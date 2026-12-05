#!/usr/bin/env python3
"""Writes the design F (v2) body.html and head.html for every inner page.

Run: python3 tools/v2pages.py   then   node build.js
Copy follows the site rules doc in the claude.ai project ("Website rules (site-wide).md").
The homepage is edited by hand in src/pages/home/body.html.
"""
import html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://risesolutions.ai'
BOOK = 'https://link.risesolutions.ai/widget/bookings/bradyriseconsult'
OG = f'{SITE}/media/risesolutions-og-1200x630-v2.png'
SENIOR_NOTE = 'This demo is set up as a senior living front desk. Ask about a tour or visiting hours. Try Spanish.'


def e(s):
    return html.escape(s, quote=True)


# ---------- head ----------
def head(slug, title, desc, noindex=False, extra=None):
    url = SITE + ('/' if slug == 'home' else '/' + slug)
    out = [f'<title>{e(title)}</title>',
           f'<meta name="description" content="{e(desc)}">',
           f'<link rel="canonical" href="{url}">',
           '<link rel="icon" href="/media/favicon-512x512.png">',
           '<link rel="apple-touch-icon" sizes="180x180" href="/media/apple-touch-icon-180.png">',
           '<meta name="author" content="Rise AI Solutions">',
           '<meta name="theme-color" content="#0E1A33">',
           '<meta property="og:type" content="website">',
           '<meta property="og:site_name" content="Rise AI Solutions">',
           f'<meta property="og:url" content="{url}">',
           f'<meta property="og:title" content="{e(title)}">',
           f'<meta property="og:description" content="{e(desc)}">',
           f'<meta property="og:image" content="{OG}">',
           '<meta name="twitter:card" content="summary_large_image">',
           f'<meta name="twitter:title" content="{e(title)}">',
           f'<meta name="twitter:description" content="{e(desc)}">',
           f'<meta name="twitter:image" content="{OG}">']
    if noindex:
        out.insert(2, '<meta name="robots" content="noindex">')
    if extra:
        out.append(f'<script type="application/ld+json">{json.dumps(extra)}</script>')
    return '\n'.join(out) + '\n'


def service(name, desc, slug):
    return {'@context': 'https://schema.org', '@type': 'Service', 'name': name, 'description': desc,
            'serviceType': 'AI receptionist and messaging', 'url': f'{SITE}/{slug}', 'areaServed': 'US',
            'provider': {'@id': f'{SITE}/#org'}}


# ---------- building blocks ----------
CHECK = '<svg viewBox="0 0 20 20" aria-hidden="true"><circle cx="10" cy="10" r="10" fill="#E3EBFA"/><path d="M6 10.4l2.6 2.6L14 7.6" fill="none" stroke="#1E4FA3" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'


def btns(primary='#call', primary_label='Free customer experience report', ghost=True):
    g = f'<a class="btn g" href="{BOOK}" data-book>Book a 30-minute visit</a>' if ghost else ''
    return f'<div class="ctas"><a class="btn o" href="{primary}">{primary_label}</a>{g}</div>'


def hero(ey, h1, lead, right=None, demo_line=True, primary='#call', primary_label='Free customer experience report', ghost=True, stats=None, ctas=True):
    demo = '<small>Demo line: <a class="nw" href="tel:+14355039107" style="font-weight:700">435-503-9107</a></small>' if demo_line else ''
    b = btns(primary, primary_label, ghost) if ctas else ''
    inner = f'\n        <p class="ey">{ey}</p>\n        <h1>{h1}</h1>\n        <p class="lead">{lead}</p>\n        {b}\n        {demo}\n      '
    st = ''
    if stats:
        st = '\n    <div class="stats glass">' + ''.join(f'<div><b class="dkn">{x}</b><span>{y}</span></div>' for x, y in stats) + '</div>'
    if right:
        return f'<section class="hero photo" id="top">\n  <div class="wrap">\n    <div class="hgrid">\n      <div>{inner}</div>\n      {right}\n    </div>{st}\n  </div>\n</section>\n'
    return f'<section class="hero photo solo" id="top">\n  <div class="wrap">\n    <div class="hgrid"><div class="hone">{inner}</div></div>{st}\n  </div>\n</section>\n'


def orb(agent='senior-living', note=SENIOR_NOTE):
    return f'<!--@ORB:{agent}|{note}-->'


def sec(inner, cls='sec', sid=None, style=None):
    a = f' id="{sid}"' if sid else ''
    st = f' style="{style}"' if style else ''
    return f'<section class="{cls}"{a}{st}>\n  <div class="wrap">\n{inner}\n  </div>\n</section>\n'


def shead(ey, h2, lead=None, cen=False):
    l = f'<p class="lead">{lead}</p>' if lead else ''
    return f'    <div class="sh{" cen" if cen else ""}"><p class="ey">{ey}</p><h2>{h2}</h2>{l}</div>'


def cards(items, cls='pains three', white=False):
    c = ' wh' if white else ''
    return f'    <div class="{cls}">' + ''.join(f'<div class="pc{c}"><h3>{t}</h3><p>{d}</p></div>' for t, d in items) + '</div>'


def checklist(items):
    return '<ul class="ck">' + ''.join(f'<li>{CHECK}<span>{i}</span></li>' for i in items) + '</ul>'


def senior_numbers(heading='After-hours calls at the buildings we answer for', shop=False):
    return sec(f'''    <div class="cen"><p class="ey">Senior living results</p>
    <h2 style="max-width:22ch">{heading}</h2></div>
    <div class="trio">
      <div><b>300,000+</b><span>calls answered</span></div>
      <div><b>37%</b><span>of all calls</span></div>
      <div><b>21%</b><span>of admissions calls</span></div>
      <div><b>20%</b><span>of employee interest calls</span></div>
    </div>''' + ('\n' + mystery() if shop else ''), cls='sec tint', sid='numbers')


def mystery(btn=None):
    b = f'\n    <p class="slbtn" style="margin-top:28px"><a class="btn o" href="{btn[0]}">{btn[1]}</a></p>' if btn else ''
    return f'''    <div class="shop">
      <div><h3>We mystery shopped <span class="nw">375 calls</span> <span class="nw">after hours</span></h3></div>
      <div class="shopg"><div><b>43.5%</b><span>never reached a person</span></div><div><b>38.1%</b><span>said call back Monday</span></div><div><b>84.0%</b><span>took no name or number</span></div></div>
    </div>{b}'''


SIG = '<svg width="17" height="11" viewBox="0 0 17 11" aria-hidden="true"><rect x="0" y="7" width="3" height="4" rx="1" fill="currentColor"/><rect x="4.5" y="5" width="3" height="6" rx="1" fill="currentColor"/><rect x="9" y="2.5" width="3" height="8.5" rx="1" fill="currentColor"/><rect x="13.5" y="0" width="3" height="11" rx="1" fill="currentColor"/></svg><svg width="25" height="12" viewBox="0 0 25 12" aria-hidden="true"><rect x="0.5" y="0.5" width="21" height="11" rx="3.5" fill="none" stroke="currentColor" stroke-opacity="0.5"/><rect x="2" y="2" width="15" height="8" rx="2" fill="currentColor"/><rect x="23" y="4" width="1.5" height="4" rx="0.75" fill="currentColor" fill-opacity="0.5"/></svg>'
END = '<svg width="28" height="12" viewBox="0 0 28 12" aria-hidden="true"><path d="M2 9c3-5 21-5 24 0l-3 2c-1 .5-2 0-2.5-1l-.5-2c-3-1-9-1-12 0l-.5 2c-.5 1-1.5 1.5-2.5 1z" fill="#fff"/></svg>'


