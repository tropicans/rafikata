const $ = s => document.querySelector(s)
const main = $('main')
const nav = $('nav')
const toast = $('#toast')
const themeBtn = $('#theme-toggle')
const accountToggle = $('#account-toggle')
const mobileLayout = matchMedia('(max-width:760px)')

function closeMenu() {
  accountToggle.setAttribute('aria-expanded', 'false')
}

function arrangeAccount() {
  closeMenu()
  const compact = mobileLayout.matches && !!state?.name
  accountToggle.hidden = !compact
  if (compact) nav.append(themeBtn)
  else nav.after(themeBtn)
}

accountToggle.onclick = () => {
  accountToggle.setAttribute('aria-expanded', String(accountToggle.getAttribute('aria-expanded') !== 'true'))
}
mobileLayout.addEventListener('change', arrangeAccount)
document.addEventListener('click', e => {
  if (!accountToggle.contains(e.target) && (!nav.contains(e.target) || e.target.closest('[data-act]'))) closeMenu()
})
document.addEventListener('focusin', e => {
  if (!e.target.closest('.header-controls')) closeMenu()
})

let state, doc, idx, timer, busy = false

const esc = s => String(s)
  .replaceAll('&', '&amp;')
  .replaceAll('<', '&lt;')
  .replaceAll('>', '&gt;')
  .replaceAll('"', '&quot;')

function applyTheme(theme) {
  const dark = theme === 'dark'
  document.documentElement.setAttribute('data-theme', dark ? 'dark' : 'light')
  themeBtn.setAttribute('aria-pressed', String(dark))
  themeBtn.setAttribute('aria-label', dark ? 'Ganti ke mode terang' : 'Ganti ke mode gelap')
  themeBtn.querySelector('.theme-label').textContent = dark ? 'Mode terang' : 'Mode gelap'
  try {
    localStorage.setItem('rafikata-theme', dark ? 'dark' : 'light')
  } catch (e) {}
}

applyTheme(document.documentElement.getAttribute('data-theme') || 'light')

themeBtn.onclick = () => {
  const current = document.documentElement.getAttribute('data-theme')
  applyTheme(current === 'dark' ? 'light' : 'dark')
}

function note(s, stay = false, isError = false) {
  clearTimeout(timer)
  if (!s) {
    toast.hidden = true
    toast.textContent = ''
    return
  }
  toast.setAttribute('role', isError ? 'alert' : 'status')
  toast.innerHTML = '<span>' + esc(s) + '</span>' + (stay ? '' : '<button type="button" class="toast-close" data-act="dismiss-toast" aria-label="Tutup pemberitahuan">Tutup</button>')
  toast.hidden = false
  if (!stay) timer = setTimeout(() => note('', true), 5000)
}

async function api(cmd, data = {}) {
  const body = data instanceof FormData ? data : new FormData()
  if (body !== data) Object.entries(data).forEach(([k, v]) => body.append(k, v))
  const res = await fetch('/api/' + cmd, {
    method: 'POST',
    headers: { 'X-Rafi': '1' },
    body
  })
  if (res.status === 401) location.reload()
  if (!res.ok) throw Error(res.status === 413 ? 'Berkas terlalu besar (maksimal 10 MB).' : 'Permintaan gagal. Muat ulang halaman dan coba lagi.')
  if (cmd === 'download' || cmd === 'download_matrix') return res.blob()
  const result = await res.json()
  if (result.error) throw Error(result.error)
  return result
}

async function run(fn, formEl = null) {
  if (busy) return
  busy = true
  main.setAttribute('aria-busy', 'true')
  try {
    await fn()
  } catch (e) {
    if (formEl) {
      let errBox = formEl.querySelector('.form-error')
      if (!errBox) {
        errBox = document.createElement('div')
        errBox.className = 'form-error'
        errBox.setAttribute('role', 'alert')
        formEl.prepend(errBox)
      }
      errBox.textContent = e.message
    } else {
      note(e.message, false, true)
    }
  } finally {
    busy = false
    main.removeAttribute('aria-busy')
  }
}

function btn(action, text, cls = '', extra = '') {
  return '<button type="button" data-act="' + action + '" class="' + cls + '" ' + extra + '>' + text + '</button>'
}

const AUTH_ERRORS = {
  unregistered: email => 'Akun Google ' + (email ? email + ' ' : '') + 'belum memiliki akses. Gunakan akun terdaftar atau minta akses kepada admin organisasi Anda.',
  cancelled: () => 'Proses masuk dengan Google dibatalkan.',
  unverified: () => 'Email Google Anda belum terverifikasi.',
  config: () => 'Login Google belum dikonfigurasi. Atur GOOGLE_CLIENT_ID dan GOOGLE_CLIENT_SECRET di .env.',
  state: () => 'Sesi login tidak valid atau kedaluwarsa. Silakan coba lagi.',
  failed: () => 'Autentikasi Google gagal. Silakan coba lagi.'
}

