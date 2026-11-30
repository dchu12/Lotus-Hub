# Writes the site's HTML pages (shared header and footer in page()).
# Edit the text here, then run:  python3 academy/build_pages.py
import os, json

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "site")  # what gets published
SITE = "https://www.lotuspickleballacademy.com"
DM = "https://ig.me/m/lotuspickleballacademy_to"
IG = "https://www.instagram.com/lotuspickleballacademy_to/"
V = "2"  # bump after changing site.css or site.js so browsers fetch the new files

PRIMARY = [("/lessons/", "Lessons"), ("/socials/", "Socials"), ("/events/", "Events"), ("/about/", "About"), ("/contact/", "Contact")]
ORGS = [("/corporate/", "Corporate team building"), ("/partnerships/", "Partnerships")]

# Gold line-art icons (24×24, stroke = currentColor)
def svg(paths):
    return f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{paths}</svg>'
ICON = {
    "learn": svg('<path d="M9.5 3.5a6 6 0 0 1 6 6c0 3.6-2.7 6-6 6s-6-2.4-6-6a6 6 0 0 1 6-6Z"/><path d="m13.8 13.8 6.2 6.2"/><circle cx="19" cy="5" r="1.6"/>'),
    "play": svg('<circle cx="8" cy="7" r="3"/><circle cx="16.5" cy="8" r="2.5"/><path d="M2.5 20c.6-3.4 2.8-5.5 5.5-5.5s4.9 2.1 5.5 5.5"/><path d="M14.5 14.6c.6-.2 1.3-.3 2-.3 2.4 0 4.3 1.8 4.9 4.7"/>'),
    "experience": svg('<path d="M12 2v2"/><path d="M9 4h6"/><path d="M7 8.5C7 6 9.2 4 12 4s5 2 5 4.5v6C17 17 14.8 19 12 19s-5-2-5-4.5Z"/><path d="M7.5 9.5h9M7.5 13.5h9"/><path d="M10 19v1.5h4V19"/><path d="M12 20.5V22"/>'),
    "first": svg('<circle cx="12" cy="12" r="7.5"/><circle cx="9.5" cy="9.5" r=".9"/><circle cx="14.5" cy="9.5" r=".9"/><circle cx="12" cy="13" r=".9"/><circle cx="9" cy="14.5" r=".9"/><circle cx="15" cy="14.5" r=".9"/>'),
    "private": svg('<circle cx="12" cy="7" r="3.2"/><path d="M5.5 20.5c.8-3.7 3.4-6 6.5-6s5.7 2.3 6.5 6"/>'),
    "group": svg('<circle cx="7" cy="8" r="2.5"/><circle cx="17" cy="8" r="2.5"/><circle cx="12" cy="6.5" r="2.8"/><path d="M3 19c.5-2.8 2-4.5 4-4.5M21 19c-.5-2.8-2-4.5-4-4.5"/><path d="M7.5 20c.6-3.3 2.4-5.3 4.5-5.3s3.9 2 4.5 5.3"/>'),
    "develop": svg('<path d="M4 20h16"/><path d="M6 20v-5M11 20v-9M16 20V6"/><path d="m14 7 2-2.5L18 7"/>'),
    "drill": svg('<circle cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="4.8"/><circle cx="12" cy="12" r="1.2"/>'),
    "social": svg('<path d="M4 6.5A2.5 2.5 0 0 1 6.5 4h11A2.5 2.5 0 0 1 20 6.5v7a2.5 2.5 0 0 1-2.5 2.5H11l-4.5 4v-4h0A2.5 2.5 0 0 1 4 13.5Z"/><path d="M8.5 10h.01M12 10h.01M15.5 10h.01"/>'),
    "ranked": svg('<path d="M8 4h8v4.5a4 4 0 0 1-8 0Z"/><path d="M8 5.5H5.5a2.5 2.5 0 0 0 2.6 3.5M16 5.5h2.5a2.5 2.5 0 0 1-2.6 3.5"/><path d="M12 12.5V16"/><path d="M9 20h6l-.8-4H9.8Z"/>'),
    "challenge": svg('<path d="M12 3.5 14.4 8l5 .7-3.6 3.5.9 5-4.7-2.4-4.7 2.4.9-5L4.6 8.7l5-.7Z"/>'),
    "gather": svg('<path d="M5 10h14l-1.2 8.2a2 2 0 0 1-2 1.8H8.2a2 2 0 0 1-2-1.8Z"/><path d="M8 10V8.5a4 4 0 0 1 8 0V10"/><path d="M9.5 14h5"/>'),
    "music": svg('<path d="M9 18V5.5l10-2V16"/><circle cx="6.5" cy="18" r="2.5"/><circle cx="16.5" cy="16" r="2.5"/>'),
    "lantern": svg('<path d="M12 2v2"/><path d="M9 4h6"/><path d="M7 8.5C7 6 9.2 4 12 4s5 2 5 4.5v6C17 17 14.8 19 12 19s-5-2-5-4.5Z"/><path d="M7.5 9.5h9M7.5 13.5h9"/><path d="M10 19v1.5h4V19"/><path d="M12 20.5V22"/>'),
    "bowl": svg('<path d="M3.5 11h17a8.5 8.5 0 0 1-17 0Z"/><path d="M9 19.5h6"/><path d="M14 3 9 10M18 4l-6 6"/>'),
    "spark": svg('<path d="M12 3v4M12 17v4M3 12h4M17 12h4"/><path d="m6 6 2.5 2.5M15.5 15.5 18 18M18 6l-2.5 2.5M8.5 15.5 6 18"/>'),
    "corporate": svg('<rect x="4" y="3.5" width="11" height="17" rx="1"/><path d="M15 9h4a1 1 0 0 1 1 1v10.5"/><path d="M7.5 7h4M7.5 10.5h4M7.5 14h4"/><path d="M3 20.5h18"/>'),
    "partner": svg('<path d="m3 12 4-4 3 1 2.5-1.5L17 8l4 4"/><path d="m7 8-1 7 3.5 3.5a1.4 1.4 0 0 0 2-2"/><path d="m11 18 1 1a1.4 1.4 0 0 0 2-2l-1-1"/><path d="m14 17 .5.5a1.4 1.4 0 0 0 2-2L13 12"/><path d="m17 8 1 7-1.5 1.5"/>'),
    "pin": svg('<path d="M12 21s-6.5-6-6.5-11a6.5 6.5 0 0 1 13 0c0 5-6.5 11-6.5 11Z"/><circle cx="12" cy="10" r="2.3"/>'),
    "chat": svg('<path d="M4 6.5A2.5 2.5 0 0 1 6.5 4h11A2.5 2.5 0 0 1 20 6.5v7a2.5 2.5 0 0 1-2.5 2.5H11l-4.5 4v-4h0A2.5 2.5 0 0 1 4 13.5Z"/>'),
    "camera": svg('<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.3" cy="6.7" r=".9"/>'),
}
def icon(name, cls="icon"):
    return f'<span class="{cls}">{ICON[name]}</span>'