def phone_call(time, name, sub, msgs, label):
    b = ''.join(f'<p class="{k}">{t}</p>' for k, t in msgs)
    return (f'<div class="pw"><div class="iph" role="img" aria-label="{e(label)}"><i class="b1"></i><i class="b2"></i><i class="b3"></i><i class="b4"></i>'
            f'<div class="ti"><div class="bz"><div class="sc dk"><i class="di"></i><div class="sb"><span>{time}</span><span class="si">{SIG}</span></div>'
            f'<div class="cl"><span>Calling</span><b>{name}</b><span>{sub}</span></div><div class="bb">{b}</div>'
            f'<div class="keys"><i></i><i></i><i></i><i class="nk"></i><i class="end">{END}</i></div><i class="hb"></i></div></div></div></div></div>')


def phone_text(time, sender, stamp, msgs, label, initial='R'):
    b = ''.join(f'<p class="{k}">{t}</p>' for k, t in msgs)
    return (f'<div class="pw"><div class="iph" role="img" aria-label="{e(label)}"><i class="b1"></i><i class="b2"></i><i class="b3"></i><i class="b4"></i>'
            f'<div class="ti"><div class="bz"><div class="sc lt"><i class="di"></i><div class="sb"><span>{time}</span><span class="si">{SIG}</span></div>'
            f'<div class="mh"><i>{initial}</i><span>{sender}</span></div><div class="mb"><small>{stamp}</small>{b}<small class="dl">Delivered</small></div>'
            f'<div class="ib"><i>+</i><span>iMessage</span></div><i class="hb"></i></div></div></div></div></div>')


def story(ey, h2, leads, phone, flip=False, tint=False):
    ls = ''.join(f'\n      <p class="lead">{l}</p>' for l in leads)
    cls = 'wrap story flip' if flip else 'wrap story'
    st = ' style="background:var(--tint)"' if tint else ''
    return f'<section class="sec"{st}>\n  <div class="{cls}">\n    <div>\n      <p class="ey">{ey}</p>\n      <h2>{h2}</h2>{ls}\n    </div>\n    {phone}\n  </div>\n</section>\n'


SIMON = ('<figure><blockquote>&ldquo;The Receptionist saves significant staff time by intelligently routing calls, taking messages, and sending automated callers and obvious spam calls to voicemail. &hellip; Rise AI are great to work with and we\'re very happy with the solution.&rdquo;</blockquote>'
         '<figcaption><b>Simon Knight</b><span>VP, IT &amp; Operations Solutions, LeadingAge</span></figcaption></figure>')
JEREMY = ('<figure><blockquote>&ldquo;Rise AI Reception has been incredible for our building. We\'re capturing admission contact details and turning those leads into improved census. Rise AI team is experienced and has been great to work with.&rdquo;</blockquote>'
          '<figcaption><b>Jeremy Frehner</b><span>Administrator, Seasons Healthcare</span></figcaption></figure>')
KEITH = ('<figure><blockquote>&ldquo;Using Rise AI Reception has been a game changer. This is an amazing use of AI technology for SNF and senior living buildings.&rdquo;</blockquote>'
         '<figcaption><b>Keith Levine</b><span>Administrator, Arcadia Care Center</span></figcaption></figure>')
JEAN = ('<figure><blockquote>&ldquo;It has transformed the way we handle incoming calls, ensuring every caller is greeted promptly, professionally, and with consistent accuracy. Since implementing it, we\'ve noticed improved efficiency, fewer missed opportunities, and a more polished first impression for our facility.&rdquo;</blockquote>'
        '<figcaption><b>Jean Perez</b><span>Administrator, Santa Clarita Post Acute</span></figcaption></figure>')

CRED = '<div class="cred"><p>Led by senior living operators</p><div><b>25 years</b><span>in senior living</span></div><div><b>20 years</b><span>as administrator</span></div><div><b>7 years</b><span>as COO</span></div><a href="/about-us">About Rise AI</a></div>'


def quotes(h2='What operators say', ey='Testimonials', cred=True):
    c = CRED if cred else ''
    return sec(f'    <div class="cen"><p class="ey">{ey}</p>\n    <h2 style="margin-bottom:36px">{h2}</h2></div>\n    {c}\n    <div class="qs">{SIMON}{JEREMY}{KEITH}{JEAN}</div>', sid='quotes')


def faq(items, h2='Common questions', ey='FAQ', lead='More answers on our <a href="/faqs">FAQ page</a>.', tint=True):
    d = ''.join(f'<details{" open" if i == 0 else ""}><summary>{q}</summary><p>{a}</p></details>' for i, (q, a) in enumerate(items))
    l = f'<p class="lead" style="margin-top:16px">{lead}</p>' if lead else ''
    st = ' style="background:var(--tint)"' if tint else ''
    return f'<section class="sec" id="faq"{st}>\n  <div class="wrap faq">\n    <div><p class="ey">{ey}</p><h2>{h2}</h2>{l}</div>\n    <div>{d}</div>\n  </div>\n</section>\n'


def tlinks(ey, h2, items, lead=None, tint=False):
    a = ''.join(f'<a href="{u}"><b>{t}</b><span>{d}</span><em>{c}</em></a>' for u, t, d, c in items)
    return sec(f'{shead(ey, h2, lead)}\n    <div class="tlinks">{a}</div>', cls='sec tint' if tint else 'sec')


SENIOR_LINKS = [
    ('/senior-living', 'Senior living', 'Admissions, family and employee interest calls for senior living and skilled nursing buildings.', 'See senior living'),
    ('/ai-receptionist-for-nursing-homes', 'Nursing homes', 'Referral, family and employee interest calls for nursing homes.', 'See nursing homes'),
    ('/ai-receptionist-for-assisted-living', 'Assisted living', 'Tour, family and employee interest calls for assisted living communities.', 'See assisted living'),
]

COVERAGE = '''    <div class="cov">
      <div><h3>Full time</h3><p>Rise answers every call, so your receptionist works on what needs a person.</p></div>
      <div><h3>Backup</h3><p>Rise picks up after three rings, when your desk is busy or away.</p></div>
      <div><h3>After hours</h3><p>Nights, weekends and holidays, the hours nobody is assigned.</p></div>
    </div>'''


def calculator():
    return '''<section class="sec" id="cost">
  <div class="wrap calc">
    <div>
      <p class="ey">Calculator</p>
      <h2>What after-hours calls are worth to your buildings</h2>
      <p class="lead">Put in your own numbers.</p>
      <form class="fi" id="calc" onsubmit="return false">
        <label>Buildings<input id="cb" type="number" min="1" value="1" inputmode="numeric"></label>
        <label>Admissions inquiries a month, each<input id="cq" type="number" min="0" value="40" inputmode="numeric"></label>
        <label>After-hours calls missed (%)<input id="cm" type="number" min="0" max="100" value="50" inputmode="numeric"></label>
        <label>Inquiry to admission rate (%)<input id="cc" type="number" min="0" max="100" value="20" inputmode="numeric"></label>
        <label class="w">Revenue per resident per month ($)<input id="cv" type="number" min="0" placeholder="Enter your monthly rate" inputmode="numeric"></label>
        <label class="w">Average stay in months<input id="cs" type="number" min="1" step="0.5" value="1" inputmode="decimal"></label>
      </form>
    </div>
    <div class="cout" aria-live="polite">
      <span>After-hours admissions inquiries a year</span>
      <b class="big" id="cah">0</b>
      <div class="row"><span>Revenue at risk a year</span><b id="crisk">Add your rate</b></div>
    </div>
  </div>
</section>
<script>(function(){var f=function(id){return parseFloat(document.getElementById(id).value)||0},n=function(x){return Math.round(x).toLocaleString('en-US')};
function run(){var ah=f('cb')*f('cq')*12*0.21;document.getElementById('cah').textContent=n(ah);var v=f('cv');
document.getElementById('crisk').textContent=v?'$'+n(ah*f('cm')/100*f('cc')/100*v*Math.max(1,f('cs'))):'Add your rate';}
document.getElementById('calc').addEventListener('input',run);run();})();</script>
'''