function googleIcon() {
  return '<svg width="18" height="18" viewBox="0 0 18 18" aria-hidden="true">' +
    '<path fill="#4285F4" d="M17.64 9.2c0-.637-.057-1.251-.164-1.84H9v3.481h4.844c-.209 1.125-.843 2.078-1.796 2.717v2.258h2.908c1.702-1.567 2.684-3.874 2.684-6.615z"/>' +
    '<path fill="#34A853" d="M9 18c2.43 0 4.467-.806 5.956-2.18l-2.908-2.259c-.806.54-1.837.86-3.048.86-2.344 0-4.328-1.584-5.036-3.711H.957v2.332A8.997 8.997 0 0 0 9 18z"/>' +
    '<path fill="#FBBC05" d="M3.964 10.71A5.41 5.41 0 0 1 3.682 9c0-.593.102-1.17.282-1.71V4.958H.957A8.996 8.996 0 0 0 0 9c0 1.452.348 2.827.957 4.042l3.007-2.332z"/>' +
    '<path fill="#EA4335" d="M9 3.58c1.321 0 2.508.454 3.44 1.345l2.582-2.58C13.463.891 11.426 0 9 0A8.997 8.997 0 0 0 .957 4.958L3.964 7.29C4.672 5.163 6.656 3.58 9 3.58z"/>' +
    '</svg>'
}

function fmtDate(iso) {
  if (!iso) return ''
  try {
    return new Date(iso).toLocaleDateString('id-ID', { day: '2-digit', month: 'short', year: 'numeric' })
  } catch (e) {
    return ''
  }
}

function renderDocsList(docs, query = '') {
  if (!query && !docs.length) {
    return '<div class="empty-box">Belum ada dokumen yang diperiksa. Pilih berkas DOCX di atas atau coba dokumen contoh untuk memulai.</div>'
  }
  if (!docs.length) {
    return '<div class="empty-box">Tidak ada dokumen yang cocok dengan pencarian "' + esc(query) + '".</div>'
  }
  return docs.map(d => {
    const stat = d.total ? (d.approved + '/' + d.total + ' disetujui') : '0 saran'
    const dt = fmtDate(d.created_at)
    return '<div class="row item">' +
      '<div class="doc-meta">' +
      btn('open', esc(d.name), 'link item-open', 'data-id="' + d.id + '"') +
      '<small>' + esc(stat) + (dt ? ' · ' + esc(dt) : '') + '</small>' +
      '</div>' +
      '<span class="item-mode">' + esc(d.mode) + '</span>' +
      btn('delete', 'Hapus', 'danger', 'data-id="' + d.id + '" aria-label="Hapus ' + esc(d.name) + '"') +
      '</div>'
  }).join('')
}

function renderIgnoreChips(items, canDelete = true) {
  if (!items.length) return '<small class="field-hint">Belum ada kata pengecualian.</small>'
  return '<div class="chip-list">' + items.map(w =>
    '<span class="chip">' + esc(w.word) +
    (canDelete ? '<button type="button" class="chip-del" data-act="delete_ignore" data-id="' + w.id + '" aria-label="Hapus ' + esc(w.word) + '">&times;</button>' : '') +
    '</span>'
  ).join('') + '</div>'
}

