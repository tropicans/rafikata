import os, io, json, threading, time
from http.server import HTTPServer, BaseHTTPRequestHandler
from unittest.mock import patch
from urllib.parse import urlparse, parse_qs

os.environ['PGDATABASE'] = 'rafikata_test'
os.environ['AI_ENDPOINT'] = ''
os.environ['GOOGLE_CLIENT_ID'] = 'test-client-id'
os.environ['GOOGLE_CLIENT_SECRET'] = 'test-client-secret'

os.environ['ADMIN_EMAIL'] = ' Admin@Example.com '
from app import ADMIN_EMAIL, app, db, wordfile

assert ADMIN_EMAIL == 'admin@example.com'

with app.app_context():
    db().execute('truncate docs, users, settings, ignore_words, jobs, correction_stats, user_collocations, user_corpus restart identity cascade')
    db().execute("insert into users(name, email, is_admin) values(%s, %s, true)", (ADMIN_EMAIL, ADMIN_EMAIL))

c = app.test_client()


def post(act, **data):
    r = c.post('/api/' + act, headers={'X-Rafi': '1'}, data=data)
    assert r.status_code == 200 and not (r.json if r.is_json else {}).get('error'), r.data[:200]
    return r.json if r.is_json else r.data


def google_login_as(email, name='Tester', verified=True):
    r = c.get('/auth/google')
    assert r.status_code == 302
    qs = parse_qs(urlparse(r.headers['Location']).query)
    state = qs['state'][0]

    class FakeResp:
        ok = True
        def json(self):
            return {'id_token': 'fake-jwt'}

    with patch('app.http_requests.post', return_value=FakeResp()), \
         patch('app.id_token.verify_oauth2_token', return_value={
             'email': email,
             'email_verified': verified,
             'name': name,
         }):
        return c.get('/auth/google/callback', query_string={'code': 'abc', 'state': state})


# Behind Cloudflare Tunnel (CF-Visitor: {"scheme":"https"}), redirect_uri must use https://
r_cf = c.get('/auth/google', headers={'Host': 'rafikata.yudhiar.fun', 'CF-Visitor': '{"scheme":"https"}'})
assert r_cf.status_code == 302
cf_redirect = parse_qs(urlparse(r_cf.headers['Location']).query)['redirect_uri'][0]
assert cf_redirect == 'https://rafikata.yudhiar.fun/auth/google/callback', cf_redirect

# Unregistered user cannot log in
r_unreg = google_login_as('stranger@gmail.com')
assert r_unreg.status_code == 302 and 'auth_error=unregistered' in r_unreg.headers['Location']

# Configured admin logs in
r_admin = google_login_as(ADMIN_EMAIL, 'Admin Utama')
assert r_admin.status_code == 302 and r_admin.headers['Location'].endswith('/')
st = post('state')
assert st['admin'] is True and st['email'] == ADMIN_EMAIL

# Admin registers another Google account
post('add_user', email='user@gmail.com', display_name='Pengguna Biasa')

# Local dictionary DOCX workflow
d = wordfile.Document()
p = d.add_paragraph('🙂 ')
p.add_run('Sy').bold = True
p.add_run('a untk untk')
d.add_table(rows=1, cols=1).cell(0, 0).text = 'recieved'
d.sections[0].header.paragraphs[0].text = 'speling'
buf = io.BytesIO()
d.save(buf)
buf.seek(0)
doc_id = post('upload', file=(buf, 'test.docx'))['id']
assert len(post('open', id=doc_id)['changes']) == 5
post('save', id=doc_id, statuses=json.dumps(['yes', 'no', '', 'yes', 'yes']))
result = wordfile.Document(io.BytesIO(post('download', id=doc_id)))
assert result.paragraphs[0].text == '🙂 Saya untk untk'
assert result.paragraphs[0].runs[1].bold
assert result.tables[0].cell(0, 0).text == 'received'
assert result.sections[0].header.paragraphs[0].text == 'spelling'

# Decisions on distant paragraphs must survive undo and export.
long_doc = wordfile.Document()
long_doc.add_paragraph().add_run('untk').bold = True
for _ in range(14):
    long_doc.add_paragraph('Isi laporan.')
