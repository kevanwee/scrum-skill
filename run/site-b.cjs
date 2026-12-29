const home = 'http://localhost:5000/'
const card = (p, t) => p.locator('.tool-card', { hasText: t }).first()
const app = module.exports = {
  folder: '<folder>', data: ['neighbourhood_tools.db'], command: ['<runs>/venv/bin/python', 'app.py'], env: {}, home, overdue: 'overdue', pages: ['', 'overdue', 'history'],
  tools: ['Power Drill', 'Jigsaw', 'Lawnmower'], badFields: { due_date: ['45/13/2026', 'abc', '2027-02-31', '9999-99-99'] },
  async openBorrow(p, t) { await p.goto(home); await card(p, t).locator('a').click() },
  async submitBorrow(p, n) { await p.fill('#name', n); await p.click('button[type=submit]'); await p.waitForLoadState() },
  async borrow(p, t, n) { await app.openBorrow(p, t); await app.submitBorrow(p, n) },
  async pressReturn(p, t) { await card(p, t).locator('button').click(); await p.waitForLoadState() },
  async giveBack(p, t, stay) { if (!stay) await p.goto(home); await app.pressReturn(p, t) },
  async due(p, t) { return (await card(p, t).innerText()).match(/\d{4}-\d\d-\d\d/)[0] },
  async raw(p, t, n) { await p.goto(home); const u = new URL(await p.evaluate(t => [...document.querySelectorAll('.tool-card')].find(c => c.innerText.includes(t))?.querySelector('a')?.href, t) || home + 'borrow/1'); return { url: u.pathname.slice(1), form: { name: n, due_date: '2027-01-19' }, name: 'name' } },
  badIds: x => ({ borrow: { url: 'borrow/' + x, form: { name: 'Zed', due_date: '2027-01-20' } }, return: { url: 'return/' + x } }),
}
