import { initGlyphs } from './glyphs.js?v={{VERSION}}'

const el = (selector) => document.querySelector(selector)
const reduced = matchMedia('(prefers-reduced-motion: reduce)')
const specimen = el('.showcase')
const armenian = el('#armenian')
const latin = el('#latin')
const flower = el('#turn')
const titles = [
  ['Նին', 'Nin'],
  ['Լույս', 'Light'],
  ['Երևան', 'Yerevan'],
  ['Գարուն', 'Spring'],
  ['Երազ', 'Dream'],
]
let page = 0

// Two overlapping sets of fine, engraved petals around the same centre.
const lace = el('#lace')
for (const [count, radius, spread, rotation] of [
  [12, 146, 49, 0],
  [12, 105, 35, 15],
]) {
  for (let i = 0; i < count; i++) {
    const g = document.createElementNS(lace.namespaceURI, 'g')
    g.setAttribute('transform', `rotate(${rotation + (i * 360) / count})`)
    for (let layer = 0; layer < 7; layer++) {
      const petal = document.createElementNS(lace.namespaceURI, 'path')
      const r = radius - layer * 4.4
      const w = spread - layer * 3.5
      petal.setAttribute(
        'd',
        `M0 -25 C${-w * 1.45} ${-r * 0.67} ${-w * 0.7} ${-r} 0 ${-r} C${w * 0.7} ${-r} ${w * 1.45} ${-r * 0.67} 0 -25Z`,
      )
      g.append(petal)
    }
    lace.append(g)
  }
}

function fitTitle() {
  const width = specimen.clientWidth
  const margin = width * 0.1
  const gap = parseFloat(getComputedStyle(specimen).columnGap)
  const available = width - margin - flower.offsetWidth - gap * 2
  // Measure the actual letter spacing and kerning of each pair at a fixed em.
  specimen.style.fontSize = '100px'
  const units = (armenian.offsetWidth + latin.offsetWidth) / 100
  const size = Math.min(available / units, width * 0.245, 420)
  specimen.style.fontSize = size + 'px'
}

function showPage(step) {
  page = (page + step + titles.length) % titles.length
  ;[armenian.textContent, latin.textContent] = titles[page]
  el('#page').firstChild.nodeValue = String(page + 1).padStart(2, '0') + ' '
  fitTitle()
  if (reduced.matches) return
  const ease = 'cubic-bezier(.18,.8,.18,1)'
  for (const [i, word] of [armenian, latin].entries()) {
    word.getAnimations().forEach((animation) => animation.cancel())
    word.animate(
      [
        {
          transform: `translateY(${(i ? -1 : 1) * (step || 1) * 0.09}em)`,
          clipPath: 'inset(50% -30%)',
        },
        { transform: 'none', clipPath: 'inset(-30%)' },
      ],
      { duration: 540, delay: i * 55, fill: 'backwards', easing: ease },
    )
  }
  lace.animate([{ rotate: '0deg' }, { rotate: `${(step || 1) * 90}deg` }], {
    duration: 780,
    easing: ease,
  })
}
el('#previous').onclick = () => showPage(-1)
el('#next').onclick = () => showPage(1)
flower.onclick = () => {
  const swapped = specimen.classList.toggle('swapped')
  flower.setAttribute('aria-pressed', swapped)
  showPage(0)
}
let coverWidth
new ResizeObserver(([entry]) => {
  if (coverWidth === entry.contentRect.width) return
  coverWidth = entry.contentRect.width
  fitTitle()
}).observe(specimen)
fitTitle()

const playground = el('#playground')
const editor = el('.editor')
const primary = el('.primary')
const text = el('#text')
const comparisons = [...editor.querySelectorAll('.second')]
const picker = el('#stylePicker')
for (const b of playground.querySelectorAll('button[data-style]')) {
  picker.add(new Option(b.textContent, b.dataset.style))
}
picker.onchange = () => setField('style', picker.value)
const samples = [
  text.defaultValue,
  'Թեթև քամի անտառում\nA light breeze in the forest',
  'Լույս ու ստվեր\nLight and shadow',
  'Գարնան առաջին օրը\nThe first day of spring',
  'Արևը լեռների հետևում է։\nThe sun is behind the hills.',
  'Նամակներ Երևանից\nLetters from Yerevan',
]
let sample = 0
let letters
let autoSize = true
const fields = ['style', 'align', 'theme']
const defaults = { style: 'regular', align: 'center', theme: 'paper' }
const ranges = { weight: '', other: '', size: ' px', space: ' em', height: '' }
const settings = { ...defaults }
const weight = el('#weight')
const other = el('#other')
const family = el('#family')
const measure = document.createElement('canvas').getContext('2d')
const names = {
  100: 'Thin',
  200: 'ExtraLight',
  300: 'Light',
  400: 'Regular',
  500: 'Medium',
  600: 'SemiBold',
  700: 'Bold',
  800: 'ExtraBold',
  900: 'Black',
}

