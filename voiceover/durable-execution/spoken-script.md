# Durable execution — spoken manuscript

Status: drafted by the assistant on 2026-12-08; **not yet reviewed by the
owner**. This file is the only source of spoken words. Headings, status
text, unit IDs and Markdown emphasis are not spoken. Pronunciation
respellings, such as "C R I U", go into `segments.json` later, not here.

Delivery throughout: the Miku Teach Tech host, calm and understated. The
owner found strong emotion contrived, so emotion lives in the wording.

## ch00 — Cold open

### de-001

Your server charged the customer. The payment went through. Then, before it could arrange delivery, the process disappeared. A deploy, a crash, a machine that simply went away. Another server picks up the order. What should it remember? And what is safe to do again?

## ch01 — Workflows, durable execution, and why

### de-002

Hi, I'm Miku. Welcome to another episode of Miku Teach Tech! Lately, platforms that web developers already use have started shipping something called workflows. Vercel has a Workflow SDK, where you mark a function with "use workflow". Void, from VoidZero, has workflows too, running on Cloudflare.

### de-003

A workflow is business logic, written as steps, that keeps going after the request that started it has ended. Why would you want that? Because real processes, like a signup, an order, or an approval, take minutes or days, and servers don't live that long. And behind it sits a quietly big idea: a new way to manage your data. Your database keeps the facts. The execution keeps the progress.

### de-004

The technique underneath is called durable execution. It means the execution of your code outlives the process that runs it. The runtime records enough to recover progress, remember what it's waiting for, and carry on, even after a crash or a deploy. Temporal's guide puts it in three words: durable execution is crash-proof execution. Crash-proof doesn't mean a crash can't happen. In their words, it means that a crash will have no consequence.

### de-005

To see how that's possible, separate two things we usually treat as one: the process, and the execution. A process is a program running on one machine, with its memory, its threads, and its call stack. It lives until a crash, a deploy, or a scale-down. An execution is one logical run of your code, like signing up this particular user. It has its own identity. It can start in one process, wait with no process at all, and finish in another. In ordinary code, the two are welded together, so when the process dies, the execution dies with it. Durable execution pulls them apart.

### de-006

Here's an example. A user signs up. We create their account and send a verification email. Then, on this line, we wait for them to click the link. That might take five minutes, or five days. Then we set up their workspace, sleep for a week, and send a friendly check-in email.

### de-007

In ordinary code, this is a joke. No server process waits five days for a click. You'll deploy several times before the week is up, and every deploy kills whatever was running. But inside a workflow engine, code shaped like this really runs. It waits for days, survives every deploy, and carries on from the next line.

### de-008

So why do you need durable execution? Let's build the same thing without it. The signup handler creates the user, and saves a row: status, pending verification. It sends the email, and returns. Everything that handler knew is now gone.

### de-009

Days later, the user clicks the link. That's a brand-new request, in a different handler. It has to look up the token in the database, load the user, turn that row back into an object, and check the status to work out where the process had got to. Then it sets up the workspace, and writes the next status. And the check-in a week later? That needs a scheduled job that scans the table every hour, for users verified seven days ago who haven't had the email yet.

### de-010

Look at what happened to our code. It no longer describes the business logic: sign up, verify, set up, check in. It describes the implementation. Status columns, lookup code, a second handler, a cron job. The real process is scattered across all of them, and the only complete copy lives in your head.

### de-011

And we haven't handled failure yet. What if the server dies after creating the user, but before sending the email? What if the email provider times out? Every step needs its own retry, and its own way to recover.

### de-012

Durable execution turns this around, with three promises. First, it frees you from handling crashes. If the process dies, the execution carries on somewhere else. Second, it retries failed steps for you, following a policy you choose. And third, the most important one: it keeps your state for you. No status column. No loading the user back. After a five-day wait, the variable "user" is simply still there.

### de-013

That third promise is the work you were doing by hand. Saving your state into a database, then loading it back in the next handler. Serializing, and deserializing. Durable execution does that for you, so your code can describe the business logic again, top to bottom, in one function. That's where the name comes from: not just your data, but the execution itself becomes durable.

### de-014

That's the engineering idea from the start. Stateless code puts every piece of state into the database, except the one that matters most here: where the process is. We squeezed it into status columns and flags. Durable execution gives it a home. The database keeps facts. The execution keeps progress. It's a bit like garbage collection. We stopped managing memory by hand, and now we can stop managing process state by hand.

### de-015

