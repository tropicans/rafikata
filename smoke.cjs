const { chromium } = require('playwright')
;(async () => {
  const browser = await chromium.launch({ channel: 'chrome' })
  try {
    const p = await browser.newPage()
    p.setDefaultTimeout(4000)
    p.on('pageerror', console.error)
    await p.goto('http://127.0.0.1:' + process.env.TEST_PORT)
    await p.waitForSelector('a.google-btn[href="/auth/google"]')
    const label = await p.locator('a.google-btn').innerText()
    console.log('OK:', label.trim())
  } finally {
    await browser.close()
  }
})()