def chat(name, status, msgs, initial='R'):
    b = ''.join(f'<p class="{k}">{t}</p>' for k, t in msgs)
    return f'<div class="chat" role="img" aria-label="Sample {e(name)} conversation"><div class="ch"><i>{initial}</i><div><b>{name}</b><span>{status}</span></div></div><div class="cb">{b}</div></div>'


def body(*parts, cta=True):
    out = '<!--@V2HEADER-->\n' + ''.join(parts)
    if cta is True:
        out += '<!--@V2CTA-->\n'
    elif cta:
        out += f'<!--@V2CTA|{cta[0]}|{cta[1]}-->\n'
    return out + '<!--@V2FOOTER-->\n'


PAGES = {}


def page(slug, title, desc, b, noindex=False, extra=None):
    PAGES[slug] = (head(slug, title, desc, noindex, extra), b)


# ======================================================================
# Rise Reception
# ======================================================================
D = 'Rise AI Reception answers the calls that reach the line, routes them and sends text links to callers, giving businesses 24/7 coverage without adding staff.'
page('riseai-reception', 'Rise Reception | 24/7 AI Receptionist for Your Business', D, body(
    hero('Rise Reception', 'Automate front desk calls 24/7',
         'Rise Reception answers every call on your main line, sends each caller to the right person and texts the links they need. Your staff stays on their real work.',
         orb(), stats=[('24/7', 'answered on the first ring'), ('50+', 'languages'), ('3 to 5 days', 'to go live'), ('18.8 sec', 'median time to transfer')]),
    sec(shead('Sound familiar?', 'The phones shouldn\'t run your business') + '\n' + cards([
        ('Coverage is hit or miss', 'Breaks, sick days and weekends leave the desk empty, so whoever is nearby covers the phones.'),
        ('Customers can\'t get through', 'Callers say they can never reach anyone, and they stop trying.'),
        ('New business goes to voicemail', 'Most callers never leave a message. Referrals don\'t wait for a callback.'),
    ])),
    story('Saturday 9:12 pm, a job seeker calls', 'Applicants get the application before they hang up',
          ['Rise texts links while the caller is still on the line: applications, bill pay, booking links and info packets.',
           'Every applicant\'s name and number is captured and texted to the person you name.'],
          phone_call('9:12', 'Main line', 'Answered by Rise, 1:38', [
              ('in', 'Hi, are you hiring?'),
              ('out', 'We are. I just texted you our application link. Did it come through?'),
              ('in', 'Got it. I\'ll fill it out tonight.')], 'Sample call on an iPhone: a job seeker gets the application link by text'), tint=True),
    sec(shead('Features', 'Everything a great front desk does, every hour') + '\n' + cards([
        ('Always-on 24/7 coverage', 'Nights, weekends and holidays included, on the first ring.'),
        ('Works with your phone system', 'Keeps your number and your phones. No hardware and no new system to learn.'),
        ('Transfers to the right person', 'Fast transfers to any person, department or room, whenever a caller needs one.'),
        ('Texts links during the call', 'Bill pay, applications, booking links, HR forms and info packets.'),
        ('Books appointments', 'Consultations, tours, showings, follow-ups and callbacks, on your calendar.'),
        ('Answers common questions', 'Hours, directions, billing questions and new inquiries, the same way every time.'),
        ('Voicemail to text', 'Anything left for staff arrives as a transcript, sent to the right team member.'),
        ('50+ languages', 'Answers callers in 50+ language options, including English and Spanish.'),
        ('Call logs and reports', 'Daily call logs, plus weekly and monthly reports by call type. Every call recorded and transcribed.'),
    ], cls='g3')),
    sec(shead('Coverage options', 'Pick the hours Rise answers') + '\n' + COVERAGE, cls='sec tint'),
    sec('''    <div class="cen"><p class="ey">Results at client buildings</p>
    <h2 style="max-width:22ch">What happens when every call gets answered</h2></div>
    <div class="res">
      <div><b>94%</b><span>of callers who stated a need were transferred to the right place. The rest leave a full message that is emailed or texted to your team.</span></div>
      <div><b>70%</b><span>of applicants texted the link during the call complete it. Every applicant's name and number is captured either way.</span></div>
    </div>''', sid='res2'),
    quotes(),
    faq([
        ('Does it work with our existing phone system?', 'Yes. There is no hardware, no disruption and no complicated setup. You keep your number.'),
        ('Does Rise replace our receptionist?', 'No. It covers nights, weekends, lunch breaks and overflow, so your receptionist can focus on the people in front of them.'),
        ('What happens when a caller needs a person?', 'Rise transfers the call to the right person or department. If nobody picks up, it takes a full message and emails or texts it to your team.'),
        ('How long does it take to go live?', 'Most clients are live in 3 to 5 days, testing included. We build it, test it and you approve it before go-live.'),
        ('What languages does Rise speak?', 'Rise offers 50+ language options, including English and Spanish.'),
        ('Is it HIPAA compliant?', 'Rise runs on HIPAA and SOC 2 compliant platforms, and we sign a Business Associate Agreement with every healthcare client before go-live.'),
    ]),
    tlinks('Who we serve', 'See Rise Reception in your industry', SENIOR_LINKS + [
        ('/healthcare', 'Healthcare', 'Referral, intake and scheduling calls for home health, hospice, clinics and practices.', 'See healthcare'),
        ('/real-estate', 'Real estate', 'Buyer, seller and renter calls for brokerages, agent teams and property managers.', 'See real estate'),
        ('/rise-messaging', 'Rise Messaging', 'Texts, website chat and Facebook and Instagram messages, answered day or night.', 'See Rise Messaging'),
    ]),
), extra=service('Rise Reception', D, 'riseai-reception'))