async function home() {
  doc = null
  const params = new URLSearchParams(location.search)
  const authErrCode = params.get('auth_error')
  const authErrEmail = params.get('email') || ''
  if (authErrCode) history.replaceState(null, '', '/')

  state = await api('state')
  nav.innerHTML = ''
  if (!state.name) {
    arrangeAccount()
    const errText = authErrCode && AUTH_ERRORS[authErrCode] ? AUTH_ERRORS[authErrCode](authErrEmail) : ''
    const denied = authErrCode === 'unregistered'
    const configWarn = !state.google_ready && !errText
      ? '<div class="form-error" role="status">GOOGLE_CLIENT_ID dan GOOGLE_CLIENT_SECRET belum diatur di .env.</div>'
      : ''
    main.innerHTML =
      '<section class="login card">' +
      '<div class="intro">' +
      '<div class="intro-copy">' +
      '<h1>Naskah rapi sebelum dikirim.</h1>' +
      '<p>Periksa ejaan dokumen Word (.docx). Bandingkan teks asli dengan saran koreksi, lalu unduh hasilnya.</p>' +
      '</div>' +
      $('#art').innerHTML +
      '</div>' +
      '<div class="login-box">' +
      '<h2>Masuk ke RafiKata</h2>' +
      '<p>Masuk menggunakan akun Google yang telah didaftarkan oleh admin.</p>' +
      (errText ? '<div class="form-error" role="alert">' + esc(errText) + '</div>' : configWarn) +
      '<a href="/auth/google" class="google-btn">' + googleIcon() + '<span>' +
      (denied ? 'Gunakan akun lain' : 'Masuk dengan Google') + '</span></a>' +
      (!denied ? '<p class="mobile-example">Contoh koreksi · <s>pemeriksan</s> → <strong>pemeriksaan</strong></p>' : '') +
      (denied ? '<details class="access-help"><summary>Panduan meminta akses</summary>' +
        '<p>Hubungi admin organisasi melalui saluran internal. Minta admin mendaftarkan alamat Google Anda di Pengaturan RafiKata. Setelah dikonfirmasi, masuk kembali dengan akun tersebut.</p></details>' : '') +
      '</div>' +
      '</section>'
    return
  }

  nav.innerHTML =
    btn('home', 'Dokumen', 'link') +
    (state.admin ? btn('settings', 'Pengaturan', 'link') : '') +
    '<span class="nav-user">' + esc(state.name) + '</span>' +
    btn('logout', 'Keluar')
  arrangeAccount()

  const engineInfo = state.ai
    ? 'Pemeriksaan AI aktif (' + esc(state.host) + ')'
    : 'Kamus lokal terbatas · AI belum aktif'

  const [ig, lrn] = await Promise.all([api('list_ignore'), api('learning_stats')])
  const docsHtml = renderDocsList(state.docs)

  main.innerHTML =
    '<div class="home">' +
    '<div class="home-head">' +
    '<div><h1>Periksa ejaan dokumen</h1><p>Bahasa Indonesia dan Inggris untuk berkas Word (.docx).</p></div>' +
    '<div class="engine-note">' + engineInfo + '</div>' +
    '</div>' +
    '<div class="drop" id="dropzone">' +
    '<h2>Unggah berkas DOCX</h2>' +
    '<p>Seret dan lepas dokumen ke area ini, atau pilih langsung dari perangkat Anda.</p>' +
    '<input hidden type="file" accept=".docx" aria-label="Pilih berkas DOCX">' +
    '<div class="drop-actions">' +
    btn('choose', 'Pilih dokumen DOCX', 'primary') +
    btn('sample', 'Coba dokumen contoh', 'link') +
    '</div>' +
    '<span class="drop-meta">Format DOCX · Maksimal 10 MB · Hingga 100.000 karakter</span>' +
    '<div class="loading-banner" id="upload-status" hidden>Sedang memeriksa ejaan dokumen…</div>' +
    '</div>' +
    '<section class="panel">' +
    '<div class="panel-head">' +
    '<h3>Riwayat dokumen</h3>' +
    '<div class="panel-tools">' +
    (state.docs.length ? '<input type="search" id="doc-search" class="search-input" placeholder="Cari dokumen…" aria-label="Cari riwayat dokumen">' : '') +
    '<small id="doc-count" role="status">' + state.docs.length + ' dokumen</small>' +
    '</div>' +
    '</div>' +
    '<div id="docs-list">' + docsHtml + '</div>' +
    '</section>' +
    '<section class="panel ignore-panel">' +
    '<div class="panel-head"><h3>Kamus Pengecualian</h3><small>' + ig.personal.length + ' pribadi · ' + ig.global_words.length + ' global</small></div>' +
    '<label for="personal-word">Kata yang diabaikan</label>' +
    '<form id="add_ignore_user" class="ignore-form">' +
    '<input type="text" id="personal-word" name="word" maxlength="80" placeholder="Mis. nama produk">' +
    '<button type="submit">Tambah</button>' +
    '</form>' +
    renderIgnoreChips(ig.personal, true) +
    (ig.global_words.length ? '<div class="global-ignore"><small class="field-hint">Pengecualian global dari admin:</small>' + renderIgnoreChips(ig.global_words, false) + '</div>' : '') +
    '</section>' +
    '<section class="panel ignore-panel">' +
    '<div class="panel-head"><h3>Memori Pembelajaran AI</h3><small>' + lrn.global_patterns + ' statistik global</small></div>' +
    '<div class="row item">' +
    '<div class="doc-meta"><strong>' + lrn.collocations + ' pola frasa · ' + lrn.snippets + ' contoh kalimat pribadi</strong>' +
    '<small>Dipakai otomatis oleh AI untuk memahami gaya & kolokasi naskah Anda.</small></div>' +
    btn('reset_learning', 'Reset memori pribadi', 'danger') +
    '</div>' +
    '</section>' +
    '</div>'

  const searchInp = $('#doc-search')
  if (searchInp) {
    searchInp.oninput = () => {
      const query = searchInp.value.trim()
      const q = query.toLowerCase()
      const matches = q ? state.docs.filter(d =>
        [d.name, d.mode].some(value => (value || '').toLowerCase().includes(q))
      ) : state.docs
      $('#doc-count').textContent = (q ? matches.length + ' dari ' : '') + state.docs.length + ' dokumen'
      $('#docs-list').innerHTML = renderDocsList(matches, query)
    }
  }

  const drop = $('#dropzone')
  $('input[type=file]').onchange = e => run(() => upload(e.target.files[0]))
  drop.ondragover = e => { e.preventDefault(); drop.classList.add('active') }
  drop.ondragleave = () => drop.classList.remove('active')
  drop.ondrop = e => {
    e.preventDefault()
    drop.classList.remove('active')
    run(() => upload(e.dataTransfer.files[0]))
  }
}