But "it keeps your state for you" hides real questions. Vercel and Void are two examples, and you'll find the same promise on workflow engines, cloud services, and agent frameworks. They mean surprisingly different things by it. So instead of a product tour, we'll build one mental model. By the end, you should be able to ask any of these systems three questions. What does it save? How does it resume? And what is it allowed to repeat?

## ch02 — What dies with a process

### de-016

Start with an ordinary function. While it runs, its progress lives in memory: the arguments, the local variables, the call stack, the promise it's waiting on, and the line it has reached. If the process dies, all of that goes with it.

### de-017

Back to the order from the opening. The order row is in the database, so it survives. What doesn't survive is the progress inside the operation. Unless you wrote it down yourself, the way our signup did, nothing says the charge already happened, or that shipping is next. Restart the service, and it has no idea what it already did.

### de-018

You might think we already have tools for this. Let's try them on our order: charge the card, wait for the warehouse, ship.

Async and await? Our function can pause at "wait for the warehouse". But that pause lives in memory. Deploy, and it's gone.

A job queue? It won't lose the order. If a worker dies, the job goes to another worker. But that worker starts from the top, and charges the card again. The queue doesn't know the charge already happened.

A database? It keeps the order row safe. But it won't wake up when the warehouse is ready, and it won't run the next step. You'd write that part yourself, like the extra handler and the cron job in our signup.

Event sourcing? It keeps a log of everything that happened, so you can rebuild the order. But the log doesn't say: wait for the warehouse, then ship.

Each tool keeps one piece. None of them keeps the execution itself: where we are, and what comes next.

### de-019

The lines between these tools do blur. A job queue that adds saved steps and timed waits is turning into a workflow engine. So don't ask which box a product fits in. Ask whether it keeps the execution, and how much of it.

## ch03 — An execution that outlives its worker

### de-020

Here's the core idea. Durable execution gives an operation its own identity, and a record that lives outside any one process. Let's draw that record as a ledger. Order forty-two gets an entry for its input. The worker charges the card, and the result goes into the ledger: payment seven.

### de-021

Now the worker dies. The ledger doesn't. A new worker starts, reads what's already recorded, sees that the charge is done, and carries on to shipping. The operation outlived the process that was running it.

### de-022

Notice what "resume where it left off" really means here. It describes the logical behavior. It doesn't necessarily mean restoring the old instruction pointer. As we'll see, some engines actually start the function again from the top.

### de-023

One more thing that's easy to miss. Crashes aren't the only reason to keep this record. If the order has to wait three days for the warehouse, nobody wants a thread sleeping for three days. The record can hold the waiting, too. We'll come back to that.

### de-024

So here's a working definition. Durable execution gives an operation a lifetime beyond any one process. The runtime keeps enough information to recover its progress, remember its waits, and decide what should happen next.

## ch04 — When it's worth it

### de-025

When do you actually need this? Here's a practical test. If this process disappears after partial progress, do you need to remember what happened, and what remains to be done?

### de-026

If the answer is yes and you don't have durable execution, you end up building it by hand, like our signup did. Status columns. Extra handlers. A scheduled job. A retry loop. And eventually, a recovery script someone runs at two in the morning. Durable execution replaces that pile with one record.

### de-027

It fits best where an operation has obligations to remember: orders and payments, human approvals and deadlines, AI agents with tool calls and approvals, data pipelines with completed batches. Those are fits that follow from how these systems are designed. They're not benchmarks.

### de-028

Duration isn't the deciding factor. A short request that touches three independent systems can need it. A long, pure calculation might be cheaper to just run again. What matters is the cost of lost work, what happens if an effect repeats, how many parts can fail on their own, and how long you have to remember an obligation.

### de-029

Let's go back to our signup workflow. Create the account. Send the verification email. Wait for the click. Set up the workspace. Each of those is a step, and the record remembers which ones have finished.

### de-030

Now suppose the workspace setup is interrupted halfway. That step runs again from its beginning. The steps before it don't, because their results are recorded. So step size is a real design choice. Smaller steps lose less work, but cost more bookkeeping. And the email is the step you really don't want to send twice. Remember that one.

### de-031

And sometimes, simpler is enough. A change entirely inside one database can just be a transaction. One cheap job that's safe to retry can just be a queue message. A request you can simply abandon doesn't need any of this. The real question is whether keeping recoverable progress costs less than losing it, or repairing it by hand.

## ch05 — Strategy A: write down the next step

### de-032

So how do these systems actually recover? There are three basic strategies, and real engines mix them. The first is the most direct: write down the next step.

### de-033

