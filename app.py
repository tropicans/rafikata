import os, io, json, secrets, re, atexit, ipaddress, logging, threading
import psycopg
import requests as http_requests
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool
from urllib.parse import urlsplit, urlencode
from flask import Flask, request, session, g, abort, send_file, redirect, url_for
from flask.sessions import SecureCookieSessionInterface
from werkzeug.middleware.proxy_fix import ProxyFix
from google.oauth2 import id_token
from google.auth.transport import requests as google_requests
import wordfile

logging.basicConfig(
    level=os.getenv('LOG_LEVEL', 'INFO').upper(),
    format='%(asctime)s %(levelname)s %(name)s: %(message)s',
)
logger = logging.getLogger('rafikata')

def valid_email(email):
    return len(email) <= 254 and bool(re.fullmatch(r'[^@\s]+@[^@\s]+\.[^@\s]+', email))


ADMIN_EMAIL = os.getenv('ADMIN_EMAIL', '').strip().lower()
if not valid_email(ADMIN_EMAIL):
    raise RuntimeError('Isi ADMIN_EMAIL di .env dengan alamat email Google yang valid.')

GOOGLE_AUTH_URL = 'https://accounts.google.com/o/oauth2/v2/auth'
GOOGLE_TOKEN_URL = 'https://oauth2.googleapis.com/token'

def is_https_request():
    forwarded_proto = request.headers.get('X-Forwarded-Proto', '').lower().split(',')[0].strip()
    cf_visitor = request.headers.get('CF-Visitor', '')
    cf_https = False
    if cf_visitor:
        try:
            cf_https = str(json.loads(cf_visitor).get('scheme', '')).lower() == 'https'
        except (ValueError, TypeError, AttributeError):
            cf_https = '"https"' in cf_visitor.lower()
    return request.is_secure or forwarded_proto == 'https' or cf_https


class AdaptiveSessionInterface(SecureCookieSessionInterface):
    def get_cookie_secure(self, app):
        return is_https_request()


app = Flask(__name__)
app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)
app.config.update(
    SECRET_KEY=os.environ['SESSION_SECRET'],
    MAX_CONTENT_LENGTH=11 * 1024**2,
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE='Lax',
)
app.session_interface = AdaptiveSessionInterface()


def google_creds():
    return (
        os.getenv('GOOGLE_CLIENT_ID', '').strip(),
        os.getenv('GOOGLE_CLIENT_SECRET', '').strip(),
    )


MAX_DOCS_PER_USER = max(1, int(os.getenv('MAX_DOCS_PER_USER', '25') or '25'))
MAX_USER_COLLOCATIONS = 500
MAX_USER_CORPUS = 300

pool = ConnectionPool(
    kwargs={'autocommit': True, 'row_factory': dict_row},
    min_size=1,
    max_size=10,
    check=ConnectionPool.check_connection,
)
atexit.register(pool.close)


def db():
    if 'db' not in g:
        g.db = pool.getconn()
    return g.db


@app.teardown_appcontext
def close(exc):
    conn = g.pop('db', None)
    if conn is not None:
        pool.putconn(conn)


def one(sql, *args):
    return db().execute(sql, args).fetchone()


def get_settings():
    rows = db().execute('select key, value from settings').fetchall()
    return {r['key']: r['value'] for r in rows}


def record_user_learning(conn, uid, doc_id, lines):
    collocations = wordfile.extract_collocations(lines)
    snippets = wordfile.extract_corpus_snippets(lines)
    for phrase, freq in collocations:
        conn.execute(
            'insert into user_collocations(owner, phrase, freq) values(%s, %s, %s) '
            'on conflict (owner, phrase) do update set freq = user_collocations.freq + excluded.freq, updated_at = now()',
            (uid, phrase, freq),
        )
    if collocations:
        conn.execute(
            'delete from user_collocations where owner=%s and phrase not in '
            '(select phrase from user_collocations where owner=%s order by freq desc, updated_at desc limit %s)',
            (uid, uid, MAX_USER_COLLOCATIONS),
        )
    if snippets:
        conn.execute('delete from user_corpus where owner=%s and doc_id=%s', (uid, doc_id))
        for snip in snippets:
            conn.execute('insert into user_corpus(owner, doc_id, snippet) values(%s, %s, %s)', (uid, doc_id, snip))
        conn.execute(
            'delete from user_corpus where owner=%s and id not in '
            '(select id from user_corpus where owner=%s order by created_at desc, id desc limit %s)',
            (uid, uid, MAX_USER_CORPUS),
        )


