// One-time import of the GHL site into src/. Reads capture/pages.N.b64 (gzip JSON of each page's HTML),
// writes src/pages/<slug>/head.html and body.html plus src/partials/header.html and footer.html.
// Also applies the Nov 25, 2026 fixes made on the live GHL home page.
const fs = require('fs');
const path = require('path');
const zlib = require('zlib');
const ROOT = path.join(__dirname, '..');
const cap = path.join(ROOT, 'capture');
const b64 = fs.readdirSync(cap).filter((f) => /^pages\.\d+\.b64$/.test(f))
  .sort((a, b) => parseInt(a.split('.')[1]) - parseInt(b.split('.')[1]))
  .map((f) => fs.readFileSync(path.join(cap, f), 'utf8').replace(/\s+/g, '')).join('');
const pages = JSON.parse(zlib.gunzipSync(Buffer.from(b64, 'base64')).toString('utf8'));

const MAINS = ['/', '/riseai-reception', '/rise-messaging', '/digitalmarketing', '/contact', '/about-us', '/faqs',
  '/privacy-policy', '/term-of-service', '/blogs', '/senior-living', '/real-estate', '/clientsupport',
  '/ai-receptionist-for-nursing-homes', '/ai-receptionist-for-assisted-living', '/healthcare'];
const SKIP_STYLE = ['--transparent: transparent', '--sticky-header-height', '.c-row>.inner{flex-direction', 'Font Awesome',
  '--animate-duration', '.testimonial-modal-overlay', 'html,body{background:#EAF3FF!important'];
