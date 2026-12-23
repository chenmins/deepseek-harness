import { readFileSync, writeFileSync } from 'node:fs'
import { createRequire } from 'node:module'

const require = createRequire(import.meta.url)
const R = require('../node_modules/.pnpm/resedit@1.7.2/node_modules/resedit')
const [input, output] = process.argv.slice(2)
const ico = readFileSync(new URL('./icons/Hengjian.ico', import.meta.url))
const icons = R.Data.IconFile.from(ico).icons.map(item => item.data)
const exe = R.NtExecutable.from(readFileSync(input))
const resources = R.NtExecutableResource.from(exe)
R.Resource.IconGroupEntry.replaceIconsForResource(resources.entries, 1, 1033, icons)
resources.outputResource(exe)
const binary = Buffer.from(exe.generate())
const check = R.NtExecutableResource.from(R.NtExecutable.from(binary))
if (check.entries.filter(entry => entry.type === 3).length !== 7) {
  throw new Error('Missing icon sizes')
}
writeFileSync(output, binary)
