'use strict'

const calm = matchMedia('(prefers-reduced-motion: reduce)')

for (const button of document.querySelectorAll('.copy')) {
  button.addEventListener('click', async () => {
    const code = button.parentElement.querySelector('code')
    let copied = true
    try {
      await navigator.clipboard.writeText(code.textContent)
    } catch {
      getSelection().selectAllChildren(code)
      copied = document.execCommand('copy')
    }
    button.textContent = copied ? 'Copied' : 'Press Ctrl+C'
    setTimeout(() => { button.textContent = 'Copy' }, 2000)
  })
}

const tabs = [...document.querySelectorAll('[role=tab]')]
const choose = chosen => tabs.forEach(tab => {
  const on = tab === chosen
  tab.setAttribute('aria-selected', on)
  tab.tabIndex = on ? 0 : -1
  document.getElementById(tab.getAttribute('aria-controls')).hidden = !on
})
tabs.forEach((tab, index) => {
  tab.addEventListener('click', () => choose(tab))
  tab.addEventListener('keydown', event => {
    if (event.key !== 'ArrowLeft' && event.key !== 'ArrowRight') return
    const other = tabs[(index + 1) % tabs.length]
    choose(other)
    other.focus()
  })
})
choose(tabs[0])

const stories = {
  1: ['US-1', 'Borrow a tool', 3],
  2: ['US-2', 'See what I have on loan', 2],
  3: ['US-3', 'Bring a tool back', 2],
  4: ['US-4', 'Get to my loans from the front page', 1]
}
const notes = { '!': ['failed', 'Failed'], '-': ['failed', 'Failed once'], '+': ['proved', 'Proof saved'] }
const steps = [...document.querySelectorAll('.step')]
const rail = document.getElementById('rail')
const play = document.getElementById('play')
const back = document.getElementById('back')
const next = document.getElementById('next')
const lanes = Object.fromEntries([...document.querySelectorAll('.lane')].map(lane => [lane.dataset.lane, lane.querySelector('ul')]))
const readingTime = 8000
let current = 0
let timer = 0

const slips = Object.fromEntries(Object.entries(stories).map(([key, [id, title, points]]) => {
  const slip = document.createElement('li')
  const parts = [['b', id], ['span', title], ['small', `${points} ${points === 1 ? 'point' : 'points'}`], ['em', '']]
  slip.append(...parts.map(([tag, text]) => Object.assign(document.createElement(tag), { textContent: text })))
  slip.className = 'slip'
  return [key, slip]
}))

const arrange = layout => {
  const before = Object.values(slips).map(slip => [slip, slip.isConnected && slip.getBoundingClientRect()])
  Object.values(slips).forEach(slip => slip.remove())
  for (const place of layout.split(' ')) {
    const [lane, cards] = place.split(':')
    for (const card of cards.split(',')) {
      const slip = slips[card[0]]
      const [state, note] = notes[card[1]] || ['', '']
      slip.dataset.state = state
      slip.lastChild.textContent = note
      lanes[lane].append(slip)
    }
  }
  if (calm.matches) return
  for (const [slip, from] of before) {
    if (!from || !slip.isConnected) continue
    const to = slip.getBoundingClientRect()
    if (from.left === to.left && from.top === to.top) continue
    slip.animate([{ transform: `translate(${from.left - to.left}px, ${from.top - to.top}px)` }, { transform: 'none' }], { duration: 450, easing: 'cubic-bezier(.2,.7,.2,1)' })
  }
}

const pause = () => {
  clearTimeout(timer)
  timer = 0
  play.textContent = current === steps.length - 1 ? 'Play again' : 'Play'
}

const show = index => {
  current = index
  steps.forEach((step, position) => { step.hidden = position !== index })
  ;[...rail.querySelectorAll('button')].forEach((button, position) => {
    if (position === index) button.setAttribute('aria-current', 'step')
    else button.removeAttribute('aria-current')
    button.classList.toggle('past', position < index)
  })
  back.disabled = index === 0
  next.disabled = index === steps.length - 1
  arrange(steps[index].dataset.board)
}

const advance = () => {
  show(current + 1)
  if (current === steps.length - 1) return pause()
  timer = setTimeout(advance, readingTime)
}

steps.forEach((step, index) => {
  const item = document.createElement('li')
  const button = document.createElement('button')
  button.type = 'button'
  button.textContent = step.dataset.name
  button.addEventListener('click', () => { show(index); pause() })
  item.append(button)
  rail.append(item)
})
back.addEventListener('click', () => { show(current - 1); pause() })
next.addEventListener('click', () => { show(current + 1); pause() })
play.addEventListener('click', () => {
  if (timer) return pause()
  if (current === steps.length - 1) show(0)
  else show(current + 1)
  if (current === steps.length - 1) return pause()
  play.textContent = 'Pause'
  timer = setTimeout(advance, readingTime)
})
show(0)
