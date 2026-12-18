// One AOT build of the app: the Elysia AOT plugin runs every route's JIT
// at build time and writes the functions into dist/.
import { aot } from 'elysia/plugin/aot/bun'
const a = performance.now()
const out = await Bun.build({ entrypoints: ['src/app.ts'], outdir: 'dist', target: 'bun', plugins: [aot('src/app.ts')] })
const b = performance.now()
if (!out.success) { console.error(out.logs); process.exit(1) }
console.log(JSON.stringify({ build: b - a }))
process.exit(0)