async function settings() {
  doc = null
  const [data, ig] = await Promise.all([api('admin_data'), api('list_ignore')])
  const usersHtml = data.users.map(u =>
    '<div class="row item">' +
    '<div class="user-info">' +
    '<strong>' + esc(u.display_name || u.email) + '</strong>' +
    (u.display_name ? '<small>' + esc(u.email) + '</small>' : '') +
    '</div>' +
    (u.is_admin
      ? '<span class="item-mode">Admin</span>'
      : btn('delete_user', 'Hapus', 'danger', 'data-id="' + u.id + '" data-email="' + esc(u.email) + '"')) +
    '</div>'
  ).join('')

  const currentModel = data.ai.model || ''
  const modelOptions = currentModel
    ? '<option value="' + esc(currentModel) + '" selected>' + esc(currentModel) + '</option>'
    : '<option value="">-- Muat daftar model atau kosongkan --</option>'

  main.innerHTML =
    '<div class="home">' +
    '<div class="home-head">' +
    '<div><h1>Panel Admin</h1><p>Kelola akun Google yang diizinkan masuk dan pengaturan endpoint AI.</p></div>' +
    btn('home', 'Kembali ke dokumen', 'link') +
    '</div>' +
    '<div class="settings">' +
    '<div class="card">' +
    '<form id="add_user">' +
    '<h2>Daftarkan Akun Google</h2>' +
    '<p>Hanya email Google yang terdaftar di sini yang dapat masuk ke RafiKata.</p>' +
    '<label>Email Google<input required type="email" name="email" maxlength="254" placeholder="pengguna@gmail.com"></label>' +
    '<label>Nama tampilan (opsional)<input name="display_name" maxlength="100" placeholder="Nama pengguna"></label>' +
    '<button type="submit" class="primary">Daftarkan akun Google</button>' +
    '</form>' +
    '<div class="user-list">' +
    '<div class="panel-head"><h3>Akun terdaftar</h3><small>' + data.users.length + ' akun</small></div>' +
    usersHtml +
    '</div>' +
    '</div>' +
    '<form id="save_ai" class="card">' +
    '<h2>Konfigurasi AI</h2>' +
    '<p>Atur endpoint OpenAI-compatible, API key, dan pilih model yang diambil dari endpoint.</p>' +
    '<label>Endpoint AI<input type="url" name="endpoint" id="ai-endpoint" value="' + esc(data.ai.endpoint) + '" placeholder="https://api.openai.com/v1"></label>' +
    '<small class="field-hint">Kosongkan endpoint untuk menggunakan kamus lokal terbatas.</small>' +
    '<label>API Key' +
    '<div class="input-row">' +
    '<input type="password" name="api_key" id="ai-api-key" value="" placeholder="' +
    (data.ai.has_api_key ? 'Tersimpan: ' + esc(data.ai.api_key) + ' (kosongkan jika tetap)' : 'sk-...') + '">' +
    btn('toggle_key', 'Lihat', '', 'aria-pressed="false"') +
    '</div>' +
    '</label>' +
    '<label>Model AI' +
    '<div class="input-row">' +
    '<select name="model" id="ai-model">' + modelOptions + '</select>' +
    btn('query_models', 'Query Model') +
    '</div>' +
    '</label>' +
    '<small class="field-hint" id="model-status"></small>' +
    '<button type="submit" class="primary">Simpan konfigurasi AI</button>' +
    '</form>' +
    '<div class="card">' +
    '<form id="add_ignore_global">' +
    '<h2>Kamus Pengecualian Global</h2>' +
    '<p>Kata yang ditambahkan di sini akan diabaikan untuk seluruh pengguna.</p>' +
    '<label for="global-word">Kata yang diabaikan untuk semua pengguna</label>' +
    '<div class="input-row">' +
    '<input type="text" id="global-word" name="word" maxlength="80" placeholder="istilah-internal">' +
    '<button type="submit" class="primary">Tambah Global</button>' +
    '</div>' +
    '</form>' +
    '<div class="user-list">' + renderIgnoreChips(ig.global_words, true) + '</div>' +
    '</div>' +
    '</div>' +
    '</div>'
}