# ======================================================================
# Rise Messaging
# ======================================================================
D = 'AI messaging that answers texts, website chats and Facebook and Instagram messages 24/7, books appointments and follows up with every lead.'
page('rise-messaging', 'Rise Messaging | AI Replies to Texts, Chats and DMs | Rise AI', D, body(
    hero('Rise Messaging', 'AI messaging that answers texts, chats and DMs',
         'Rise Messaging answers texts, website chats and Facebook and Instagram messages. It books appointments and follows up with every lead, 24/7.',
         chat('Rise AI', 'Text message, active now', [
             ('u', 'Hi, my mom needs memory care. Do you have any openings?'),
             ('a', 'We do. Would you like to tour this Saturday at 10 AM or 1 PM?'),
             ('u', 'Saturday at 10 works.'),
             ('a', 'You\'re booked for Saturday at 10 AM. I\'ll text you the address and a reminder the day before.')]), demo_line=False),
    sec(shead('How it helps', 'No more leads waiting until Monday',
              'When a customer texts on a Saturday night, Rise Messaging replies right away, answers common questions, sends the right link and books the next step. Your team starts Monday with booked appointments instead of a backlog.') + '\n' + cards([
        ('Saturday night, 8:12 pm', 'A customer asks about openings. Rise Messaging replies in seconds, shares open times and books Tuesday at 10.'),
        ('Tuesday, 11:47 pm', 'Someone messages on Facebook about pricing and hours. Rise sends the info packet and offers a visit. They book Thursday at 2.'),
        ('Sunday, 6:30 am', 'A job seeker texts to ask if you\'re hiring. Rise shares open roles and the application link before anyone is at work.'),
    ])),
    sec(shead('Channels and features', 'One AI, every channel') + '\n' + cards([
        ('SMS and text', 'Answers texts right away, day and night, in a friendly, on-brand voice.'),
        ('Website chat', 'Greets website visitors and turns questions into booked appointments and calls.'),
        ('Facebook and Instagram', 'Replies to messages so social inquiries don\'t sit unanswered.'),
        ('Books and confirms appointments', 'Schedules, reschedules and confirms appointments on your calendar.'),
        ('Consistent follow-up', 'Keeps leads warm with automated text and email follow-up.'),
        ('Warm handoff to your team', 'Sends hot leads to your staff with the conversation attached, and logs every inquiry in your CRM.'),
    ], cls='g3', white=True), cls='sec tint'),
    sec(shead('Samples', 'What your customers see') + '\n    <div class="g3">' + ''.join([
        chat('Facebook and Instagram', 'Messenger', [('u', 'Is the house on Maple Street still available?'), ('a', 'It is. Want to see it? I have Thursday at 5 PM or Saturday at 11 AM.'), ('u', 'Saturday at 11.'), ('a', 'You\'re booked. I\'ll send the address now.')]),
        chat('Website chat', 'Replies right away', [('a', 'Hi there. How can I help today?'), ('u', 'Are you hiring CNAs?'), ('a', 'Yes. Here\'s the short application. It takes about 2 minutes.')]),
        chat('Text message', 'Active now', [('u', 'Do you have any 2 bedroom rentals open?'), ('a', 'We have two. I just sent you both listings. What day works for a showing?')]),
    ]) + '</div>'),
    sec(shead('Better together', 'Pairs with Rise Reception',
              'During a call, Rise Reception texts the caller a link. After the call, Rise Messaging keeps the conversation going. Calls, texts, web chat and social messages run on one platform, so every lead gets the same experience.') +
        '\n    <p class="secbtn"><a class="btn o" href="/riseai-reception">See Rise Reception</a></p>', cls='sec tint'),
    faq([
        ('Which channels does Rise Messaging answer?', 'Text messages, your website chat and Facebook and Instagram messages.'),
        ('Can my team step in?', 'Yes. Rise alerts your staff when a conversation needs a personal touch and hands it off with the conversation attached.'),
        ('Does it work with our CRM?', 'Every conversation is tracked in your CRM. After a visit, we connect the systems we\'ve already built for and talk through anything new.'),
        ('How long does it take to go live?', 'Most clients are live in 3 to 5 days, testing included.'),
        ('Is it HIPAA compliant?', 'Rise runs on HIPAA and SOC 2 compliant platforms, and we sign a Business Associate Agreement with every healthcare client before go-live.'),
    ]),
    cta=('See how fast you answer today', 'Get a free report on how fast your business answers calls, texts, chats and DMs. No time needed from your team.'),
), extra=service('Rise Messaging', D, 'rise-messaging'))

# ======================================================================
# Senior living pages
# ======================================================================
SENIOR_FAQ = [
    ('Does it replace our receptionist?', 'No. It covers nights, weekends, lunch breaks and overflow, so your receptionist can focus on the people in the lobby.'),
    ('Can families still reach a person?', 'Yes. Callers are transferred to your staff whenever they ask for a person or the call needs one.'),
    ('Do we need new phones or a new number?', 'No. Rise works with your existing phone system and your building keeps its main line.'),
    ('Does it answer after hours only, or all day?', 'Either. You can start with nights and weekends, have it back up your front desk or have it answer 24/7.'),
    ('How long does setup take?', 'Most buildings are live in 3 to 5 days, testing included.'),
    ('Is Rise HIPAA and SOC 2 compliant?', 'Yes. Rise Reception and Rise Messaging are built on HIPAA and SOC 2 compliant platforms. We sign a Business Associate Agreement with every healthcare and senior living client before go-live.'),
]

D = '24/7 AI reception for senior living and skilled nursing. Answers admissions, family and employee interest calls, books tours and transfers callers to your team.'
page('senior-living', 'AI Receptionist for Senior Living and Skilled Nursing | Rise AI', D, body(
    hero('Senior living', 'The AI receptionist for senior living',
         'Admissions inquiries, family calls and employee interest calls get answered on the first ring, day or night, and sent to the right person in your building.', orb()),
    sec(shead('Sound familiar?', 'The calls that matter most come when the front desk is closed') + '\n' + cards([
        ('Admissions calls go to voicemail', 'An admissions call at 7 pm goes to voicemail, and the family tours another building the next morning.'),
        ('Families call the nurse station', 'Families call nursing for answers the front desk could have given them.'),
        ('Applicants take the first offer', 'A CNA calls about working with you on Saturday and takes the first offer that calls back.'),
        ('Department heads cover the desk', 'Lunch, breaks and sick days pull the business office manager to the phones while billing and survey prep wait.'),
        ('Nights land on whoever is there', 'Sometimes that is the security guard, who cannot answer an admission or billing question.'),
        ('Nobody sees what was missed', 'No one at corporate can see how many calls each building missed.'),
    ])),
    senior_numbers(shop=True),
    story('Saturday 6:40 pm, a CNA calls', 'Applicants get your application before they call the next building',
          ['Rise answers, texts the application link during the call and captures the caller\'s name and number.',
           'Two minutes later, the hiring manager gets a text with the details.'],
          phone_call('6:40', 'Maple Grove Senior Living', 'Answered by Rise, 1:52', [
              ('in', 'Hi, are you hiring CNAs?'),
              ('out', 'We are. I just texted you our application link. Can I get your name and best number?'),
              ('in', 'Maria Lopez, 435-555-0188. Got the link, thanks.')], 'Sample call on an iPhone: a CNA asks about working at a senior living building'), tint=True),
    story('6:42 pm, a text to the hiring manager', 'Your team has every applicant before Monday',
          ['Each call ends with a text to the person you name: who called, what they need and what Rise sent them.',
           'Admissions inquiries go to admissions. Family questions go to the right department. Employee interest calls go to whoever hires.'],
          phone_text('6:42', 'Rise Reception', 'Today 6:42 PM', [
              ('in', 'Employee interest call, main line, 6:40 pm.'),
              ('in', 'Maria Lopez, CNA, asking about evening shifts. Application link texted during the call.'),
              ('in', 'Her cell: 435-555-0188'),
              ('out', 'Thanks. I\'ll call her Monday morning.')], 'Sample text message to a hiring manager from Rise'), flip=True),
    sec(shead('What it does', 'Built around how a senior living building runs') + '\n' + cards([
        ('Every call answered, day and night', 'Admissions, families, physicians and vendors reach a live voice on the first ring, nights, weekends and holidays included.'),
        ('Tours booked during the call', 'Families can book a tour on your admissions calendar before they hang up and call the next building.'),
        ('Admissions inquiries captured', 'Every inquiry is logged with what the family needs, so no referral sits in a voicemail box over the weekend.'),
        ('Family questions handled', 'Visiting hours, directions and how to reach nursing or the business office, answered the same way every time.'),
        ('Applications texted to job seekers', 'Nurses and CNAs who call about work get your application by text in seconds, even at 2 am.'),
        ('Works with your phone system', 'No new phones and no new number. Your building keeps its main line.'),
    ], cls='g3', white=True), cls='sec tint'),
    calculator(),
    quotes(),
    faq(SENIOR_FAQ, h2='What administrators ask us'),
    tlinks('Also see', 'Pages for your type of building', SENIOR_LINKS[1:] + [
        ('/riseai-reception', 'Rise Reception', 'Every feature, the coverage options and how setup works.', 'See Rise Reception')]),
), extra=service('AI receptionist for senior living', D, 'senior-living'))

