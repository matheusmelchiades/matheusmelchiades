// Draws the contribution graph as a sea, with a surfer riding the weekly swell.
// Run by .github/workflows/surf-graph.yml. Needs GITHUB_TOKEN and USERNAME.
// Optional: SAMPLE=1 draws made-up data for a local preview.
import { writeFileSync, mkdirSync } from "node:fs";

const user = process.env.USERNAME || "matheusmelchiades";
const out = process.env.OUT_DIR || "dist";

async function load() {
  if (process.env.SAMPLE) {
    const days = [];
    const start = new Date(Date.UTC(2025, 11, 14));
    for (let i = 0; i < 365; i++) {
      const d = new Date(start); d.setUTCDate(d.getUTCDate() + i);
      days.push({ date: d.toISOString().slice(0, 10), contributionCount: Math.max(0, Math.round(6 * Math.sin(i / 19) + 4 * Math.sin(i / 5) + (i % 7 > 4 ? -4 : 2))) });
    }
    const weeks = [];
    for (let i = 0; i < days.length; i += 7) weeks.push({ contributionDays: days.slice(i, i + 7) });
    return weeks;
  }
  const q = `query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{weeks{contributionDays{contributionCount date}}}}}}`;
  const r = await fetch("https://api.github.com/graphql", {
    method: "POST",
    headers: { Authorization: `bearer ${process.env.GITHUB_TOKEN}`, "Content-Type": "application/json" },
    body: JSON.stringify({ query: q, variables: { login: user } }),
  });
  const j = await r.json();
  if (!j.data) throw new Error(JSON.stringify(j.errors || j));
  return j.data.user.contributionsCollection.contributionCalendar.weeks;
}

const THEMES = {
  dark: { cells: ["#161b22", "#0A5C66", "#0E7F86", "#22B9B0", "#5FE3D2"], ink: "#EAF6F4", foam: "#EAF6F4" },
  light: { cells: ["#ebedf0", "#B8E8E2", "#5FC9C0", "#0E7F86", "#0A5C66"], ink: "#0B2229", foam: "#0B2229" },
};

function draw(weeks, t) {
  const c = THEMES[t], cell = 13, gap = 3, step = cell + gap, top = 46, left = 8;
  const w = left * 2 + weeks.length * step, h = top + 7 * step + 8;
  const all = weeks.flatMap((wk) => wk.contributionDays.map((d) => d.contributionCount)).filter((n) => n > 0).sort((a, b) => a - b);
  const q = (p) => all.length ? all[Math.min(all.length - 1, Math.floor(p * all.length))] : 1;
  const cut = [q(0.25), q(0.5), q(0.75)];
  const level = (n) => (n === 0 ? 0 : n <= cut[0] ? 1 : n <= cut[1] ? 2 : n <= cut[2] ? 3 : 4);
  let rects = "";
  weeks.forEach((wk, x) => wk.contributionDays.forEach((d) => {
    const y = new Date(d.date + "T00:00:00Z").getUTCDay();
    rects += `<rect x="${left + x * step}" y="${top + y * step}" width="${cell}" height="${cell}" rx="3" fill="${c.cells[level(d.contributionCount)]}"><title>${d.date}: ${d.contributionCount}</title></rect>`;
  }));
  // swell line: weekly totals, smoothed, drawn above the grid
  const tot = weeks.map((wk) => wk.contributionDays.reduce((s, d) => s + d.contributionCount, 0));
  const max = Math.max(1, ...tot);
  const sm = tot.map((_, i) => (tot[Math.max(0, i - 1)] + 2 * tot[i] + tot[Math.min(tot.length - 1, i + 1)]) / 4);
  const pts = sm.map((v, i) => [left + i * step + cell / 2, top - 6 - Math.sqrt(v / max) * 30]);
  let path = `M${pts[0][0]} ${pts[0][1].toFixed(1)}`;
  for (let i = 1; i < pts.length; i++) {
    const [x0, y0] = pts[i - 1], [x1, y1] = pts[i], mx = (x0 + x1) / 2;
    path += ` C${mx} ${y0.toFixed(1)},${mx} ${y1.toFixed(1)},${x1} ${y1.toFixed(1)}`;
  }
  const dur = Math.max(10, weeks.length / 4);
  const surfer = `<g><animateMotion dur="${dur}s" repeatCount="indefinite" rotate="auto" path="${path}"/>
    <rect x="-13" y="-3" width="26" height="6" rx="3" fill="#FF6D33"/>
    <path d="M-1 -4 L-4 -10 M1 -4 L3 -10 M-4 -10 L0 -17 L3 -10 M0 -16 L-7 -19 M0 -16 L7 -13" stroke="${c.ink}" stroke-width="2.2" stroke-linecap="round" fill="none"/>
    <circle cx="0" cy="-21" r="3.2" fill="${c.ink}"/></g>`;
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}" width="${w}" height="${h}" role="img" aria-label="Contribution graph of ${user} drawn as a sea, with a surfer riding the weekly activity">
<style>@media (prefers-reduced-motion: reduce){animateMotion{display:none}}</style>
<path d="${path}" fill="none" stroke="${c.foam}" stroke-opacity=".35" stroke-width="2"/>
${rects}
${surfer}
</svg>
`;
}

const weeks = await load();
mkdirSync(out, { recursive: true });
for (const t of Object.keys(THEMES)) writeFileSync(`${out}/surf-graph-${t}.svg`, draw(weeks, t));
console.log(`wrote ${out}/surf-graph-{dark,light}.svg from ${weeks.length} weeks`);