def cta(label, kind, cls="btn"):
    return f'<a class="{cls}" href="{DM}" data-cta="{kind}" target="_blank" rel="noopener">{label}</a>'

def head_block(kicker, title, lede):
    return f'''<section class="page-head">
  <div class="wrap">
    <p class="kicker">{kicker}</p>
    <hr class="rule">
    <h1>{title}</h1>
    <p class="lede">{lede}</p>
  </div>
</section>'''

def band(title, text, buttons):
    return f'''<section>
  <div class="wrap">
    <div class="band">
      <h2>{title}</h2>
      <p>{text}</p>
      <div class="ctas">{buttons}</div>
    </div>
  </div>
</section>'''

def card(ic, title, text, extra="", tag="", anchor=""):
    t = f'<span class="tag">{tag}</span>' if tag else ""
    i = f' id="{anchor}"' if anchor else ""
    return f'<article class="card"{i}>{t}{icon(ic)}<h3>{title}</h3><p>{text}</p>{extra}</article>'

def ticks(items):
    return '<ul class="ticks">' + "".join(f"<li>{x}</li>" for x in items) + "</ul>"

def faq(items):
    return '<div class="faq">' + "".join(f"<details><summary>{q}</summary><div><p>{a}</p></div></details>" for q, a in items) + "</div>"