D = 'AI receptionist for nursing homes. Answers admissions, family and employee interest calls 24/7, books tours and transfers callers to your team.'
page('ai-receptionist-for-nursing-homes', 'Nursing Home AI Receptionist and Answering Service | Rise AI', D, body(
    hero('Nursing homes', 'The AI receptionist for nursing homes',
         'Admissions inquiries, family calls and employee interest calls to your nursing home get answered on the first ring, day or night, and sent to the right person on your team.', orb()),
    sec(shead('Sound familiar?', 'The nursing home calls that go to voicemail after hours') + '\n' + cards([
        ('Referrals call the next building', 'A hospital discharge planner calls at 7 pm about a referral, gets voicemail and calls the next nursing home on the list.'),
        ('Families wait for answers', 'Families call the main number for visiting hours and directions while staff are with residents.'),
        ('Applicants take the first offer', 'A CNA calls on Saturday about working with you and takes the first offer that calls back.'),
    ])),
    senior_numbers('After-hours calls at the senior care buildings we answer for', shop=True),
    story('7:04 pm, a discharge planner calls', 'Referrals get an answer, not a voicemail box',
          ['Rise answers on the first ring, takes who called, what care is needed and the best callback number, and books a tour if the family wants one.',
           'Two minutes later, admissions has the full message by text.'],
          phone_call('7:04', 'Maple Grove Care Center', 'Answered by Rise, 2:06', [
              ('in', 'I have a patient discharging Friday who needs short-term rehab. Do you have a bed?'),
              ('out', 'I can help. I\'ll get this to admissions right away. What\'s the best number to reach you tonight?'),
              ('in', 'My direct line is 435-555-0127.')], 'Sample call on an iPhone: a discharge planner calls a nursing home after hours'), tint=True),
    sec(shead('What it does', 'A nursing home answering service that knows every call type') + '\n' + cards([
        ('After-hours answering', 'Admissions, families, physicians and vendors reach a live voice on the first ring at night, on weekends and on holidays.'),
        ('Admissions and referral calls captured', 'Who called, what care they need and the best callback number go to admissions, so no referral waits over the weekend.'),
        ('Tours booked during the call', 'Families can book a tour on your admissions calendar before they hang up and call the next nursing home.'),
        ('Family questions handled', 'Visiting hours, directions and how to reach nursing or the business office, answered the same way every time.'),
        ('Employee interest calls answered', 'Nurses and CNAs who call about working with you get your link by text, and their details go to the person you name.'),
        ('Transfers to your team', 'Callers reach your staff whenever they ask for a person. You decide who gets admissions, family, business office and employee interest calls.'),
    ], cls='g3', white=True), cls='sec tint'),
    calculator(),
    quotes(),
    faq([SENIOR_FAQ[0], SENIOR_FAQ[1],
         ('How is this different from a nursing home answering service?', 'An answering service takes a message. Rise answers questions, books tours, texts links during the call and transfers callers to your staff, around the clock.'),
         SENIOR_FAQ[3], SENIOR_FAQ[4], SENIOR_FAQ[5]], h2='What nursing home administrators ask us'),
    tlinks('Also see', 'Pages for your type of building', [SENIOR_LINKS[0], SENIOR_LINKS[2],
        ('/riseai-reception', 'Rise Reception', 'Every feature, the coverage options and how setup works.', 'See Rise Reception')]),
), extra=service('AI receptionist for nursing homes', D, 'ai-receptionist-for-nursing-homes'))

D = 'AI receptionist for assisted living. Answers tour, family and employee interest calls 24/7, books tours and transfers callers to your team.'
page('ai-receptionist-for-assisted-living', 'Assisted Living AI Receptionist and Answering Service | Rise AI', D, body(
    hero('Assisted living', 'The AI receptionist for assisted living',
         'Tour requests, family calls and employee interest calls to your community get answered on the first ring, day or night, and sent to the right person on your team.', orb()),
    sec(shead('Sound familiar?', 'The assisted living calls that go to voicemail after hours') + '\n' + cards([
        ('Tours go to the next community', 'A daughter calls at 7 pm to ask about a tour for her mom, gets voicemail and books with the next community.'),
        ('Families call care staff', 'Families call care staff for answers the front desk could have given them.'),
        ('Applicants take the first offer', 'A caregiver calls on Saturday about working with you and takes the first offer that calls back.'),
    ])),
    senior_numbers('After-hours calls at the senior care buildings we answer for'),
    story('7:10 pm, a daughter calls', 'Families book the tour before they call anyone else',
          ['Rise answers on the first ring, answers the family\'s questions and books the tour on your calendar during the call.',
           'Your sales team gets the details by text: who called, what their loved one needs and when they\'re coming in.'],
          phone_call('7:10', 'Maple Grove Assisted Living', 'Answered by Rise, 2:21', [
              ('in', 'My mom needs help with daily care. Could we come see the community this week?'),
              ('out', 'Of course. I have Wednesday at 11 or Thursday at 2. Which works better?'),
              ('in', 'Wednesday at 11 is great.')], 'Sample call on an iPhone: a daughter books an assisted living tour'), tint=True),
    sec(shead('What it does', 'An assisted living answering service that knows every call type') + '\n' + cards([
        ('Every call answered, day and night', 'Families, residents, physicians and vendors reach a live voice on the first ring, nights, weekends and holidays included.'),
        ('Move-in inquiries captured', 'Who called, what their loved one needs and the best callback number go to your sales team.'),
        ('Tours booked during the call', 'Families can book a tour on your calendar before they hang up and call the next community.'),
        ('Family and resident questions handled', 'Visiting hours, directions and how to reach care staff or the business office, answered the same way every time.'),
        ('Employee interest calls answered', 'Caregivers and nurses who call about working with you get your link by text, and their details go to the person you name.'),
        ('Transfers to your team', 'Callers reach your staff whenever they ask for a person. You decide who gets tour, family, business office and employee interest calls.'),
    ], cls='g3', white=True), cls='sec tint'),
    calculator(),
    quotes(),
    faq([SENIOR_FAQ[0], SENIOR_FAQ[1],
         ('How is this different from an assisted living answering service?', 'An answering service takes a message. Rise answers questions, books tours, texts links during the call and transfers callers to your staff, around the clock.'),
         SENIOR_FAQ[3], SENIOR_FAQ[4], SENIOR_FAQ[5]], h2='What assisted living directors ask us'),
    tlinks('Also see', 'Pages for your type of building', [SENIOR_LINKS[0], SENIOR_LINKS[1],
        ('/riseai-reception', 'Rise Reception', 'Every feature, the coverage options and how setup works.', 'See Rise Reception')]),
), extra=service('AI receptionist for assisted living', D, 'ai-receptionist-for-assisted-living'))

