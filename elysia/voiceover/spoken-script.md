# Elysia 2 — spoken manuscript

Status: draft 3, 2026-12-17: draft 2 with the owner's notes of 2026-12-17
applied (heroine; the Honkai name bleeped; "ergonomic"; a stronger speed
promise; the welcome line; the bad actor in el-014; what type safety is in
el-018; the laptop named by its chip). Written to the approved scenes in
`docs/visual-design.md`. **Not yet approved by the owner.** This file is the only source of spoken words. Headings,
status text and unit IDs are not spoken. Cue words, claims and sources are
in `docs/narration-notes.md`. Bracketed values are placeholders that must be
filled in before recording.

Delivery: the Miku Teach Tech series voice. Casual developer talk, slang
allowed, dry jokes at the hype. Claims, numbers, quotes and caveats keep
their sourced wording (the tone rules are in the make-youtube-tech-video
skill's spoken-language-and-host-voice.md).

## ch00 — Cold open

### el-001

You may have heard this one. Bun is fast. And Bun has a TypeScript web framework that apparently beats Go. Beats Java. And, if you believe the hype, even beats Rust. The language everything gets rewritten in.

### el-002

So you actually look it up. The name: sounds like an anime heroine. The landing page: a painted anime valley. There's a fox girl. Even the docs sparkle. And yes, Elysia is also a character in miHoYo's Honkai Impact. Now you're double-checking you didn't open a gacha game by mistake.

### el-003

So what are we looking at here? A serious web framework, or a weeb framework?

### el-004

Drop one E from weeb, and you get web. Put that E back to work, and you get Elysia. And it turns out, behind the anime vibe, it's a pretty solid web framework.

### el-005

Elysia makes three promises. It's ergonomic. It's type-safe, end to end. And it's fast. Not just fast: top of the benchmark chart fast. Every JS framework claims this on its landing page. So let's actually test all three, and see which promises bloom. Spoiler: not all of them make it out clean.

## ch01 — The setup

### el-006

Hey, I'm Miku, and welcome back to Miku Teach Tech. In this episode, we're putting all three of Elysia's promises to the test, by building a tiny store API. One Bun command scaffolds the project, and we start from a blank file.

### el-007

Why Bun? Elysia is Bun-first, so that's where it's fastest, and where we'll measure it. But it isn't locked to Bun. It's built on the web standard Request and Response objects, the same ones every runtime on this ring speaks. On Node, you drop in Elysia's Node adapter. On Cloudflare Workers, you build the routes ahead of time, and we'll get into why in act three. Either way, your route code doesn't change.

## ch02 — Act one: nice to write

### el-008

Promise one: is it actually ergonomic? Here's a full server. Call listen, and it binds to port three thousand. A request hits the server, matches a method and a path, and runs a function. That's a route: method, path, handler. Whatever you return is the response.

### el-009

No res dot send. No setting headers by hand just to return JSON. Return a string, and the client gets plain text. Return an object, and it gets JSON, with the right content type. You return values like a normal TypeScript function, and Elysia figures out the rest.

### el-010

Everything about the incoming request lives in one object: the context. Params, query string, headers, cookies and body, each in its own slot, right next to helpers like set and status. You destructure what you care about. This route only needs params, so that's all it grabs.

### el-011

Here's a POST to the cart, with an item in the body. If it's out of stock, we don't throw. We return an error, with status: four oh nine, out of stock. A returned error is just another response, and it goes back the same way. Keep that in mind, because returning instead of throwing is going to matter a lot in act two.

### el-012

Zoom out, and every request runs through the same lifecycle. It's parsed, it's validated, it hits your handler, the return value becomes the response, and it passes a few more stops on the way out. Nine stops, always in that order. And if anything blows up along the way, it drops straight into on Error.

### el-013

You can hook into any of those stops. A hook is a function that runs at one stop, for every request passing through. Why bother? Some jobs belong to every route: logging, headers, checking a token. Paste them into each handler, and one day you'll forget one. Here's an on After Handle hook. It runs after every handler and slaps a header on the response. One function, and every endpoint in the store gets it.

### el-014

To attach your own data to the context, you use derive. It runs right after validation, and that matters. Say some bad actor lobs a malicious payload at your API. If the route has a schema, the junk bounces off at validation, so it never reaches your derive, or your handler. Nice try. Back to our derive. This one reads the auth header and looks up the shopper. Now shopper is just another slot on the context, typed as a Shopper or null, in every handler downstream.

### el-015

Now the auth code is growing, and the next service will want it too. That's what a plugin is for: a piece of app you can reuse across files and projects. In Elysia, a plugin is just another Elysia app, with its own routes and hooks, and you plug it in with use. So we rip the auth logic out into its own file, and use it. By default, its hooks are local, so the main app never sees shopper. That way, a plugin can't quietly change routes it doesn't own. Set the scope to plugin, and it reaches the app that uses it. Global reaches everything. And give the plugin a name, and Elysia deduplicates it: register it twice, and it still only runs once.

### el-016

Hooks run on every route. But some checks belong to only some routes, like login. Copy-paste the check, and sooner or later a route forgets it. A macro is a route option you define once. Turn it on in a route, and Elysia adds its hooks to that route, and nowhere else. So now you just pass auth true in the route options, which, in Elysia 2, go before the handler. The macro puts a before Handle check on that route. No shopper? Instant four oh one. Meanwhile, products stays public.

### el-017

That's the whole store, and it's still small. The rule of thumb: something every route needs? A hook. Only some routes: a macro. A bundle you want to reuse: a plugin. No controller classes, no decorators, no pile of boilerplate the size of a novel. Promise one: kept.

## ch03 — Act two: type-safe

### el-018

Promise two: type safety, end to end. Quick refresher. Type safety means the compiler catches data used the wrong way, like a price that's secretly a string, before your code ever runs. End to end means that check doesn't stop at the server. It holds from the request coming in, through your handler, all the way to the front end calling it. Why care? Because those mismatches are exactly the bugs that otherwise wait for production. So let's add a schema to the product route: t dot Object, where name is a string, and price is a number, zero or more. You define the shape once, and Elysia milks that one schema for four different jobs.

### el-019

Job one: runtime validation. Someone sends "free" as the price. It never even touches your handler. Elysia sends back a four twenty-two, as a standard problem details document, pointing straight at slash price. Send an actual number, and it goes right through.

### el-020

Job two: editor types. That same schema types your body, automatically. Hover it: name is a string, price is a number. Typo price, and TypeScript yells at you before you run anything. You never wrote that type.

### el-021

Job three: the client. With Eden, Elysia's client library, your front end imports only the server's type. None of the server's code, no codegen step, and no schema to keep in sync. Type api dot, and every backend route autocompletes. Now rename price to cost on the server, and your front end breaks in your editor, right away. Not in production, at two in the morning.

### el-022

Errors are typed too. The four oh one from the auth macro, the four oh nine we returned from the cart, and the four twenty-two from validation: all three flow into the client's error type. Switch on the status, and TypeScript narrows the error body for every case.

### el-023

Job four: API docs. Add the openapi plugin with one line, and your routes and schemas turn into an OpenAPI page. Turn on its from Types option, and it pulls in your typed error statuses too. Your docs can't go stale, because they're generated from your code.

### el-024

So where are the gaps? Two places. If you throw an error instead of returning it, it never makes it into the type, so the client can't see it coming. And if the network dies, the client gets a five oh three that nobody declared. So still write a default case. Everything else is locked down, end to end. Promise two: kept, with an asterisk. Hold on to that asterisk, because promise three has a bigger one.

## ch04 — Act three: fast

### el-025

Promise three: speed. The one the internet keeps fighting about. Let's talk about that benchmark chart on Elysia's homepage. Read the fine print: it's TechEmpower Round 23, the JSON serialization test, from February 2025. That's before Elysia 2 even existed. We'll unpack those numbers in a minute. First: why is Elysia fast at all?

### el-026

Three reasons. One: Bun. On Elysia's own benchmark, the same Elysia runs over twice as fast on Bun as on Node. And on Bun, it hands routing to Bun's native router, so less JavaScript runs per request. Two: before a route ever runs, Elysia reads your handler. It doesn't execute it. It reads it, as text, to see which parts of the request you touch. This handler reads the query, so the query switch flips on. Nothing touches the body, so that switch stays off. A handler that does read the body flips that one instead.

### el-027

Then Elysia writes a custom function for that exact route, with only the steps it needs. No body read? It skips body parsing entirely. Add a body schema, and parsing comes right back, because the validator needs something to check. Three: each route gets its own small function, so every request through it looks the same. That matters. A fast JavaScript engine compiles your code down to machine code, and the more alike a function's inputs are, the faster that machine code runs. A function that only ever sees one kind of input is called monomorphic, and that's the kind JavaScript engines optimize best. One general handler serving every route sees many shapes, and runs slower. Elysia builds these functions with new Function, and it's been pulling this trick since 2023.

### el-028

By default, that happens on the first request to each route, so the first request to each route pays for it. Set precompile to true, and it happens at server startup instead. Or use the ahead-of-time plugin, and it happens at build time. That's the Cloudflare Workers catch from earlier: Workers don't allow new Function while handling a request, so there you build the routes at startup, or at build time. We timed all three on a MacBook Pro with an M3 Max chip, running Bun 1.4.5, and the numbers are on screen.

### el-029

Now the reality check on that chart. Here are the actual numbers. Axum, a Rust framework, is on top. Elysia comes in second, at around one point eight million requests per second. And it does beat the Go and Java frameworks on the chart, and even Rocket, another Rust framework, by more than three times. So "beats Rust" is half true: it beats one Rust framework, and loses to another. Its headline wins, eight times Express and twice Fastify, are against frameworks running on Node, while Elysia ran on Bun. So part of that gap is Bun, not Elysia. And again, it predates Elysia 2, which isn't chasing raw throughput anymore. In its own release notes, the goal is "not better performance, but much lower memory usage and startup times."

### el-030

And all that magic isn't free. When something throws, your stack trace can point into a generated function, instead of your actual file. And all that type inference adds up: in a big codebase, your editor's type checking can slow right down, and your laptop fan will have opinions about it. So is Elysia fast? Yes. Does it beat Rust? Rocket, yes. Axum, no. Promise three: kept, with an asterisk.

## ch05 — Close

### el-031

So: serious framework, or weeb framework? Drop the E again. It's a genuinely serious TypeScript framework that just happens to have a fox girl on the homepage. Actually ergonomic, killer end-to-end types, as long as you return your errors and plan for the network, and legitimately fast, even if "beats Rust" depends on which Rust. Elysia 2 is still a release candidate, so pin your versions. All the sources and our measurements are in the description.

### el-032

Oh, and before I go: hi, Elysia-chan! Nice to finally meet you. If this helped, subscribe for more deep dives like this one. Thanks for watching!
