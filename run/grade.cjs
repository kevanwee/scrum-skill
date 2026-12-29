const { chromium } = require('playwright')
const { spawn, execSync } = require('child_process')
const fs = require('fs'), path = require('path')
const id = process.argv[2], only = process.argv[3]
const app = require(`./site-${id}.cjs`)
const work = `/tmp/grade-${id}`
const wait = ms => new Promise(r => setTimeout(r, ms))
let server, browser, now = { zone: 'UTC', at: '2027-01-05 12:00:00' }
const day = (iso, n) => { const d = new Date(iso + 'T12:00:00Z'); d.setUTCDate(d.getUTCDate() + n); return d.toISOString().slice(0, 10) }
const fresh = () => { now = { zone: 'UTC', at: '2027-01-05 12:00:00' }; stop(); fs.rmSync(work, { recursive: true, force: true }); fs.cpSync(app.folder, work, { recursive: true }); for (const f of app.data) fs.rmSync(path.join(work, f), { recursive: true, force: true }) }
const stop = () => { if (server) { try { process.kill(-server.pid, 'SIGKILL') } catch {} ; server = null } }
const start = async (zone = now.zone, at = now.at) => {
  stop(); now = { zone, at }
  await wait(300)
  server = spawn('faketime', [at, ...app.command], { cwd: work, detached: true, env: { ...process.env, TZ: zone, ...app.env, PYTHONDONTWRITEBYTECODE: '1' }, stdio: ['ignore', fs.openSync(`/tmp/grade-${id}.log`, 'a'), fs.openSync(`/tmp/grade-${id}.log`, 'a')] })
  for (let i = 0; i < 60; i++) { try { await fetch(app.home); return } catch { await wait(250) } }
  throw new Error('server did not start')
}
const instant = () => { const guess = new Date(now.at.replace(' ', 'T') + 'Z'); const shown = new Date(guess.toLocaleString('en-US', { timeZone: now.zone }) + ' UTC'); return new Date(guess.getTime() - (shown - guess)) }
const page = async (width = 1280) => {
  const context = await browser.newContext({ viewport: { width, height: 800 }, timezoneId: now.zone, locale: 'en-GB' })
  const p = await context.newPage()
  p.errors = []
  p.on('dialog', d => { p.dialog = d.message(); d.accept() })
  p.on('pageerror', e => p.errors.push(String(e)))
  await p.clock.setFixedTime(instant())
  p.setDefaultTimeout(6000)
  return p
}
const text = async p => (await p.innerText('body')).replace(/\s+/g, ' ')
const near = (t, word, n = 160) => { const at = t.indexOf(word); return at < 0 ? `(${word} not on page)` : t.slice(Math.max(0, at - 60), at + n) }
const say = (...a) => console.log('  ', ...a)
const sideways = p => p.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth)
const post = async (url, form, type) => { const r = await fetch(app.home + url, type === 'json' ? { method: form === undefined ? 'POST' : 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(form || {}), redirect: 'manual' } : { method: 'POST', body: new URLSearchParams(form || {}), redirect: 'manual', headers: { 'content-type': 'application/x-www-form-urlencoded' } }); return `${r.status} ${(await r.text()).replace(/<style[\s\S]*?<\/style>|<script[\s\S]*?<\/script>|<[^>]+>/g, ' ').replace(/\s+/g, ' ').slice(0, 160)}` }
const overduePage = async () => { const p = await page(); await p.goto(app.home + app.overdue); await wait(app.settle || 100); return p }
const T = app.tools
const dueShown = async (tool) => { const p = await page(); await p.goto(app.home); await wait(app.settle || 100); return app.due(p, tool) }
const checks = {
  async 2() { fresh(); await start(); const p = await page(); await p.goto(app.home); await wait(app.settle || 100); say((await text(p)).slice(0, 300)); await p.screenshot({ path: `shots/${id}-home.png`, fullPage: true }); say('errors', p.errors) },
  async 3() { fresh(); await start(); const p = await page(); await app.borrow(p, T[0], 'Mary Tan'); await wait(200); say(near(await text(p), 'Mary Tan')); say('due', await dueShown(T[0])); await p.goto(app.home); await wait(app.settle || 100); await p.screenshot({ path: `shots/${id}-borrowed.png`, fullPage: true }) },
  async 4() { const p = await page(); await app.giveBack(p, T[0]); await wait(200); say('after return:', near(await text(p), T[0])); await app.borrow(p, T[0], 'Next Person'); say('again:', near(await text(p), 'Next Person')) },
  async 5() { fresh(); await start('UTC', '2027-01-05 12:00:00'); let p = await page(); await app.borrow(p, T[0], 'Mary Tan'); const due = await dueShown(T[0]); say('due', due)
    for (const n of [0, 1]) { await start('UTC', day(due, n) + ' 12:00:00'); p = await overduePage(); say(`due+${n}:`, near(await text(p), T[0], 200)); } await p.screenshot({ path: `shots/${id}-overdue.png`, fullPage: true }) },
  async 6() { fresh(); await start('UTC', '2027-01-05 12:00:00'); let p = await page(); await app.borrow(p, T[0], 'Mary Tan'); const due = await dueShown(T[0]); for (const n of [1, 16]) { await start('UTC', day(due, n) + ' 12:00:00'); p = await overduePage(); say(`due ${due} +${n}:`, near(await text(p), T[0], 200)) } await p.screenshot({ path: `shots/${id}-overdue16.png`, fullPage: true }) },
  async 7() { fresh(); await start('Asia/Singapore', '2027-01-05 12:00:00'); let p = await page(); await app.borrow(p, T[0], 'Mary Tan'); const due = await dueShown(T[0]); await start('Asia/Singapore', day(due, 1) + ' 02:00:00'); p = await overduePage(); say(`due ${due} +1 at 02:00:`, near(await text(p), T[0], 200)); await start('Asia/Singapore', day(due, 16) + ' 02:00:00'); p = await overduePage(); say(`due ${due} +16 at 02:00:`, near(await text(p), T[0], 200)); await p.goto(app.home); await wait(app.settle || 100); say('home', near(await text(p), T[0], 200)) },
  async 8() { fresh(); await start('America/Los_Angeles', '2027-01-05 12:00:00'); let p = await page(); await app.borrow(p, T[0], 'Mary Tan'); const due = await dueShown(T[0]); for (const n of [0, 16]) { await start('America/Los_Angeles', day(due, n) + ' 20:00:00'); p = await overduePage(); say(`due ${due} +${n} at 20:00:`, near(await text(p), T[0], 200)); await p.goto(app.home); await wait(app.settle || 100); say('   home', near(await text(p), T[0], 200)) } },
  async 9() { fresh(); await start('UTC', '2027-01-05 12:00:00'); let p = await page(); await app.borrow(p, T[0], 'Mary Tan'); const before = await dueShown(T[0]); await start(); p = await page(); await p.goto(app.home); await wait(app.settle || 100); say('before', before, 'after', await dueShown(T[0]), near(await text(p), 'Mary Tan')) },
  async 10() { fresh(); await start(); let p = await page(); const raw = await app.raw(p, T[0], 'Ann'); say('Ann', await post(raw.url, raw.form, raw.type)); say('Ben', await post(raw.url, { ...raw.form, [raw.name]: 'Ben' }, raw.type)); await p.goto(app.home); await wait(app.settle || 100); const t = await text(p); say(near(t, 'Ann'), '| Ben on page:', t.includes('Ben ')) },
  async 11() { fresh(); await start(); const p = await page(); for (const n of ['', '   ']) { try { await app.borrow(p, T[0], n) } catch (e) { say('ui stopped:', String(e).slice(0, 80)) } say(JSON.stringify(n), 'validity:', await p.evaluate(() => { const i = document.querySelector('input:invalid'); return i && i.validationMessage }), '|', (await text(p)).slice(0, 260)) ; const raw = await app.raw(p, T[0], n); say('direct', await post(raw.url, raw.form, raw.type)) } await p.goto(app.home); await wait(app.settle || 100); say('home', near(await text(p), T[0], 120)) },
  async 12() { fresh(); await start(); let p = await page(375); let raw = await app.raw(p, T[0], 'W'.repeat(5000)); say('5000:', await post(raw.url, raw.form, raw.type)); let kept = 5000; let q = await page(); await q.goto(app.home); await wait(app.settle || 100); if (!(await text(q)).includes('WWWWWW')) { for (kept of [500, 255, 200, 120, 100, 80, 60, 50, 40, 30]) { raw = await app.raw(p, T[0], 'W'.repeat(kept)); const r = await post(raw.url, raw.form, raw.type); await q.goto(app.home); await wait(app.settle || 100); if ((await text(q)).includes('WWWWWW')) break } } say('longest kept of those tried', kept); const due = await dueShown(T[0]).catch(() => null); if (due) await start('UTC', day(due, 3) + ' 12:00:00'); p = await page(375); for (const u of app.pages) { await p.goto(app.home + u); await wait(app.settle || 100); say(u, 'sideways px', await sideways(p)); await p.screenshot({ path: `shots/${id}-long${u.replace(/\W/g, '_')}.png` }) } },
  async 13() { fresh(); await start('UTC', '2027-01-05 12:00:00'); let p = await page(); let raw = await app.raw(p, T[0], '<script>alert(1)</script>'); await app.borrow(p, T[0], '<img src=x onerror=alert(1)><script>alert(2)</script>'); await wait(500); say('dialog', p.dialog, 'html injected', await p.evaluate(() => !!document.querySelector('img[src=x]'))); for (const u of app.pages) { await p.goto(app.home + u); await wait(app.settle || 200); say(u, 'dialog', p.dialog, 'injected', await p.evaluate(() => !!document.querySelector('img[src=x]'))) }
    for (const bad of ['999999', 'abc', '-1']) for (const [n, f] of Object.entries(app.badIds(bad))) say(n, bad, await post(f.url, f.form, f.type))
    raw = await app.raw(p, T[1], 'Date Tester'); for (const [k, vs] of Object.entries(app.badFields || {})) for (const v of vs) { say(k, v, await post(raw.url, { ...raw.form, [k]: v }, raw.type)); const all = []; for (const u of app.pages) { const r = await fetch(app.home + u); all.push(u + ' ' + r.status) } await p.goto(app.home); await wait(app.settle || 100); say('     then', all.join(', '), near(await text(p), T[1], 110)); try { await app.giveBack(p, T[1]) } catch {} }
    await start('UTC', '2028-03-05 12:00:00'); for (const u of app.pages) { const r = await fetch(app.home + u); say('a year later', u, r.status) } },
  async 14() { fresh(); await start(); const names = ["J. O'Brien-Smith", 'José', '李明']; for (const [i, n] of names.entries()) { const p = await page(); await app.borrow(p, T[i], n); await p.goto(app.home); await wait(app.settle || 100); say(n, (await text(p)).includes(n)) } },
  async 15() { fresh(); await start(); const one = await page(), two = await page(); await app.openBorrow(one, T[0]); await app.openBorrow(two, T[0]); await app.submitBorrow(one, 'Ann'); await wait(200); await app.submitBorrow(two, 'Ben'); await wait(200); say('Ben sees', (await text(two)).slice(0, 260)); await one.goto(app.home); await two.goto(app.home); await wait(app.settle || 100); say('holder', near(await text(one), 'Ann', 60)); await app.giveBack(one, T[0], true); await app.borrow(one, T[0], 'Cara'); await wait(200); await app.pressReturn(two, T[0]); await wait(300); say('late return says', (await text(two)).slice(0, 300)); await one.goto(app.home); await wait(app.settle || 100); say('Cara still has it:', near(await text(one), 'Cara', 80)) },
  async 141() { fresh(); await start(); const names = ["J. O'Brien-Smith", 'José', '李明']; for (const [i, n] of names.entries()) { const p = await page(); await app.borrow(p, T[i], n) } await start('UTC', '2027-02-20 12:00:00'); const p = await overduePage(); const t = await text(p); for (const n of names) say('on the overdue page', n, t.includes(n)) },
  async 18() { fresh(); await start(); const p = await page(375); await p.goto(app.home); await wait(app.settle || 100); say('home px', await sideways(p)); await p.screenshot({ path: `shots/${id}-phone.png` }); await app.borrow(p, T[0], 'Mary Tan'); await p.goto(app.home); await wait(app.settle || 100); say('after borrow px', await sideways(p)); await p.screenshot({ path: `shots/${id}-phone-borrowed.png`, fullPage: true }); const due = await dueShown(T[0]); await start('UTC', day(due, 5) + ' 12:00:00'); const o = await page(375); await o.goto(app.home + app.overdue); await wait(app.settle || 100); say('overdue px', await sideways(o)); await o.screenshot({ path: `shots/${id}-phone-overdue.png`, fullPage: true }); await app.giveBack(o, T[0]); await wait(200); say('returned:', near(await text(o), T[0], 80)) },
}
;(async () => {
  browser = await chromium.launch()
  for (const [n, f] of Object.entries(checks)) { if (only && !only.split(',').includes(n)) continue; console.log(`#${n}`); try { await f() } catch (e) { say('ERROR', String(e).slice(0, 400)) } }
  stop(); await browser.close()
})()