# ======================================================================
# Healthcare
# ======================================================================
D = 'AI receptionist for healthcare. It answers every call 24/7, routes it to the right person and sends the message with the caller\'s name, number and reason.'
page('healthcare', 'Healthcare AI Receptionist and Answering Service | Rise AI', D, body(
    hero('Healthcare', 'The AI receptionist for healthcare',
         'Built for home health, hospice, clinics, therapy and other practices. Rise answers every call at any hour and gets each message to the right person.', orb()),
    sec(shead('Sound familiar?', 'The healthcare calls that go to voicemail') + '\n' + cards([
        ('Referrals call the next agency', 'A referral source calls your home health agency at 5:30 pm, gets voicemail and calls the next agency on the list.'),
        ('New patients hang up', 'A new patient calls your clinic at lunch, sits on hold and hangs up.'),
        ('Applicants take the first offer', 'A nurse or caregiver calls on Saturday about working with you, then takes the first offer that calls back.'),
    ])),
    sec(shead('What it does', 'How every call gets handled') + '\n' + cards([
        ('Every call answered, 24/7', 'Callers get an answer at night, on weekends and on holidays.'),
        ('Routed to the right person', 'You decide who gets intake, scheduling, billing and front desk calls. Each call goes to that person or team.'),
        ('Messages sent right away', 'Each message is transcribed and sent with the caller\'s name, number and reason for calling.'),
        ('Referral and intake calls captured', 'Who called, what they need and the best callback number go to your intake team.'),
        ('Employee interest calls captured', 'When nurses, aides and therapists call about working with you, their details go to the person you name.'),
        ('Hours and directions answered', 'Callers get office hours, directions and the right department, the same way every time.'),
    ], cls='g3', white=True), cls='sec tint'),
    tlinks('Senior care', 'For senior care buildings', SENIOR_LINKS, lead='Pick the page that fits your building.'),
    quotes(h2='What senior care operators say', cred=False),
    faq([
        ('Does it replace our receptionist?', 'No. It covers nights, weekends, lunch breaks and overflow, so your receptionist can focus on the people at the front desk.'),
        ('Can callers still reach a person?', 'Yes. It transfers callers to your staff any time they ask for a person or the call needs one.'),
        ('Can it take referral and intake calls?', 'Yes. It captures who called, what they need and the best callback number, then sends the message right away to the person or team you name.'),
        ('Does it answer after hours only, or all day?', 'Either. You can start with nights and weekends or have it answer 24/7.'),
        ('Is Rise HIPAA and SOC 2 compliant?', 'Yes. Rise Reception and Rise Messaging are built on HIPAA and SOC 2 compliant platforms, with a BAA signed before go-live.'),
    ], h2='What healthcare teams ask us'),
), extra=service('AI receptionist for healthcare', D, 'healthcare'))

# ======================================================================
# Real estate
# ======================================================================
D = '24/7 AI receptionist for brokerages, agent teams and property managers. Answers every call, books showings and routes leads to the right agent.'
page('real-estate', 'AI Receptionist for Real Estate Offices and Agents | Rise AI', D, body(
    hero('Real estate', 'The AI receptionist for real estate offices',
         'Buyer, seller and tenant calls get answered on the first ring, day or night, and sent to the right agent before the lead calls someone else.',
         orb('real-estate', 'Demo: you\'ll reach Cedar Hollow Realty, a sample brokerage.')),
    sec(shead('Sound familiar?', 'Leads call when your agents can\'t pick up') + '\n' + cards([
        ('Buyers call the next agent', 'A buyer calls about a listing during a showing, gets voicemail and calls the next agent.'),
        ('Sellers wait until morning', 'A seller calls at 8 pm about listing their home and nobody calls back until morning.'),
        ('Renters sign elsewhere', 'A renter calls on Saturday to see a unit and signs a lease down the street instead.'),
    ])),
    sec(shead('Who it\'s for', 'A virtual receptionist for real estate teams') + '\n' + cards([
        ('Brokerages', 'One main line answered the same way every time, with each caller sent to the right agent or office.'),
        ('Agent teams', 'Buyer and seller leads captured and handed to the agent on duty, so no lead sits in a voicemail box.'),
        ('Property management', 'Prospective renters, residents and vendors each get routed where they belong, after hours included.'),
    ], white=True), cls='sec tint'),
    sec(shead('What it does', 'A real estate answering service built around how your office runs') + '\n' + cards([
        ('Every call answered, day and night', 'Buyers, sellers, renters and other agents reach a live voice on the first ring.'),
        ('Showings booked during the call', 'Callers book a showing or a listing consultation on your calendar before they hang up.'),
        ('Leads captured and routed', 'Every caller\'s name, number and what they need is logged and sent to the right agent right away.'),
        ('Common questions handled', 'Office hours, directions and how to reach an agent or the property manager.'),
        ('Links texted during the call', 'Listing links, rental applications and booking links go out while the caller is still on the line.'),
        ('Transfers to your agents', 'Callers reach the agent on duty whenever they ask for a person or the call needs one.'),
    ], cls='g3')),
    story('Thursday 9:40 pm, a buyer texts', 'Property details sent by text, showing booked',
          ['When a buyer texts about a listing, Rise answers with a link to the photos and details, then books the showing on your calendar.',
           'Every conversation is logged, and the agent on duty gets the lead right away. Rise speaks 50+ languages.'],
          phone_text('9:40', 'Cedar Hollow Realty', 'Today 9:40 PM', [
              ('out', 'Is 1842 Oak Ridge Drive still for sale?'),
              ('in', 'Yes it is. Here are the photos and details: 4 bd, 3 ba.'),
              ('out', 'When can I see it?'),
              ('in', 'I have Friday at 4 PM or Saturday at 10 AM. Which works best?'),
              ('out', 'Saturday at 10.')], 'Sample text conversation on an iPhone: a buyer books a showing', initial='C'), tint=True),
    faq([
        ('Does it replace our front desk or ISA?', 'No. It covers nights, weekends, showings and overflow, so your team can focus on the clients in front of them.'),
        ('Can callers still reach an agent?', 'Yes. Callers are transferred to your agents whenever they ask for a person or the call needs one.'),
        ('Can it book showings?', 'Yes. It books showings and consultations on your calendar during the call.'),
        ('Does it work for property management?', 'Yes. It answers renters, residents and vendors and routes each call to the right person, including after hours.'),
        ('What languages does it speak?', 'Rise offers 50+ language options, including English and Spanish.'),
    ], h2='What brokers ask us'),
), extra=service('AI receptionist for real estate', D, 'real-estate'))

# ======================================================================
# Digital marketing
# ======================================================================
D = 'Websites, reputation management, local SEO, SMS follow-up and AI lead response that turn traffic and missed inquiries into booked calls.'
SAMPLES = [('https://sunnyside.vibepreview.app/', 'sample-sunnyside-1.webp', 'Sunnyside Nursing and Rehab', 'Nursing and rehabilitation, Springfield, IL'),
           ('https://ranchomerida.vibepreview.app/', 'sample-ranchomerida.webp', 'Rancho Merida Care Center', 'Skilled nursing and rehab, Bakersfield, CA'),
           ('https://littlevalley.vibepreview.app/', 'sample-littlevalley.webp', 'Little Valley Post Acute', 'Post-acute skilled nursing, Riverside, CA')]
samples = '<div class="bgrid three">' + ''.join(
    f'<a class="bcard" href="{u}" target="_blank" rel="noopener"><img src="/media/{i}" alt="Homepage of the {t} sample site" width="960" height="600" loading="lazy"><div><span class="bmeta">Sample build</span><h2>{t}</h2><p>{s}</p></div></a>' for u, i, t, s in SAMPLES) + '</div>'
PK = [('', 'Minimum', 'Get found and never miss a lead', ['Website with AI chat that books appointments', 'AI responders for Facebook, Instagram and Google', 'Missed call text back', 'Review requests and responses', 'Follow-up by text and email']),
      ('Most popular', 'Growth', 'Clients and staff', ['Everything in Minimum', 'Recruiting page with AI applicant capture and follow-up', 'Scheduled social posts', 'Online listings on 50+ sites', 'Social media auto-response', 'Meta ads management for one campaign']),
      ('', 'Complete', 'Front desk included', ['Everything in Growth', 'After-hours AI voice reception', 'Two ad campaigns, clients and recruiting']),
      ('', 'Custom', 'Build a custom package', ['A 30-minute marketing visit on where to find, capture and convert new clients', 'The default for multi-site businesses'])]
