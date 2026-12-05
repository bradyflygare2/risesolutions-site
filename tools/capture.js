// Captures the live GHL site into capture/pages.N.b64 (gzip JSON of each page's HTML), like the Nov 25 capture.
// Runs in GitHub Actions, which can reach risesolutions.ai. Page list: the live sitemap plus the known pages.
const fs = require('fs');
const path = require('path');
const zlib = require('zlib');
const ROOT = path.join(__dirname, '..');
const SITE = 'https://risesolutions.ai';
const KNOWN = ['/', '/riseai-reception', '/rise-messaging', '/digitalmarketing', '/contact', '/about-us', '/faqs',
  '/privacy-policy', '/term-of-service', '/blogs', '/senior-living', '/real-estate', '/clientsupport',
  '/ai-receptionist-for-nursing-homes', '/ai-receptionist-for-assisted-living', '/healthcare'];
const get = async (url) => {
  const r = await fetch(url, { headers: { 'user-agent': 'Mozilla/5.0 (risesolutions-site capture)' } });
  if (!r.ok) throw new Error(`${r.status} ${url}`);
  return r.text();
};
(async () => {
  const urls = new Set(KNOWN);
  for (const sm of ['/sitemap.xml', '/post-sitemap.xml']) {
    try { for (const m of (await get(SITE + sm)).matchAll(/<loc>([^<]+)<\/loc>/g)) urls.add(new URL(m[1].trim()).pathname.replace(/\/$/, '') || '/'); } catch (e) { console.log('no', sm); }
  }
  // Blog posts linked from the blog list.
  try { for (const m of (await get(SITE + '/blogs')).matchAll(/href="(?:https:\/\/risesolutions\.ai)?(\/post\/[a-z0-9-]+)"/g)) urls.add(m[1]); } catch (e) {}
  const pages = {};
  for (const u of urls) {
    if (u.startsWith('/cx/')) continue; // mystery shopping reports stay in GHL
    try {
      let h = await get(SITE + u);
      // GHL page data scripts are huge and not needed.
      h = h.replace(/<script\b[^>]*>[\s\S]*?<\/script>/g, (s) => (s.length > 40000 ? '' : s));
      pages[u] = h;
      console.log('captured', u, h.length);
    } catch (e) { console.log('skipped', u, e.message); }
  }
  const b64 = zlib.gzipSync(Buffer.from(JSON.stringify(pages))).toString('base64');
  const dir = path.join(ROOT, 'capture');
  for (const f of fs.readdirSync(dir)) if (/^pages\.\d+\.b64$/.test(f)) fs.unlinkSync(path.join(dir, f));
  const size = 290000;
  for (let i = 0; i * size < b64.length; i++) fs.writeFileSync(path.join(dir, `pages.${i}.b64`), b64.slice(i * size, (i + 1) * size).replace(/(.{76})/g, '$1\n'));
  const known = new Set([...KNOWN]);
  const extra = Object.keys(pages).filter((u) => !known.has(u) && !u.startsWith('/post/') && !u.startsWith('/rise-solutions-ai'));
  console.log('pages', Object.keys(pages).length, 'not built yet:', extra.join(' ') || 'none');
})().catch((e) => { console.error(e); process.exit(1); });
