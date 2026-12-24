// The same cases as bench/main.blood, on the TypeScript Cordis. Nanoseconds per operation, median of the rounds.
// Run it: npm install cordis@4.0.0-rc.16 && node bench/cordis.mjs
import { Context, FiberState } from 'cordis'
const now = () => Number(process.hrtime.bigint()), R = Number(process.argv[2] ?? 31)
const must = (x, m) => { if (!x) throw new Error('check failed: ' + m) }
const median = a => a.sort((x, y) => x - y)[a.length >> 1]
const cases = {
  async 'lifecycle/spawn_initial_settle'(n) { const c = new Context(); let t = 0, starts = 0; const p = { name: 'noop', apply() { starts++ } }; for (let i = 0; i < n; i++) { const a = now(); const f = c.use(p, i); await f; t += now() - a; await f.dispose() } must(starts === n, 'starts'); return t / n },
  async 'lifecycle/restart'(n) { const c = new Context(); let starts = 0; const f = c.use({ name: 'noop', apply() { starts++ } }, 0); await f; const a = now(); for (let i = 0; i < n; i++) { f.restart(); await f } const t = now() - a; must(starts === n + 1 && f.state === FiberState.ACTIVE, 'restarts ' + starts); return t / n },
  async 'lifecycle/era_swap'(n) { const c = new Context(); let starts = 0; const p = { name: 'noop', apply() { starts++ } }; let f = c.use(p, 0); await f; const a = now(); for (let i = 0; i < n; i++) { await f.dispose(); f = c.use(p, i); await f } const t = now() - a; must(starts === n + 1, 'swaps'); return t / n },
  ...Object.fromEntries([0, 1, 32].map(k => ['event/emit/' + k, async n => { const c = new Context(); let sum = 0; for (let i = 0; i < k; i++) c.on('bench', () => { sum++ }); const a = now(); for (let i = 0; i < n; i++) c.emit('bench', 1); const t = now() - a; must(sum === n * k, 'emits'); return t / n }])),
  ...Object.fromEntries([0, 1, 32].map(k => ['service/publish_and_converge/' + k, async n => { const c = new Context(); let starts = 0; const fs = []; for (let i = 0; i < k; i++) fs.push(c.use({ name: 'user', inject: ['db'], apply() { starts++ } }, i)); let t = 0; for (let i = 0; i < n; i++) { const a = now(); const off = c.provide('db', { i }); for (const f of fs) await f; t += now() - a; must(starts === (i + 1) * k, 'users ' + starts); await off(); for (const f of fs) await f.settle?.().catch?.(() => {}); must(fs.every(f => f.state !== FiberState.ACTIVE), 'users stopped') } return t / n }])),
}
const size = { 'event/emit/0': 200000, 'event/emit/1': 200000, 'event/emit/32': 30000, 'service/publish_and_converge/32': 200 }
for (const [k, f] of Object.entries(cases)) { try { const n = size[k] ?? 3000; await f(n); await f(n); const xs = []; for (let i = 0; i < R; i++) xs.push(await f(n)); console.log(k + '\t' + median(xs).toFixed(1)) } catch (e) { console.log(k + '\tERROR ' + e.message) } }
