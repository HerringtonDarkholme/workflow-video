// The same bundle without the AOT plugin, for the build-time baseline.
const a = performance.now()
const out = await Bun.build({ entrypoints: ['src/app.ts'], outdir: 'dist-plain', target: 'bun' })
const b = performance.now()
if (!out.success) { console.error(out.logs); process.exit(1) }
console.log(JSON.stringify({ build: b - a }))