function weightLabels() {
  for (const item of [primary, ...comparisons]) {
    const value = item.classList.contains('other') ? other.value : weight.value
    const style = item.classList.contains('italic') ? 'Italic' : 'Upright'
    item.dataset.label = `${style} · ${value}`
  }
}

for (const [value, name] of Object.entries(names)) {
  const row = document.createElement('div')
  row.className = 'family-row'
  const label = document.createElement('span')
  label.className = 'family-label'
  label.innerHTML = `<strong>${value}</strong> ${name}`
  row.append(label)
  for (const style of ['regular', 'italic']) {
    const button = document.createElement('button')
    button.style.fontWeight = value
    if (style === 'italic') button.style.fontStyle = 'italic'
    const title = `Try ${name}${style === 'italic' ? ' Italic' : ''} · ${value}`
    button.title = title
    button.setAttribute('aria-label', title)
    button.onclick = () => {
      setRange('weight', value)
      setField('style', style)
      weight.focus({ preventScroll: true })
      playground.scrollIntoView({ behavior: 'instant' })
    }
    row.append(button)
  }
  family.append(row)
}
const familyButtons = [...family.querySelectorAll('button')]

for (const slider of [weight, other]) {
  const presets = document.createElement('div')
  presets.className = 'presets'
  for (const [value, name] of Object.entries(names)) {
    const b = document.createElement('button')
    const label = document.createElement('span')
    label.textContent = name
    b.append(label)
    b.setAttribute('aria-label', `${slider.labels[0].textContent} ${name}, ${value}`)
    b.title = `${name} · ${value}`
    b.dataset.weight = value
    b.style.fontWeight = value
    b.onclick = () => setRange(slider.id, value)
    presets.append(b)
  }
  slider.after(presets)
}
function resizeText() {
  text.style.height = '0'
  text.style.height = text.scrollHeight + 1 + 'px'
}
function syncText() {
  for (const sample of comparisons) sample.textContent = text.value
  if (!family.hidden) {
    for (const button of familyButtons) button.textContent = text.value || 'Նին · Nin'
  }
  resizeText()
  if (!letters) return
  const missing = [
    ...new Set(
      [...text.value.normalize('NFC')].filter(
        (ch) => !(ch in letters) && !/[\s\u0300\u0301\u0303\u0304\u0308]/u.test(ch),
      ),
    ),
  ]
  const warning = el('#warning')
  warning.hidden = !missing.length
  warning.textContent = missing.length
    ? 'Outside Nin’s character set: ' + missing.slice(0, 20).join(' ')
    : ''
}
function setField(key, value) {
  const group = [...playground.querySelectorAll(`button[data-${key}]`)]
  if (!group.some((b) => b.dataset[key] === value)) value = defaults[key]
  for (const b of group) b.setAttribute('aria-pressed', b.dataset[key] === value)
  if (
    key === 'style' &&
    value === 'compare' &&
    settings.style !== value &&
    weight.value === other.value
  ) {
    setRange('other', weight.valueAsNumber > 550 ? 400 : 700)
  }
  settings[key] = value
  playground.className = 'theme-' + settings.theme
  editor.dataset.style = settings.style
  editor.style.textAlign = settings.align
  picker.value = settings.style
  family.hidden = settings.style !== 'family'
  el('.weights').hidden = !family.hidden
  el('#alternative').hidden = settings.style !== 'compare'
  for (const sample of comparisons) sample.hidden = settings.style !== 'compare'
  if (key === 'style' && autoSize) setRange('size', defaultSize())
  syncText()
}
function setRange(key, value) {
  const input = el('#' + key)
  input.value = value
  const { min, max, valueAsNumber } = input
  input.style.setProperty('--fill', ((valueAsNumber - min) / (max - min)) * 100 + '%')
  el('#' + key + 'Value').value = input.value + ranges[key]
  editor.style.setProperty('--' + key, input.value + ranges[key].trim())
  if (input === weight || input === other) {
    const name = names[input.value]
    input.setAttribute('aria-valuetext', name ? `${name}, ${input.value}` : input.value)
    for (const b of input.parentElement.querySelectorAll('button')) {
      b.setAttribute('aria-pressed', b.dataset.weight === input.value)
    }
    weightLabels()
  }
  resizeText()
}
function defaultSize() {
  // Measure once at the widest weight so dragging the slider never changes
  // the type size and the two specimens keep the same line breaks when possible.
  const width = (family.hidden ? primary : familyButtons[0]).clientWidth
  let em = 8
  for (const style of ['normal', 'italic']) {
    measure.font = `${style} 900 100px "Nin Variable"`
    for (const line of text.value.split('\n')) {
      em = Math.max(em, measure.measureText(line).width / 100 + 0.5)
    }
  }
  const min = family.hidden ? 23 : 16
  const max = family.hidden ? 160 : 68
  return Math.min(max, Math.max(min, Math.floor(width / Math.min(14, em))))
}
function restore(params = new URLSearchParams()) {
  // Preview links shared before the weight slider used four style IDs.
  if (['bold', 'bold-italic'].includes(params.get('style'))) {
    params.set('style', params.get('style') === 'bold' ? 'regular' : 'italic')
    params.set('weight', '700')
  }
  autoSize = !params.has('size')
  text.value = (params.get('text') ?? samples[0]).slice(0, text.maxLength)
  for (const key of fields) setField(key, params.get(key))
  for (const key of Object.keys(ranges)) {
    const fallback = key === 'size' ? defaultSize() : el('#' + key).defaultValue
    setRange(key, params.get(key) || fallback)
  }
  sample = Math.max(0, samples.indexOf(text.value))
  syncText()
}

