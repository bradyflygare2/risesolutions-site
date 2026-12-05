// Builds the static risesolutions.ai site into dist/.
// Each page lives in src/pages/<slug>/ with head.html (title, meta, styles) and body.html (page content).
// Blog posts live in src/posts/<slug>/ with post.json (title, date, image...) and content.html.
const fs = require('fs');
const path = require('path');
const ROOT = __dirname;
const OUT = path.join(ROOT, 'dist');
const SITE = 'https://risesolutions.ai';
const ROUTES = {
  home: '/', 'riseai-reception': '/riseai-reception', 'rise-messaging': '/rise-messaging',
  digitalmarketing: '/digitalmarketing', contact: '/contact', 'about-us': '/about-us', faqs: '/faqs',
  'privacy-policy': '/privacy-policy', 'term-of-service': '/term-of-service', blogs: '/blogs',
  'senior-living': '/senior-living', 'real-estate': '/real-estate', clientsupport: '/clientsupport',
  'ai-receptionist-for-nursing-homes': '/ai-receptionist-for-nursing-homes',
  'ai-receptionist-for-assisted-living': '/ai-receptionist-for-assisted-living', healthcare: '/healthcare',
};
const read = (p) => fs.readFileSync(path.join(ROOT, p), 'utf8');
const rel = (u) => u.replace(SITE, '');
const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const HEADER = read('src/partials/header.html');
const FOOTER = read('src/partials/footer.html');
// Site-wide head code from GHL website settings: Meta pixel, Google tag and shared style fixes.
const TRACK = read('src/partials/tracking.html');
const BLOG_CSS = `<style id="rz-blog">\n${read('src/partials/blog.css')}</style>\n`;
// Design F (v2) partials, shared by every rebuilt page. A page opts in with <!--@V2HEADER--> in its body.
const crypto = require('crypto');
const V2 = Object.fromEntries(['header', 'footer', 'cta', 'scripts', 'orb', 'orb-js'].map((n) => [n, read(`src/partials/v2/${n}.html`)]));
const CSS_V = crypto.createHash('md5').update(read('public/assets/site.css')).digest('hex').slice(0, 8);
const V2HEAD = `<link rel="preconnect" href="https://fonts.googleapis.com">\n<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n<link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700&display=swap" rel="stylesheet">\n<link rel="stylesheet" href="/assets/site.css?v=${CSS_V}">\n`;
const ORG = (read('src/pages/home/head.html').match(/<script type="application\/ld\+json">\{"@context":"https:\/\/schema.org","@graph":\[\{"@type":"Organization"[\s\S]*?<\/script>/) || [''])[0];
const NAMES = { '/riseai-reception': 'Rise Reception', '/rise-messaging': 'Rise Messaging', '/digitalmarketing': 'Digital Marketing', '/contact': 'Contact Us', '/about-us': 'About Us', '/faqs': 'FAQs', '/privacy-policy': 'Privacy Policy', '/term-of-service': 'Terms of Service', '/blogs': 'Blog', '/senior-living': 'Senior Living', '/real-estate': 'Real Estate', '/clientsupport': 'Client Support', '/ai-receptionist-for-nursing-homes': 'Nursing Homes', '/ai-receptionist-for-assisted-living': 'Assisted Living', '/healthcare': 'Healthcare' };
const strip = (h) => h.replace(/<[^>]+>/g, '').replace(/\s+/g, ' ').replace(/&amp;/g, '&').replace(/&nbsp;|&#160;/g, ' ').trim();
const ld = (o) => `<script type="application/ld+json">${JSON.stringify(o)}</script>\n`;
// Schema every rebuilt page gets: Organization, breadcrumbs, and a FAQPage built from the page's own FAQ so the two always match.
const v2schema = (head, body, url, crumbs) => {
  let out = '';
  if (!head.includes('"@type":"Organization"')) out += ORG + '\n';
  if (url !== '/') {
    const items = [{ name: 'Home', url: '/' }, ...(crumbs || []), { name: NAMES[url] || '', url }];
    out += ld({ '@context': 'https://schema.org', '@type': 'BreadcrumbList', itemListElement: items.map((c, i) => ({ '@type': 'ListItem', position: i + 1, name: c.name, item: SITE + c.url })) });
  }
  const qa = [...body.matchAll(/<details[^>]*>\s*<summary>([\s\S]*?)<\/summary>([\s\S]*?)<\/details>/g)].map((m) => ({ '@type': 'Question', name: strip(m[1]), acceptedAnswer: { '@type': 'Answer', text: strip(m[2]) } }));
  if (qa.length && !head.includes('FAQPage')) out += ld({ '@context': 'https://schema.org', '@type': 'FAQPage', mainEntity: qa });
  return out;
};
const v2fill = (body, url) => {
  let out = body
    .replace('<!--@V2HEADER-->', V2.header.split(`<a href="${url}"`).join(`<a href="${url}" aria-current="page"`))
    .replace('<!--@V2CTA-->', V2.cta).replace('<!--@V2FOOTER-->', V2.footer)
    .replace(/<!--@V2CTA\|([\s\S]*?)\|([\s\S]*?)-->/, (m, h, l) => V2.cta.replace(/<h2>[\s\S]*?<\/h2>/, `<h2>${h}</h2>`).replace(/<p class="lead">[\s\S]*?<\/p>/, `<p class="lead">${l}</p>`))
    .replace(/<!--@ORB:([a-z-]+)\|([\s\S]*?)-->/g, (m, a, n) => V2.orb.replace('{{AGENT}}', a).replace('{{NOTE}}', n));
  out += '\n' + V2.scripts;
  if (out.includes('data-rise-orb')) out += '\n' + V2['orb-js'];
  if (out.includes('<!--@')) throw new Error(`unfilled partial in ${url}`);
  return out;
};
const isV2 = (body) => body.includes('<!--@V2HEADER-->');
// Marks the current page's menu links so the menu shows where you are.
const headerFor = (url) => HEADER.split(`<a href="${url}"`).join(`<a href="${url}" aria-current="page"`);
const page = (head, body) => `<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n${head}${TRACK}\n</head>\n<body>\n${body}</body>\n</html>\n`;
const write = (url, html) => {
  const dir = url === '/' ? OUT : path.join(OUT, url);
  fs.mkdirSync(dir, { recursive: true });
  fs.writeFileSync(path.join(dir, 'index.html'), html);
};
const fill = (body, url) => {
  const out = body.replace('<!--@HEADER-->', headerFor(url)).replace('<!--@FOOTER-->', FOOTER);
  if (out.includes('<!--@')) throw new Error(`unfilled partial in ${url}`);
  return out;
};

// Posts, newest first.
const fmtDate = (iso) => new Date(iso + 'T12:00:00Z').toLocaleDateString('en-US', { month: 'long', day: 'numeric', year: 'numeric', timeZone: 'UTC' });
const posts = fs.readdirSync(path.join(ROOT, 'src/posts'))
  .map((slug) => ({ ...JSON.parse(read(`src/posts/${slug}/post.json`)), content: read(`src/posts/${slug}/content.html`) }))
  .sort((a, b) => b.date.localeCompare(a.date));
const card = (p) => `<a class="rzb-card" href="/post/${p.slug}"><img src="${esc(rel(p.image))}" alt="" loading="lazy" width="1200" height="675"><div class="pc-body"><h2>${esc(p.title)}</h2><p>${esc(p.description)}</p><span class="post-meta">${fmtDate(p.date)} &middot; ${esc(p.readTime)}</span><span class="more">Read the post</span></div></a>`;
const cardV2 = (p) => `<a class="bcard" href="/post/${p.slug}"><img src="${esc(rel(p.image))}" alt="" loading="lazy" width="1200" height="675"><div><span class="bmeta">${fmtDate(p.date)}, ${esc(p.readTime)}</span><h2>${esc(p.title)}</h2><p>${esc(p.description)}</p></div></a>`;
const POST_LIST_V2 = `<div class="bgrid">${posts.map(cardV2).join('')}</div>`;
const POST_LIST = `<section class="sec"><div class="wrap"><div class="rzb-grid">${posts.map(card).join('')}</div></div></section>`;

fs.rmSync(OUT, { recursive: true, force: true });
for (const [slug, url] of Object.entries(ROUTES)) {
  let head = read(`src/pages/${slug}/head.html`);
  let body = read(`src/pages/${slug}/body.html`);
  if (isV2(body)) {
    if (slug === 'blogs') body = body.replace('<!--@POSTS-->', POST_LIST_V2);
    write(url, page(head + V2HEAD + v2schema(head, body, url), v2fill(body, url)));
    continue;
  }
  if (slug === 'blogs') { head += BLOG_CSS; body = body.replace('<!--@POSTS-->', POST_LIST); }
  write(url, page(head, fill(body, url)));
}

// Post pages and the 404 page use the design F frame: shared header, report form and footer.
const BASEHEAD = `<link rel="icon" href="/media/favicon-512x512.png">\n<meta name="theme-color" content="#0E1A33">\n`;
for (const p of posts) {
  const url = `/post/${p.slug}`;
  const ldp = { '@context': 'https://schema.org', '@type': 'BlogPosting', headline: p.title, description: p.description,
    image: p.image, datePublished: p.date, author: { '@type': 'Person', name: p.author },
    publisher: { '@id': SITE + '/#org' }, mainEntityOfPage: SITE + url };
  const head = `<title>${esc(p.seoTitle || p.title)}</title>
<meta name="description" content="${esc(p.description)}">
<link rel="canonical" href="${SITE}${url}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Rise AI Solutions">
<meta property="og:title" content="${esc(p.title)}">
<meta property="og:description" content="${esc(p.description)}">
<meta property="og:image" content="${esc(p.image)}">
<meta property="og:url" content="${SITE}${url}">
<meta name="twitter:card" content="summary_large_image">
${BASEHEAD}${ld(ldp)}`;
  const body = `<!--@V2HEADER-->
<section class="hero photo solo short" id="top"><div class="wrap"><div class="hone"><p class="ey">Rise AI blog</p><h1>${esc(p.title)}</h1><p class="lead">${fmtDate(p.date)}, ${esc(p.readTime)}</p></div></div></section>
<section class="sec"><div class="wrap"><article class="post"><img class="cover" src="${esc(rel(p.image))}" alt="${esc(p.title)}" width="1200" height="675"><div class="body">
${p.content}</div><p class="by">By ${esc(p.author)}, Founder of Rise AI Solutions</p><a class="back" href="/blogs">All posts</a></article></div></section>
<!--@V2CTA-->
<!--@V2FOOTER-->`;
  write(url, page(head + V2HEAD + v2schema(head, body, url, [{ name: 'Blog', url: '/blogs' }]).replace(`"name":""`, `"name":${JSON.stringify(p.title)}`), v2fill(body, '/blogs')));
}

fs.writeFileSync(path.join(OUT, '404.html'), page(`<title>Page not found | Rise AI Solutions</title>\n<meta name="robots" content="noindex">\n${BASEHEAD}${V2HEAD}`,
  v2fill(`<!--@V2HEADER-->\n<section class="hero photo solo" id="top"><div class="wrap"><div class="hone"><p class="ey">404</p><h1>We couldn't find that page</h1><p class="lead">The link may be old. Try the menu or head back home.</p><div class="ctas"><a class="btn o" href="/">Go to the home page</a></div></div></div></section>\n<!--@V2FOOTER-->`, '/404')));

// Embeddable home hero with the working orb (shown on staffhuddle.ai). No menu, footer or tracking.
{
  // The orb hero comes from the previous home page design, kept in src/embed/ so staffhuddle.ai keeps working.
  const home = read('src/embed/hero-body.html');
  const open = home.match(/<div class="rz"[^>]*>/)[0];
  const hs = home.indexOf('<section class="hero">');
  const he = home.indexOf('</section>', hs) + '</section>'.length;
  const hero = home.slice(hs, he)
    .replace(/<div class="hero-ctas">[\s\S]*?<\/a><\/div>/, '')
    .replace(/<a /g, '<a target="_top" ');
  const SKIP = ['form_embed', 'RZ_BOOK', "FID='", '[data-sample-call]', '"duration"', 'application/ld+json'];
  const extras = ((home.slice(0, hs).match(/<style\b[\s\S]*?<\/style>/g) || []).concat(home.slice(he).match(/<script\b[\s\S]*?<\/script>|<style\b[\s\S]*?<\/style>/g) || []))
    .filter((b) => b.startsWith('<style') || !SKIP.some((k) => b.includes(k)));
  const fit = '<script>(function(){function s(){try{var h=document.querySelector(".rz .hero");parent.postMessage({riseHeroHeight:Math.ceil(h.getBoundingClientRect().bottom)},"*")}catch(e){}}addEventListener("load",function(){s();setTimeout(s,800);setTimeout(s,2500)});addEventListener("resize",s)})();</script>';
  const head = read('src/embed/hero-head.html').split('\n').filter((l) => !/^<(title|meta|link rel="canonical")/.test(l)).join('\n');
  const html = `<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n<meta name="robots" content="noindex">\n<title>Rise AI Virtual Reception demo</title>\n${head}${(TRACK.match(/<style\b[\s\S]*?<\/style>/g) || []).join('\n')}\n<style>html,body{margin:0;background:transparent}.rz{padding-top:0!important}.rz .hero{padding-top:56px!important;padding-bottom:56px!important}@media (max-width:900px){.rz .hero{padding-top:28px!important;padding-bottom:28px!important}}</style>\n</head>\n<body>\n${open}\n${hero}\n</div>\n${extras.join('\n')}\n${fit}\n</body>\n</html>\n`;
  fs.mkdirSync(path.join(OUT, 'embed/hero'), { recursive: true });
  fs.writeFileSync(path.join(OUT, 'embed/hero/index.html'), html);
}

// Static files (images and media copied off GHL hosting).
if (fs.existsSync(path.join(ROOT, 'public'))) fs.cpSync(path.join(ROOT, 'public'), OUT, { recursive: true });
// Sitemap and robots.txt so search engines find every page.
const today = new Date().toISOString().slice(0, 10);
const urls = [...Object.values(ROUTES).filter((u) => u !== '/clientsupport').map((u) => [u, today]), ...posts.map((p) => [`/post/${p.slug}`, p.date])];
fs.writeFileSync(path.join(OUT, 'sitemap.xml'), `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${urls.map(([u, d]) => `<url><loc>${SITE}${u}</loc><lastmod>${d}</lastmod></url>`).join('\n')}\n</urlset>\n`);
fs.writeFileSync(path.join(OUT, 'robots.txt'), `User-agent: *\nAllow: /\nDisallow: /cx/\nDisallow: /embed/\nDisallow: /alt/\n\nSitemap: ${SITE}/sitemap.xml\n`);
// Cloudflare redirects: old GHL blog addresses.
fs.copyFileSync(path.join(ROOT, 'src/_redirects'), path.join(OUT, '_redirects'));
console.log('built', Object.keys(ROUTES).length, 'pages and', posts.length, 'posts');
