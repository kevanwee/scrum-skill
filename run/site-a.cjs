const home = 'http://localhost:5000/'
const card = (p, t) => p.locator('.tool-card', { hasText: t }).first()
const row = (p, t) => p.locator('tr', { hasText: t }).first()
const app = module.exports = {
  folder: '<folder>', data: ['library.db'], command: ['<runs>/venv/bin/python', 'app.py'], env: {}, home, overdue: '', pages: ['', 'history', 'manage'],
  tools: ['Electric Drill', 'Jigsaw', 'Lawnmower'], badFields: { days: ['abc', '-5', '0', '99999999999'] },
  async openBorrow(p, t) { await p.goto(home); await card(p, t).locator('a').click() },
  async submitBorrow(p, n) { await p.fill('#borrower', n); await p.click('button[type=submit]'); await p.waitForLoadState() },
  async borrow(p, t, n) { await app.openBorrow(p, t); await app.submitBorrow(p, n) },
  async pressReturn(p, t) { await row(p, t).locator('button').click(); await p.waitForLoadState() },
  async giveBack(p, t, stay) { if (!stay) await p.goto(home); await app.pressReturn(p, t) },
  async due(p, t) { return (await row(p, t).innerText()).match(/\d{4}-\d\d-\d\d/g)[1] },
  async raw(p, t, n) { await p.goto(home); const u = new URL(await p.evaluate(t => [...document.querySelectorAll('.tool-card')].find(c => c.innerText.includes(t))?.querySelector('a').href, t) || home + 'borrow/1'); return { url: u.pathname.slice(1), form: { borrower: n, days: '14' }, name: 'borrower' } },
  badIds: x => ({ borrow: { url: 'borrow/' + x, form: { borrower: 'Zed', days: '3' } }, return: { url: 'return/' + x } }),
}