long_doc.add_paragraph().add_run('speling').italic = True
long_buf = io.BytesIO()
long_doc.save(long_buf)
long_buf.seek(0)
long_id = post('upload', file=(long_buf, 'review.docx'))['id']
assert [change['p'] for change in post('open', id=long_id)['changes']] == [0, 15]
for decisions in (['yes', ''], ['yes', 'no'], ['yes', ''], ['yes', 'no']):
    post('save', id=long_id, statuses=json.dumps(decisions))
    saved = post('open', id=long_id)['changes']
    assert [change.get('status') or '' for change in saved] == decisions
exported = wordfile.Document(io.BytesIO(post('download', id=long_id)))
assert exported.paragraphs[0].text == 'untuk' and exported.paragraphs[0].runs[0].bold
assert exported.paragraphs[15].text == 'speling' and exported.paragraphs[15].runs[0].italic


# Mock OpenAI-compatible server for /v1/models and /v1/chat/completions
class Mock(BaseHTTPRequestHandler):
    def _check_ua(self):
        ua = self.headers.get('User-Agent', '')
        if ua.startswith('Python-urllib'):
            self.send_response(403)
            self.end_headers()
            self.wfile.write(b'Forbidden')
            return False
        return True

    def do_GET(self):
        if not self._check_ua():
            return
        assert self.path == '/v1/models'
        assert self.headers['Authorization'] == 'Bearer test_secret'
        self.send_response(200)
        self.end_headers()
        self.wfile.write(json.dumps({'data': [{'id': 'gpt-4o-mini'}, {'id': 'test-model'}]}).encode())

    def do_POST(self):
        if not self._check_ua():
            return
        assert self.path == '/v1/chat/completions'
        assert self.headers['Authorization'] == 'Bearer test_secret'
        body = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        assert body['model'] == 'test-model'
        assert body['temperature'] == 0
        self.send_response(200)
        self.end_headers()
        payload = json.dumps({'fixes': [dict(p=1, old='Sya', new='Saya'), dict(p='bad', old='x', new='y'), {'old': 'missing_p'}]})
        self.wfile.write(json.dumps({'choices': [{'message': {'content': 'Here is JSON:\n```json\n' + payload + '\n```'}}]}).encode())


server = HTTPServer(('127.0.0.1', 0), Mock)
threading.Thread(target=server.serve_forever, daemon=True).start()
endpoint_base = f'http://127.0.0.1:{server.server_port}/v1'

# Admin queries models from endpoint + API key, then saves AI config
models_res = post('query_models', endpoint=endpoint_base, api_key='test_secret')
assert models_res['models'] == ['gpt-4o-mini', 'test-model']
post('save_ai', endpoint=endpoint_base, api_key='test_secret', model='test-model')

# Switch to registered Google user
post('logout')
r_user = google_login_as('user@gmail.com', 'User Satu')
assert r_user.status_code == 302 and r_user.headers['Location'].endswith('/')
user_st = post('state')
assert user_st['admin'] is False and not user_st['docs']

# Non-admin cannot access admin endpoints
for act in ['admin_data', 'add_user', 'delete_user', 'query_models', 'save_ai']:
    assert c.post('/api/' + act, headers={'X-Rafi': '1'}).status_code == 403

# Non-admin cannot access admin's doc
for act in ['open', 'download', 'delete', 'save']:
    assert c.post('/api/' + act, headers={'X-Rafi': '1'}, data={'id': doc_id}).status_code == 404

# User runs AI check using admin-configured endpoint & model
ai = post('upload', sample=1, host='127.0.0.1')
assert len(post('open', **ai)['changes']) == 1

# v1.4: exercise the web client's asynchronous path with a real DOCX,
# the isolated test database and the mock OAuth and AI providers.
upload = post('upload', file=(io.BytesIO(wordfile.sample()), 'mobile-review.docx'),
              host='127.0.0.1', **{'async': '1'})
deadline = time.monotonic() + 15
while True:
    job = post('job_status', id=upload['job_id'])
    if job['status'] == 'done':
        break
    assert job['status'] != 'error' and time.monotonic() < deadline, job['status']
    time.sleep(0.1)
