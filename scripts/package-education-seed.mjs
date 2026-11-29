import { readFile, writeFile, mkdir } from 'node:fs/promises'
import { resolve, relative, isAbsolute } from 'node:path'
import { randomBytes, createCipheriv, createHash } from 'node:crypto'
import { gzipSync } from 'node:zlib'

const [bundlePath, sourcePath, packName = 'school-ctf'] = process.argv.slice(2)
if (!bundlePath || !sourcePath) throw new Error('Usage: node scripts/package-education-seed.mjs <private-import.json> <source-root> [pack-name]')
if (!/^school-ctf(?:-offline-[0-9]{8})?$/.test(packName)) throw new Error('Invalid education pack name')
const catalog = JSON.parse(await readFile(resolve(bundlePath), 'utf8'))
if (packName !== 'school-ctf' && (catalog.subjects.length || catalog.courses.length || catalog.challenges.some(({ challenge }) => challenge.type !== 'static'))) {
  throw new Error('An offline release must contain only new static challenges')
}
const assets = []
for (const { challenge } of catalog.challenges) {
  for (const file of challenge.files) {
    const root = resolve(sourcePath, 'challenges', challenge.id)
    const path = resolve(root, file.name)
    const child = relative(root, path)
    if (child.startsWith('..') || isAbsolute(child)) throw new Error('Invalid asset path')
    const data = await readFile(path)
    if (data.length !== file.size || data.length > 10 * 1024 * 1024) throw new Error('Invalid asset size')
    assets.push({ challengeId: challenge.id, name: file.name, data: data.toString('base64') })
  }
}
await mkdir('build', { recursive: true })
const keyPath = 'build/education-seed-key.txt'
const configuredKey = process.env.APP_EDUCATION_SEED_KEY?.trim()
let key
if (configuredKey) {
  key = Buffer.from(configuredKey, 'base64')
} else {
  try {
    key = Buffer.from((await readFile(keyPath, 'utf8')).trim(), 'base64')
  } catch (error) {
    if (error.code !== 'ENOENT' || packName !== 'school-ctf') throw error
    key = randomBytes(32)
    await writeFile(keyPath, key.toString('base64'), { flag: 'wx', mode: 0o600 })
  }
}
if (key.length !== 32) throw new Error('Invalid private seed key')
const id = packName === 'school-ctf' ? 'school-ctf-20261126' : packName
const nonce = randomBytes(12)
const cipher = createCipheriv('aes-256-gcm', key, nonce)
cipher.setAAD(Buffer.from(id))
const compressed = gzipSync(Buffer.from(JSON.stringify({ catalog, assets })))
const encrypted = Buffer.concat([cipher.update(compressed), cipher.final(), cipher.getAuthTag()])
const directory = 'src/main/resources/education'
await mkdir(directory, { recursive: true })
await writeFile(`${directory}/${packName}.enc`, encrypted)
await writeFile(`${directory}/${packName}.json`, JSON.stringify({ format: 1, id, label: packName === 'school-ctf' ? 'School CTF 기본 교육팩' : 'School CTF 오프라인 문제 추가팩', challenges: catalog.challenges.length, courses: catalog.courses.length, assets: assets.length, nonce: nonce.toString('base64'), sha256: createHash('sha256').update(encrypted).digest('hex') }, null, 2) + '\n')
console.log(JSON.stringify({ challenges: catalog.challenges.length, courses: catalog.courses.length, assets: assets.length, encryptedBytes: encrypted.length }))
