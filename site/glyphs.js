// Consecutive off-curve points in a TrueType contour imply an on-curve
// point halfway between them. Include the closing pair in that calculation.
function pointsFor(contour) {
  const points = []
  for (let i = 0; i < contour.length; i += 3) {
    const [x, y, on] = contour.slice(i, i + 3)
    const next = (i + 3) % contour.length
    points.push({ x, y, on })
    if (!on && !contour[next + 2]) {
      points.push({
        x: (x + contour[next]) / 2,
        y: (y + contour[next + 1]) / 2,
        on: true,
        implied: true,
      })
    }
  }
  if (!points[0].on) points.push(points.shift())
  return points
}

// The exported drawings alternate upright and italic at each master.
const masters = [100, 400, 700, 900]
function interpolate(glyph, face, weight) {
  const next = masters.findIndex((w, i) => i > 0 && weight <= w)
  const index = 1 + 2 * (next - 1) + face
  const [width, contours] = glyph[index]
  const [boldWidth, boldContours] = glyph[index + 2]
  const t = (weight - masters[next - 1]) / (masters[next] - masters[next - 1])
  const mix = (a, b) => Math.round((a + (b - a) * t) * 100) / 100
  return [
    mix(width, boldWidth),
    contours.map((points, i) => points.map((v, j) => mix(v, boldContours[i][j]))),
  ]
}

function draw(container, [advance, contours], outlined) {
  let path = '',
    handles = '',
    markers = ''
  const coords = (p) => p.x + ' ' + p.y
  let left = 0,
    right = advance
  for (const contour of contours) {
    const points = pointsFor(contour)
    path += 'M' + coords(points[0])
    for (let i = 0; i < points.length; i++) {
      const p = points[i]
      const next = points[(i + 1) % points.length]
      left = Math.min(left, p.x)
      right = Math.max(right, p.x)
      if (p.on) {
        if (next.on) path += 'L' + coords(next)
        else path += 'Q' + coords(next) + ' ' + coords(points[(i + 2) % points.length])
      }
      if (outlined) {
        if (!p.on || !next.on) handles += 'M' + coords(p) + 'L' + coords(next)
        if (!p.implied)
          markers += p.on
            ? `<rect x="${p.x - 6}" y="${p.y - 6}" width="12" height="12" fill="currentColor"/>`
            : `<circle cx="${p.x}" cy="${p.y}" r="7" fill="var(--wine)" stroke="var(--gold)" stroke-width="3"/>`
      }
    }
    path += 'Z'
  }
  const w = Math.max(1310, right - left + 210)
  const x = (w - left - right) / 2
  // All coordinates come from the bundled font data. No user text enters SVG.
  container.innerHTML = `<svg viewBox="0 -166 ${w} 1330" xmlns="http://www.w3.org/2000/svg">
 <path d="M0 160H${w}M0 880H${w}M${x} -166V1164M${x + advance} -166V1164" stroke="currentColor" stroke-width="2" opacity=".36" stroke-dasharray="9 12"/>
 <g transform="translate(${x} 880) scale(1 -1)">
 <path d="${path}" ${outlined ? 'stroke="currentColor" stroke-width="3"' : 'fill="currentColor"'}/>
 <path d="${handles}" stroke="var(--gold)" stroke-width="2"/>${markers}
 </g></svg>`
}

export function initGlyphs(letters, copy) {
  const get = (s) => document.querySelector(s)
  const map = get('#map')
  const groupButtons = [...document.querySelectorAll('[data-script]')]
  const faces = [...document.querySelectorAll('[data-face]')]
  const outline = get('#outline')
  const weight = get('#glyphWeight')
  const groups = { armenian: [], latin: [], symbols: [] }
  for (const ch of Object.keys(letters).sort()) {
    const script = /[\u0530-\u058f]/u.test(ch)
      ? 'armenian'
      : /\p{Script=Latin}/u.test(ch)
        ? 'latin'
        : 'symbols'
    groups[script].push(ch)
  }
  let face = 0
  let current
  let outlined = false
  function preview(ch) {
    const glyph = letters[ch]
    const drawing = interpolate(glyph, face, weight.valueAsNumber)
    draw(get('#drawing'), drawing, outlined)
    get('#glyphName').textContent = glyph[0].toLowerCase()
    get('#code').textContent = 'U+' + ch.codePointAt(0).toString(16).toUpperCase().padStart(4, '0')
  }
  function choose(button) {
    if (current) {
      current.tabIndex = -1
      current.setAttribute('aria-pressed', false)
    }
    current = button
    button.tabIndex = 0
    button.setAttribute('aria-pressed', true)
    preview(button.textContent)
  }
  function showGroup(script, initial) {
    for (const b of groupButtons) b.setAttribute('aria-pressed', b.dataset.script === script)
    const buttons = groups[script].map((ch) => {
      const b = document.createElement('button')
      b.textContent = ch
      b.lang = script === 'armenian' ? 'hy' : 'en'
      b.tabIndex = -1
      b.setAttribute('aria-pressed', false)
      b.onclick = () => choose(b)
      b.onpointerenter = (e) => {
        if (e.pointerType === 'mouse') preview(ch)
      }
      b.onpointerleave = (e) => {
        if (e.pointerType === 'mouse') preview(current.textContent)
      }
      return b
    })
    map.replaceChildren(...buttons)
    choose(buttons.find((b) => b.textContent === initial) ?? buttons[0])
  }
  map.onkeydown = (e) => {
    const columns = getComputedStyle(map).gridTemplateColumns.split(' ').length
    const offsets = { ArrowLeft: -1, ArrowRight: 1, ArrowDown: columns, ArrowUp: -columns }
    if (!Object.hasOwn(offsets, e.key)) return
    e.preventDefault()
    const i = [...map.children].indexOf(current) + offsets[e.key]
    const next = map.children[i]
    if (next) {
      choose(next)
      next.focus()
    }
  }
  for (const b of groupButtons) b.onclick = () => showGroup(b.dataset.script)
  for (const b of faces)
    b.onclick = () => {
      face = Number(b.dataset.face)
      for (const option of faces) option.setAttribute('aria-pressed', option === b)
      map.style.fontStyle = face ? 'italic' : 'normal'
      preview(current.textContent)
    }
  weight.oninput = () => {
    weight.style.setProperty(
      '--fill',
      ((weight.valueAsNumber - weight.min) / (weight.max - weight.min)) * 100 + '%',
    )
    get('#glyphWeightValue').value = weight.value
    map.style.fontWeight = weight.value
    preview(current.textContent)
  }
  outline.onclick = () => {
    outlined = !outlined
    outline.setAttribute('aria-pressed', outlined)
    preview(current.textContent)
  }
  get('#copyGlyph').onclick = () => copy(current.textContent, 'Character copied')
  showGroup('armenian', 'Ն')
  weight.oninput()
}
