/**
 * Self-test for ui/index.html. No framework, no dependencies:
 *
 *     node ui/selftest.mjs
 *
 * The page carries measured numbers inline, so the thing that can rot is the agreement between
 * them -- an anatomy that no longer sums to its sequence length, a template whose `*` count
 * stops matching its k, a cost model edited away from the quoted points, or a design shown
 * promising more than the learning curve supports. Each of those is asserted here.
 *
 * It runs the page's own script against a stub DOM rather than a copy of the logic, so the
 * assertions test what ships.
 */
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";

const here = dirname(fileURLToPath(import.meta.url));
const html = readFileSync(join(here, "index.html"), "utf8");
const m = html.match(/<script>([\s\S]*?)<\/script>/);
if (!m) {
  console.error("no <script> block found in index.html");
  process.exit(1);
}

// --- the smallest DOM the page needs in order to finish evaluating -------------------------
const stub = new Proxy({}, {
  get: (_t, k) => {
    if (k === "innerHTML" || k === "value") return "";
    if (k === "classList") return { add() {}, remove() {} };
    if (k === "style") return {};
    if (k === "firstChild") return stub;
    if (k === "getBoundingClientRect") return () => ({ left: 0, top: 0, width: 520, height: 300 });
    return () => stub;
  },
  set: () => true,
});
globalThis.document = {
  createElement: () => stub, createElementNS: () => stub, getElementById: () => stub,
  documentElement: { setAttribute() {}, getAttribute() { return null; } },
  addEventListener() {},
};
globalThis.window = { addEventListener() {}, scrollTo() {} };
globalThis.localStorage = { getItem: () => null, setItem() {} };
globalThis.location = { hash: "#/" };
globalThis.matchMedia = () => ({ matches: false });

const SRC = m[1];
let scope2;
const scope = {};
new Function("scope", m[1] + `
  scope.PROTEINS = PROTEINS; scope.costSmooth = costSmooth; scope.costFlat = costFlat;
  scope.expectedRho = expectedRho; scope.lev = lev; scope.contextString = contextString;
  scope.CEILING = CEILING; scope.MIN_ORDER = MIN_ORDER; scope.MEASURED_TO = MEASURED_TO;
`)(scope);
const { PROTEINS, costSmooth, costFlat, expectedRho, lev, contextString, MIN_ORDER } = scope;

let failed = 0;
const ok = (cond, msg) => { if (!cond) { console.log("  FAIL  " + msg); failed++; } };

// --- cost model reproduces the quoted points ------------------------------------------------
ok(Math.abs(costSmooth(65536) - 85457) < 50, "smooth cost at 65,536 is ~EUR 85k");
ok(Math.abs(costFlat(65536) - 209715) < 50, "flat-rate cost at 65,536 is ~EUR 210k");
ok(Math.abs(costFlat(100000) - 100000) < 1, "flat rate at 100,000 is EUR 100k");
ok(costFlat(MIN_ORDER - 1) === null, "below the vendor minimum there is no flat price");
ok(costFlat(100000) < costFlat(65536), "the bill is non-monotonic: 100k is cheaper than 65,536");

// --- string helpers --------------------------------------------------------------------------
ok(lev("ACGU", "ACGU") === 0, "levenshtein: identical");
ok(lev("ACGU", "ACGA") === 1, "levenshtein: one substitution");
ok(lev("ACGU", "ACG") === 1, "levenshtein: one deletion");

// --- the biology baked into the page -----------------------------------------------------------
for (const key of Object.keys(PROTEINS)) {
  const p = PROTEINS[key], a = p.anatomy;
  ok(p.wt.length === p.ss.length, `${key}: wild type and structure are the same length`);
  ok(2 * a.lower + 2 * a.upper + a.bulge + a.loop === p.wt.length,
     `${key}: anatomy sums to the sequence length`);
  ok(a.unpaired === a.loop + a.bulge, `${key}: unpaired capacity is loop + bulge`);
  ok(contextString(p).length === p.wt.length, `${key}: context string matches the sequence`);
  ok((p.ss.match(/\(/g) || []).length === (p.ss.match(/\)/g) || []).length,
     `${key}: dot-bracket is balanced`);

  for (const d of p.designs) {
    const tag = `${key} design k=${d.k} (${d.loop}+${d.bulge})`;
    ok(d.k === d.loop + d.bulge, `${tag}: k equals loop* + bulge*`);
    ok((d.tmpl.match(/\*/g) || []).length === d.k, `${tag}: template star count equals k`);
    ok(d.inWindow > 0 && d.inWindow <= 1, `${tag}: in-window fraction is a fraction`);
    const e = expectedRho(p, d);
    ok(e.rho >= p.zeroShot - 1e-9, `${tag}: never shown below zero-shot`);
    ok(e.rho <= 0.45, `${tag}: expected rho stays inside the measured range`);
    ok(Number.isFinite(d.cells) && d.cells >= 1, `${tag}: anatomy cells measured`);
    ok(d.effCells >= 1 && d.effCells <= d.cells + 1e-9,
       `${tag}: effective cells lie between 1 and the cells actually hit`);
    ok(d.topShare > 0 && d.topShare <= 1, `${tag}: top-cell share is a fraction`);
    // the whole point of the diversity column: a wildcard library is nothing like the
    // 112-cell library the curve was measured on, and the page must not imply otherwise
    ok(d.effCells < 20, `${tag}: a single-backbone library cannot rival the measured library`);
    ok(e.rho < scope.CEILING, `${tag}: expected rho stays under the replicate ceiling`);
  }
  // the curve must be monotone in n for the scratch arm, which is the one that really learns
  const scratch = p.curve.map(r => r[2]);
  ok(scratch[scratch.length - 1] > scratch[0], `${key}: the scratch arm improves with labels`);
}

// --- the render functions must survive being called, not just the constants ----------------
// The table grew to eleven columns and a diversity cell; a template-string typo there would
// never show up in a constants-only test.
scope2 = {};
try {
  new Function("scope", SRC + `
    scope.pickProtein = pickProtein; scope.chooseDesign = chooseDesign;
    scope.renderDesignRows = renderDesignRows; scope.updateReadout = updateReadout;
    scope.viewList = viewList; scope.viewNew = viewNew; scope.predict = predict;
  `)(scope2);
  scope2.viewList();
  scope2.viewNew();
  scope2.pickProtein("PP7");
  for (let i = 0; i < PROTEINS.PP7.designs.length; i++) scope2.chooseDesign(i);
  scope2.renderDesignRows();
  scope2.updateReadout();
  scope2.predict("PP7");
  console.log("  render pass: every view and every PP7 design rendered without throwing");
} catch (e) {
  console.log("  FAIL  render threw: " + e.message);
  failed++;
}

// --- the headline the UI is built around --------------------------------------------------------
console.log("\n  protein   zero-shot   best design   gain");
for (const key of Object.keys(PROTEINS)) {
  const p = PROTEINS[key];
  const best = Math.max(...p.designs.map(d => expectedRho(p, d).rho));
  console.log(`  ${key.padEnd(9)} ${p.zeroShot.toFixed(3)}       ${best.toFixed(3)}        `
    + `${(best - p.zeroShot >= 0 ? "+" : "") + (best - p.zeroShot).toFixed(3)}`);
  ok(best - p.zeroShot < 0.05,
     `${key}: the page must not promise a gain the measurement does not show`);
}

console.log(failed ? `\n  ${failed} FAILURE(S)\n` : "\n  all assertions pass\n");
process.exit(failed ? 1 : 0);