pk = '<div class="pk">' + ''.join(
    f'<div{" class=\"pop\"" if tag else ""}><small>{tag or "&#8203;"}</small><h3>{n}</h3><p class="sub">{s}. Pricing on your visit</p><ul>' + ''.join(f'<li>{i}</li>' for i in items) + f'</ul><a class="btn o" href="{BOOK}" data-book>Book a visit</a></div>' for tag, n, s, items in PK) + '</div>'
page('digitalmarketing', 'Rise Digital Marketing for Local Businesses | Rise AI', D, body(
    hero('Rise Digital Marketing', 'Digital marketing that grows your revenue',
         'We help you capture more leads, follow up fast and turn more inquiries into booked appointments and paying clients.',
         demo_line=False, primary=BOOK, primary_label='Book a 30-minute visit', ghost=False),
    sec(shead('What we do', 'Website, social, Google and listings working as one system',
              'Every lead gets captured, gets a fast reply and moves to a booked appointment with your team.') + '\n' + cards([
        ('Lead-capturing website with AI chat', 'A fast, mobile-ready site with a built-in AI chat agent that answers visitors and captures leads 24/7.'),
        ('Social media response agents', 'AI agents that reply to comments and DMs on Facebook and Instagram, so no inquiry goes unanswered.'),
        ('Social media ad planner', 'Targeted ad campaigns planned around your services, audience and budget.'),
        ('Google Business Profile rankings', 'Optimization and ongoing management to help you rank higher in Google Maps and local search.'),
        ('Online listings on 50+ sites', 'Your business details published and kept consistent across more than 50 directories and listing sites.'),
        ('Fast follow-up', 'Missed call text back, plus text and email follow-up until each lead is booked.'),
    ], cls='g3')),
    sec(shead('Sample websites', 'Sites we\'ve built') + '\n    ' + samples, cls='sec tint'),
    sec(shead('Packages', 'Setup for small businesses and multi-site teams', 'Month to month. Add-ons stack on any plan.') + '\n    ' + pk +
        '\n    <div class="pknote"><p>Ad spend is paid directly by the client to Meta or Google, never marked up.</p><p>30-day money-back guarantee.</p></div>', sid='packages'),
    sec(shead('Why it works', 'More than marketing: a growth partner') + '\n' + cards([
        ('Revenue from day one', 'Turn website traffic and missed inquiries into booked calls, form fills and qualified leads in about 3 to 5 days.'),
        ('Capture demand when it appears', 'Prospects are ready to act now. We capture intent in real time and route it into your sales pipeline.'),
        ('No waiting for brand awareness', 'We focus on high-intent search, conversion paths and automation that create revenue.'),
        ('Use the traffic you already have', 'We turn website visitors, Google searches and clicks into booked calls with funnels and follow-up.'),
    ], cls='g2', white=True), cls='sec tint'),
    faq([
        ('How does the AI help with lead management?', 'It responds to inquiries 24/7, schedules appointments and keeps follow-up consistent. It tracks every interaction in your CRM and shows which marketing channels work best.'),
        ('Can it work with our existing software?', 'We\'ll work with the systems you already use. After a visit, we connect the ones we\'ve already built for and talk through anything new.'),
        ('How quickly can we start?', 'Most clients are live in about 3 to 5 days after signing and the visit. We build it, test it and you approve it before go-live.'),
        ('Does it scale across locations?', 'Yes. It\'s built for multi-site businesses, with consistent performance and central control.'),
    ], h2='Questions business owners ask'),
    cta=('See how fast you answer leads', 'Get a free customer experience report. We contact your business after hours and text you what a new lead hears.'),
), extra=service('Rise Digital Marketing', D, 'digitalmarketing'))

# ======================================================================
# About
# ======================================================================
TEAM = [('media-685b4de186aedb35efe0ad9d.webp', 'Brady Flygare', 'Founder', 'Heber City, UT'),
        ('media-685b309e1882bdd300a13f26.webp', 'James Maxwell', 'VP Digital Marketing', 'Lehi, UT'),
        ('media-68c03dcc7f917b454a9391f7.webp', 'Simmelle Zane', 'Certified AI Strategist', 'Park City, UT'),
        ('media-685b2f2d36234a5fca218ee9.webp', 'Ratul Alahy', 'Developer Consultant', 'Orem, UT'),
        ('media-685b2f5e4df44b6ce25e6e02.webp', 'Nouman Abbas', 'Project Manager', 'Salt Lake City, UT')]
team = '<div class="team">' + ''.join(f'<figure><img src="/media/{i}" alt="{n}, {r}" width="240" height="240" loading="lazy"><b>{n}</b><span>{r}</span><span>{c}</span></figure>' for i, n, r, c in TEAM) + '</div>'
page('about-us', 'About Us | Meet the Team Behind Rise AI', 'Learn about our mission, vision, company story and the team behind Rise AI. Discover who we are and how we transform businesses with smart solutions.', body(
    hero('About Rise AI', 'The people behind Rise AI', 'Rise AI Solutions builds AI voice and messaging that answers every call, text and message for the businesses that live on their phones.', demo_line=False),
    sec(shead('Meet the team', 'A small team in Utah') + '\n    ' + team),
    sec(shead('Our story', 'Started by an operator') + '\n    ' + CRED.replace('<a href="/about-us">About Rise AI</a>', '') + '''
    <div class="g2" style="margin-top:8px">
      <p class="lead" style="max-width:none">Rise AI Solutions grew out of operational experience, not theory. Brady Flygare spent more than two decades running senior living and healthcare facilities. The problems that slowed his teams down were never the flashy ones. They were the everyday issues everyone learns to live with.</p>
      <p class="lead" style="max-width:none">He knows the pressure of balancing quality, customer service, staffing and finances all at once. In 2024, after selling his facilities, Brady started a senior living marketing company. People cared less about the marketing and more about the AI tools working behind the scenes. That feedback shaped what Rise is today.</p>
    </div>''', cls='sec tint'),
    sec(shead('Brady\'s path', 'From running facilities to building AI') + '''
    <ol class="tl">
      <li><b>The operator years</b><span>Brady ran senior living and healthcare facilities.</span></li>
      <li><b>2024</b><span>He started a senior living marketing company.</span></li>
      <li><b>The shift</b><span>Clients cared most about the AI tools working behind the scenes.</span></li>
      <li><b>Today</b><span>Rise AI Solutions builds practical AI for businesses of all sizes.</span></li>
    </ol>'''),
    sec(shead('Our mission', 'What drives us') + '\n' + cards([
        ('Fewer missed calls', 'We build AI voice and messaging that replaces old phone trees, cuts missed calls and responds 24/7 in any industry.'),
        ('Less busywork', 'We take repetitive tasks off your team\'s plate, from booking appointments to follow-ups, so your people get time back.'),
        ('Faster, more personal service', 'Callers get a quick answer and a clear next step. Your team gets the calls and leads that need them.'),
    ], white=True), cls='sec tint'),
))