Store the process as a state machine. The record says: order forty-two, phase, waiting for the warehouse. Payment, payment seven. When the warehouse event arrives, the engine reads the phase, picks the transition, runs the next task, and writes the new state. The old worker's call stack is never needed, because the next action is written down.

### de-034

This is the model behind explicit state machines, like AWS Step Functions in its Standard mode. And it isn't limited to straight lines. These models can branch, loop, and fan out.

### de-035

A close cousin is the graph. LangGraph, for example, saves graph state as checkpoints at step boundaries. One consequence: if a node is interrupted, that node runs again from its beginning. Smaller tasks inside it can save progress at a finer grain.

### de-036

The upside is clarity. You can see the phase, inspect the state, and reason about exactly what happens next. The cost is that your control flow has to fit the model, the state's shape becomes a contract you must keep compatible, and every task still needs its own recovery policy. So this strategy saves the next step, and the data it needs.

## ch06 — Strategy B: run it again, remember the answers

### de-037

The second strategy sounds strange at first. Don't save where you are. Save what happened, and run the code again.

### de-038

Here's our order function: charge, wait for the warehouse, ship. The ledger is now a journal. Charge: completed, payment seven. Warehouse ready: received. The worker crashes, and a new one starts the function from the top.

### de-039

It reaches the charge step. The journal already has a completed result, so the step doesn't call the payment service. It just hands back payment seven. The same goes for the warehouse event. Then it reaches ship. There's no record for that one, so this time the step really runs.

### de-040

That's the trick. Resuming, logically, can mean re-running, physically. Local variables are rebuilt by running the code again. Outside effects are replaced by their recorded results. Temporal works this way: it matches what the workflow code does against its recorded history. Several other engines use variations of the same idea.

### de-041

Here's a minimal sketch. Read the record. If this step already completed, return the saved result. Otherwise, run it, then record the result. It's missing almost everything a real engine needs. But look at the order of those last two lines. The operation runs first, and only then is the result recorded. Keep that gap in mind.

### de-042

Notice what replay quietly assumes. Your code does two kinds of work. There's pure computation: deciding what to do next from what you already know. Run it twice with the same inputs, and you get the same answer. And there are side effects: charging a card, sending an email, reading the clock. Replay only works if you can pull those two apart. The pure part can run again as often as it likes. The effects go through steps, so they happen once and get recorded. If that sounds familiar, it's the same split functional programming makes between pure functions and effects, and the one effect libraries, like Effect in TypeScript, write into your types. Replay turns that old idea into a way to recover.

### de-043

So replay comes with a rule. When the code runs again, it has to make the same decisions it made the first time. A fresh clock read, a random number, a network response, or an LLM call can all change the path. So those observations go through a recorded step, and replay reuses the answer. An LLM call is fine, as long as its result is recorded and reused.

### de-044

That doesn't mean your whole application has to be deterministic. Steps can do ordinary input and output. The obligation sits on the coordination code between them.

### de-045

Where that boundary shows up is a separate design choice. Some engines give you explicit workflow and activity APIs. Some give you steps on a context object. Some use compiler directives. And some put it inside a WebAssembly runtime that records the outside world for you. Those are different interfaces, not different recovery algorithms.

### de-046

Replay also doesn't mean restarting the whole function after every step. Engines can keep an execution warm, run several steps in one go, or start from a snapshot. The costs are real, though: code that stays replay-compatible, histories that grow, and work to rebuild state. So replay saves results, resumes by running again, and reuses whatever was recorded.

## ch07 — Strategy C: freeze the execution

### de-047

The third strategy is the one people often imagine first. Instead of rebuilding the execution, capture it.

### de-048

One version is a serialized continuation: a saved position in the program, plus the live values it needs. Conceptually, a compiler could turn our function into a few phases, each holding only the values still in use. Ordinary async code doesn't give you that for free, though. You'd need a storage format, stable identities, and rules for things like open connections.

### de-049

The bigger version is a process or VM snapshot. Trigger.dev, for example, uses a Linux tool called CRIU to checkpoint a task's process at supported waits, and restore it later. But here's the interesting part. When a task fails, its retry starts the run function again from the top. Planned suspension and failure recovery take different paths, even inside one product.

### de-050

Hybrids exist, too: restore a snapshot, then replay only what happened after it. Either way, recovery starts from the last usable saved state, not from the instruction where the crash happened. Snapshots can save rebuilding work, but they cost capture time, storage, and compatibility with the runtime. And restoring a local snapshot can't undo something a remote service already did.