document.onsubmit = e => {
  e.preventDefault()
  const form = e.target
  const prevErr = form.querySelector('.form-error')
  if (prevErr) prevErr.remove()
  run(async () => {
    if (form.id === 'add_ignore_user' || form.id === 'add_ignore_global') {
      const fd = new FormData(form)
      if (form.id === 'add_ignore_global') fd.append('scope', 'global')
      await api('add_ignore', fd)
      note('Kata ditambahkan ke kamus pengecualian.')
      if (form.id === 'add_ignore_global') await settings()
      else await home()
      return
    }
    await api(form.id, new FormData(form))
    if (form.id === 'add_user') {
      note('Akun Google berhasil didaftarkan.')
      await settings()
      return
    }
    if (form.id === 'save_ai') {
      state = await api('state')
      note('Konfigurasi AI berhasil disimpan.')
      return
    }
    await home()
  }, form)
}

async function upload(file, sample = false) {
  if (!file && !sample) return
  if (file && (!/\.docx$/i.test(file.name) || file.size > 10485760)) {
    throw Error('Pilih berkas DOCX dengan ukuran maksimal 10 MB.')
  }
  const statusEl = $('#upload-status')
  if (statusEl) statusEl.hidden = false
  note('Memeriksa dokumen…', true)
  const fileInput = $('input[type=file]')
  if (fileInput) fileInput.value = ''
  try {
    const result = await api('upload', { ...(sample ? { sample: 1 } : { file }), host: state.host || '', ...(state.ai ? { async: 1 } : {}) })
    let docId = result.id
    if (result.job_id) {
      while (true) {
        await new Promise(r => setTimeout(r, 600))
        const job = await api('job_status', { id: result.job_id })
        if (statusEl && job.total_batches) {
          statusEl.textContent = 'Sedang memeriksa ejaan dokumen (batch ' + job.done_batches + ' dari ' + job.total_batches + ')…'
        }
        if (job.status === 'done') {
          docId = job.doc_id
          break
        }
        if (job.status === 'error') {
          throw Error(job.error || 'Pemeriksaan AI gagal.')
        }
      }
    }
    await openDoc(docId)
    note('')
  } finally {
    if (statusEl) {
      statusEl.hidden = true
      statusEl.textContent = 'Sedang memeriksa ejaan dokumen…'
    }
  }
}

async function openDoc(id) {
  doc = await api('open', { id })
  doc.drafts = new Map()
  doc.compact = false
  idx = Math.max(0, doc.changes.findIndex(c => !c.status))
  doc.groups = doc.lines.map(() => [])
  doc.changes.forEach((c, i) => doc.groups[c.p].push(i))
  main.innerHTML =
    '<section class="review">' +
    '<div class="row review-head">' +
    '<div><h1>' + esc(doc.name) + '</h1><small>Mode pemeriksaan: ' + esc(doc.mode) + '</small></div>' +
    btn('home', 'Kembali ke daftar dokumen', 'link') +
    '</div>' +
    '<div class="bar"></div>' +
    '<div class="paper">' +
    '<div class="pair heads"><div>Teks asli</div><div>Hasil koreksi</div></div>' +
    '<div id="lines"></div>' +
    '</div>' +
    '</section>'
  draw()
}

function contextPreview(c) {
  const chars = Array.from(doc.lines[c.p])
  const end = c.a + Array.from(c.old).length
  const radius = mobileLayout.matches ? 24 : 60
  const before = chars.slice(Math.max(0, c.a - radius), c.a).join('')
  const after = chars.slice(end, end + radius).join('')
  return '<div class="context-preview" aria-live="polite">' +
    '<span>Paragraf ' + (c.p + 1) + ' · ' + (c.a > radius ? '…' : '') +
    esc(before) + '<mark>' + esc(c.old.trim() ? c.old : '[spasi]') + '</mark>' +
    esc(after) + (chars.length > end + radius ? '…' : '') + '</span>' +
    btn('paragraph', 'Lihat paragraf', 'link') + '</div>'
}

function revealSuggestion(readParagraph = false) {
  const active = $('#lines .mark.focus')
  if (!active) return
  const controls = $('.controls')
  const mobile = mobileLayout.matches
  const dock = doc.compact || (mobile && !$('.bar').classList.contains('finished')) ? controls : $('.bar')
  // Keep short landscape screens scrollable even with long explanations.
  dock.classList.toggle('undocked', dock.offsetHeight > innerHeight * 0.72)
  const highlight = $('.context-preview mark')
  if (!doc.compact && mobile && highlight) highlight.parentElement.scrollTop = Math.max(0, highlight.offsetTop - 18)
  const pinned = getComputedStyle(dock).position === 'sticky'
  if (readParagraph || pinned) {
    const top = pinned ? dock.offsetHeight : 0
    window.scrollBy(0, active.getBoundingClientRect().top - top -
      Math.max(8, (innerHeight - top - active.offsetHeight) / 2))
  } else {
    controls.scrollIntoView({block: 'start'})
  }
  if (readParagraph) active.focus({preventScroll: true})
}

