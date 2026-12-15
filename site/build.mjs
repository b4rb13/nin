import { copyFile, mkdir, readFile, writeFile } from 'node:fs/promises'
import { createHash } from 'node:crypto'
import { fileURLToPath } from 'node:url'

process.chdir(fileURLToPath(new URL('../', import.meta.url)))
const version = (await readFile('VERSION', 'utf8')).trim()
const archive = `Nin-${version}.zip`
const local = process.argv.includes('--local')
const zip = local ? '/' + archive : `https://github.com/b4rb13/nin/releases/download/v${version}/${archive}`
const html = (await readFile('site/index.html', 'utf8'))
  .replaceAll('{{ZIP}}', zip)
  .replaceAll('{{VERSION}}', version)
const { hashes } = JSON.parse(await readFile('site/outlines.json', 'utf8'))
await mkdir('public/fonts', { recursive: true })
if (local) await copyFile('dist/' + archive, 'public/' + archive)
for (const file of Object.keys(hashes)) {
  if (!/^Nin-[A-Za-z]+\.woff2$/.test(file)) throw new Error('Unexpected font filename')
  const font = await readFile('fonts/' + file)
  if (createHash('sha256').update(font).digest('hex') !== hashes[file]) {
    throw new Error(`${file} changed. Run python site/extract.py to rebuild the glyphs.`)
  }
  await writeFile('public/fonts/' + file, font)
}
for (const file of ['nin.css', 'nin-variable.css']) {
  const css = await readFile('fonts/' + file, 'utf8')
  await writeFile('public/fonts/' + file, css.replaceAll('.woff2"', `.woff2?v=${version}"`))
}
for (const file of ['OFL.txt', 'specimen.png']) {
  await copyFile(file, 'public/' + file)
}
const js = await readFile('site/site.js', 'utf8')
await writeFile('public/site.js', js.replaceAll('{{VERSION}}', version))
for (const file of [
  'site.css',
  'glyphs.js',
  'outlines.json',
  'ui.woff2',
  'DM-Sans-OFL.txt',
  'mark.svg',
]) {
  await copyFile('site/' + file, 'public/' + file)
}
await writeFile('public/index.html', html)
console.log('Built Nin', version, 'in public/')