def faq_ld(items):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in items]}

def ld(obj):
    return f'<script type="application/ld+json">{json.dumps(obj)}</script>\n'

PRICE = '<p class="price">Pricing coming soon</p>'

def page(path, title, desc, body, extra_head=""):
    cur = ' aria-current="page"'
    links = "".join(f'<a href="{h}"{cur if h == path else ""}>{t}</a>' for h, t in PRIMARY)
    more = '<span class="nav-label">For organisations</span>' + "".join(f'<a class="nav-more" href="{h}"{cur if h == path else ""}>{t}</a>' for h, t in ORGS)
    full_title = title if path == "/" else f"{title} · Lotus Pickleball Academy"
    foot = lambda items: "".join(f'<li><a href="{h}">{t}</a></li>' for h, t in items)
    html = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{full_title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{SITE}{path}">
<meta name="theme-color" content="#fff5e1">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Lotus Pickleball Academy">
<meta property="og:title" content="{full_title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{SITE}{path}">
<meta property="og:image" content="{SITE}/assets/og-image.jpg?v={V}">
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
    <nav class="nav" id="site-nav" aria-label="Main">{links}{more}{cta("Book a lesson", "lesson", "btn")}</nav>
    {cta("Book a lesson", "lesson", "btn sm head-book")}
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
        <p class="muted">Where pickleball meets culture &amp; community. Toronto, Ontario.</p>
        <p><a href="{IG}" target="_blank" rel="noopener">Instagram @lotuspickleballacademy_to</a></p>
      </div>
      <div>
        <h2>Learn · Play · Experience</h2>
        <ul>{foot(PRIMARY[:3])}<li><a href="/lessons/#first-rally">First Rally</a></li></ul>
      </div>
      <div>
        <h2>Lotus</h2>
        <ul>{foot([("/about/", "About Lotus")] + ORGS + [("/contact/", "Contact")])}</ul>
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

# ================================================================= Home
org = {"@context": "https://schema.org", "@type": "SportsOrganization", "name": "Lotus Pickleball Academy",
       "url": SITE + "/", "logo": SITE + "/assets/logo-480.png", "sport": "Pickleball",
       "slogan": "Where pickleball meets culture & community",
       "description": "A Toronto pickleball community: lessons, social and ranked play, and signature cultural events.",
       "areaServed": "Toronto, Ontario", "sameAs": [IG]}
page("/", "Lotus Pickleball Academy · Where pickleball meets culture & community",
     "Pickleball lessons, socials and cultural events in Toronto. Learn the game, find your people and celebrate together. Everyone's welcome.",
f'''<section class="hero">
  <div class="wrap">
    <div class="hero-card">
      <picture class="hero-logo"><source srcset="/assets/logo-480.webp" type="image/webp"><img src="/assets/logo-480.png" alt="Lotus Pickleball Academy logo: a red lotus holding a yellow pickleball" width="480" height="371"></picture>
      <div>
        <p class="kicker">Toronto · Pickleball, culture &amp; community</p>
        <h1>Where pickleball meets <em>culture &amp; community.</em></h1>
        <p class="lede">Learn the game, find your people and celebrate together, on and off the court. Everyone's welcome, whatever your age, background or level.</p>
        <div class="ctas"><a class="btn" href="/lessons/#first-rally">Find your First Rally</a><a class="btn ghost" href="/socials/">Join a social</a></div>
      </div>
    </div>
  </div>
</section>

<section>
  <div class="wrap">
    <div class="section-head center" style="text-align:center">
      <p class="kicker">Three ways to Lotus</p>
      <hr class="rule">
      <h2>Learn. Play. <em>Experience.</em></h2>
    </div>
    <div class="grid three pillars">
      <article class="card">{icon("learn")}<p class="label">Learn</p><h3>Lotus Academy</h3><p>From your very first rally to sharper strategy: private and group lessons, drilling and player development.</p><a class="more" href="/lessons/">Book a lesson</a></article>
      <article class="card">{icon("play")}<p class="label">Play</p><h3>Lotus Community</h3><p>Social Play, Ranked Play and community challenges. Show up, play, and leave with new friends.</p><a class="more" href="/socials/">Join a social</a></article>
      <article class="card">{icon("experience")}<p class="label">Experience</p><h3>Lotus Experiences</h3><p>Signature events that mix pickleball with music, food and culture. Bring friends who've never played.</p><a class="more" href="/events/">Explore upcoming events</a></article>
    </div>
  </div>
</section>

<section class="deep">
  <div class="wrap">
    <div class="section-head">
      <p class="kicker">Lotus Experiences</p>
      <hr class="rule">
      <h2>Pickleball, <em>but make it a celebration</em></h2>
      <p class="muted">Our signature events bring together players, music, food and culture. No experience needed.</p>
    </div>
    <div class="grid three">
      {card("music", "Purple Rally", "A K-pop-inspired pickleball party with music, karaoke and culture.")}
      {card("lantern", "Lunar Rally", "Celebrate Lunar New Year on the court, with friends old and new.")}
      {card("bowl", "Ramen Cup", "A themed competitive tournament with a delicious twist.")}
    </div>
    <div class="ctas" style="margin-top:24px"><a class="btn gold" href="/events/">Explore upcoming events</a></div>
  </div>
</section>

<section>
  <div class="wrap split">
    <div>
      <p class="kicker">New to pickleball?</p>
      <hr class="rule">
      <h2>Start with <em>First Rally</em></h2>
      <p class="muted">Never held a paddle? First Rally is a relaxed introduction to pickleball. You'll learn the basics, play real points, and meet people starting out just like you.</p>
      <div class="ctas"><a class="btn" href="/lessons/#first-rally">Find your First Rally</a></div>
    </div>
    <div class="panel">
      <ul class="values">
        <li><b>No experience needed</b><span>We start from the very first serve.</span></li>
        <li><b>Learn by playing</b><span>Short instruction, lots of rallies.</span></li>
        <li><b>Leave with a crew</b><span>Meet other new players and keep playing together at our socials.</span></li>
      </ul>
    </div>
  </div>
</section>

<section>
  <div class="wrap">
    <div class="band">
      <h2>Join our community</h2>
      <p>Follow along for upcoming socials, events and openings, and come say hi.</p>
      <div class="ctas"><a class="btn gold" href="{IG}" target="_blank" rel="noopener">Follow on Instagram</a>{cta("Send us a message", "social", "btn ghost")}</div>
    </div>
  </div>
</section>

<section style="padding-top:8px">
  <div class="wrap">
    <div class="section-head">
      <p class="kicker">For organisations</p>
      <hr class="rule">
    </div>
    <div class="grid two org">
      <article class="card">{icon("corporate", "icon light")}<div><h3>Corporate team building</h3><p>Pickleball experiences that bring colleagues together.</p><a href="/corporate/">Plan a corporate event</a></div></article>
      <article class="card">{icon("partner", "icon light")}<div><h3>Partnerships</h3><p>Sponsorships, activations and co-branded experiences.</p><a href="/partnerships/">Partner with Lotus</a></div></article>
    </div>
  </div>
</section>''', ld(org))

# ================================================================= Lessons
lesson_faq = [
 ("I've never played. Where do I start?", "First Rally. It's made for people who have never played, and it's the easiest way to try pickleball and meet other new players."),
 ("Which lesson is right for me?", "Private lessons give you one-on-one attention. Group lessons are great with friends or players at a similar level. Player Development and Drilling Sessions are for players who want to keep improving. Not sure? Send us a message and we'll recommend one."),
 ("What should I bring?", "Court shoes, water and a paddle if you have one. If you don't have a paddle yet, let us know when you book."),
 ("Do I need a DUPR rating?", "No. DUPR only matters for Ranked Play. Lessons are open to everyone."),
 ("How much do lessons cost?", "Prices are being finalised. Message us for current rates."),
]
page("/lessons/", "Lessons",
     "Pickleball lessons in Toronto for every level: First Rally for first-timers, private and group lessons, player development and drilling sessions.",
head_block("Lotus Academy · Learn", "Learn pickleball, <em>your way</em>",
           "From your very first rally to sharper strategy, our coaching meets you where you are, in a supportive and welcoming environment.") + f'''
<section style="padding-top:12px">
  <div class="wrap">
    <h2 class="sr-only">Lessons and programs</h2>
    <div class="grid two">
      {card("first", "First Rally", "An introduction to pickleball for people who have never played. Learn the basics, play real points and meet other new players.", ticks(["No experience or equipment needed", "Learn the rules, the serve and scoring", "The best first step into the Lotus community"]) + PRICE + cta("Find your First Rally", "lesson", "btn sm"), "Start here", "first-rally")}
      {card("private", "Private Lessons", "Personalised one-on-one coaching focused entirely on your game.", ticks(["Work on the shots that matter to you", "Coaching at your pace", "Great for every level"]) + PRICE + cta("Book a lesson", "lesson", "btn sm"))}
      {card("group", "Group Lessons", "Structured coaching for small groups of similar skill levels.", ticks(["Learn with friends or other players at your level", "Coaching and lots of play", "A fun, social way to improve"]) + PRICE + cta("Book a group lesson", "lesson", "btn sm"))}
      {card("develop", "Player Development", "Progressive training programs to build your technique, consistency and game strategy.", ticks(["A plan that builds week to week", "Technique, consistency and strategy", "For players ready to level up"]) + PRICE + cta("Ask about programs", "lesson", "btn sm"))}
      {card("drill", "Drilling Sessions", "Focused practice sessions targeting specific pickleball skills.", ticks(["High-rep practice on one skill at a time", "Dinks, drives, drops, resets and more", "Turn practice into habits you use in games"]) + PRICE + cta("Book a drilling session", "lesson", "btn sm"))}
    </div>
    <p class="note" style="margin-top:20px">Prices are being finalised. Message us for current rates and availability.</p>
  </div>
</section>
<section>
  <div class="wrap">
    <div class="section-head"><p class="kicker">Questions</p><hr class="rule"><h2>Lesson FAQ</h2></div>
    {faq(lesson_faq)}
  </div>
</section>
''' + band("Not sure where to start?", "Tell us your level and what you'd like to work on. We'll point you to the right lesson.", cta("Book a lesson", "lesson", "btn gold") + '<a class="btn ghost" href="/socials/">Or join a social</a>'),
ld(faq_ld(lesson_faq)))

# ================================================================= Socials
page("/socials/", "Socials",
     "Social Play, Ranked Play, community challenges and gatherings in Toronto. Play regularly, meet new people and belong.",
head_block("Lotus Community · Play &amp; connect", "Come for the games, <em>stay for the people</em>",
           "Regular ways to play, meet new people and be part of something. Whether you want friendly games or real competition, there's a spot for you.") + f'''
<section style="padding-top:12px">
  <div class="wrap">
    <h2 class="sr-only">Ways to play</h2>
    <div class="grid two">
      {card("social", "Social Play", "Friendly recreational pickleball. Rotate partners, play lots of games and make new friends.", ticks(["Relaxed and welcoming", "Great after a First Rally", "Come solo or bring friends"]) + cta("Join a social", "social", "btn sm"))}
      {card("ranked", "Ranked Play", "Structured competitive games for players who want more of a challenge.", ticks(["Competitive, organised matches", "Players of similar levels", "Matches can count toward your DUPR rating"]) + cta("Join Ranked Play", "social", "btn sm"))}
      {card("challenge", "Community Challenges", "Participation-based challenges with rewards and friendly competition, like our October Lotus Challenge.", ticks(["Earn points for showing up and playing", "Rewards and prizes", "A fun reason to keep playing"]) + cta("Get notified", "social", "btn sm"))}
      {card("gather", "Community Gatherings", "Ways to connect with other players, on and off the court.", ticks(["Meet the Lotus community", "Food, drinks and good company", "Everyone's welcome"]) + cta("Get notified", "social", "btn sm"))}
    </div>
    <p class="note" style="margin-top:20px">Upcoming socials are announced on <a href="{IG}" target="_blank" rel="noopener">Instagram</a>. Follow along so you don't miss one.</p>
  </div>
</section>
''' + band("Find your people", "New to pickleball? Start with First Rally, then join a social with the friends you've made.", cta("Join a social", "social", "btn gold") + '<a class="btn ghost" href="/lessons/#first-rally">Find your First Rally</a>'))

# ================================================================= Events
page("/events/", "Events",
     "Lotus Experiences: Purple Rally, Lunar Rally, Ramen Cup and more. Signature Toronto pickleball events that mix sport, music, food and culture.",
head_block("Lotus Experiences · Celebrate", "Events you'll <em>talk about after</em>",
           "Our signature events combine pickleball with culture, music, food and entertainment. Bring friends who've never played, because everyone's welcome.") + f'''
<section style="padding-top:12px">
  <div class="wrap">
    <h2 class="sr-only">Signature events</h2>
    <div class="grid two">
      {card("music", "Purple Rally", "A K-pop-inspired pickleball party combining pickleball, music, karaoke and cultural experiences.", '<p class="when">Date to be announced</p>' + cta("Get notified", "event", "btn sm"))}
      {card("lantern", "Lunar Rally", "A Lunar New Year-themed pickleball celebration. Ring in the new year on the court.", '<p class="when">Date to be announced</p>' + cta("Get notified", "event", "btn sm"))}
      {card("bowl", "Ramen Cup", "A themed competitive pickleball tournament.", '<p class="when">Date to be announced</p>' + cta("Get notified", "event", "btn sm"))}
      {card("spark", "Special Events", "Seasonal celebrations, tournaments and collaborations with partners we love.", '<p class="when">Announced on Instagram</p>' + f'<a class="btn sm ghost" href="{IG}" target="_blank" rel="noopener">Follow for updates</a>')}
    </div>
  </div>
</section>
<section style="padding-top:0">
  <div class="wrap">
    <div class="grid two org">
      <article class="card">{icon("corporate", "icon light")}<div><h3>Want a private event?</h3><p>We create custom pickleball experiences for teams and groups.</p><a href="/corporate/">Plan a corporate event</a></div></article>
      <article class="card">{icon("partner", "icon light")}<div><h3>Bring your brand to an event</h3><p>Sponsor or co-host a Lotus Experience.</p><a href="/partnerships/">Partner with Lotus</a></div></article>
    </div>
  </div>
</section>
''' + band("Be first to know", "Event dates are announced on Instagram first. Follow us, or message us to get a heads-up.", f'<a class="btn gold" href="{IG}" target="_blank" rel="noopener">Follow on Instagram</a>' + cta("Get notified", "event", "btn ghost")))

# ================================================================= Corporate
page("/corporate/", "Corporate team building",
     "Pickleball team-building, employee wellness and private group experiences in Toronto, customised for your organisation.",
head_block("Lotus Corporate · Team building", "Bring your team <em>together</em>",
           "Pickleball is easy to learn, fun to play and naturally social. That makes it a great way to bring colleagues together. We plan the experience, you enjoy it.") + f'''
<section style="padding-top:12px">
  <div class="wrap">
    <h2 class="sr-only">What we offer</h2>
    <div class="grid three">
      {card("group", "Team-building events", "Friendly competition and coached play that gets everyone involved, whatever their level.")}
      {card("develop", "Employee wellness", "Active, social sessions that support your team's wellbeing.")}
      {card("gather", "Private group experiences", "Celebrations, offsites and outings for your group.")}
      {card("chat", "Networking events", "Pickleball as an icebreaker for clients, partners and communities.")}
      {card("spark", "Custom experiences", "Themed events built around your organisation and your goals.")}
    </div>
  </div>
</section>
<section>
  <div class="wrap">
    <div class="section-head"><p class="kicker">How it works</p><hr class="rule"><h2>Simple from <em>start to finish</em></h2></div>
    <ol class="steps grid three">
      <li><h3>Tell us about your group</h3><p>Group size, goals, dates and anything special you have in mind.</p></li>
      <li><h3>We design the experience</h3><p>We plan the format, coaching and extras to suit your team.</p></li>
      <li><h3>Your team plays</h3><p>Show up and have fun. No experience needed.</p></li>
    </ol>
  </div>
</section>
''' + band("Plan a corporate event", "Send us a message with your group size and preferred dates. We'll come back with ideas.", cta("Plan a corporate event", "corporate", "btn gold")))

# ================================================================= Partnerships
page("/partnerships/", "Partnerships",
     "Partner with Lotus Pickleball Academy: event sponsorships, brand activations, venue partnerships and co-branded experiences in Toronto.",
head_block("Lotus Partnerships · Collaborate", "Let's create <em>something together</em>",
           "We collaborate with businesses, pickleball facilities, community organisations, cultural groups and brands that share our values.") + f'''
<section style="padding-top:12px">
  <div class="wrap">
    <h2 class="sr-only">Partnership opportunities</h2>
    <div class="grid three">
      {card("experience", "Event sponsorships", "Support our signature events and reach an engaged community.")}
      {card("spark", "Brand activations", "Bring your brand to life on and around the court.")}
      {card("pin", "Venue partnerships", "Host Lotus lessons, socials and events at your facility.")}
      {card("play", "Community collaborations", "Team up with us on programs that bring people together.")}
      {card("learn", "Product partnerships", "Get your products into the hands of active, curious players.")}
      {card("partner", "Co-branded experiences", "Create a one-of-a-kind event together.")}
    </div>
  </div>
</section>
<section>
  <div class="wrap split">
    <div>
      <p class="kicker">Why Lotus</p>
      <hr class="rule">
      <h2>A community people <em>want to belong to</em></h2>
      <p class="muted">Lotus sits where sport, culture and community meet. Our audience includes young professionals, people new to pickleball, players at every level and people interested in Asian culture and cultural experiences.</p>
    </div>
    <div class="panel">
      <ul class="values">
        <li><b>Engaged community</b><span>Players who show up, week after week.</span></li>
        <li><b>Culturally distinctive</b><span>Events like Purple Rally and Lunar Rally that people remember and share.</span></li>
        <li><b>Beyond pickleball</b><span>Our events attract people who've never played.</span></li>
      </ul>
    </div>
  </div>
</section>
''' + band("Partner with Lotus", "Tell us about your organisation and what you'd like to create. We'd love to hear from you.", cta("Partner with Lotus", "partner", "btn gold")))

# ================================================================= About
page("/about/", "About Lotus",
     "Lotus Pickleball Academy is a Toronto pickleball community where sport, culture and community meet. Our vision, mission and story.",
head_block("About Lotus", "More than a <em>pickleball academy</em>",
           "Lotus Pickleball Academy is a Toronto-based pickleball community that brings people together through sport, culture and community. We create meaningful experiences on and off the court, and we welcome everyone.") + f'''
<section style="padding-top:12px">
  <h2 class="sr-only">Vision and mission</h2>
  <div class="wrap grid two">
    <article class="card"><p class="kicker">Our vision</p><h3>A community-driven pickleball brand</h3><p>To become a leading community-driven pickleball brand that brings people together through sport, culture and meaningful experiences.</p></article>
    <article class="card"><p class="kicker">Our mission</p><h3>Learn, play, connect, belong</h3><p>To create a welcoming environment where people can learn, play, connect and belong through pickleball.</p></article>
  </div>
</section>
<section class="deep">
  <div class="wrap">
    <div class="section-head"><p class="kicker">What we stand for</p><hr class="rule"><h2>Sport. Culture. <em>Community.</em></h2></div>
    <div class="grid three">
      {card("learn", "Sport", "Coaching, player development and competition for every level.")}
      {card("lantern", "Culture", "Cultural celebrations, creative storytelling and entertainment.")}
      {card("play", "Community", "Friendships, meaningful connections and a place to belong.")}
    </div>
  </div>
</section>
<section>
  <div class="wrap split">
    <div>
      <p class="kicker">Meet the crew</p>
      <hr class="rule">
      <h2>Say hi to <em>Durian Danny</em> &amp; <em>Lumpia Lou</em></h2>
      <p class="muted">Every community needs its characters. Durian Danny and Lumpia Lou bring the playful side of Lotus to life. Keep an eye out for them at our events and on our Instagram.</p>
    </div>
    <div class="panel">
      <ul class="values">
        <li><b>Welcoming</b><span>People of every background, age and level.</span></li>
        <li><b>Playful</b><span>Serious about fun, on and off the court.</span></li>
        <li><b>Authentic</b><span>Inspired by Asian culture, open to everyone.</span></li>
      </ul>
    </div>
  </div>
</section>
<section>
  <div class="wrap">
    <div class="section-head"><p class="kicker">Coaches</p><hr class="rule"><h2>Meet the coaches</h2></div>
    <!-- Coach profiles: copy this card once per coach (name, role, short bio, photo). -->
    <div class="grid two">
      <article class="card coach"><div class="avatar"><img src="/assets/logo-160.webp" alt="" width="160" height="124"></div><div><h3>Coach profiles coming soon</h3><p class="role">Lotus Academy</p><p>We're putting together bios and photos of the coaching team. In the meantime, say hi on Instagram.</p></div></article>
    </div>
  </div>
</section>
''' + band("Come be part of it", "Start with First Rally, join a social, or come celebrate at one of our events.", '<a class="btn gold" href="/lessons/#first-rally">Find your First Rally</a><a class="btn ghost" href="/events/">Explore upcoming events</a>'))

# ================================================================= Contact
general_faq = [
 ("Who is Lotus for?", "Everyone. People who have never played, recreational players at every level, people looking to make new friends, and anyone interested in culture and community. Lotus draws inspiration from Asian culture and welcomes everyone."),
 ("Where do you play?", "In Toronto. We confirm the court and time when you book or sign up."),
 ("How do I book or sign up?", "Use the buttons on our Lessons, Socials and Events pages, or send us a message on Instagram with what you're interested in."),
 ("I don't have a paddle. Can I still come?", "Let us know when you book and we'll help you sort it out."),
 ("Do you run private or corporate events?", "Yes. See Corporate team building, or send us a message with your group size and dates."),
]
page("/contact/", "Contact",
     "Get in touch with Lotus Pickleball Academy in Toronto: lessons, socials, events, corporate team building and partnerships.",
head_block("Contact", "We'd love to <em>hear from you</em>",
           "Questions about lessons, socials or events? Planning something for your team? The quickest way to reach us is a message on Instagram.") + f'''
<section style="padding-top:12px">
  <div class="wrap">
    <h2 class="sr-only">Ways to reach us</h2>
    <div class="grid three">
      {card("chat", "Send us a message", "Lessons, socials, events or anything else.", cta("Message us", "social", "btn sm"))}
      {card("camera", "Follow along", "Upcoming socials, events and openings are posted on Instagram.", f'<a class="btn sm ghost" href="{IG}" target="_blank" rel="noopener">@lotuspickleballacademy_to</a>')}
      {card("pin", "Where we are", "Toronto, Ontario. We confirm the court and time when you book.")}
    </div>
  </div>
</section>
<section style="padding-top:0">
  <div class="wrap">
    <div class="grid two org">
      <article class="card">{icon("corporate", "icon light")}<div><h3>Corporate team building</h3><p>Group size, dates and goals: tell us and we'll plan it.</p>{cta("Plan a corporate event", "corporate", "btn sm")}</div></article>
      <article class="card">{icon("partner", "icon light")}<div><h3>Partnerships &amp; sponsorships</h3><p>Brands, venues and community groups.</p>{cta("Partner with Lotus", "partner", "btn sm")}</div></article>
    </div>
  </div>
</section>
<section>
  <div class="wrap">
    <div class="section-head"><p class="kicker">FAQ</p><hr class="rule"><h2>Common questions</h2></div>
    {faq(general_faq)}
  </div>
</section>''', ld(faq_ld(general_faq)))

# ================================================================= 404
page("/404.html", "Page not found", "This page doesn't exist.",
'''<section class="page-head">
  <div class="wrap" style="text-align:center">
    <picture><source srcset="/assets/logo-480.webp" type="image/webp"><img src="/assets/logo-480.png" alt="" width="480" height="371" style="width:140px;margin:0 auto 16px"></picture>
    <h1>Out of bounds</h1>
    <p class="lede" style="margin:0 auto 24px">We couldn't find that page.</p>
    <div class="ctas" style="justify-content:center"><a class="btn" href="/">Go to the home page</a></div>
  </div>
</section>''')
print("ok")