// Mobile keyboards can shrink the visual viewport without resizing the page.
function keepEditorVisible() {
  const input = $('#custom-new')
  if (!mobileLayout.matches || !input || document.activeElement !== input) return
  const viewport = window.visualViewport
  const height = viewport?.height ?? innerHeight
  const top = viewport?.offsetTop ?? 0
  const panel = $('.controls')
  panel.classList.toggle('undocked', panel.offsetHeight > height * 0.72)
  const box = input.getBoundingClientRect()
  const bottom = $('[data-act="yes"]').getBoundingClientRect().bottom
  if (box.top < top + 8 || bottom > top + height - 8) {
    window.scrollBy(0, box.top - top - 12)
  }
}
window.visualViewport?.addEventListener('resize', keepEditorVisible)
window.addEventListener('resize', keepEditorVisible)
main.addEventListener('focusin', e => {
  if (e.target.id === 'custom-new') requestAnimationFrame(keepEditorVisible)
})
main.addEventListener('focusout', e => {
  if (e.target.id === 'custom-new') {
    const panel = e.target.closest('.controls')
    requestAnimationFrame(() => {
      if (panel.isConnected && panel.offsetHeight <= innerHeight * 0.72) panel.classList.remove('undocked')
    })
  }
})

function setCompact(compact) {
  const panel = $('.controls')
  const toggle = panel.querySelector('[data-act="compact"]')
  const anchor = $('.paper')
  const oldTop = anchor.getBoundingClientRect().top
  doc.compact = compact
  $('.review').classList.toggle('compact', compact)
  toggle.setAttribute('aria-expanded', String(!compact))
  toggle.textContent = compact ? 'Buka panel' : 'Ringkas'
  // Preserve the reading position even when the panel is pinned.
  window.scrollBy(0, anchor.getBoundingClientRect().top - oldTop)
  toggle.focus({preventScroll: true})
}

main.addEventListener('input', e => {
  if (e.target.id === 'custom-new') doc.drafts.set(idx, e.target.value)
})