for (const key of fields) {
  for (const b of playground.querySelectorAll(`button[data-${key}]`)) {
    b.onclick = () => setField(key, b.dataset[key])
  }
}
for (const key of Object.keys(ranges)) {
  el('#' + key).oninput = (e) => {
    if (key === 'size') autoSize = false
    setRange(key, e.target.value)
  }
}
function changeText() {
  if (autoSize) setRange('size', defaultSize())
  syncText()
}
text.oninput = changeText
el('#edit').onclick = () => {
  text.focus()
  text.select()
}
el('#shuffle').onclick = () => {
  sample = (sample + 1) % samples.length
  text.value = samples[sample]
  changeText()
}
el('#reset').onclick = () => {
  restore()
  history.replaceState(null, '', location.pathname + '#playground')
  notify('Playground reset')
}
let timer
function notify(message) {
  const toast = el('.toast')
  toast.textContent = message
  toast.classList.add('visible')
  clearTimeout(timer)
  timer = setTimeout(() => toast.classList.remove('visible'), 2100)
}
async function copy(value, message) {
  try {
    await navigator.clipboard.writeText(value)
    notify(message)
  } catch {
    const dialog = el('dialog')
    const input = dialog.querySelector('textarea')
    input.value = value
    dialog.showModal()
    input.focus()
    input.select()
  }
}
el('#css').onclick = () => {
  const style = settings.style === 'italic' ? 'italic' : 'normal'
  const body = `/* Load fonts/nin-variable.css from the Nin download first. */
.nin {
  font-family: "Nin Variable", serif;
  font-weight: ${weight.value};
  font-style: ${style};
  font-size: ${el('#size').value}px;
  letter-spacing: ${el('#space').value}em;
  line-height: ${el('#height').value};
  text-align: ${settings.align};
}`
  const compare = `
.nin.italic { font-style: italic; }
.nin.other { font-weight: ${other.value}; }`
  const all = Object.keys(names)
    .map((w) => `.nin.w${w} { font-weight: ${w}; }`)
    .join('\n')
  const extra =
    settings.style === 'family'
      ? `
.nin.italic { font-style: italic; }
${all}`
      : settings.style === 'compare'
        ? compare
        : ''
  copy(body + extra, 'CSS copied')
}
el('#share').onclick = () => {
  const params = new URLSearchParams({ ...settings, text: text.value })
  for (const key of Object.keys(ranges)) {
    if (key === 'other' && settings.style !== 'compare') continue
    if (key !== 'size' || !autoSize) params.set(key, el('#' + key).value)
  }
  copy(location.origin + location.pathname + '#playground?' + params, 'Preview link copied')
}
const prefix = '#playground?'
function openShared() {
  if (!location.hash.startsWith(prefix)) return
  restore(new URLSearchParams(location.hash.slice(prefix.length)))
  playground.scrollIntoView({ behavior: 'instant' })
}
restore()
openShared()
window.addEventListener('hashchange', openShared)
let lastWidth
new ResizeObserver(([entry]) => {
  if (lastWidth === entry.contentRect.width) return
  lastWidth = entry.contentRect.width
  if (autoSize) setRange('size', defaultSize())
  else resizeText()
}).observe(primary)
document.fonts.ready.then(() => {
  fitTitle()
  changeText()
})
document.fonts.addEventListener('loadingdone', resizeText)

async function loadGlyphs() {
  try {
    const res = await fetch('/outlines.json' + new URL(import.meta.url).search)
    if (!res.ok) throw Error('Font outlines unavailable')
    letters = (await res.json()).letters
    initGlyphs(letters, copy)
    syncText()
  } catch (error) {
    console.error(error)
    const retry = document.createElement('button')
    retry.textContent = 'Reload glyphs'
    retry.onclick = loadGlyphs
    el('#map').replaceChildren(retry)
  }
}
loadGlyphs()