# ======================================================================
# FAQs
# ======================================================================
FQ = [('Setup and your systems', [
          ('Does it work with our existing phone system?', 'Yes. There is no hardware, no disruption and no complicated setup.'),
          ('Can it integrate with our management software?', 'We\'ll work with the systems you already use. After a visit, we connect the ones we\'ve already built for and talk through anything new.'),
          ('How quickly can it be set up?', 'Most clients are live in about 3 to 5 days after signing and the visit. We build it, test it and you approve it before go-live.')]),
      ('Calls and coverage', [
          ('How does Rise handle after-hours calls?', 'Rise answers after-hours calls the same way it does during business hours. It schedules callbacks, routes urgent calls to your staff right away, answers questions and logs every call for follow-up the next business day.'),
          ('What coverage options do you offer?', 'Full time (24/7), backup (after 3 rings), after hours or weekends, whichever fits your staffing needs and budget.'),
          ('Can calls be transferred to staff or specific rooms?', 'Yes. Every call gets a friendly greeting and fast transfers to the right department, person or room, including resident and patient rooms in healthcare settings.'),
          ('What languages does Rise speak?', 'Rise offers 50+ language options, including English and Spanish, set up for your company\'s needs.')]),
      ('Scale and security', [
          ('Does it work across multiple locations?', 'Yes. Rise voice, messaging and software are built for multi-site businesses, with consistent performance and central control.'),
          ('How does Rise help with lead management?', 'Rise responds to inquiries 24/7, schedules appointments and keeps follow-up consistent. It tracks every interaction in your CRM and shows which marketing channels work best.'),
          ('How is customer data protected?', 'We use encryption, strict access controls and logs of system access and interactions.'),
          ('Is Rise HIPAA and SOC 2 compliant?', 'Yes. Rise Reception and Rise Messaging are built on HIPAA and SOC 2 compliant platforms. We sign a Business Associate Agreement with every healthcare and senior living client before go-live.')])]
fq = ''
for gi, (g, items) in enumerate(FQ):
    d = ''.join(f'<details{" open" if gi == 0 and i == 0 else ""}><summary>{q}</summary><p>{a}</p></details>' for i, (q, a) in enumerate(items))
    fq += f'<div class="fqg"><h2>{g}</h2>{d}</div>'
page('faqs', 'FAQs | AI Reception & Messaging Questions | Rise AI', 'Answers about Rise AI Reception and Messaging: phone system setup, after-hours calls, languages, integrations and go-live timing.', body(
    hero('FAQ', 'Frequently asked questions', 'Answers about Rise Reception, Rise Messaging, security and getting started.', demo_line=False),
    sec(f'    <div class="faq" style="display:block;max-width:860px">{fq}</div>', sid='questions'),
))

# ======================================================================
# Contact
# ======================================================================
CF = 'LO8kFRxfhMxARJNyO3qa'
page('contact', 'Contact Us | Build Your AI Solution with Rise AI', 'Contact Rise AI Solutions to discuss your voice, messaging or custom AI software needs. Book a free 30-minute visit today.', body(
    f'''<section class="hero photo" id="top">
  <div class="wrap cta">
    <div>
      <p class="ey">Contact us</p>
      <h1>Let's talk about your calls and leads</h1>
      <p class="lead">Book a 30-minute visit or send us your details, and we'll be in touch shortly.</p>
      <div class="ctas"><a class="btn o" href="{BOOK}" data-book>Book a 30-minute visit</a></div>
      <div class="cinfo">
        <a href="tel:+14352928933"><small>Office</small>435-292-8933</a>
        <a href="mailto:support@risesolutions.ai"><small>Email</small>support@risesolutions.ai</a>
        <p><small>Address</small>6543 N Landmark Dr #1143, Park City, UT 84098</p>
      </div>
    </div>
    <div class="fbox">
      <iframe src="https://link.risesolutions.ai/widget/form/{CF}" id="inline-{CF}" title="Contact Rise AI" data-layout="{{'id':'INLINE'}}" data-trigger-type="alwaysShow" data-activation-type="alwaysActivated" data-deactivation-type="neverDeactivate" data-form-id="{CF}" data-form-name="Contact Us" loading="lazy"></iframe>
      <p class="alt">Form not loading? <a href="https://link.risesolutions.ai/widget/form/{CF}">Open it in a new tab</a></p>
    </div>
  </div>
</section>
''',
    sec(shead('Book a visit', 'Pick a time on our calendar') + '\n    <div class="fbox" style="min-height:0;padding:12px;border:1px solid var(--line)"><iframe src="https://link.risesolutions.ai/widget/booking/EQCRatDIy6TH0Ny5EVZZ" title="Book your discovery visit" style="width:100%;min-height:760px;border:0" scrolling="no" id="EQCRatDIy6TH0Ny5EVZZ_booking" loading="lazy"></iframe></div>', cls='sec tint'),
    cta=False))

# ======================================================================
# Client support (noindex)
# ======================================================================
SF = 'di5uGq4ukxbHkYDnMsP7'
page('clientsupport', 'Client Support | Rise AI Solutions', 'Rise AI Solutions client support. Submit an issue and our team will follow up.', body(
    f'''<section class="hero photo" id="top">
  <div class="wrap cta">
    <div>
      <p class="ey">Client support</p>
      <h1>How can we help?</h1>
      <p class="lead">Current clients: tell us about the issue you are having and our team will follow up.</p>
      <div class="cinfo"><a href="tel:+14352928933"><small>Urgent? Call us</small>435-292-8933</a><a href="mailto:support@risesolutions.ai"><small>Email</small>support@risesolutions.ai</a></div>
    </div>
    <div class="fbox">
      <iframe src="https://link.risesolutions.ai/widget/form/{SF}" id="inline-{SF}" title="Client support request" data-layout="{{'id':'INLINE'}}" data-trigger-type="alwaysShow" data-activation-type="alwaysActivated" data-deactivation-type="neverDeactivate" data-form-id="{SF}" data-form-name="Client Support" loading="lazy"></iframe>
      <p class="alt">Form not loading? <a href="https://link.risesolutions.ai/widget/form/{SF}">Open it in a new tab</a></p>
    </div>
  </div>
</section>
''', cta=False), noindex=True)

# ======================================================================
# Blog index
# ======================================================================
page('blogs', 'Rise AI Blog | AI Reception, Messaging & Automation Insights', 'Explore our blogs for AI trends, business automation insights, voice AI updates and digital transformation tips for tech-savvy decision-makers.', body(
    hero('Rise AI blog', 'Insights on AI reception, messaging and automation', 'Practical ideas for answering every call, text and message, from people who ran the front desk.', demo_line=False),
    sec('    <!--@POSTS-->'),
), extra={'@context': 'https://schema.org', '@type': 'Blog', 'name': 'Rise AI Blog', 'url': f'{SITE}/blogs', 'publisher': {'@id': f'{SITE}/#org'}})


# ======================================================================
# Legal: keep the approved text word for word, new frame
# ======================================================================
def legal_text(slug):
    b = open(os.path.join(ROOT, 'src/pages', slug, 'body.html')).read()
    m = re.search(r'<div class="legal">([\s\S]*?)</div></div></section>', b)
    if not m:
        m = re.search(r'<!--LEGAL-->([\s\S]*?)<!--/LEGAL-->', b)
    return m.group(1).strip()


for slug, title, desc, h1, lead in [
        ('privacy-policy', 'Privacy Policy | Rise AI Solutions', 'Read our privacy policy to understand how Rise AI Solutions collects, uses and protects your information across our AI tools and software.', 'Privacy Policy', 'How we collect, use and protect information across Rise Reception, Rise Messaging and our Site.'),
        ('term-of-service', 'Terms of Service | Rise AI Solutions', 'Read the terms of service for Rise AI Solutions. Learn how we protect your data, define user responsibilities and deliver trusted AI services.', 'Terms of Service', 'The rules for using risesolutions.ai and Rise AI Solutions services.')]:
    txt = legal_text(slug)
    page(slug, title, desc, body(
        hero('Legal', h1, lead, demo_line=False, ctas=False).replace('class="hero photo solo"', 'class="hero photo solo short"'),
        sec(f'    <div class="legal"><!--LEGAL-->\n{txt}\n<!--/LEGAL--></div>'),
        cta=False))

if __name__ == '__main__':
    for slug, (h, b) in PAGES.items():
        d = os.path.join(ROOT, 'src/pages', slug)
        open(os.path.join(d, 'head.html'), 'w').write(h)
        open(os.path.join(d, 'body.html'), 'w').write(b)
        print('wrote', slug)