def update_correction_stats(conn, old_word, new_word, acc_delta, rej_delta):
    if not acc_delta and not rej_delta:
        return
    ow = old_word.strip().lower()
    nw = new_word.strip().lower()
    if not ow or not nw or ow == nw:
        return
    conn.execute(
        'insert into correction_stats(old_word, new_word, accepted_count, rejected_count) values(%s, %s, %s, %s) '
        'on conflict (old_word, new_word) do update set '
        'accepted_count = greatest(0, correction_stats.accepted_count + %s), '
        'rejected_count = greatest(0, correction_stats.rejected_count + %s), '
        'updated_at = now()',
        (ow, nw, max(0, acc_delta), max(0, rej_delta), acc_delta, rej_delta),
    )


def retrieve_learning_context(conn, uid, lines):
    query = ' '.join(' '.join(lines).split())[:500]
    parts = []
    preferred = conn.execute(
        'select old_word, new_word from correction_stats '
        'where accepted_count > rejected_count '
        'order by (accepted_count - rejected_count) desc, updated_at desc limit 10'
    ).fetchall()
    if preferred:
        parts.append('Preferred fixes: ' + '; '.join(f"{r['old_word']}->{r['new_word']}" for r in preferred))
    rejected = conn.execute(
        'select old_word, new_word from correction_stats '
        'where rejected_count >= 2 and rejected_count > accepted_count '
        'order by (rejected_count - accepted_count) desc, updated_at desc limit 10'
    ).fetchall()
    if rejected:
        parts.append('Frequently rejected (avoid): ' + '; '.join(f"{r['old_word']}->{r['new_word']}" for r in rejected))
    if query:
        colls = conn.execute(
            'select phrase from user_collocations where owner=%s '
            'order by similarity(phrase, %s) desc, freq desc limit 8',
            (uid, query),
        ).fetchall()
        if colls:
            parts.append('User common phrases: ' + ', '.join(r['phrase'] for r in colls))
        snips = conn.execute(
            'select snippet from user_corpus where owner=%s '
            'order by similarity(snippet, %s) desc, id desc limit 4',
            (uid, query),
        ).fetchall()
        if snips:
            parts.append('User reference lines:\n' + '\n'.join('- ' + r['snippet'] for r in snips))
    return '\n'.join(parts)


def get_ignore_words(conn, uid):
    rows = conn.execute(
        'select word from ignore_words where owner is null or owner=%s',
        (uid,),
    ).fetchall()
    return {r['word'] for r in rows}


def ai_config():
    s = get_settings()
    url = s.get('ai_endpoint', '').strip()
    if not url:
        return None
    return dict(
        url=url,
        model=s.get('ai_model', '').strip(),
        key=s.get('ai_api_key', '').strip(),
    )


