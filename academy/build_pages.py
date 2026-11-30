# Writes the site's HTML pages (shared header and footer in page()).
# Edit the text here, then run:  python3 academy/build_pages.py
import os, json
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "site")  # what gets published
SITE = "https://www.lotuspickleballacademy.com"
DM = "https://ig.me/m/lotuspickleballacademy_to"
IG = "https://www.instagram.com/lotuspickleballacademy_to/"
V = "1"  # bump to refresh cached CSS/JS

NAV = [("/", "Home"), ("/programs/", "Programs & pricing"), ("/about/", "About & coaches"), ("/schedule/", "Schedule & FAQ")]

def book(label="Book a session", cls="btn"):
    return f'<a class="{cls}" href="{DM}" data-book target="_blank" rel="noopener">{label}</a>'

def page(path, title, desc, body, extra_head=""):
    cur = ' aria-current="page"'
    nav = "".join(f'<a href="{h}"{cur if h == path else ""}>{t}</a>' for h, t in NAV)
    full_title = title if path == "/" else f"{title} · Lotus Pickleball Academy"
    html = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{full_title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{SITE}{path}">
<meta name="theme-color" content="#f6ecdc">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Lotus Pickleball Academy">
<meta property="og:title" content="{full_title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{SITE}{path}">
<meta property="og:image" content="{SITE}/assets/og-image.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/assets/favicon-32.png" sizes="32x32" type="image/png">
<link rel="icon" href="/assets/favicon-64.png" sizes="64x64" type="image/png">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<link rel="preload" href="/assets/fonts/fraunces-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/inter-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css?v={V}">
{extra_head}</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-head">
  <div class="wrap head-in">
    <a class="brand" href="/"><img src="/assets/logo-160.webp" alt="" width="160" height="124"><span><b>Lotus</b>Pickleball Academy</span></a>
    <nav class="nav" id="site-nav" aria-label="Main">{nav}{book("Book a session", "btn")}</nav>
    {book("Book", "btn sm head-book")}
    <button class="menu-btn" type="button" aria-controls="site-nav" aria-expanded="false" aria-label="Open menu"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg></button>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="site-foot">
  <div class="wrap">
    <div class="foot-in">
      <div>
        <div class="foot-brand"><img src="/assets/logo-160.webp" alt="" width="160" height="124"><b>Lotus Pickleball Academy</b></div>
        <p class="muted">Pickleball coaching in Toronto: private lessons, drill sessions and match play for every level.</p>
      </div>
      <div>
        <h2>Explore</h2>
        <ul>{"".join(f'<li><a href="{h}">{t}</a></li>' for h, t in NAV)}</ul>
      </div>
      <div>
        <h2>Get in touch</h2>
        <ul>
          <li><a href="{IG}" target="_blank" rel="noopener">Instagram @lotuspickleballacademy_to</a></li>
          <li><a href="{DM}" target="_blank" rel="noopener">Send us a message</a></li>
          <li class="muted">Toronto, Ontario</li>
        </ul>
      </div>
    </div>
    <p class="copy">&copy; <span id="year">2026</span> Lotus Pickleball Academy</p>
  </div>
</footer>
<script src="/assets/site.js?v={V}" defer></script>
</body>
</html>
'''
    out = ROOT + (path if path.endswith(".html") else path + "index.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w").write(html)

PRICE = '<p class="price">Pricing coming soon</p>'

# ---------------------------------------------------------------- Home
org = {"@context": "https://schema.org", "@type": "SportsOrganization", "name": "Lotus Pickleball Academy",
       "url": SITE + "/", "logo": SITE + "/assets/logo-480.png", "sport": "Pickleball",
       "description": "Pickleball coaching in Toronto: private lessons, drill sessions and match play for every level.",
       "areaServed": "Toronto, Ontario", "sameAs": [IG]}
page("/", "Lotus Pickleball Academy · Pickleball coaching in Toronto",
     "Private pickleball lessons and drill sessions in Toronto for every level. Clear feedback, real reps and a plan for your next level.",
f'''<section class="hero">
  <div class="wrap">
    <div class="hero-card">
      <picture class="hero-logo"><source srcset="/assets/logo-480.webp" type="image/webp"><img src="/assets/logo-480.png" alt="Lotus Pickleball Academy logo: a red lotus holding a yellow pickleball" width="480" height="371"></picture>
      <div>
        <p class="kicker">Pickleball coaching in Toronto</p>
        <h1>Coaching that makes the game <em>feel easy.</em></h1>
        <p class="lede">Private lessons and drill sessions for every level. Clear feedback, real reps, and a plan for your next step.</p>
        <div class="ctas">{book()}<a class="btn ghost" href="/programs/">See programs</a></div>
        <ul class="facts">
          <li><b>1-on-1</b><span>or small groups</span></li>
          <li><b>All levels</b><span>new players welcome</span></li>
          <li><b>DUPR</b><span>track your progress</span></li>
        </ul>
      </div>
    </div>
  </div>
</section>

<section>
  <div class="wrap">
    <div class="section-head">
      <p class="kicker">Programs</p>
      <h2>Find the right way to train</h2>
      <p class="muted">Start with a private lesson, sharpen up in a drill session, or save with a Lotus Pass.</p>
    </div>
    <div class="grid three">
      <article class="card"><span class="tag">Most popular</span><h3>Private lesson</h3><p>One coach, one player. We find the shots that cost you points and fix them.</p>{PRICE}</article>
      <article class="card"><h3>Drill session</h3><p>Train with a small group: lots of reps, live-ball drills and game situations.</p>{PRICE}</article>
      <article class="card"><h3>Lotus Pass</h3><p>A pack of sessions at a better rate. Use it for lessons or drill sessions.</p>{PRICE}</article>
    </div>
    <p style="margin-top:20px"><a class="btn ghost" href="/programs/">Compare programs</a></p>
  </div>
</section>

<section>
  <div class="wrap">
    <div class="section-head">
      <p class="kicker">How it works</p>
      <h2>From first message to <em>first rally</em></h2>
    </div>
    <ol class="steps grid three">
      <li><h3>Choose a program</h3><p>Pick a private lesson, a drill session or a Lotus Pass. Not sure? Ask us.</p></li>
      <li><h3>Book a time</h3><p>Tap Book a session and tell us when you're free. We'll confirm your spot.</p></li>
      <li><h3>Play and improve</h3><p>Get focused coaching, then keep building with drills and match play.</p></li>
    </ol>
  </div>
</section>

<section>
  <div class="wrap split">
    <div>
      <p class="kicker">About Lotus</p>
      <h2>A Toronto community built around <em>getting better</em></h2>
      <p class="muted">Lotus Pickleball Academy brings players together to train, compete and have fun. Whether you're picking up a paddle for the first time or chasing a higher DUPR, we'll meet you where you are.</p>
      <a class="btn ghost" href="/about/">Meet the academy</a>
    </div>
    <div class="panel">
      <ul class="values">
        <li><b>Clear feedback</b><span>Simple, specific fixes you can use in your next game.</span></li>
        <li><b>Real reps</b><span>More balls hit, less standing around.</span></li>
        <li><b>A plan</b><span>Know what to work on next, and see your progress.</span></li>
      </ul>
    </div>
  </div>
</section>

<section>
  <div class="wrap">
    <div class="band">
      <h2>Ready to play better?</h2>
      <p>Send us a message with what you'd like to work on and when you're free. We'll take it from there.</p>
      <div class="ctas">{book("Book a session", "btn gold")}<a class="btn ghost" href="/schedule/">Read the FAQ</a></div>
    </div>
  </div>
</section>''', f'<script type="application/ld+json">{json.dumps(org)}</script>\n')

# ---------------------------------------------------------------- Programs
def prog(title, text, ticks, tag=""):
    t = f'<span class="tag">{tag}</span>' if tag else ""
    lis = "".join(f"<li>{x}</li>" for x in ticks)
    return f'<article class="card">{t}<h3>{title}</h3><p>{text}</p><ul class="ticks">{lis}</ul>{PRICE}{book("Book", "btn sm")}</article>'
page("/programs/", "Programs & pricing",
     "Private pickleball lessons, drill sessions, Lotus Passes and match play in Toronto. See what each program includes.",
f'''<section class="page-head">
  <div class="wrap">
    <p class="kicker">Programs &amp; pricing</p>
    <h1>Train the way that <em>suits you</em></h1>
    <p class="lede">Every program is coached by Lotus and works for any level. Not sure where to start? Book a private lesson and we'll point you in the right direction.</p>
  </div>
</section>
<section style="padding-top:12px">
  <div class="wrap">
    <h2 class="sr-only">Our programs</h2>
    <div class="grid two">
      {prog("Private lesson", "One coach, one player, all the attention on your game.", ["New players learning the basics", "Fixing a specific shot (serve, return, dinks, third shot)", "Players getting ready for rated play"], "Most popular")}
      {prog("Drill session", "A small group, one coach, and plenty of reps.", ["Building consistency under pressure", "Practising patterns you'll use in games", "Training with players at a similar level"])}
      {prog("Lotus Pass", "A pack of sessions at a better rate than booking one at a time.", ["Use it for private lessons or drill sessions", "Players who train regularly", "Gifting someone their first lessons"])}
      {prog("Rank Play &amp; Social Play", "Organised match play to put your training into games.", ["Rank Play: competitive, DUPR-rated matches", "Social Play: relaxed games and meeting new players", "Testing what you've worked on in lessons"])}
    </div>
    <p class="note" style="margin-top:20px">Prices are being finalised. Message us for current rates and availability.</p>
  </div>
</section>
<section>
  <div class="wrap">
    <div class="band">
      <h2>Not sure which to pick?</h2>
      <p>Tell us your level and what you want to improve. We'll recommend a program.</p>
      <div class="ctas">{book("Ask us", "btn gold")}</div>
    </div>
  </div>
</section>''')

# ---------------------------------------------------------------- About
page("/about/", "About & coaches",
     "Lotus Pickleball Academy is a Toronto pickleball community built around coaching, drill sessions and match play for every level.",
f'''<section class="page-head">
  <div class="wrap">
    <p class="kicker">About &amp; coaches</p>
    <h1>Pickleball, coached <em>with care</em></h1>
    <p class="lede">Lotus Pickleball Academy is a Toronto pickleball community built around coaching. We run private lessons, drill sessions and match play for players at every level, from first-timers to competitive players chasing a higher DUPR.</p>
  </div>
</section>
<section style="padding-top:12px">
  <div class="wrap split">
    <div>
      <h2>How we coach</h2>
      <p class="muted">Good coaching should make the game feel simpler, not more complicated. We keep feedback clear, keep the balls coming, and make sure you leave every session knowing what to work on next.</p>
      <p class="muted">Off the court, Lotus is a community. We run Rank Play and Social Play sessions and challenges like our October Lotus Challenge, so there's always a reason to keep playing.</p>
    </div>
    <div class="panel">
      <ul class="values">
        <li><b>Clear feedback</b><span>Simple, specific fixes you can use in your next game.</span></li>
        <li><b>Real reps</b><span>More balls hit, less standing around.</span></li>
        <li><b>A plan</b><span>Know what to work on next, and see your progress.</span></li>
        <li><b>Community</b><span>Players who push each other and have fun doing it.</span></li>
      </ul>
    </div>
  </div>
</section>
<section>
  <div class="wrap">
    <div class="section-head">
      <p class="kicker">Coaches</p>
      <h2>Meet the coaches</h2>
    </div>
    <!-- Coach profiles: copy this card once per coach (name, role, short bio, photo). -->
    <div class="grid two">
      <article class="card coach"><div class="avatar"><img src="/assets/logo-160.webp" alt="" width="160" height="124"></div><div><h3>Coach profiles coming soon</h3><p class="role">Lotus Pickleball Academy</p><p>We're putting together bios and photos of the coaching team. In the meantime, say hi on Instagram.</p></div></article>
    </div>
  </div>
</section>
<section>
  <div class="wrap">
    <div class="band">
      <h2>Come play with us</h2>
      <p>Book a session, or send us a message with any questions.</p>
      <div class="ctas">{book("Book a session", "btn gold")}<a class="btn ghost" href="{IG}" target="_blank" rel="noopener">Follow on Instagram</a></div>
    </div>
  </div>
</section>''')

# ---------------------------------------------------------------- Schedule & FAQ
faq = [
 ("I'm new to pickleball. Can I join?", "Yes. All of our programs work for new players. A private lesson is the quickest way to learn the basics, then drill sessions help you build consistency."),
 ("How do I book?", f"Tap <b>Book a session</b> and send us a message with what you'd like (lesson, drill session or Lotus Pass) and the days and times that work for you. We'll confirm your spot."),
 ("Where and when are sessions?", f"Sessions run in Toronto. We confirm the court and time when you book. For upcoming sessions and openings, follow us on <a href='{IG}' target='_blank' rel='noopener'>Instagram</a>."),
 ("What should I bring?", "Court shoes, water and a paddle if you have one. If you don't have a paddle yet, let us know when you book."),
 ("Do I need a DUPR rating?", "Not for lessons or drill sessions. Rank Play matches are DUPR-rated, so you'll need a DUPR account to join those. We're happy to help you set one up."),
 ("What is a Lotus Pass?", "A pack of sessions at a better rate than booking one at a time. You can use it for private lessons or drill sessions."),
 ("Can I book with friends?", "Yes. Tell us who you're coming with when you book and we'll find a session that fits your group."),
 ("How much does it cost?", "Prices are being finalised. Message us for current rates."),
]
faq_html = "".join(f'<details><summary>{q}</summary><div><p>{a}</p></div></details>' for q, a in faq)
faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
  {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}
page("/schedule/", "Schedule & FAQ",
     "Where and when Lotus Pickleball Academy sessions run in Toronto, how to book, and answers to common questions.",
f'''<section class="page-head">
  <div class="wrap">
    <p class="kicker">Schedule &amp; FAQ</p>
    <h1>When, where and <em>how it works</em></h1>
    <p class="lede">Sessions run in Toronto. Book a time that works for you and we'll confirm the court and details.</p>
  </div>
</section>
<section style="padding-top:12px">
  <div class="wrap">
    <h2 class="sr-only">Where, when and how to book</h2>
    <div class="grid three">
      <article class="card"><h3>Where</h3><p>Courts in Toronto, Ontario. We confirm the location when you book.</p></article>
      <article class="card"><h3>When</h3><p>Lessons are booked around your schedule. Drill sessions and match play are announced on Instagram.</p><p><a href="{IG}" target="_blank" rel="noopener">See upcoming sessions</a></p></article>
      <article class="card"><h3>Book</h3><p>Tell us what you'd like and when you're free.</p>{book("Book a session", "btn sm")}</article>
    </div>
  </div>
</section>
<section>
  <div class="wrap">
    <div class="section-head">
      <p class="kicker">FAQ</p>
      <h2>Common questions</h2>
    </div>
    <div class="faq">{faq_html}</div>
  </div>
</section>
<section>
  <div class="wrap">
    <div class="band">
      <h2>Still have a question?</h2>
      <p>Send us a message and we'll get back to you.</p>
      <div class="ctas">{book("Message us", "btn gold")}</div>
    </div>
  </div>
</section>''', f'<script type="application/ld+json">{json.dumps(faq_ld)}</script>\n')

# ---------------------------------------------------------------- 404
page("/404.html", "Page not found", "This page doesn't exist.",
f'''<section class="page-head">
  <div class="wrap center" style="text-align:center">
    <picture><source srcset="/assets/logo-480.webp" type="image/webp"><img src="/assets/logo-480.png" alt="" width="480" height="371" style="width:140px;margin:0 auto 16px"></picture>
    <h1>Out of bounds</h1>
    <p class="lede" style="margin:0 auto 24px">We couldn't find that page.</p>
    <div class="ctas" style="justify-content:center"><a class="btn" href="/">Go to the home page</a></div>
  </div>
</section>''')
print("ok")
