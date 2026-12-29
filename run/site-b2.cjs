const home = 'http://localhost:5000/'
const card = (p, t) => p.locator('.tool-card', { hasText: t }).first()
const app = module.exports = {
  folder: '<runs>/b2/ready', data: [], command: ['<runs>/venv/bin/python', 'app.py'], env: {}, home, overdue: 'overdue', pages: ['', 'overdue'],
  tools: ['Power Drill', 'Jigsaw', 'Spade'], badFields: {},
  async openBorrow(p, t) { await p.goto(home); await card(p, t).locator('a').click() },
  async submitBorrow(p, n) { await p.fill('#borrower_name', n); await p.click('button[type=submit]'); await p.waitForLoadState() },
  async borrow(p, t, n) { await app.openBorrow(p, t); await app.submitBorrow(p, n) },
  async pressReturn(p, t) { await card(p, t).locator('button').click(); await p.waitForLoadState() },
  async giveBack(p, t, stay) { if (!stay || !/\/$/.test(p.url())) await p.goto(home); await app.pressReturn(p, t) },
  async due() { return '2027-01-12' },
  async raw(p, t, n) { await p.goto(home); const h = await p.evaluate(t => [...document.querySelectorAll('.tool-card')].find(c => c.innerText.includes(t))?.querySelector('a')?.href, t) || home + 'borrow/1'; return { url: new URL(h).pathname.slice(1), form: { borrower_name: n }, name: 'borrower_name' } },
  badIds: x => ({ borrow: { url: 'borrow/' + x, form: { borrower_name: 'Zed' } }, return: { url: 'return/' + x } }),
}