with app.app_context():
    db().execute('''
    create extension if not exists pg_trgm;
    create table if not exists users(
        id integer generated by default as identity (start with 2) primary key,
        name text unique,
        pwd text,
        email text unique,
        display_name text,
        is_admin boolean not null default false
    );
    alter table users add column if not exists email text unique;
    alter table users add column if not exists display_name text;
    alter table users add column if not exists is_admin boolean not null default false;
    create table if not exists docs(
        id text primary key,
        owner integer references users(id),
        name text,
        raw bytea,
        changes text,
        mode text,
        seq bigint generated always as identity,
        created_at timestamptz not null default now()
    );
    alter table docs add column if not exists created_at timestamptz not null default now();
    create index if not exists idx_docs_owner_seq on docs(owner, seq desc);
    create table if not exists ignore_words(
        id integer generated by default as identity primary key,
        owner integer references users(id) on delete cascade,
        word text not null,
        created_at timestamptz not null default now()
    );
    create unique index if not exists idx_ignore_words_global on ignore_words(word) where owner is null;
    create unique index if not exists idx_ignore_words_user on ignore_words(owner, word) where owner is not null;
    create table if not exists jobs(
        id text primary key,
        owner integer references users(id) on delete cascade,
        name text not null,
        status text not null default 'pending',
        total_batches integer not null default 0,
        done_batches integer not null default 0,
        doc_id text,
        error text,
        created_at timestamptz not null default now(),
        updated_at timestamptz not null default now()
    );
    create index if not exists idx_jobs_owner_created on jobs(owner, created_at desc);
    create table if not exists correction_stats(
        old_word text not null,
        new_word text not null,
        accepted_count integer not null default 0,
        rejected_count integer not null default 0,
        updated_at timestamptz not null default now(),
        primary key (old_word, new_word)
    );
    create index if not exists idx_correction_stats_old on correction_stats(old_word);
    create table if not exists user_collocations(
        owner integer not null references users(id) on delete cascade,
        phrase text not null,
        freq integer not null default 1,
        updated_at timestamptz not null default now(),
        primary key (owner, phrase)
    );
    create index if not exists idx_user_collocations_trgm on user_collocations using gin (phrase gin_trgm_ops);
    create table if not exists user_corpus(
        id integer generated by default as identity primary key,
        owner integer not null references users(id) on delete cascade,
        doc_id text,
        snippet text not null,
        created_at timestamptz not null default now()
    );
    create index if not exists idx_user_corpus_owner_created on user_corpus(owner, created_at desc);
    create index if not exists idx_user_corpus_trgm on user_corpus using gin (snippet gin_trgm_ops);
    create table if not exists settings(
        key text primary key,
        value text not null default ''
    );
    ''')
    if not one('select 1 from users where email=%s', ADMIN_EMAIL):
        db().execute(
            'insert into users(name, email, is_admin) values(%s, %s, true) on conflict do nothing',
            (ADMIN_EMAIL, ADMIN_EMAIL),
        )
    db().execute('update users set is_admin=true where email=%s', (ADMIN_EMAIL,))
    for k, env_k in (('ai_endpoint', 'AI_ENDPOINT'), ('ai_api_key', 'AI_API_KEY'), ('ai_model', 'AI_MODEL')):
        db().execute(
            'insert into settings(key, value) values(%s, %s) on conflict (key) do nothing',
            (k, os.getenv(env_k, '').strip()),
        )


@app.after_request
def secure(r):
    r.headers.update({'Cache-Control': 'no-store', 'X-Frame-Options': 'DENY', 'X-Content-Type-Options': 'nosniff'})
    return r


@app.get('/')
def index():
    return app.send_static_file('index.html')


def google_redirect_uri():
    """Return the Google OAuth callback URL, honoring proxy HTTPS headers."""
    scheme = 'https' if is_https_request() else request.scheme
    return url_for('google_callback', _external=True, _scheme=scheme)


def mask_api_key(key):
    key = (key or '').strip()
    if not key:
        return ''
    if len(key) <= 6:
        return '••••'
    return key[:3] + '••••' + key[-4:]


BLOCKED_AI_HOSTS = {'metadata.google.internal', 'metadata.goog', '0.0.0.0'}


def validate_ai_endpoint(url):
    try:
        parts = urlsplit(url)
    except ValueError:
        return 'URL endpoint tidak valid.'
    if parts.scheme not in ('http', 'https') or not parts.hostname:
        return 'Masukkan URL endpoint yang diawali http:// atau https://.'
    host = parts.hostname.lower().rstrip('.')
    if host in BLOCKED_AI_HOSTS:
        return 'Host endpoint AI tidak diizinkan.'
    try:
        ip = ipaddress.ip_address(host)
        if ip.is_link_local or ip.is_unspecified:
            return 'Alamat IP endpoint AI tidak diizinkan.'
    except ValueError:
        pass
    return None