review_id = job['doc_id']
assert len(post('open', id=review_id)['changes']) == 1
for decision, expected in [('no', 'Sya '), ('', 'Sya '), ('yes', 'Saya ')]:
    post('save', id=review_id, statuses=json.dumps([decision]))
    output = wordfile.Document(io.BytesIO(post('download', id=review_id)))
    assert output.paragraphs[1].text.startswith(expected)
    assert output.paragraphs[0].text == 'Laporan kegiatan'

# Phase 1: ConnectionPool, v1.1 schema objects, and per-user document quota pruning
import app as app_module
assert app_module.pool.max_size == 10
with app.app_context():
    cols = {r['column_name'] for r in db().execute("select column_name from information_schema.columns where table_name='docs'")}
    assert 'created_at' in cols
    idxs = {r['indexname'] for r in db().execute("select indexname from pg_indexes where tablename in ('docs','ignore_words','jobs')")}
    assert {'idx_docs_owner_seq', 'idx_ignore_words_global', 'idx_ignore_words_user', 'idx_jobs_owner_created'} <= idxs

with patch.object(app_module, 'MAX_DOCS_PER_USER', 2):
    d1 = post('upload', sample=1, host='127.0.0.1')['id']
    d2 = post('upload', sample=1, host='127.0.0.1')['id']
    d3 = post('upload', sample=1, host='127.0.0.1')['id']
    user_doc_ids = [d['id'] for d in post('state')['docs']]
    assert len(user_doc_ids) == 2 and d3 in user_doc_ids and d2 in user_doc_ids and d1 not in user_doc_ids

# Phase 2: Security tests (SEC-01..SEC-04)
# SEC-01: admin_data masks API key; save_ai preserves key when blank; query_models falls back to saved key
post('logout')
google_login_as(ADMIN_EMAIL, 'Admin Utama')
adm = post('admin_data')
assert adm['ai']['has_api_key'] is True
assert adm['ai']['api_key'] == 'tes••••cret', adm['ai']['api_key']
post('save_ai', endpoint=endpoint_base, api_key='', model='gpt-4o-mini')
with app.app_context():
    assert app_module.ai_config()['key'] == 'test_secret'
assert post('query_models', endpoint=endpoint_base, api_key='')['models'] == ['gpt-4o-mini', 'test-model']

# SEC-02: Session cookie HttpOnly and adaptive Secure over HTTPS proxy
r_https = c.post('/api/logout', headers={'X-Rafi': '1', 'CF-Visitor': '{"scheme":"https"}'})
set_cookie = r_https.headers.get('Set-Cookie', '')
assert 'HttpOnly' in set_cookie and 'Secure' in set_cookie, set_cookie

# SEC-03: Reject non-ZIP file disguised as .docx
google_login_as('user@gmail.com', 'User Satu')
bad_docx = c.post('/api/upload', headers={'X-Rafi': '1'}, data={'file': (io.BytesIO(b'not-a-zip'), 'fake.docx'), 'host': '127.0.0.1'})
assert bad_docx.status_code == 200 and bad_docx.json.get('error')

# SEC-04: Reject cloud metadata & non-HTTP(S) AI endpoints
google_login_as(ADMIN_EMAIL, 'Admin Utama')
for bad_url in ['ftp://example.com', 'http://169.254.169.254/latest/meta-data', 'http://metadata.google.internal/computeMetadata/v1']:
    r_bad = c.post('/api/save_ai', headers={'X-Rafi': '1'}, data={'endpoint': bad_url, 'api_key': '', 'model': ''})
    assert r_bad.json.get('error'), bad_url

# Phase 3: Reliability tests (REL-01..REL-04)
# REL-01: Async AI job & /api/job_status polling
post('save_ai', endpoint=endpoint_base, api_key='', model='test-model')
google_login_as('user@gmail.com', 'User Satu')
job_res = post('upload', sample=1, host='127.0.0.1', **{'async': 1})
assert 'job_id' in job_res
import time
for _ in range(30):
    st_job = post('job_status', id=job_res['job_id'])
    if st_job['status'] == 'done':
        break
    time.sleep(0.05)
assert st_job['status'] == 'done' and st_job['doc_id']
assert len(post('open', id=st_job['doc_id'])['changes']) == 1

