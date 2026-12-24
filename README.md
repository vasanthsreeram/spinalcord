# Spinalcord

A plugin runtime for long-lived programs, written in [Blood](https://github.com/anomalyco/blood).

Your program is made of plugins. Plugins offer services, use each other's services, listen to events and come and go while the program runs. Spinalcord decides **what starts, what stops and in which order**. Your code does the actual work.

It's a redesign of the ideas in [cordis-rs](https://github.com/dshbox/cordis-rs) for Blood.

> **Early version.** Blood itself is pre-alpha, and this API may still change. This version is built for Blood 0.0.22.

## Why it's easy to put in any app

A `Cord` is an ordinary value. It has no threads, locks, async runtime, clock or global state, and asks for no capabilities. You ask it for the next job, do the job your way, and tell it how it went:

```rust
while cord.next() is .Some(step) {
    let spinalcord.Step { ticket, job } = move step
    // Start a plugin or undo something: here, on a thread, or after an await of your own.
    cord.done(move ticket)      // or cord.fail(move ticket, "why")
}
```

The ticket is `linear`: **a program that forgets to finish a job doesn't compile.** For the simple case, `cord.settle { .. }` runs this loop for you.

## Install

```sh
blood pkg add github:vasanthsreeram/spinalcord@v0.1.1
```

## Quick start

Describe your app with three types: its plugins, its services, and the messages you want back from listeners, timers and cleanups.

```rust
@derive(Copy) pub enum Plugin { Database, Greeter }
pub struct Service { greeting: str }
@derive(Copy) pub enum Msg { CloseDatabase, Greet }

let cord: spinalcord.Cord<Plugin, Service, Msg> = spinalcord.Cord.new()

// The greeter comes first, but it waits for the database.
let _ = cord.spawn(cord.root(), spinalcord.Spec.new("greeter", Plugin.Greeter).using("db"))?
let _ = cord.spawn(cord.root(), spinalcord.Spec.new("database", Plugin.Database))?
```

One function does the work. It may use any service you like, such as files or the network:

```rust
match job {
    .Start { cx, plugin } => match plugin {
        .Database => {
            let _ = cord.cleanup(cx, .CloseDatabase)?
            let _ = cord.publish(cx, "db", Service { greeting: "hello" })?
        },
        .Greeter => { let _ = cord.on(cx, "visit", .Greet)? },
    },
    .Undo { msg, .. } => { /* close what msg names */ },
}
```

The whole program is in [`examples/hello`](examples/hello/main.blood):

```console
$ blood run hello.main
database: open
greeter: ready
hello, Ada
database: closed
```

[`examples/chat`](examples/chat/main.blood) loads two tenants from JSON, changes one while it runs, and uses timers.

[`examples/body`](examples/body/main.blood) is the story of the launch film: a brain and an eye wait for a heart, the heart is torn out, and everything stops and starts again in the right order.

## What you get

| | |
|---|---|
| **Services** | A plugin starts when everything it uses is there. When a service goes away or is replaced, its users stop and start again by themselves. |
| **Safe order** | A plugin's users are **fully cleaned up before the plugin itself**. During cleanup, a plugin still sees the services it started with. |
| **Cleanup** | Everything a plugin registers goes away with it, newest first. A failed start is rolled back and tried again when a service it uses changes. |
| **Live changes** | `restart`, `update` (same id, new config), `replace` (new id, after the old one is gone), `spawn_child` (stops with its owner), `shutdown`. |
| **Events** | `emit`, `emit_all`, `query` (first answer wins) and `waterfall` (each listener changes the value), with scopes, `once`, `first` and `global`. |
| **Realms** | Give a tenant its own database and share the metrics: `isolate`, `new_realm`, `place`. |
| **Timers** | `after` and `every`, on a clock that you pass in. Tests never have to wait. |
| **Plans** | Load plugins from JSON with groups, realms and disabled rows. A misspelled field is an error that says where. |
| **Insight** | `fibers()` shows each plugin's state and what it's waiting for; `watch` keeps a log of changes. |

`blood map 'spinalcord.*' --docs` lists every function.

## Compared with cordis-rs

What Spinalcord does better:

- **Cleanup order is guaranteed between plugins.** A database can't close while a plugin that uses it is still cleaning up. Cordis hides the service first, but doesn't wait for its users.
- **No self-deadlock to guard against.** Nothing in a cord waits, so a plugin may dispose or restart itself, or anyone else, at any time. Cordis needs a `LifecycleRecursion` error for this.
- **No type mismatches at run time.** Services and messages are your own enums, so the compiler checks them.
- **It runs where you want.** No Tokio, no dependencies.
- **It has `shutdown`,** and children that stop with their owner.

It's also faster. Same cases and same timed part as cordis-core's own benchmark, on one Apple Silicon Mac:

| Case | Spinalcord 0.1.1 | cordis-core 0.6 |
|---|---:|---:|
| Start a plugin | 77 ns | 487 ns |
| Restart a plugin | 30 ns | 7,822 ns |
| Update a plugin | 29 ns | 8,147 ns |
| Replace a plugin | 52 ns | 8,738 ns |
| Event to 1 listener | 7 ns | 142 ns |
| Event to 32 listeners | 83 ns | 2,373 ns |
| New service, 1 user starts | 54 ns | 7,948 ns |
| New service, 32 users start | 875 ns | 50,492 ns |

Read these fairly: Cordis runs async plugins across threads and that costs time, above all in the restart and update rows. A cord leaves threads to you. The plugins here do nothing, so this is only the runtime's own cost. Spinalcord's column is the slowest of eight runs; run it yourself with `blood build bench.main -o bench-sc && ./bench-sc`.

What Cordis has and Spinalcord doesn't:

- **Built-in async.** Here you run the jobs, on whatever you like.
- **Catching panics.** A trap in Blood ends the program. Return failures instead.
- **Thread-safe handles.** To share a cord, put it in a `Shared<Mutex<..>>`.
- **Layered service configuration, a logger, and veto hooks on updates.** Put config in your plugin value, log in your job function, and check an update before you call `update`.
- **`around` listeners.** `waterfall` goes one way.

## Good to know

- Your plugin and message types must be cloneable. Keep big or linear things in services.
- An id or context of a stopped plugin is refused, never reused by mistake. With several cords in one program, give each its own number: `Cord.tagged(2)`.
- Names of services and events are remembered for the life of the cord. Don't make them up per request; use a realm or a scope for that, which leave nothing behind.

## How it's tested

`blood test` runs a test for each behaviour above, plus random programs that check the runtime's rules after every step with up to four jobs open at once. To run more of those: `blood test --release -k 'random programs' --seeds 0:400` (7 million steps).

## License

[MIT](LICENSE). See [NOTICE](NOTICE) for the credit to Cordis.