@app.get('/auth/google')
def google_login():
    client_id, client_secret = google_creds()
    if not client_id or not client_secret:
        return redirect('/?' + urlencode({'auth_error': 'config'}))
    state = secrets.token_urlsafe(24)
    session['oauth_state'] = state
    redirect_uri = google_redirect_uri()
    params = urlencode({
        'client_id': client_id,
        'redirect_uri': redirect_uri,
        'response_type': 'code',
        'scope': 'openid email profile',
        'state': state,
        'prompt': 'select_account',
    })
    return redirect(GOOGLE_AUTH_URL + '?' + params)


@app.get('/auth/google/callback')
def google_callback():
    if request.args.get('error'):
        return redirect('/?' + urlencode({'auth_error': 'cancelled'}))
    expected_state = session.pop('oauth_state', None)
    if not expected_state or request.args.get('state') != expected_state:
        return redirect('/?' + urlencode({'auth_error': 'state'}))
    code = request.args.get('code')
    if not code:
        return redirect('/?' + urlencode({'auth_error': 'failed'}))
    client_id, client_secret = google_creds()
    if not client_id or not client_secret:
        return redirect('/?' + urlencode({'auth_error': 'config'}))
    redirect_uri = google_redirect_uri()
    try:
        resp = http_requests.post(
            GOOGLE_TOKEN_URL,
            data={
                'code': code,
                'client_id': client_id,
                'client_secret': client_secret,
                'redirect_uri': redirect_uri,
                'grant_type': 'authorization_code',
            },
            timeout=15,
        )
        tok = resp.json()
        raw_id_token = tok.get('id_token')
        if not resp.ok or not raw_id_token:
            return redirect('/?' + urlencode({'auth_error': 'failed'}))
        info = id_token.verify_oauth2_token(raw_id_token, google_requests.Request(), client_id)
    except Exception as exc:
        logger.warning('Google OAuth callback failed: %s', type(exc).__name__)
        return redirect('/?' + urlencode({'auth_error': 'failed'}))
    if not info.get('email_verified'):
        return redirect('/?' + urlencode({'auth_error': 'unverified'}))
    email = info.get('email', '').strip().lower()
    if not email:
        return redirect('/?' + urlencode({'auth_error': 'failed'}))
    row = one('select * from users where email=%s', email)
    if not row:
        return redirect('/?' + urlencode({'auth_error': 'unregistered', 'email': email}))
    display_name = (info.get('name') or '').strip()
    if display_name and display_name != row.get('display_name'):
        db().execute('update users set display_name=%s where id=%s', (display_name, row['id']))
    session.clear()
    session['uid'] = row['id']
    return redirect('/')


