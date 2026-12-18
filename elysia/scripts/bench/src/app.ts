// The film's store API: the routes, schemas, hooks, derive, plugin and
// macro the video shows. `PRECOMPILE=1` builds it with precompile: true.
import { Elysia, t } from 'elysia'

const products = [{ id: 7, name: 'Mug', price: 12 }]
const findProduct = (id: number) => products.find((p) => p.id === id)
const findShopper = (token?: string) => (token === 'Bearer ada' ? { id: 17, name: 'Ada' } : null)
const inStock = (id: number) => id !== 99

export const auth = new Elysia({ name: 'auth' })
    .derive('plugin', ({ headers }) => ({ shopper: findShopper(headers.authorization) }))
    .macro({
        auth: {
            beforeHandle({ shopper, status }) {
                if (!shopper) return status(401)
            }
        }
    })

const Product = t.Object({ name: t.String(), price: t.Number({ minimum: 0 }) })

export const app = new Elysia({ precompile: process.env.PRECOMPILE === '1' })
    .use(auth)
    .onAfterHandle(({ set }) => {
        set.headers['x-store'] = 'elysia'
    })
    .get('/', () => 'Welcome to the store')
    .get('/products', () => products)
    .get('/products/:id', ({ params }) => findProduct(Number(params.id)))
    .post('/products', { body: Product }, ({ body }) => ({ id: 8, ...body }))
    .post('/cart', { body: t.Object({ id: t.Number() }) }, ({ body, status }) => {
        if (!inStock(body.id)) return status(409, 'Out of stock')
        return { added: body.id }
    })
    .get('/orders', { auth: true }, ({ shopper }) => [{ id: 1, shopper: shopper!.id }])
    .get('/me', { auth: true }, ({ shopper }) => shopper)
    .post('/checkout', { auth: true }, () => ({ ok: true }))