## ch08 — The machinery underneath

### de-051

Whichever strategy you pick, a saved record isn't enough by itself. Something has to accept the work durably, hand it to a worker, record progress, wake waiting executions, notice when a worker is gone, and start another one. That machinery can be a separate service, a library plus your database, a sidecar, or a managed runtime.

### de-052

And noticing a dead worker is harder than it sounds. A worker that looks dead may still be running. Now two attempts are alive at once. Some engines use ownership tokens, so the old attempt can't write stale progress. But its outside call may already be on the wire. Stopping conflicting progress and stopping duplicate effects are two separate problems.

## ch09 — The effect gap

### de-053

Which brings us back to the opening. Let's move the crash one moment earlier. The payment service accepts the charge. And then the worker dies, before the result is recorded.

### de-054

Look at the two markers. The provider has committed the charge. Our history hasn't. No strategy we've seen can look across that gap. Replay, graphs, snapshots: none of them can work out what a remote service did from an acknowledgement that never arrived.

### de-055

So on recovery, the step runs again. The fix is to give the operation a stable key, and send it with the request. The retry carries the same key. The payment service recognizes it, and returns the original charge instead of making a new one. Then the result gets recorded.

### de-056

Three conditions make that work. The key has to be durable before the effect happens. It has to stay the same across retries. And the receiver has to enforce it. Generating a key, or checking a local flag, isn't enough on its own.

### de-057

Systems make different choices here. Some retry the unfinished step, and rely on deduplication. Some refuse an ambiguous repeat and report the outcome as unknown, so your application can reconcile it. Engines that live in your database can commit your write and their checkpoint in one transaction. And durable services that call each other can carry a stable identity across the call. Each is stronger inside its own boundary. None of them extends automatically to an arbitrary third-party API.

### de-058

So whenever a product says "exactly once", it's worth asking: once at which boundary? One accepted workflow, one committed result, one database write, and one payment are four different promises.

## ch10 — Durable time, and an execution that moves

### de-059

Now the gentler case. The order is charged and waiting for the warehouse. That could take days. The engine records what should wake it: an event, a deadline, or a callback. Then the worker is released. Nothing is running. Nothing has crashed.

### de-060

Three days later, the warehouse event arrives. The engine starts a fresh activation, rebuilds or restores the execution, and carries on to shipping. What survived the wait was an obligation: when this happens, continue this execution. That's why durable execution is useful even when nothing ever crashes.

### de-061

And here's the real payoff of separating the execution from the process. Once they're apart, the execution doesn't have to come back to the same place. It can start on one machine, wait with nothing running at all, and continue on a different one. While it waits, you're storing a record, not keeping a server awake. Vercel's docs put it simply: your compute can scale to zero, and resume from any point in the workflow.

### de-062

It goes further. Different steps can run on different workers: a small machine for the email, a big one for the heavy job. And a deploy stops being something every running execution has to survive. It becomes something the execution simply passes through. Well, mostly. Old work meeting new code is one of the choices we'll look at next.

## ch11 — Two more choices

### de-063

Two more choices change what you're actually getting. First: old work meets new code. A workflow started last month can still be waiting when you deploy. Replay needs code that makes compatible decisions. State machines need compatible definitions. Snapshots need a compatible runtime. The answers are pinning old deployments, versioning, replay patches, or migrations. They move the work around. They don't remove it.

### de-064

Second: what is actually durable? AWS Step Functions has two workflow types that share one language. Standard saves execution state between steps. Express doesn't. Same syntax, different guarantee. And durable doesn't mean successful. A rejected card stays rejected. If shipping fails after payment, the fix is a new action, a refund, recorded as new history.

## ch12 — The three questions

### de-065

Let's put it together. Explicit state saves the next step, and resumes by reading it. Replay saves results, and resumes by running the code again. Captured state saves an image, and resumes by restoring it. And in all three, whatever wasn't recorded before the crash may run again.

### de-066

When you meet a new framework, you can go further. What is the durable identity? What's recorded, and when is it committed? Where does a restart begin? Which code can run twice? What happens when an effect succeeded but wasn't recorded? Are time and races recorded? What wakes waiting work? What happens when old work meets new code? Which failures are outside the guarantee? And what do step size and history length cost?

### de-067

But if you only remember one thing, make it this. Durable execution turns the progress of your program into data. So to understand any durable execution system, ask what it saves, how it resumes, and what it is allowed to repeat. Those three answers are its data model. Thanks for watching. I'm Miku, and I'll see you in the next one.