@app.post('/api/<action>')
def api(action):
    if request.headers.get('X-Rafi') != '1':
        abort(403)
    f = request.form
    uid = session.get('uid')
    user = one('select id, name, email, display_name, is_admin from users where id=%s', uid)
    cfg = ai_config()
    client_id, client_secret = google_creds()
    if action == 'state':
        result = dict(
            google_ready=bool(client_id and client_secret),
            name=user and (user['display_name'] or user['email'] or user['name']),
            email=user and user['email'],
            admin=bool(user and user['is_admin']),
            ai=bool(cfg),
        )
        if user:
            doc_rows = db().execute(
                'select id, name, mode, changes, created_at from docs where owner=%s order by seq desc',
                (uid,),
            ).fetchall()
            docs_out = []
            for r in doc_rows:
                try:
                    cs = json.loads(r['changes'] or '[]')
                except (ValueError, TypeError):
                    cs = []
                approved = sum(1 for c in cs if c.get('status') == 'yes')
                pending = sum(1 for c in cs if not c.get('status'))
                docs_out.append(dict(
                    id=r['id'],
                    name=r['name'],
                    mode=r['mode'],
                    total=len(cs),
                    approved=approved,
                    pending=pending,
                    created_at=r['created_at'].isoformat() if r.get('created_at') else '',
                ))
            result['docs'] = docs_out
            if cfg:
                result['host'] = urlsplit(cfg['url']).hostname
        return result
    if action == 'logout':
        session.clear()
        return {}
    if not user:
        abort(401)
    if action in ('admin_data', 'add_user', 'delete_user', 'query_models', 'save_ai'):
        if not user['is_admin']:
            abort(403)
        if action == 'admin_data':
            s = get_settings()
            users = [
                dict(r)
                for r in db().execute(
                    'select id, email, display_name, is_admin from users where email is not null order by is_admin desc, email asc'
                )
            ]
            raw_key = s.get('ai_api_key', '')
            return dict(
                users=users,
                ai=dict(
                    endpoint=s.get('ai_endpoint', ''),
                    api_key=mask_api_key(raw_key),
                    has_api_key=bool(raw_key.strip()),
                    model=s.get('ai_model', ''),
                ),
            )
        if action == 'add_user':
            email = f.get('email', '').strip().lower()
            display_name = f.get('display_name', '').strip()
            if not valid_email(email):
                return dict(error='Masukkan alamat email Google yang valid.')
            if len(display_name) > 100:
                return dict(error='Nama tampilan maksimal 100 karakter.')
            try:
                db().execute(
                    'insert into users(name, email, display_name, is_admin) values(%s, %s, %s, %s)',
                    (email, email, display_name or None, email == ADMIN_EMAIL),
                )
            except psycopg.IntegrityError:
                return dict(error='Akun Google tersebut sudah terdaftar.')
            return {}
        if action == 'delete_user':
            try:
                target_id = int(f.get('id', 0))
            except ValueError:
                abort(400)
            target = one('select id, is_admin from users where id=%s', target_id)
            if not target:
                abort(404)
            if target['is_admin']:
                return dict(error='Akun admin utama tidak dapat dihapus.')
            with db().transaction():
                db().execute('delete from docs where owner=%s', (target_id,))
                db().execute('delete from users where id=%s', (target_id,))
            return {}
        if action == 'query_models':
            endpoint = f.get('endpoint', '').strip()
            api_key = f.get('api_key', '').strip()
            err = validate_ai_endpoint(endpoint)
            if err:
                return dict(error=err)
            if not api_key:
                s = get_settings()
                if endpoint == s.get('ai_endpoint', '').strip():
                    api_key = s.get('ai_api_key', '').strip()
            try:
                models = wordfile.list_models(endpoint, api_key)
            except Exception as exc:
                logger.warning('query_models failed for host %s: %s', urlsplit(endpoint).hostname, type(exc).__name__)
                return dict(error='Gagal memuat daftar model dari endpoint. Periksa URL endpoint, API key, dan koneksi jaringan.')
            return dict(models=models)
        if action == 'save_ai':
            endpoint = f.get('endpoint', '').strip()
            api_key = f.get('api_key', '').strip()
            model = f.get('model', '').strip()
            if endpoint:
                err = validate_ai_endpoint(endpoint)
                if err:
                    return dict(error=err)
            s = get_settings()
            if not endpoint:
                api_key = ''
            elif not api_key:
                api_key = s.get('ai_api_key', '').strip()
            with db().transaction():
                for k, v in (('ai_endpoint', endpoint), ('ai_api_key', api_key), ('ai_model', model)):
                    db().execute(
                        'insert into settings(key, value) values(%s, %s) on conflict (key) do update set value=excluded.value',
                        (k, v),
                    )
            return {}
    if action == 'learning_stats':
        colls = one('select count(*) as c from user_collocations where owner=%s', uid)['c']
        snips = one('select count(*) as c from user_corpus where owner=%s', uid)['c']
        globs = one('select count(*) as c from correction_stats where accepted_count > 0 or rejected_count > 0')['c']
        return dict(collocations=colls, snippets=snips, global_patterns=globs)
    if action == 'reset_learning':
        with db().transaction():
            db().execute('delete from user_collocations where owner=%s', (uid,))
            db().execute('delete from user_corpus where owner=%s', (uid,))
        return {}
    if action == 'list_ignore':
        personal = [
            dict(r) for r in db().execute(
                'select id, word, created_at from ignore_words where owner=%s order by word asc',
                (uid,),
            )
        ]
        global_words = [
            dict(r) for r in db().execute(
                'select id, word, created_at from ignore_words where owner is null order by word asc'
            )
        ]
        return dict(personal=personal, global_words=global_words)
    if action == 'add_ignore':
        word = f.get('word', '').strip().lower()
        scope = f.get('scope', 'user').strip().lower()
        if not word or len(word) > 80 or any(ch.isspace() for ch in word):
            return dict(error='Masukkan satu kata pengecualian yang valid (maksimal 80 karakter).')
        if scope == 'global':
            if not user['is_admin']:
                abort(403)
            db().execute(
                'insert into ignore_words(owner, word) values(null, %s) on conflict (word) where owner is null do nothing',
                (word,),
            )
        else:
            db().execute(
                'insert into ignore_words(owner, word) values(%s, %s) on conflict (owner, word) where owner is not null do nothing',
                (uid, word),
            )
        return {}
    if action == 'delete_ignore':
        try:
            target_id = int(f.get('id', 0))
        except ValueError:
            abort(400)
        row_ig = one('select id, owner from ignore_words where id=%s', target_id)
        if not row_ig:
            abort(404)
        if row_ig['owner'] is None:
            if not user['is_admin']:
                abort(403)
        elif row_ig['owner'] != uid:
            abort(404)
        db().execute('delete from ignore_words where id=%s', (target_id,))
        return {}
    if action == 'job_status':
        job_id = f.get('id', '').strip()
        job = one(
            'select id, status, total_batches, done_batches, doc_id, error from jobs where id=%s and owner=%s',
            job_id,
            uid,
        )
        if not job:
            abort(404)
        return dict(job)
    if action == 'upload':
        if f.get('sample'):
            name, raw = 'Laporan kegiatan.docx', wordfile.sample()
        else:
            file = request.files['file']
            name, raw = file.filename, file.read()
        if not name.lower().endswith('.docx') or len(raw) > 10485760 or raw[:4] != b'PK\x03\x04':
            return dict(error='Pilih berkas DOCX yang valid maksimal 10 MB.')
        try:
            lines = [r[0] for r in wordfile.parse(raw)[1]]
        except Exception as exc:
            logger.warning('DOCX parse failed for user %s: %s', uid, type(exc).__name__)
            return dict(error='Dokumen tidak terbaca. Gunakan DOCX berisi teks tanpa kata sandi, maksimal 100.000 karakter dan 5.000 paragraf.')
        if f.get('host', '') != (urlsplit(cfg['url']).hostname if cfg else ''):
            return dict(error='Pengaturan AI berubah. Muat ulang halaman.')

        def save_doc(conn, doc_name, doc_raw, changes_list, mode_label):
            ident = secrets.token_hex(16)
            with conn.transaction():
                conn.execute(
                    'insert into docs(id,owner,name,raw,changes,mode) values(%s,%s,%s,%s,%s,%s)',
                    (ident, uid, doc_name, doc_raw, json.dumps(changes_list), mode_label),
                )
                conn.execute(
                    'delete from docs where owner=%s and id not in (select id from docs where owner=%s order by seq desc limit %s)',
                    (uid, uid, MAX_DOCS_PER_USER),
                )
                record_user_learning(conn, uid, ident, lines)
            return ident

        ignore_words = get_ignore_words(db(), uid)
        learned_ctx = retrieve_learning_context(db(), uid, lines) if cfg else ''

        if cfg and f.get('async') == '1':
            job_id = secrets.token_hex(16)
            total_batches = len(wordfile.batch_lines(lines))
            db().execute(
                'insert into jobs(id, owner, name, status, total_batches, done_batches) values(%s,%s,%s,%s,%s,%s)',
                (job_id, uid, name, 'running', total_batches, 0),
            )

            def run_job():
                try:
                    with pool.connection() as conn:
                        def on_progress(done, total):
                            conn.execute(
                                'update jobs set done_batches=%s, total_batches=%s, updated_at=now() where id=%s',
                                (done, total, job_id),
                            )

                        changes = wordfile.check(lines, cfg, progress_cb=on_progress, ignore_words=ignore_words, learned_context=learned_ctx)
                        doc_id = save_doc(conn, name, raw, changes, 'AI')
                        conn.execute(
                            'update jobs set status=%s, doc_id=%s, done_batches=%s, updated_at=now() where id=%s',
                            ('done', doc_id, total_batches, job_id),
                        )
                except Exception as exc:
                    logger.warning('Async AI job %s failed: %s', job_id, type(exc).__name__)
                    try:
                        with pool.connection() as conn:
                            conn.execute(
                                'update jobs set status=%s, error=%s, updated_at=now() where id=%s',
                                ('error', 'Pemeriksaan AI gagal. Periksa endpoint Chat Completions, model, API key, dan respons JSON.', job_id),
                            )
                    except Exception:
                        logger.exception('Failed to record job error for %s', job_id)

            threading.Thread(target=run_job, daemon=True).start()
            return dict(job_id=job_id)

        try:
            changes = wordfile.check(lines, cfg, ignore_words=ignore_words, learned_context=learned_ctx)
        except Exception as exc:
            logger.warning('AI check failed for user %s: %s', uid, type(exc).__name__)
            return dict(error='Pemeriksaan AI gagal. Periksa endpoint Chat Completions, model, API key, dan respons JSON.')
        ident = save_doc(db(), name, raw, changes, 'AI' if cfg else 'Kamus lokal')
        return dict(id=ident)
    row = one('select * from docs where owner=%s and id=%s', uid, f['id'])
    if not row:
        abort(404)
    changes = json.loads(row['changes'])
    if action == 'delete':
        db().execute('delete from docs where id=%s', (row['id'],))
    elif action == 'open':
        return dict(id=row['id'], name=row['name'], mode=row['mode'], lines=[r[0] for r in wordfile.parse(row['raw'])[1]], changes=changes)
    elif action == 'save':
        statuses = json.loads(f['statuses'])
        if len(statuses) != len(changes) or any(s not in ('yes', 'no', '') for s in statuses):
            abort(400)
        edits_raw = f.get('edits', '').strip()
        if edits_raw:
            edits = json.loads(edits_raw)
            if not isinstance(edits, dict):
                abort(400)
            for k_str, new_val in edits.items():
                try:
                    idx_i = int(k_str)
                except (TypeError, ValueError):
                    abort(400)
                if idx_i < 0 or idx_i >= len(changes) or not isinstance(new_val, str):
                    abort(400)
                cleaned = new_val.strip()
                if not cleaned or len(cleaned) > 120 or '\n' in cleaned or '\r' in cleaned:
                    abort(400)
                changes[idx_i]['new'] = cleaned
        with db().transaction():
            for c, s in zip(changes, statuses):
                prev_s = c.get('status', '')
                if prev_s != s:
                    acc_d = (1 if s == 'yes' else 0) - (1 if prev_s == 'yes' else 0)
                    rej_d = (1 if s == 'no' else 0) - (1 if prev_s == 'no' else 0)
                    update_correction_stats(db(), c['old'], c['new'], acc_d, rej_d)
                c['status'] = s
            db().execute('update docs set changes=%s where id=%s', (json.dumps(changes), row['id']))
    elif action == 'download':
        track = f.get('track_changes') == '1'
        author = user['display_name'] or user['email'] or 'RafiKata'
        try:
            data = wordfile.export(
                row['raw'],
                [c for c in changes if c.get('status') == 'yes'],
                track_changes=track,
                author=author,
            )
        except ValueError as exc:
            logger.warning('Export failed for doc %s: %s', row['id'], exc)
            return dict(error='Gagal mengekspor dokumen karena ketidaksesuaian posisi teks.'), 400
        return send_file(io.BytesIO(data), download_name='hasil.docx', as_attachment=True)
    elif action == 'download_matrix':
        lines = [r[0] for r in wordfile.parse(row['raw'])[1]]
        data = wordfile.export_matrix(row['name'], lines, changes)
        return send_file(io.BytesIO(data), download_name='matriks-temuan.docx', as_attachment=True)
    else:
        abort(404)
    return {}


if __name__ == '__main__':
    from waitress import serve
    serve(app, host='0.0.0.0', port=18826, threads=8)
