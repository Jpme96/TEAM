/* Runs every test in tests/cases – each test starts its own stand-in for Cloudflare (lib/team-server.mjs) on its own port.
   node run.js              – all tests
   node run.js dwg files    – only the tests whose file name contains one of the words
   -j 3                     – 3 tests at the same time (default 2)
   --shard 2/4              – only every 4th test starting with the 2nd (GitHub splits the run over machines)
   Exit code 1 when any test fails. */
const { spawn } = require('child_process');
const fs = require('fs'), path = require('path');
const CASES = path.join(__dirname, 'cases'), BASE = +(process.env.PORT || 8770);
const args = process.argv.slice(2), only = [];
let JOBS = +(process.env.TEST_JOBS || 2), SHARD = null;
for (let i = 0; i < args.length; i++) { if (args[i] === '-j') JOBS = +args[++i]; else if (args[i] === '--shard') SHARD = args[++i].split('/').map(Number); else only.push(args[i]); }
let files = fs.readdirSync(CASES).filter(f => f.endsWith('.test.js') && (!only.length || only.some(w => f.includes(w)))).sort();
if (SHARD) files = files.filter((f, i) => i % SHARD[1] === SHARD[0] - 1);
(async () => {
  const results = [], queue = files.slice();
  async function one(f, PORT) {
    const t0 = Date.now();
    await new Promise(res => {
      const t = spawn(process.execPath, [path.join(CASES, f)], { env: Object.assign({}, process.env, { PORT: String(PORT) }), stdio: ['ignore', 'pipe', 'pipe'] });
      let out = ''; t.stdout.on('data', d => { out += d; }); t.stderr.on('data', d => { out += d; });
      const kill = setTimeout(() => { out += '\n(timed out after 300 s)'; t.kill('SIGKILL'); }, 300000);
      t.on('exit', c => { clearTimeout(kill); results.push({ f, ok: c === 0, out, ms: Date.now() - t0 }); res(); });
    });
    const r = results[results.length - 1];
    console.log((r.ok ? '✓ ' : '✗ ') + f.replace('.test.js', '').padEnd(22) + (r.ms / 1000).toFixed(1) + ' s');
    if (!r.ok) console.log('   ' + r.out.trim().split('\n').slice(-25).join('\n   '));
  }
  async function worker(k) { let f; while ((f = queue.shift())) await one(f, BASE + k * 1000); }
  await Promise.all(Array.from({ length: Math.max(1, JOBS) }, (_, k) => worker(k)));
  const bad = results.filter(r => !r.ok);
  console.log('\n' + (results.length - bad.length) + ' of ' + results.length + ' passed');
  process.exit(bad.length ? 1 : 0);
})();