const dec = (h) => { const k = parseInt(h.slice(0, 2), 16); let s = ''; for (let i = 2; i < h.length; i += 2) s += String.fromCharCode(parseInt(h.slice(i, i + 2), 16) ^ k); return s; };
const cleanEmail = (s) => s
  .replace(/<a href="\/cdn-cgi\/l\/email-protection" class="__cf_email__" data-cfemail="([0-9a-f]+)">\[email&#160;protected\]<\/a>/g, (m, h) => `<a href="mailto:${dec(h)}">${dec(h)}</a>`)
  .replace(/\/cdn-cgi\/l\/email-protection#([0-9a-f]+)/g, (m, h) => 'mailto:' + dec(h))
  .replace(/<span class="__cf_email__" data-cfemail="([0-9a-f]+)">\[email&#160;protected\]<\/span>/g, (m, h) => dec(h))
  .replace(/<script[^>]*cdn-cgi[^>]*><\/script>/g, '');

const HOME_CSS = fs.readFileSync(path.join(__dirname, 'home-fixes.css'), 'utf8');
let header = null, footer = null;
for (const url of MAINS) {
  const h = pages[url];
  const head = h.slice(0, h.indexOf('</head>'));
  const keep = [];
  keep.push(head.match(/<title[^>]*>[\s\S]*?<\/title>/)[0].replace(/<title[^>]*>/, '<title>'));
  for (const m of head.matchAll(/<meta\b[^>]*>/g)) if (/name="(description|robots|keywords|author)"|property="og:|name="twitter:|name="theme-color"/.test(m[0])) keep.push(m[0]);
  for (const m of head.matchAll(/<link\b[^>]*>/g)) if (/rel="(canonical|icon|apple-touch-icon)"/.test(m[0])) keep.push(m[0]);
  for (const m of head.matchAll(/<script type="application\/ld\+json"[^>]*>[\s\S]*?<\/script>/g)) keep.push(m[0]);
  for (const m of head.matchAll(/<style\b[^>]*>([\s\S]*?)<\/style>/g)) if (!SKIP_STYLE.some((k) => m[1].includes(k))) keep.push(`<style>${m[1]}</style>`);
  // Outermost custom code blocks only: a block can hold another block (home does since Dec 2026).
  const blocks = []; let from = 0, m0;
  const startRe = /<!-- RB-START (\S+) (\S+) -->/g;
  while ((m0 = startRe.exec(h))) {
    if (m0.index < from) continue;
    const endTag = `<!-- RB-END ${m0[1]} ${m0[2]} -->`;
    const e = h.indexOf(endTag, m0.index);
    if (e < 0) continue;
    blocks.push(h.slice(m0.index, e + endTag.length)); from = e + endTag.length;
  }
  let body = blocks.join('\n');
  body = cleanEmail(body);
  // Dec 4, 2026: Google Ads test starts Dec 14; pass gbraid and wbraid along with gclid.
  body = body.split('fbclid|gclid|am_id').join('fbclid|gclid|gbraid|wbraid|am_id');
  const hdr = body.match(/<header class="hdr"[\s\S]*?<\/header>/)[0];
  const ftr = body.match(/<footer class="ftr"[\s\S]*?<\/footer>/)[0];
  if (url === '/') { header = hdr.split(' aria-current="page"').join(''); footer = ftr; }
  body = body.replace(hdr, '<!--@HEADER-->').replace(ftr, '<!--@FOOTER-->');
  let headOut = cleanEmail(keep.join('\n')) + '\n';
  // Nov 25, 2026: no "Rise Reception" label on the closing "Coverage 24 hours a day" card, on every page.
  body = body.replace(/<div class="copy"><span class="eyebrow">Rise(?:&#160;|&nbsp;| )Reception<\/span>/g, '<div class="copy">');
  if (url === '/' || url === '/senior-living') {
    // Nov 25, 2026: testimonial job title on one line, facility on the next.
    body = body.replace(/<span class="cx-role">([^,<]+),\s*/g, '<span class="cx-role">$1<br>');
  }
  if (url === '/') {
    // Nov 25, 2026 home edits from Brady.
    // 1. Remove the "Industries / Built for the calls your industry gets" section.
    body = body.replace(/<section class="sec">\s*<div class="wrap">\s*<div class="center rv">\s*<span class="eyebrow">Industries<\/span>[\s\S]*?<\/section>\n?/, '');
    // 2. Messaging section label.
    body = body.replace('id="messaging"><div class="wrap"><div class="center"><span class="eyebrow">AI Messaging</span>', 'id="messaging"><div class="wrap"><div class="center"><span class="eyebrow">Rise Messaging</span>');
    // 3. No Customer Experience Report button in the messaging section.
    const mi = body.indexOf('id="messaging"'), me = body.indexOf('</section>', mi);
    body = body.slice(0, mi) + body.slice(mi, me).replace(/<a class="btn btn-cta"[^>]*data-cx-call>[\s\S]*?<\/a>/, '') + body.slice(me);
    // Headline without periods after "Every call answered" and "Every lead captured".
    body = body.split('<span class="pd">.</span>').join('');
    // 4. Who we serve: Real Estate right after Senior Living.
    const re = body.match(/<div class="card aud has-ph">(?:(?!<div class="card aud has-ph">)[\s\S])*?<h3>Real(?:&#160;|&nbsp;| )Estate<\/h3>[\s\S]*?(?=<div class="card aud has-ph">|<\/div>\s*<\/div>\s*<\/section>)/);
    if (re) {
      body = body.replace(re[0], '');
      const si = body.search(/<div class="card aud has-ph">(?:(?!<div class="card aud has-ph">)[\s\S])*?<h3>Senior(?:&#160;|&nbsp;| )Living<\/h3>/);
      const next = body.indexOf('<div class="card aud has-ph">', si + 10);
      body = body.slice(0, next) + re[0] + body.slice(next);
    }
  }
  if (url === '/about-us') {
    // Nov 25, 2026: Meet the team first, then Our story and Brady's path. Intro and How Rise works removed.
    const m0 = body.indexOf('<main id="main">') + '<main id="main">'.length, m1 = body.indexOf('</main>');
    const secs = body.slice(m0, m1).match(/<section[\s\S]*?<\/section>/g);
    if (secs.length === 7) {
    const team = secs[3].replace('<h2>The people behind&#160;Rise&#160;AI</h2>', '<h1>The people behind&#160;Rise&#160;AI</h1>');
    body = body.slice(0, m0) + '\n' + [team, secs[1], secs[2], secs[5], secs[6]].join('\n') + '\n' + body.slice(m1);
    }
  }
  if (url === '/faqs') {
    // Dec 4, 2026 (Brady): the hero chat showed "What languages does the AI support?" with no answer, next to the phone-system answer. Drop it.
    body = body.replace(/<div class="gx-b q b3">What languages does the AI support\?<\/div><div class="gx-b a gx-typing b4"><i><\/i><i><\/i><i><\/i><\/div>/, '');
    // We do not claim the AI handles emergencies.
    body = body.replace('It can schedule callbacks, handle emergencies, provide information', 'It can schedule callbacks, route urgent calls to your staff right away, provide information');
  }
  if (url === '/senior-living') {
    // Nov 25, 2026: Brady removed the "Why Rise AI / Built for senior living buildings" section.
    body = body.replace(/<section class="sec tint">\s*<div class="wrap">\s*<div class="center rv">\s*<span class="eyebrow">Why Rise AI<\/span>[\s\S]*?<\/section>\n?/, '');
  }
  if (url === '/') {
    body = body.replace('<span class="eyebrow">For senior living, real estate and growing businesses</span>\n', '');
    const ctaM = body.match(/<div class="hero-ctas">[\s\S]*?<\/a><\/div>/);
    const end = '</li></ul></div></section>';
    const i = body.indexOf('<section class="trust"'); const j = i < 0 ? -1 : body.indexOf(end, i);
    if (ctaM && j > 0 && !body.includes('cta-m')) body = body.slice(0, j) + '</li></ul>' + ctaM[0].replace('class="hero-ctas"', 'class="hero-ctas cta-m"') + '</div></section>' + body.slice(j + end.length);
    headOut += `<style id="rz-home-fixes">\n${HOME_CSS}</style>\n`;
  }
  // Dec 4, 2026: the home page is the new design in src/pages/home. The live GHL home is kept in src/embed/
  // as the source of the orb hero that staffhuddle.ai embeds.
  if (url === '/') {
    fs.mkdirSync(path.join(ROOT, 'src/embed'), { recursive: true });
    fs.writeFileSync(path.join(ROOT, 'src/embed/hero-head.html'), headOut);
    fs.writeFileSync(path.join(ROOT, 'src/embed/hero-body.html'), body + '\n');
    continue;
  }
  const slug = url.slice(1);
  fs.mkdirSync(path.join(ROOT, 'src/pages', slug), { recursive: true });
  // Pages rebuilt in design F (tools/v2pages.py) are the source of truth now: never overwrite them from GHL.
  const cur = path.join(ROOT, 'src/pages', slug, 'body.html');
  if (fs.existsSync(cur) && fs.readFileSync(cur, 'utf8').includes('<!--@V2HEADER-->')) { console.log('kept design F page', slug); continue; }
  fs.writeFileSync(path.join(ROOT, 'src/pages', slug, 'head.html'), headOut);
  fs.writeFileSync(path.join(ROOT, 'src/pages', slug, 'body.html'), body + '\n');
}
fs.mkdirSync(path.join(ROOT, 'src/partials'), { recursive: true });
fs.writeFileSync(path.join(ROOT, 'src/partials/header.html'), header);
fs.writeFileSync(path.join(ROOT, 'src/partials/footer.html'), footer);
console.log('extracted', MAINS.length, 'pages');