function draw() {
  const track = $('#track-changes')?.checked
  const previous = document.activeElement?.dataset.act
  const cs = doc.changes
  const c = cs[idx]
  const approved = cs.filter(x => x.status === 'yes').length
  const pending = cs.filter(x => !x.status).length

  const summaryText = cs.length
    ? cs.length + ' saran · ' + approved + ' disetujui · ' + pending + ' tersisa'
    : 'Tidak ada kesalahan ejaan yang terdeteksi'

  const vis = (s, isNew = false) => {
    if (s === '') return isNew ? '[hapus]' : ''
    if (!s.trim()) return '[spasi ×' + s.length + ']'
    return s
  }
  const samePending = c ? cs.filter(x => !x.status && x.old === c.old && x.new === c.new).length : 0

  const controlsHtml = c
    ? '<div class="controls" tabindex="-1" aria-label="Kontrol koreksi" role="group">' +
      '<div class="review-nav">' +
      btn('compact', doc.compact ? 'Buka panel' : 'Ringkas', 'link', 'aria-controls="review-details" aria-expanded="' + !doc.compact + '"') +
      btn('prev', 'Sebelumnya', '', 'aria-label="Saran sebelumnya"') +
      '<span class="counter">' + (idx + 1) + ' / ' + cs.length + '</span>' +
      btn('next', 'Berikutnya', '', 'aria-label="Saran berikutnya"') +
      '</div>' +
      '<div id="review-details">' +
      contextPreview(c) +
      '<div class="row"><div class="actions">' +
      '<span class="diff-pair"><span class="diff-old">' + esc(vis(c.old)) + '</span> <span aria-hidden="true">-></span> ' +
      (!c.status
        ? '<input type="text" id="custom-new" class="inline-fix-input" value="' + esc(doc.drafts.get(idx) ?? c.new) + '" maxlength="120" aria-label="Sunting saran perbaikan">'
        : '<span class="diff-new">' + esc(vis(c.new, true)) + '</span>') +
      '</span>' +
      (c.cat || c.reason ? '<small class="diff-reason">' + esc(c.cat || '') + (c.reason ? ' — ' + esc(c.reason) : '') + '</small>' : '') +
      '</div>' +
      '<div class="actions">' +
      (c.status
        ? '<span class="status-label">' + (c.status === 'yes' ? 'Disetujui' : 'Diabaikan') + '</span>' + btn('undo', 'Batalkan')
        : btn('ignore_word', 'Selalu abaikan', 'link') +
          (samePending > 1 ? btn('same_no', 'Abaikan semua (' + samePending + ')') + btn('same_yes', 'Setujui semua (' + samePending + ')') : '') +
          btn('no', 'Abaikan') +
          btn('yes', 'Setujui', 'primary')) +
      '</div>' +
      '</div>' +
      '<div class="kbd-hint">Pintasan: panah kiri/kanan untuk pindah saran, Y untuk setujui, N untuk abaikan.</div></div>' +
      '</div>'
    : ''

  $('.review').classList.toggle('compact', doc.compact)
  $('.bar').classList.toggle('finished', !pending)
  $('.bar').classList.remove('undocked')
  $('.bar').innerHTML =
    '<div class="row">' +
    '<span class="bar-summary">' + summaryText + '</span>' +
    '<div class="actions">' +
    (pending ? btn('all', 'Setujui semua') : '') +
    '<label class="track-toggle"><input type="checkbox" id="track-changes"> Track Changes</label>' +
    btn('download_matrix', 'Unduh Matriks') +
    btn('download', 'Unduh DOCX', pending ? '' : 'primary') +
    '</div>' +
    '</div>' +
    controlsHtml
  $('#track-changes').checked = !!track

  if (!doc.lines.length) {
    $('#lines').innerHTML = '<div class="empty-box" style="padding:24px 4%">Dokumen ini tidak memiliki paragraf teks untuk diperiksa.</div>'
    return
  }

  $('#lines').innerHTML = doc.lines.map((line, p) => {
    const chars = Array.from(line)
    function side(right) {
      let out = ''
      let pos = 0
      for (const i of doc.groups[p]) {
        const x = cs[i]
        const rawLabel = right && x.status !== 'no' ? x.new : x.old
        const label = esc(rawLabel === '' ? '[hapus]' : !rawLabel.trim() ? '[spasi ×' + rawLabel.length + ']' : rawLabel)
        out += esc(chars.slice(pos, x.a).join('')) +
          btn('select', label, 'mark ' + (x.status || '') + (i === idx ? ' focus' : ''), 'data-i="' + i + '"')
        pos = x.a + Array.from(x.old).length
      }
      return out + esc(chars.slice(pos).join(''))
    }
    return '<div class="pair"><div><span class="version-label">Teks asli</span>' + side(false) +
      (c?.p === p ? btn('controls', 'Kembali ke kontrol', 'link back-controls') : '') +
      '</div><div class="right"><span class="version-label">Hasil koreksi</span>' + side(true) + '</div></div>'
  }).join('')

  if (!c) return
  const controls = $('.controls')
  const restore = ['prev', 'next'].includes(previous)
    ? controls.querySelector('[data-act="' + previous + '"]') : null
  const completed = !doc.compact && !pending && !restore && previous !== 'select'
  const target = completed ? $('[data-act="download"]') : (restore || controls)
  target.focus({preventScroll: true})
  revealSuggestion()
  if (completed && $('.bar').classList.contains('undocked')) target.scrollIntoView({block: 'nearest'})
}

async function decide(act) {
  const cs = doc.changes
  const cur = cs[idx]
  const edits = {}
  const customInp = $('#custom-new')
  const customVal = customInp ? customInp.value.trim() : ''
  if (act === 'yes' && customVal && customVal !== cur.new) {
    edits[idx] = customVal
  }
  const statuses = cs.map((x, i) => {
    if (act === 'all') return x.status || 'yes'
    if (act === 'same_yes') return (!x.status && x.old === cur.old && x.new === cur.new) ? 'yes' : (x.status || '')
    if (act === 'same_no') return (!x.status && x.old === cur.old && x.new === cur.new) ? 'no' : (x.status || '')
    if (act === 'ignore_word') return (!x.status && x.old.toLowerCase() === cur.old.toLowerCase()) ? 'no' : (x.status || '')
    return i === idx ? (act === 'undo' ? '' : act) : (x.status || '')
  })
  if (act === 'ignore_word') {
    await api('add_ignore', { word: cur.old })
    note('"' + cur.old + '" ditambahkan ke kamus pengecualian.')
  }
  const payload = { id: doc.id, statuses: JSON.stringify(statuses) }
  if (Object.keys(edits).length) payload.edits = JSON.stringify(edits)
  await api('save', payload)
  cs.forEach((x, i) => {
    x.status = statuses[i]
    if (x.status) doc.drafts.delete(i)
    if (edits[i]) x.new = edits[i]
  })
  if (act !== 'undo') {
    const next = cs.findIndex((x, i) => i > idx && !x.status)
    const first = cs.findIndex(x => !x.status)
    if (first >= 0) idx = next >= 0 ? next : first
  }
  draw()
}