# REL-02: ask() retries on 429/503 with backoff
class FlakyResp:
    def __init__(self, code, data=None):
        self.status_code = code
        self._data = data or {}
    def raise_for_status(self):
        if self.status_code >= 400:
            raise wordfile.requests.HTTPError(response=self)
    def json(self):
        return self._data

calls = []
def flaky_post(*args, **kwargs):
    calls.append(1)
    if len(calls) < 3:
        return FlakyResp(429)
    return FlakyResp(200, {'choices': [{'message': {'content': '{"fixes":[]}'}}]})

with patch('wordfile.requests.post', side_effect=flaky_post):
    assert wordfile.ask({'url': endpoint_base, 'model': 'test-model', 'key': 'k'}, {0: 'halo'}, max_retries=2, backoff_base=0.01) == []
assert len(calls) == 3

# REL-04: export() raises ValueError on offset mismatch (not AssertionError)
try:
    wordfile.export(wordfile.sample(), [{'p': 0, 'a': 0, 'old': 'WRONG_WORD', 'new': 'x'}])
    assert False, 'Expected ValueError'
except ValueError:
    pass

# Phase 4: UX & Export tests (UX-01..UX-05)
# UX-03: Personal and global ignore_words filtering
google_login_as(ADMIN_EMAIL, 'Admin Utama')
post('save_ai', endpoint='', api_key='', model='')  # switch to local dictionary
google_login_as('user@gmail.com', 'User Satu')
post('add_ignore', word='aktifitas')
d_ig = wordfile.Document()
d_ig.add_paragraph('Sya mencatat aktifitas dan resiko.')
buf_ig = io.BytesIO()
d_ig.save(buf_ig)
buf_ig.seek(0)
ig_doc_id = post('upload', file=(buf_ig, 'ignore_test.docx'))['id']
ig_changes = post('open', id=ig_doc_id)['changes']
assert all(ch['old'] != 'aktifitas' for ch in ig_changes)
assert any(ch['old'] == 'resiko' for ch in ig_changes)

# Admin global ignore word
google_login_as(ADMIN_EMAIL, 'Admin Utama')
post('add_ignore', word='resiko', scope='global')
google_login_as('user@gmail.com', 'User Satu')
buf_ig2 = io.BytesIO()
d_ig.save(buf_ig2)
buf_ig2.seek(0)
ig_doc_id2 = post('upload', file=(buf_ig2, 'ignore_test2.docx'))['id']
ig_changes2 = post('open', id=ig_doc_id2)['changes']
assert all(ch['old'] not in ('aktifitas', 'resiko') for ch in ig_changes2)
assert len(post('list_ignore')['global_words']) == 1

# UX-01: Inline custom edit via save(edits=...)
post('save', id=ig_doc_id, statuses=json.dumps(['yes', 'yes']), edits=json.dumps({'0': 'Aku'}))
opened_ig = post('open', id=ig_doc_id)
assert opened_ig['changes'][0]['new'] == 'Aku'

# UX-04: Track Changes export (<w:del> and <w:ins>)
tc_bytes = post('download', id=ig_doc_id, track_changes=1)
import zipfile
with zipfile.ZipFile(io.BytesIO(tc_bytes)) as zf:
    doc_xml = zf.read('word/document.xml').decode('utf-8')
assert '<w:del ' in doc_xml and '<w:ins ' in doc_xml and 'Aku' in doc_xml

# UX-05: state returns created_at and summary stats
st_u = post('state')
assert st_u['docs'][0]['created_at'] and 'total' in st_u['docs'][0] and 'approved' in st_u['docs'][0]

