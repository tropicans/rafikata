// Run with Playwright and axe-core on NODE_PATH. No live account or server needed.
const { chromium } = require('playwright')
const assert = require('node:assert/strict')
const path = require('node:path')

async function check(browser, width, height) {
  const page = await browser.newPage({ viewport: { width, height }, hasTouch: width < 760 })
  page.setDefaultTimeout(3500)
  const errors = []
  page.on('pageerror', err => errors.push(err.message))
  const url = 'http://rafikata.test/'
  const doc = {
    id: 1, name: 'Laporan evaluasi pelaksanaan kegiatan semester ganjil 2026.docx',
    mode: 'Kamus lokal', total: 2, approved: 0,
    lines: ['Laporan pemeriksan selesai.', ...Array(14).fill('Isi paragraf kegiatan semester ini.'), 'Jadual rapat tersedia.'],
    changes: [{ p: 0, a: 8, old: 'pemeriksan', new: 'pemeriksaan' },
      { p: 15, a: 0, old: 'Jadual', new: 'Jadwal' }]
  }
  const state = { google_ready: true, docs: [doc] }
  const fixtures = { state, open: doc, upload: { id: 1 }, save: {},
    learning_stats: { global_patterns: 0, collocations: 0, snippets: 0 },
    list_ignore: { personal: [], global_words: [] }, admin_data: { users: [], ai: {} } }
  await page.route('**/*', route => {
    const file = new URL(route.request().url()).pathname
    if (['/', '/static/ui.js', '/static/style.css'].includes(file)) {
      return route.fulfill({ path: path.join(__dirname, file === '/' ? 'static/index.html' : file) })
    }
    const json = fixtures[file.slice(5)]
    return json ? route.fulfill({ json }) : route.abort()
  })
  const el = selector => page.locator(selector)
  const click = action => el('[data-act="' + action + '"]').click()
  const shot = async name => {
    await page.evaluate(() => Promise.all(document.getAnimations().filter(a => a instanceof CSSTransition).map(a => a.finished.catch(() => {}))))
    if (process.env.UX_SHOTS) await page.screenshot({ path: path.join(process.env.UX_SHOTS, width + '-' + name + '.png') })
    assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), name + ' overflow')
    if (!await page.evaluate(() => !!window.axe)) await page.addScriptTag({ path: require.resolve('axe-core/axe.min.js') })
    const findings = await page.evaluate(async () => (await axe.run()).violations.map(v => [v.id, v.nodes[0].target]))
    assert.deepEqual(findings, [], name + ' ' + JSON.stringify(findings))
  }
  await page.goto(url)
  const login = await el('.google-btn').boundingBox()
  assert(login.y >= 0 && login.y + login.height <= height)
  assert.equal(await el('.mobile-example').isVisible(), width < 760)
  await shot('login')
  await page.goto(url + '?auth_error=unregistered')
  await page.getByText('Panduan meminta akses').click()
  assert.equal(await page.getByRole('link', {name:'Gunakan akun lain'}).getAttribute('href'), '/auth/google')
  await shot('denied')
  state.name = 'Nadia Pratama'
  await page.goto(url)
  await el('#personal-word').fill('Contoh')
  assert(await page.getByText('Kata yang diabaikan', {exact:true}).isVisible())
  assert.equal(await el('[data-act=settings]').count(), 0)
  for (const [q, count] of [['ZZZ', '0 dari 1'], ['lokal', '1 dari 1'], ['', '1']]) {
    await el('#doc-search').fill(q)
    assert.equal(await el('#doc-count').innerText(), count + ' dokumen')
  }
  state.admin = true
  await page.goto(url)
  await el('#dropzone').waitFor()
  await shot('home')
  if (width < 760) {
    await el('#account-toggle').click()
    await el('#theme-toggle').click()
    await shot('menu')
    await el('#theme-toggle').click()
    await page.keyboard.press('Escape')
    assert(!await el('nav').isVisible())
    await el('#account-toggle').click()
  }
  await click('settings')
  await el('#add_user').waitFor()
  await shot('settings')
  await el('main [data-act=home]').click()
  await click('sample')
  const context = async n => {
    await page.getByText('Paragraf ' + n + ' ·', {exact:false}).first().waitFor()
    const active = await el('.mark.focus').first().boundingBox()
    const dock = await el('.controls').boundingBox()
    assert(active.y >= dock.y + dock.height - 1 && active.y + active.height <= height + 1,
      JSON.stringify({width, n, active, dock}))
  }
  await context(1)
  await el('#track-changes').check()
  const labels = el('#lines .version-label')
  assert.equal(await labels.count(), 32)
  assert.equal(await labels.first().isVisible(), width < 760)
  assert.deepEqual(await el('#lines .pair').nth(1).locator('.version-label').allTextContents(),
    ['Teks asli', 'Hasil koreksi'])
  const editor = el('#custom-new')
  await editor.fill('Suntingan uji')
  if (width < 760) {
    await page.setViewportSize({width, height: 285})
    await page.waitForFunction(() => {
      const input = document.querySelector('#custom-new').getBoundingClientRect()
      return input.top >= 0 && document.querySelector('[data-act=yes]').getBoundingClientRect().bottom <= innerHeight
    })
    await shot('keyboard')
    await page.setViewportSize({width, height})
  }
  const expanded = await el('.controls').boundingBox()
  await click('compact')
  assert(!await editor.isVisible())
  const compact = await el('.controls').boundingBox()
  assert(compact.height < expanded.height / 2)
  assert.equal(await el('[data-act=compact]').getAttribute('aria-expanded'), 'false')
  await click('next')
  await shot('compact')
  await click('prev')
  await click('compact')
  assert.equal(await editor.inputValue(), 'Suntingan uji')
  assert(await el('#track-changes').isChecked())
  await editor.fill('pemeriksaan')
  await click('next')
  await context(16)
  await click('paragraph')
  assert(await page.locator('.mark.focus:focus').count())
  await click('controls')
  assert(await page.locator('.controls:focus').count())
  await click('prev')
  await context(1)
  await click('yes')
  await context(16)
  assert(await el('#track-changes').isChecked())
  await shot('review')
  await click('no')
  await el('.primary[data-act=download]').waitFor()
  await context(16)
  await click('compact')
  await click('compact')
  assert.match(await el('.bar-summary').innerText(), /1 disetujui · 0 tersisa/)
  assert(await el('#track-changes').isChecked())
  await shot('done')
  await click('undo')
  await el('.primary[data-act=yes]').waitFor()
  await context(16)
  assert.match(await el('.bar-summary').innerText(), /1 disetujui · 1 tersisa/)
  assert.deepEqual(errors, [])
  console.log('PASS', width, height)
  await page.close()
}

;(async () => {
  const browser = await chromium.launch({channel: process.env.UX_BROWSER || 'msedge'})
  try {
    for (const [w,h] of [[320,568],[390,844],[1440,900]]) await check(browser,w,h)
  } finally { await browser.close() }
})().catch(err => { console.error(err); process.exitCode = 1 })