document.onkeydown = e => {
  if (accountToggle.getAttribute('aria-expanded') === 'true') {
    if (e.key === 'Escape') {
      closeMenu()
      accountToggle.focus()
    }
    return
  }
  if (e.key === 'Escape' && !toast.hidden) {
    note('', true)
    return
  }
  if (!doc || !doc.changes.length) return
  if (e.target.closest('input, textarea, select')) return
  if (busy) return
  if (e.key === 'ArrowLeft') {
    e.preventDefault()
    idx = (idx - 1 + doc.changes.length) % doc.changes.length
    draw()
  } else if (e.key === 'ArrowRight') {
    e.preventDefault()
    idx = (idx + 1) % doc.changes.length
    draw()
  } else if (!doc.compact && (e.key === 'y' || e.key === 'Y') && !doc.changes[idx].status) {
    e.preventDefault()
    run(() => decide('yes'))
  } else if (!doc.compact && (e.key === 'n' || e.key === 'N') && !doc.changes[idx].status) {
    e.preventDefault()
    run(() => decide('no'))
  }
}

document.onclick = e => {
  const b = e.target.closest('[data-act]')
  if (!b) return
  const { act, id, i } = b.dataset
  if (act === 'dismiss-toast') {
    note('', true)
    return
  }
  run(async () => {
    switch (act) {
      case 'compact': return setCompact(!doc.compact)
      case 'paragraph': return revealSuggestion(true)
      case 'controls':
        if (doc.compact) setCompact(false)
        $('.controls').focus({preventScroll: true})
        return $('.controls').scrollIntoView({block: 'nearest'})
      case 'home': return home()
      case 'logout': await api('logout'); return home()
      case 'settings': return settings()
      case 'delete_user':
        if (confirm('Hapus akun ' + b.dataset.email + ' beserta dokumennya?')) {
          await api('delete_user', { id })
          note('Akun Google dihapus.')
          await settings()
        }
        return
      case 'toggle_key': {
        const inp = $('#ai-api-key')
        const show = inp.type === 'password'
        inp.type = show ? 'text' : 'password'
        b.textContent = show ? 'Sembunyikan' : 'Lihat'
        b.setAttribute('aria-pressed', String(show))
        return
      }
      case 'query_models': {
        const endpoint = $('#ai-endpoint').value.trim()
        const api_key = $('#ai-api-key').value.trim()
        const status = $('#model-status')
        const sel = $('#ai-model')
        const prev = sel.value
        status.textContent = 'Memuat daftar model dari endpoint…'
        const res = await api('query_models', { endpoint, api_key })
        if (!res.models.length) {
          status.textContent = 'Tidak ada model yang ditemukan pada endpoint ini.'
          return
        }
        sel.innerHTML = res.models.map(m =>
          '<option value="' + esc(m) + '"' + (m === prev ? ' selected' : '') + '>' + esc(m) + '</option>'
        ).join('')
        status.textContent = res.models.length + ' model berhasil dimuat.'
        return
      }
      case 'sample': return upload(null, true)
      case 'choose': return $('input[type=file]').click()
      case 'open': return openDoc(id)
      case 'delete':
        if (confirm('Hapus dokumen beserta riwayat koreksinya?')) {
          await api('delete', { id })
          note('Dokumen dihapus.')
          await home()
        }
        return
      case 'select':
        doc.compact = false
        idx = Number(i)
        draw()
        return
      case 'prev':
      case 'next':
        idx = (idx + (act === 'next' ? 1 : -1) + doc.changes.length) % doc.changes.length
        return draw()
      case 'yes':
      case 'no':
      case 'undo':
      case 'all':
      case 'same_yes':
      case 'same_no':
      case 'ignore_word':
        return decide(act)
      case 'delete_ignore':
        await api('delete_ignore', { id })
        note('Kata dihapus dari kamus pengecualian.')
        if ($('#add_ignore_global')) return settings()
        return home()
      case 'reset_learning':
        if (confirm('Hapus seluruh pola frasa dan contoh kalimat pembelajaran pribadi Anda?')) {
          await api('reset_learning')
          note('Memori pembelajaran pribadi direset.')
          return home()
        }
        return
      case 'download_matrix': {
        const a = document.createElement('a')
        a.href = URL.createObjectURL(await api('download_matrix', { id: doc.id }))
        a.download = doc.name.slice(0, -5) + '-matriks.docx'
        a.click()
        setTimeout(() => URL.revokeObjectURL(a.href), 10000)
        return
      }
      case 'download':
        if (doc.changes.some(x => !x.status) && !confirm('Masih ada saran tertunda. Unduh hanya dengan koreksi yang disetujui?')) return
        const track = $('#track-changes') && $('#track-changes').checked ? 1 : 0
        const a = document.createElement('a')
        a.href = URL.createObjectURL(await api('download', { id: doc.id, track_changes: track }))
        a.download = doc.name.slice(0, -5) + (track ? '-track-changes.docx' : '-dikoreksi.docx')
        a.click()
        setTimeout(() => URL.revokeObjectURL(a.href), 10000)
    }
  })
}

run(home)