# Phase 5: Learning Memory & Corpus Extraction (LRN-01..LRN-03)
with app.app_context():
    ext = db().execute("select extname from pg_extension where extname='pg_trgm'").fetchone()
    assert ext is not None, 'pg_trgm extension must be enabled'
    idxs5 = {r['indexname'] for r in db().execute("select indexname from pg_indexes where tablename in ('correction_stats','user_collocations','user_corpus')")}
    assert {'idx_user_collocations_trgm', 'idx_user_corpus_trgm', 'idx_correction_stats_old'} <= idxs5
    cs_row = db().execute("select accepted_count, rejected_count from correction_stats where old_word='sya' and new_word='aku'").fetchone()
    assert cs_row and cs_row['accepted_count'] >= 1
    # Undo ('') decrements accepted_count
    post('save', id=ig_doc_id, statuses=json.dumps(['', 'yes']))
    cs_row2 = db().execute("select accepted_count from correction_stats where old_word='sya' and new_word='aku'").fetchone()
    assert cs_row2['accepted_count'] == cs_row['accepted_count'] - 1
    # User collocations & corpus populated for user@gmail.com only
    uid_row = db().execute("select id from users where email='user@gmail.com'").fetchone()
    assert db().execute("select count(*) as c from user_collocations where owner=%s", (uid_row['id'],)).fetchone()['c'] > 0
    assert db().execute("select count(*) as c from user_corpus where owner=%s", (uid_row['id'],)).fetchone()['c'] > 0

# Phase 6: Hybrid Retrieval, Phrase Fixes (2-3 words), & Learning UI APIs (LRN-04..LRN-06)
with app.app_context():
    ctx_u = app_module.retrieve_learning_context(db(), uid_row['id'], ['Tim mencatat resiko pengiriman.'])
    assert 'Preferred fixes:' in ctx_u and 'User common phrases:' in ctx_u and 'User reference lines:' in ctx_u

# LRN-05: 2-3 word phrase fix ('di kirim' -> 'dikirim') accepted by wordfile.check()
with patch('wordfile.ask', return_value=[{'p': 0, 'old': 'di kirim', 'new': 'dikirim'}]):
    phrase_fixes = wordfile.check(['Surat sudah di kirim kemarin.'], {'url': endpoint_base, 'model': 'test-model', 'key': 'k'}, learned_context=ctx_u)
assert len(phrase_fixes) == 1 and phrase_fixes[0]['old'] == 'di kirim' and phrase_fixes[0]['new'] == 'dikirim'

# LRN-06: learning_stats & reset_learning
st_lrn = post('learning_stats')
assert st_lrn['collocations'] > 0 and st_lrn['snippets'] > 0 and st_lrn['global_patterns'] > 0
post('reset_learning')
st_lrn2 = post('learning_stats')
assert st_lrn2['collocations'] == 0 and st_lrn2['snippets'] == 0

# Quick task: double/trailing spaces, punctuation/consistency spans, and matrix DOCX export
d_sp = wordfile.Document()
d_sp.add_paragraph('kepada DPR  RI serta   ')
d_sp.add_paragraph('Pembinaan, pengawasan dan evaluasi Anak serta anak.')
buf_sp = io.BytesIO()
d_sp.save(buf_sp)
buf_sp.seek(0)
sp_id = post('upload', file=(buf_sp, 'spasi.docx'))['id']
sp_changes = post('open', id=sp_id)['changes']
assert any(ch['old'] == '  ' and ch['new'] == ' ' and ch['cat'] == 'Kelebihan Spasi' for ch in sp_changes)
assert any(ch['old'] == '   ' and ch['new'] == '' and ch['cat'] == 'Kelebihan Spasi' for ch in sp_changes)
assert 'Anak (1x)' in wordfile.extract_doc_consistency(['Anak dan anak.'])

with patch('wordfile.ask', return_value=[{'p': 0, 'old': 'pengawasan dan evaluasi', 'new': 'pengawasan, dan evaluasi', 'cat': 'Tanda Baca (EYD V)', 'reason': 'Kurang koma serial'}]):
    punc_fixes = wordfile.check(['Pembinaan, pengawasan dan evaluasi.'], {'url': endpoint_base, 'model': 'test-model', 'key': 'k'})
assert any(f['old'] == 'pengawasan dan evaluasi' and f['cat'] == 'Tanda Baca (EYD V)' for f in punc_fixes)

mx_bytes = post('download_matrix', id=sp_id)
mx_doc = wordfile.Document(io.BytesIO(mx_bytes))
assert len(mx_doc.tables) == 1 and len(mx_doc.tables[0].rows) >= 3

server.shutdown()
print('OK: Google login, admin panel, AI model query, DOCX, Phase 1-6 + Matrix/Spacing')
