// One cold measurement in a fresh process: import, build the router
// (`app.fetch`, where precompile: true compiles every route), the first
// request to POST /products, then the median of 200 warm ones.
const t0 = performance.now()
const { app } = await import(process.env.ENTRY ?? './app.ts')
const t1 = performance.now()
const fetch = app.fetch
const t2 = performance.now()
const req = () => new Request('http://localhost/products', {
    method: 'POST', headers: { 'content-type': 'application/json' },
    body: JSON.stringify({ name: 'Mug', price: 12 })
})
const t3 = performance.now()
const res = await fetch(req())
await res.text()
const t4 = performance.now()
if (res.status !== 200) throw new Error(`status ${res.status}`)
const warm: number[] = []
for (let i = 0; i < 200; i++) {
    const a = performance.now(); const r = await fetch(req()); await r.text(); warm.push(performance.now() - a)
}
warm.sort((a, b) => a - b)
console.log(JSON.stringify({ import: t1 - t0, router: t2 - t1, first: t4 - t3, warm: warm[100] }))
