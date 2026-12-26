# Writes the site's HTML pages (shared header and footer in page()).
# Edit the text here, then run:  python3 academy/build_pages.py
import html as html_lib
import os, json, re, datetime, hashlib

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "site")  # what gets published
# The address search engines and shared links should use. It's the bare
# domain while www.lotuspickleballacademy.com is still attached to the lots-hub
# Hosting site; switch to "https://www.lotuspickleballacademy.com" once www is
# moved to the lotuspickleballacademy site (academy/README.md).
SITE = "https://lotuspickleballacademy.com"
DM = "https://ig.me/m/lotuspickleballacademy_to"
IG = "https://www.instagram.com/lotuspickleballacademy_to/"
CLINIC_PAGE = "/lessons/beginner-clinic/"
ROAD_PAGE = "/lessons/road-to-open-play/"
WA = "https://chat.whatsapp.com/HnR6wCyjRj1LWBX5sFAAyz"  # the Lotus WhatsApp community (invite link)
DAY_PLAY_WA = "https://chat.whatsapp.com/JbFR6PAPHDhDuuxfaKxe9t"    # Lotus Day Play WhatsApp group
NIGHT_PLAY_WA = "https://chat.whatsapp.com/HjHDSR2Rla6H2vuiknYTKO"  # Lotus Night Play WhatsApp group
# Bloom: clubs we recommend for drop-in open play (Lessons page map + list). "q" is what the map searches for.
OPEN_PLAY_CLUBS = [
    {"name": "Pickleplex Social Club &ndash; Downsview", "area": "Downsview, Toronto &middot; Indoor courts",
     "note": "Our home for Purple Rally and Ramen Cup.", "q": "Pickleplex Social Club Downsview, Toronto, ON",
     "site": "https://pickleplexclub.ca"},
]
OPEN_PLAY_TO = "https://www.toronto.ca/explore-enjoy/parks-recreation/program-activities/sports/drop-in-sports-map/"  # City of Toronto drop-in sports map (filter: pickleball)

def open_play_section():
    from urllib.parse import quote_plus
    if not OPEN_PLAY_CLUBS:
        return ""
    embed = lambda q: f"https://maps.google.com/maps?q={quote_plus(q)}&z=14&output=embed"
    OP_INTRO = ("Our home court has been personally vetted by Lotus Pickleball Academy and shares the values we bring to every session. Check its open play times and bring a friend from your class."
                if len(OPEN_PLAY_CLUBS) == 1 else
                "Every club here has been personally vetted by Lotus Pickleball Academy and shares the values we bring to every session. Check each club for its open play times and bring a friend from your class.")
    def club(c, i):
        show = (f'<button class="op-show" type="button" data-map="{embed(c["q"])}" aria-pressed="{"true" if i == 0 else "false"}">Show on map</button>'
                if len(OPEN_PLAY_CLUBS) > 1 else "")
        site = f'<a href="{c["site"]}" target="_blank" rel="noopener">Website</a>' if c.get("site") else ""
        note = f'<p>{c["note"]}</p>' if c.get("note") else ""
        return (f'<li class="op-club">{icon("pin")}<div><h3>{c["name"]}</h3><p class="op-area">{c["area"]}</p>{note}'
                f'<p class="op-links"><a href="https://www.google.com/maps/search/?api=1&amp;query={quote_plus(c["q"])}" target="_blank" rel="noopener">Directions</a>{site}{show}</p></div></li>')
    return f'''<section class="open-play-sec" id="open-play" style="padding-top:0">
  <div class="wrap">
    <div class="section-head"><p class="kicker">Stage 4 &middot; Bloom</p><hr class="rule"><h2>Where to play open play</h2>
      <p class="muted">{OP_INTRO}</p></div>
    <div class="op-map"><iframe src="{embed(OPEN_PLAY_CLUBS[0]["q"])}" title="Map of our recommended open play clubs" loading="lazy" referrerpolicy="no-referrer-when-downgrade" allowfullscreen></iframe></div>
    <ul class="op-list{" op-single" if len(OPEN_PLAY_CLUBS) == 1 else ""}">{"".join(club(c, i) for i, c in enumerate(OPEN_PLAY_CLUBS))}</ul>
    <p class="op-more">Looking for more? See <a href="{OPEN_PLAY_TO}" target="_blank" rel="noopener">City of Toronto drop&#8209;in pickleball</a>.</p>
  </div>
</section>
'''

EMAIL = "lotuspickleballacademy@gmail.com"
V = "183"  # bump after changing site.css or site.js so browsers fetch the new files

PRIMARY = [("/about/", "About"), ("/pickleball/", "Pickleball 101"), ("/lessons/", "Learn"), ("/socials/", "Play"), ("/events/", "Experience"), ("/lucky-draw/", "Lucky Draw"), ("/contact/", "Contact")]
# Footer "Learn · Play · Experience" links
PLAY_LINKS = [("/lessons/", "The Lotus Path for Beginners"), ("/private-lessons/", "Opportunities Beyond the Path"), ("/socials/", "Social Play"), ("/community/", "The Greater Community"), ("/events/", "Signature Events &amp; Celebrations"), ("/lucky-draw/", "Lucky Draw")]
ORGS = [("/corporate/", "Lotus for Teams"), ("/partnerships/", "Partnerships")]
# Phone menu: a small hint under these items (hidden in the desktop bar); NAV_SUB items sit indented under the item before them.
PHRASE_PAGE = "/phrase-of-the-month/"
NAV_HINTS = {"/community/": "Pickleball in Toronto &middot; coming soon", "/private-lessons/": "Private Lessons &ndash; Omakase, Nakama &amp; Dojo Sessions", "/about/": "Vision, Mission &amp; The Lotus Way", "/contact/": "Instagram, email &amp; WhatsApp", "/corporate/": "Team building &amp; company events", "/partnerships/": "Sponsors &amp; collaborations", "/pickleball/": "The basics &amp; rules", PHRASE_PAGE: "One pickleball word a month", "/about/happiness-managers/": "Durian Danny &amp; Lumpia Lou", "/lessons/": "First Rally, Beginner Clinic &amp; Prepare for Open Play", "/socials/": "Day Time &amp; Night Time Play", "/events/": "Purple Rally, Ramen Cup &amp; more", "/lucky-draw/": "Our free prize game"}
NAV_SUB = {"/events/", "/socials/", "/community/", "/lucky-draw/", "/pickleball/", "/lessons/", "/private-lessons/", PHRASE_PAGE, "/about/", "/about/happiness-managers/"}
# Phone menu: a group heading shown before an item, and different link text on phones.
# "Learn" opens a dropdown on desktop and is a small heading in the phone menu.
MASCOTS_PAGE = "/about/happiness-managers/"
# Menu groups: a dropdown on desktop, a small heading with its pages under it on phones.
NAV_DROPS = [
    ("/about/", "About", [("/about/", "Our Story"), (MASCOTS_PAGE, "Our Happiness Managers")]),
    ("/lessons/", "Learn", [("/lessons/", "The Lotus Path for Beginners"), ("/private-lessons/", "Opportunities Beyond the Path"), ("/pickleball/", "Pickleball 101"), (PHRASE_PAGE, "Phrase of the Month")]),
    ("/socials/", "Play", [("/socials/", "Social Play"), ("/community/", "The Greater Community")]),
    ("/events/", "Experience", [("/events/", "Signature Events &amp; Celebrations"), ("/lucky-draw/", "Lucky Draw")]),
]

# Gold line-art icons (24×24, stroke = currentColor)
def svg(paths):
    return f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{paths}</svg>'
ICON = {
    "learn": svg('<rect x="3.5" y="2.5" width="11" height="12.5" rx="5.5"/><path d="M7.5 15v5.2a1.3 1.3 0 0 0 1.3 1.3h.4a1.3 1.3 0 0 0 1.3-1.3V15"/><circle cx="19" cy="17.5" r="2.5"/>'),
    "play": svg('<circle cx="8" cy="7" r="3"/><circle cx="16.5" cy="8" r="2.5"/><path d="M2.5 20c.6-3.4 2.8-5.5 5.5-5.5s4.9 2.1 5.5 5.5"/><path d="M14.5 14.6c.6-.2 1.3-.3 2-.3 2.4 0 4.3 1.8 4.9 4.7"/>'),
    "experience": svg('<path d="M12 2v2"/><path d="M9 4h6"/><path d="M7 8.5C7 6 9.2 4 12 4s5 2 5 4.5v6C17 17 14.8 19 12 19s-5-2-5-4.5Z"/><path d="M7.5 9.5h9M7.5 13.5h9"/><path d="M10 19v1.5h4V19"/><path d="M12 20.5V22"/>'),
    # A pickleball: one hole in the middle, a ring of six, and edge holes squashed as the ball curves away (like the logo's ball)
    "first": svg('<circle cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="1.25" fill="currentColor" stroke="none"/><ellipse cx="12.00" cy="7.60" rx="0.95" ry="1.2" transform="rotate(-90.0 12.00 7.60)" fill="currentColor" stroke="none"/><ellipse cx="15.81" cy="9.80" rx="0.95" ry="1.2" transform="rotate(-30.0 15.81 9.80)" fill="currentColor" stroke="none"/><ellipse cx="15.81" cy="14.20" rx="0.95" ry="1.2" transform="rotate(30.0 15.81 14.20)" fill="currentColor" stroke="none"/><ellipse cx="12.00" cy="16.40" rx="0.95" ry="1.2" transform="rotate(90.0 12.00 16.40)" fill="currentColor" stroke="none"/><ellipse cx="8.19" cy="14.20" rx="0.95" ry="1.2" transform="rotate(150.0 8.19 14.20)" fill="currentColor" stroke="none"/><ellipse cx="8.19" cy="9.80" rx="0.95" ry="1.2" transform="rotate(210.0 8.19 9.80)" fill="currentColor" stroke="none"/><ellipse cx="15.55" cy="5.85" rx="0.55" ry="1.0" transform="rotate(-60.0 15.55 5.85)" fill="currentColor" stroke="none"/><ellipse cx="19.10" cy="12.00" rx="0.55" ry="1.0" transform="rotate(0.0 19.10 12.00)" fill="currentColor" stroke="none"/><ellipse cx="15.55" cy="18.15" rx="0.55" ry="1.0" transform="rotate(60.0 15.55 18.15)" fill="currentColor" stroke="none"/><ellipse cx="8.45" cy="18.15" rx="0.55" ry="1.0" transform="rotate(120.0 8.45 18.15)" fill="currentColor" stroke="none"/><ellipse cx="4.90" cy="12.00" rx="0.55" ry="1.0" transform="rotate(180.0 4.90 12.00)" fill="currentColor" stroke="none"/><ellipse cx="8.45" cy="5.85" rx="0.55" ry="1.0" transform="rotate(240.0 8.45 5.85)" fill="currentColor" stroke="none"/>'),
    "private": svg('<circle cx="12" cy="7" r="3.2"/><path d="M5.5 20.5c.8-3.7 3.4-6 6.5-6s5.7 2.3 6.5 6"/>'),
    "group": svg('<circle cx="7" cy="8" r="2.5"/><circle cx="17" cy="8" r="2.5"/><circle cx="12" cy="6.5" r="2.8"/><path d="M3 19c.5-2.8 2-4.5 4-4.5M21 19c-.5-2.8-2-4.5-4-4.5"/><path d="M7.5 20c.6-3.3 2.4-5.3 4.5-5.3s3.9 2 4.5 5.3"/>'),
    "seed": svg('<path d="M12 4.5c3.6 2.6 4.6 7.2 2.8 11-.7 1.5-1.6 2.7-2.8 3.8-1.2-1.1-2.1-2.3-2.8-3.8-1.8-3.8-.8-8.4 2.8-11Z"/><path d="M12 9v8"/>'),
    "sprout": svg('<path d="M12 20.5V12"/><path d="M12 13c-.3-3.9-3-6.3-7-6.3.2 3.9 3 6.3 7 6.3Z"/><path d="M12 11c.3-3.3 2.6-5.3 6-5.3-.2 3.3-2.6 5.3-6 5.3Z"/><path d="M7.5 20.5h9"/>'),
    "bud": svg('<path d="M12 3.2c2.4 2.3 3.5 4.6 3.5 6.7 0 2.2-1.5 3.7-3.5 3.7s-3.5-1.5-3.5-3.7c0-2.1 1.1-4.4 3.5-6.7Z"/><path d="M12 13.6c-2.6 0-4.7-1.6-5.3-4.4 1.8-.2 3.2.3 4.2 1.2"/><path d="M12 13.6c2.6 0 4.7-1.6 5.3-4.4-1.8-.2-3.2.3-4.2 1.2"/><path d="M12 13.6v6.9"/><path d="M7.5 20.5h9"/>'),
    "bloom": svg('<path d="M12 16c-1.8-1.7-2.7-3.8-2.7-6 0-2 .9-4 2.7-5.9 1.8 1.9 2.7 3.9 2.7 5.9 0 2.2-.9 4.3-2.7 6Z"/><path d="M10.2 15.5c-2.2-1-3.5-3.2-3.6-6.1 1.3.1 2.3.6 3 1.3"/><path d="M13.8 15.5c2.2-1 3.5-3.2 3.6-6.1-1.3.1-2.3.6-3 1.3"/><path d="M12 16c-4 .2-7.4-1.4-9-4.4 1.2-.3 2.4-.4 3.6-.2"/><path d="M12 16c4 .2 7.4-1.4 9-4.4-1.2-.3-2.4-.4-3.6-.2"/><path d="M6.5 19.5h11"/>'),
    "grow": svg('<path d="M12 18.6c-1.6-1.5-2.4-3.2-2.4-5 0-1.7.8-3.4 2.4-5 1.6 1.6 2.4 3.3 2.4 5 0 1.8-.8 3.5-2.4 5Z"/><path d="M10.3 18.2c-2.3-.8-3.7-2.6-3.9-5.2 1.2 0 2.2.4 2.9 1.1"/><path d="M13.7 18.2c2.3-.8 3.7-2.6 3.9-5.2-1.2 0-2.2.4-2.9 1.1"/><path d="M6 21h12"/><path d="M17.8 2.6c.3 1.5 1 2.2 2.5 2.5-1.5.3-2.2 1-2.5 2.5-.3-1.5-1-2.2-2.5-2.5 1.5-.3 2.2-1 2.5-2.5Z"/><path d="M6.4 4.6c.2 1 .7 1.5 1.7 1.7-1 .2-1.5.7-1.7 1.7-.2-1-.7-1.5-1.7-1.7 1-.2 1.5-.7 1.7-1.7Z"/>'),
    "develop": svg('<path d="M4 20h16"/><path d="M6 20v-5M11 20v-9M16 20V6"/><path d="m14 7 2-2.5L18 7"/>'),
    "drill": svg('<circle cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="4.8"/><circle cx="12" cy="12" r="1.2"/>'),
    "social": svg('<path d="M4 6.5A2.5 2.5 0 0 1 6.5 4h11A2.5 2.5 0 0 1 20 6.5v7a2.5 2.5 0 0 1-2.5 2.5H11l-4.5 4v-4h0A2.5 2.5 0 0 1 4 13.5Z"/><path d="M8.5 10h.01M12 10h.01M15.5 10h.01"/>'),
    "challenge": svg('<path d="M12 3.5 14.4 8l5 .7-3.6 3.5.9 5-4.7-2.4-4.7 2.4.9-5L4.6 8.7l5-.7Z"/>'),
    "gather": svg('<path d="M5 10h14l-1.2 8.2a2 2 0 0 1-2 1.8H8.2a2 2 0 0 1-2-1.8Z"/><path d="M8 10V8.5a4 4 0 0 1 8 0V10"/><path d="M9.5 14h5"/>'),
    "music": svg('<path d="M9 18V5.5l10-2V16"/><circle cx="6.5" cy="18" r="2.5"/><circle cx="16.5" cy="16" r="2.5"/>'),
    "lantern": svg('<path d="M12 2v2"/><path d="M9 4h6"/><path d="M7 8.5C7 6 9.2 4 12 4s5 2 5 4.5v6C17 17 14.8 19 12 19s-5-2-5-4.5Z"/><path d="M7.5 9.5h9M7.5 13.5h9"/><path d="M10 19v1.5h4V19"/><path d="M12 20.5V22"/>'),
    "bowl": svg('<path d="M3.5 11h17a8.5 8.5 0 0 1-17 0Z"/><path d="M9 19.5h6"/><path d="M14 3 9 10M18 4l-6 6"/>'),
    "trophy": svg('<path d="M8 3.5h8V9a4 4 0 0 1-8 0Z"/><path d="M8 5.5H5.5a3 3 0 0 0 3 4M16 5.5h2.5a3 3 0 0 1-3 4"/><path d="M12 13v3.5M9 20.5h6M10 16.5h4v4h-4z"/>'),
    "star": svg('<path d="m12 3.5 2.6 5.3 5.9.9-4.3 4.1 1 5.8L12 16.9l-5.2 2.7 1-5.8-4.3-4.1 5.9-.9Z"/>'),
    "spark": svg('<path d="M12 3v4M12 17v4M3 12h4M17 12h4"/><path d="m6 6 2.5 2.5M15.5 15.5 18 18M18 6l-2.5 2.5M8.5 15.5 6 18"/>'),
    "corporate": svg('<rect x="4" y="3.5" width="11" height="17" rx="1"/><path d="M15 9h4a1 1 0 0 1 1 1v10.5"/><path d="M7.5 7h4M7.5 10.5h4M7.5 14h4"/><path d="M3 20.5h18"/>'),
    "partner": svg('<path d="m3 12 4-4 3 1 2.5-1.5L17 8l4 4"/><path d="m7 8-1 7 3.5 3.5a1.4 1.4 0 0 0 2-2"/><path d="m11 18 1 1a1.4 1.4 0 0 0 2-2l-1-1"/><path d="m14 17 .5.5a1.4 1.4 0 0 0 2-2L13 12"/><path d="m17 8 1 7-1.5 1.5"/>'),
    "medal": svg('<circle cx="12" cy="9" r="5.5"/><path d="M8.6 13.3 7 21l5-2.6 5 2.6-1.6-7.7"/>'),
    "clock": svg('<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/>'),
    "mail": svg('<rect x="3" y="5" width="18" height="14" rx="2.5"/><path d="m4 7 8 6 8-6"/>'),
    "instagram": svg('<rect x="3.5" y="3.5" width="17" height="17" rx="5"/><circle cx="12" cy="12" r="4"/><path d="M17.2 6.8h.01"/>'),
    "pin": svg('<path d="M12 21s-6.5-6-6.5-11a6.5 6.5 0 0 1 13 0c0 5-6.5 11-6.5 11Z"/><circle cx="12" cy="10" r="2.3"/>'),
    "heart": svg('<path d="M12 20s-7.5-4.6-7.5-10.2A4.3 4.3 0 0 1 12 7.2a4.3 4.3 0 0 1 7.5 2.6C19.5 15.4 12 20 12 20Z"/>'),
    "whatsapp": svg('<path d="M4.2 19.8 5.3 16A8.2 8.2 0 1 1 8.2 18.8Z"/><path d="M9.2 8.6c-.2 2.7 3.4 6.3 6.2 6.2l.9-1.4-1.9-1-1 .8c-1-.4-2.3-1.7-2.7-2.7l.8-1-1-1.9Z"/>'),
    "chat": svg('<path d="M4 6.5A2.5 2.5 0 0 1 6.5 4h11A2.5 2.5 0 0 1 20 6.5v7a2.5 2.5 0 0 1-2.5 2.5H11l-4.5 4v-4h0A2.5 2.5 0 0 1 4 13.5Z"/>'),
    "photo-cam": svg('<path d="M4 8.5A2 2 0 0 1 6 6.5h2l1.4-2h5.2l1.4 2h2a2 2 0 0 1 2 2V17a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2Z"/><circle cx="12" cy="12.6" r="3.3"/>'),
    "camera": svg('<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.3" cy="6.7" r=".9"/>'),
}
# ---- Photo slots ------------------------------------------------------------
# Each slot shows a gold court-line placeholder until a photo with the slot's
# name is added to site/assets/photos/ (e.g. home-hero.webp or .jpg); the next
# build then uses the photo. Add ?photos=1 to any page address to see each
# slot's name and the shot it wants. PHOTOS.md (written below) is the shot list.
PHOTO_DIR = os.path.join(ROOT, "assets", "photos")
SHOTS = {
    # slot: (page, what to shoot, shape)
    "home-hero": ("Home, top", "A big, smiling group with paddles at a Lotus session. Landscape (4:3).", "4/3"),
    "home-first-rally": ("Home, New to pickleball", "First Rally group on the podium. Landscape (4:3).", "4/3"),
    "home-moment-1": ("Home, Moments gallery", "Night drill session, practice balls everywhere.", "1/1"),
    "home-moment-2": ("Home, Moments gallery", "Two players on a winners' podium.", "1/1"),
    "home-moment-3": ("Home, Moments gallery", "Night selfie after a game.", "1/1"),
    "home-moment-4": ("Home, Moments gallery", "Group lineup on an outdoor court at dusk.", "1/1"),
    "home-moment-5": ("Home, Moments gallery", "Coach and player in Lotus shirts on court.", "1/1"),
    "home-moment-6": ("Home, Moments gallery", "Group shot on an outdoor court at night.", "1/1"),
    "first-rally-hero": ("First Rally, top", "First Rally group on the podium. Landscape (4:3).", "4/3"),
    "fr-moment-1": ("First Rally, moments", "A First Rally group tapping paddles. Portrait (4:5).", "4/5"),
    "fr-moment-2": ("First Rally, moments", "A First Rally group tapping paddles. Portrait (4:5).", "4/5"),
    "fr-moment-3": ("First Rally, moments", "A First Rally group tapping paddles. Portrait (4:5).", "4/5"),
    "fr-moment-4": ("First Rally, moments", "A First Rally group tapping paddles. Portrait (4:5).", "4/5"),
    "first-rally-play": ("First Rally, What to expect", "Players tapping paddles over the net. Landscape (4:3).", "4/3"),
    "lessons-private": ("Lessons, Omakase (Private Lessons) card", "Coach and player on court. Landscape (3:2).", "3/2"),
    "lessons-drilling": ("Lessons, Dojo (Drilling Sessions) card", "Coach and player with a full bag of practice balls. Landscape (16:9).", "16/9"),
    "lessons-group": ("Lessons, Nakama (Private Group Lessons) card", "Two players together on court. Landscape (16:9).", "16/9"),
    "lessons-hero": ("Lessons, top", "A coach giving feedback to a player at the kitchen line.", "4/3"),
    "socials-hero": ("Socials, top", "Players having fun on court. Square (1:1).", "1/1"),
    "socials-group": ("Socials, between Day Play and Night Play", "Everyone together after a social. Landscape (4:3).", "4/3"),
    "socials-7": ("Socials, Moments", "A group on an outdoor court at dusk. Landscape (16:9).", "16/9"),
    "socials-1": ("Socials, Moments", "A group shot with Lotus shirts or the flag. Landscape (16:9).", "16/9"),
    "socials-3": ("Socials, Moments", "Friends between games. Landscape (16:9).", "16/9"),
    "socials-4": ("Socials, Moments", "A night selfie after games. Landscape (16:9).", "16/9"),
    "socials-5": ("Socials, Moments", "A group under the lights. Landscape (16:9).", "16/9"),
    "socials-6": ("Socials, Moments", "Friends at an indoor social. Landscape (16:9).", "16/9"),
    "events-hero": ("Events, top", "A crowd at a Lotus event, music and energy.", "4/3"),
    "community-under-construction": ("The Greater Community", "Durian Danny in a hard hat with an Under Construction sign.", "1000/1094"),
    "about-social-rally": ("About milestones, The Social Rally", "The Social Rally group shot, cropped to 4:3.", "4/3"),
    "about-purple-rally": ("About milestones, Purple Rally", "The Purple Rally group shot, extended to 4:3 so everyone fits.", "4/3"),
    "event-purple-rally": ("Events + Home, Purple Rally card", "Purple Rally group shot under the purple balloon arch. Landscape.", "16/9"),
    "purple-rally-1": ("Purple Rally page, Moments", "A Purple Rally moment. Portrait (4:5).", "4/5"),
    "purple-rally-2": ("Purple Rally page, Moments", "A Purple Rally moment. Portrait (4:5).", "4/5"),
    "purple-rally-3": ("Purple Rally page, Moments", "A Purple Rally moment. Portrait (4:5).", "4/5"),
    "purple-rally-4": ("Purple Rally page, Moments", "A Purple Rally moment. Portrait (4:5).", "4/5"),
    "purple-rally-5": ("Purple Rally page, Moments", "A Purple Rally moment. Portrait (4:5).", "4/5"),
    "purple-rally-winner": ("Purple Rally page, Inside the party", "A grand prize winner, cropped to the poster's shape.", "800/1055"),
    "purple-rally-grand-prize": ("Purple Rally page, Inside the party", "The grand prize poster: pick the red ball, win BTS screening tickets.", "800/1055"),
    "purple-rally-poster": ("Purple Rally page, Inside the party", "The event poster.", "800/1055"),
    "purple-rally-missions": ("Purple Rally page, Inside the party", "The mission stamp card, cropped to the poster's shape.", "800/1055"),
    "ramen-cup-1": ("Ramen Cup page, photo gallery", "A Ramen Cup moment: matches, the champions, the ramen prizes. Portrait (3:4).", "3/4"),
    "ramen-cup-2": ("Ramen Cup page, photo gallery", "A Ramen Cup moment: matches, the champions, the ramen prizes. Portrait (3:4).", "3/4"),
    "ramen-hero": ("Ramen Cup page, top", "A Ramen Cup player mid-rally. Landscape (4:3).", "4/3"),
    "ramen-cup-3": ("Ramen Cup page, photo gallery", "A Ramen Cup moment: matches, the champions, the ramen prizes. Portrait (3:4).", "3/4"),
    "ramen-cup-4": ("Ramen Cup page, photo gallery", "A Ramen Cup moment: matches, the champions, the ramen prizes. Portrait (3:4).", "3/4"),
    "ramen-cup-5": ("Ramen Cup page, photo gallery", "A Ramen Cup moment: matches, the champions, the ramen prizes. Portrait (3:4).", "3/4"),
    "ramen-cup-6": ("Ramen Cup page, photo gallery", "A Ramen Cup moment: matches, the champions, the ramen prizes. Portrait (3:4).", "3/4"),
    "ramen-cup-video": ("Ramen Cup page, highlight video (poster)", "A still from the Ramen Cup highlight clip. Square (1:1).", "1/1"),
    "ramen-cup-card": ("Ramen Cup page, Champion card", "The Ramen Cup Champion Edition card artwork. Portrait (5:7).", "5/7"),
    "clinic-1": ("Beginner Clinic, Inside the clinic", "Players rallying across the net. Square (1:1).", "1/1"),
    "clinic-2": ("Beginner Clinic, Inside the clinic", "Partners in a ready position. Square (1:1).", "1/1"),
    "road-hero": ("Prepare for Open Play, top", "New partners at the net. Landscape (4:3).", "4/3"),
    "road-1": ("Prepare for Open Play, Inside the session", "Drilling on court. Landscape (4:3).", "4/3"),
    "road-2": ("Prepare for Open Play, Inside the session", "Drilling on court. Landscape (4:3).", "4/3"),
    "clinic-hero": ("Beginner Clinic, top", "Clinic players at the net. Landscape (4:3).", "4/3"),
    "pickleball-hero": ("Pickleball 101, top", "A player in action on court. Landscape (4:3).", "4/3"),
    "special-social-rally": ("Special Events page, The Social Rally hosted by PB&JAM", "The group with the Lotus banner. Landscape (3:2).", "3/2"),
    "special-social-rally-2": ("Special Events page, The Social Rally hosted by PB&JAM", "Everyone together at the end of the night. Landscape (3:2).", "3/2"),
    "special-malaysia-1": ("Special Events page, Malaysians in Toronto First Rally gallery", "A moment from the Malaysians in Toronto First Rally. Landscape (4:3).", "4/3"),
    "special-malaysia-2": ("Special Events page, Malaysians in Toronto First Rally gallery", "A moment from the Malaysians in Toronto First Rally. Landscape (4:3).", "4/3"),
    "special-malaysia-3": ("Special Events page, Malaysians in Toronto First Rally gallery", "A moment from the Malaysians in Toronto First Rally. Landscape (4:3).", "4/3"),
    "special-malaysia-4": ("Special Events page, Malaysians in Toronto First Rally gallery", "A moment from the Malaysians in Toronto First Rally. Landscape (4:3).", "4/3"),
    "special-malaysia-5": ("Special Events page, Malaysians in Toronto First Rally gallery", "A moment from the Malaysians in Toronto First Rally. Landscape (4:3).", "4/3"),
    "special-malaysia-6": ("Special Events page, Malaysians in Toronto First Rally gallery", "A moment from the Malaysians in Toronto First Rally. Landscape (4:3).", "4/3"),
    "event-ramen-cup": ("Events + Home, Ramen Cup card", "Ramen Cup poster art or tournament play. Landscape.", "16/9"),
    "coach-derek": ("Lessons + About, Meet your coach (main)", "Derek on court in a ready position with paddle and ball. Landscape (4:3).", "4/3"),
    "coach-derek-2": ("Lessons + About, Meet your coach (second)", "Derek coaching players at the net. Landscape (4:3).", "4/3"),
    "lucky-army-1": ("Lucky Draw, BTS ARMY Lessons", "Winner holding their prize and ball. Portrait (4:5).", "4/5"),
    "lucky-army-2": ("Lucky Draw, BTS ARMY Lessons", "Winner holding their prize and ball. Portrait (4:5).", "4/5"),
    "lucky-army-3": ("Lucky Draw, BTS ARMY Lessons", "Winner holding their prize and ball. Portrait (4:5).", "4/5"),
    "lucky-army-4": ("Lucky Draw, BTS ARMY Lessons", "Winner holding their prize and ball. Portrait (4:5).", "4/5"),
    "lucky-army-5": ("Lucky Draw, BTS ARMY Lessons", "Winner holding their prize and ball. Portrait (4:5).", "4/5"),
    "lucky-army-6": ("Lucky Draw, BTS ARMY Lessons", "Winner holding their prize and ball. Portrait (4:5).", "4/5"),
    "lucky-army-7": ("Lucky Draw, BTS ARMY Lessons", "Winner holding their prize and ball. Portrait (4:5).", "4/5"),
    "lucky-army-8": ("Lucky Draw, BTS ARMY Lessons", "Winner holding their prize and ball. Portrait (4:5).", "4/5"),
    "lucky-army-9": ("Lucky Draw, BTS ARMY Lessons", "Winner holding their prize and ball. Portrait (4:5).", "4/5"),
    "lucky-army-10": ("Lucky Draw, BTS ARMY Lessons", "Winner holding their prize and ball. Portrait (4:5).", "4/5"),
    "lucky-gacha-1": ("Lucky Draw, Lotus Gachapon", "A Gachapon winner with their prize and ball, or a moment from the draw. Square (1:1).", "1/1"),
    "lucky-gacha-2": ("Lucky Draw, Lotus Gachapon", "A Gachapon winner with their prize and ball, or a moment from the draw. Square (1:1).", "1/1"),
    "lucky-gacha-3": ("Lucky Draw, Lotus Gachapon", "A Gachapon winner with their prize and ball, or a moment from the draw. Square (1:1).", "1/1"),
    "lucky-gacha-4": ("Lucky Draw, Lotus Gachapon", "A Gachapon winner with their prize and ball, or a moment from the draw. Square (1:1).", "1/1"),
    "lucky-gacha-5": ("Lucky Draw, Lotus Gachapon", "A Gachapon winner with their prize and ball, or a moment from the draw. Square (1:1).", "1/1"),
    "lucky-gacha-6": ("Lucky Draw, Lotus Gachapon", "A Gachapon winner with their prize and ball, or a moment from the draw. Square (1:1).", "1/1"),
    "lucky-gacha-7": ("Lucky Draw, Lotus Gachapon", "A Gachapon winner with their prize and ball, or a moment from the draw. Square (1:1).", "1/1"),
    "lucky-gacha-8": ("Lucky Draw, Lotus Gachapon", "A Gachapon winner with their prize and ball, or a moment from the draw. Square (1:1).", "1/1"),

    "lucky-hero": ("Lucky Draw, top (poster frame for the video)", "A still from the Lucky Draw video. Portrait (4:5).", "4/5"),
    "lucky-hanny": ("Lucky Draw, winners wall", "Winner holding their prize and the ball they drew. Portrait (4:5).", "4/5"),
    "lucky-salomon": ("Lucky Draw, winners wall", "Winner holding their prize and the ball they drew. Portrait (4:5).", "4/5"),
    "champ-ramen-cup": ("Events, Championship Wall", "Ramen Cup champions with their paddles by the Championship Wall board. Portrait (4:5).", "4/5"),
    "event-special": ("Events + Home, Special Events card", "Any seasonal or partner event.", "16/9"),
    "corporate-hero": ("Corporate, top", "A team of colleagues playing and laughing together.", "4/3"),
    "partnerships-hero": ("Partnerships, top", "A branded or co-hosted moment at a partner event.", "4/3"),
    "community-crown-booth": ("Partnerships, Where you'll find Lotus", "The Lotus booth at The Crown (Apex Series). Landscape (4:3).", "4/3"),
    "about-story": ("About, top", "A group shot that shows the Lotus community. Landscape (4:3).", "4/3"),
    "grow-video": ("Lessons, Grow in action (video poster)", "A still from the Player Development drill clip. Landscape (16:9).", "16/9"),
    "grow-2": ("Lessons, Grow in action", "A Player Development group. Landscape (16:9).", "16/9"),
    "mascot-danny-intro": ("Our Happiness Managers, Who is Durian Danny?", "Durian Danny on his first day at Lotus. Portrait (about 11:12).", "1000/1094"),
    "mascot-lou-intro": ("Our Happiness Managers, Who is Lumpia Lou?", "Lumpia Lou on a first day at Lotus. Portrait (about 11:12).", "1000/1094"),
    "about-characters": ("About, Our Happiness Managers", "Artwork of Durian Danny and Lumpia Lou together. Landscape (16:9).", "16/9"),
}
def photo(slot, alt, cls="", eager=False, caption=""):
    where, shot, ratio = SHOTS[slot]
    for ext in ("webp", "jpg", "jpeg", "png"):
        if os.path.exists(os.path.join(PHOTO_DIR, f"{slot}.{ext}")):
            load = 'fetchpriority="high"' if eager else 'loading="lazy"'
            # ?v=<content hash>: a replaced photo gets a new address, so phones that
            # saved the old one (photos are cached for a week) fetch the new one.
            ver = hashlib.sha1(open(os.path.join(PHOTO_DIR, f"{slot}.{ext}"), "rb").read()).hexdigest()[:8]
            img = f'<img src="/assets/photos/{slot}.{ext}?v={ver}" alt="{alt}" {load} decoding="async">'
            if caption:  # caption sits under the photo
                return (f'<figure class="photo-with-cap {cls}"><div class="photo" style="aspect-ratio:{ratio}">{img}</div>'
                        f'<figcaption class="photo-cap">{ICON["photo-cam"]}<span>{caption}</span></figcaption></figure>')
            return f'<figure class="photo {cls}" style="aspect-ratio:{ratio}">{img}</figure>'
    return f'<figure class="photo ph {cls}" style="aspect-ratio:{ratio}" data-slot="{slot}" data-shot="{shot}" aria-hidden="true"></figure>'

def whatsapp_callout(text="Be the first to hear about new Social Play dates, find people to play with and chat with fellow players."):
    return f'''<div class="wa-callout">
      <span class="wa-icon">{ICON["whatsapp"]}</span>
      <div><h3>Join our WhatsApp community</h3><p>{text}</p></div>
      <a class="btn sm" href="{WA}" target="_blank" rel="noopener">Join on WhatsApp</a>
    </div>'''

def icon(name, cls="icon"):
    return f'<span class="{cls}">{ICON[name]}</span>'

def cta(label, kind, cls="btn", opt=""):
    """kind: lesson | social (to the booking form, opt preselects the program),
    message (Instagram DM), or event | corporate | partner (DM until a link is set in site.js)."""
    if kind in ("lesson", "social"):
        href = "/book/" + (f"?for={opt}" if opt else "")
        return f'<a class="{cls}" href="{href}" data-cta="{kind}">{label}</a>'
    return f'<a class="{cls}" href="{DM}" data-cta="{kind}" target="_blank" rel="noopener">{label}</a>'

def has_photo(slot):
    return any(os.path.exists(os.path.join(PHOTO_DIR, f"{slot}.{ext}")) for ext in ("webp", "jpg", "jpeg", "png"))

MOMENT_ALTS = {
    1: "Players laughing on an outdoor court at night with practice balls everywhere, at the first Lotus event in June 2025",
    2: "Two players with paddles sitting on a winners' podium in front of a colourful mural",
    4: "Eight players with paddles lined up on an outdoor court at dusk",
    5: "Derek and a smiling player in Lotus shirts holding paddles on an outdoor court",
}
# Home "Life at Lotus" gallery: shows the moment photos that exist, once there are at least 3.
def moments():
    have = [n for n in range(1, 7) if has_photo(f"home-moment-{n}")]
    if len(have) < 3:
        return ""
    return f'''<section class="moments">
  <div class="wrap">
    <div class="section-head">
      <p class="kicker">Play with Lotus Community</p>
      <hr class="rule">
      <h2>Life at Lotus</h2>
      <p class="muted">Rallies, high-fives and new friends. See more on <a href="{IG}" target="_blank" rel="noopener">Instagram</a>.</p>
    </div>
    <div class="gallery n{len(have)}">
      {"".join(photo(f"home-moment-{n}", MOMENT_ALTS.get(n, "A moment from a Lotus session")) for n in have)}
    </div>
  </div>
</section>
'''

def head_video(src, poster_slot, label):
    """A short silent looping clip (with a pause button). The poster is a photo slot, shown
    instead of the video when the visitor prefers reduced motion or before it loads."""
    def ver(f):
        return hashlib.sha1(open(os.path.join(ROOT, f.lstrip("/")), "rb").read()).hexdigest()[:8]
    base = src.rsplit(".", 1)[0]
    sources = "".join(f'<source src="{base}.{ext}?v={ver(base + "." + ext)}" type="video/{ext}">'
                      for ext in ("mp4", "webm") if os.path.exists(os.path.join(ROOT, (base + "." + ext).lstrip("/"))))
    poster = next(f"/assets/photos/{poster_slot}.{e}" for e in ("webp", "jpg", "jpeg", "png")
                  if os.path.exists(os.path.join(PHOTO_DIR, f"{poster_slot}.{e}")))
    pver = hashlib.sha1(open(os.path.join(ROOT, poster.lstrip("/")), "rb").read()).hexdigest()[:8]
    ratio = SHOTS[poster_slot][2]
    pause = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 5h3.5v14H7zM13.5 5H17v14h-3.5z" fill="currentColor"/></svg>'
    play = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5.5v13l11-6.5z" fill="currentColor"/></svg>'
    return (f'<figure class="photo head-video" style="aspect-ratio:{ratio}">'
            f'<video poster="{poster}?v={pver}" muted loop playsinline preload="metadata" controls aria-label="{label}">{sources}</video>'
            f'<button class="vid-toggle" type="button" aria-label="Pause video" hidden><span class="i-pause">{pause}</span><span class="i-play">{play}</span></button>'
            f'</figure>')

def head_block(kicker, title, lede, slot=None, alt="", ctas="", after="", caption="", before_ctas="", media="", keep_em=False, under_title=""):
    """ctas: optional buttons under the lede (above the photo on phones)."""
    buttons = f'\n    <div class="ctas hero-ctas head-ctas">{ctas}</div>' if ctas else ""
    text = f'''<div>
    <p class="kicker">{kicker}</p>
    <hr class="rule">
    <h1{' class="keep-em"' if keep_em else ""}>{title}</h1>{under_title}
    <p class="lede">{lede}</p>{before_ctas}{buttons}{after}
  </div>'''
    if media or (slot and has_photo(slot)):  # no photo yet: a clean text-only top instead of a placeholder
        return f'''<section class="page-head with-photo">
  <div class="wrap head-split">
  {text}
  {media or photo(slot, alt, eager=True, caption=caption)}
  </div>
</section>'''
    return f'''<section class="page-head">
  <div class="wrap">
  {text}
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

def best(text):
    return f'<p class="best"><b>Best for:</b> {text}</p>'

def card(ic, title, text, extra="", tag="", anchor=""):
    t = f'<span class="tag">{tag}</span>' if tag else ""
    i = f' id="{anchor}"' if anchor else ""
    return f'<article class="card"{i}>{t}{icon(ic)}<h3>{title}</h3><p>{text}</p>{extra}</article>'

def photo_card(slot, alt, ic, title, text, extra="", theme="", link=None):
    """link=(href, label): the title links there (the whole card is tappable) and a text link is added."""
    cls = f"card has-photo theme-{theme}" if theme else "card has-photo"
    if link:
        title = f'<a class="card-link" href="{link[0]}">{title}</a>'
        more = f'<a class="text-link more-link" href="{link[0]}" tabindex="-1" aria-hidden="true">{link[1]}</a>'
        i = extra.find('<a class="btn')  # after the date and venue, before any button
        extra = extra + more if i < 0 else extra[:i] + more + extra[i:]
    return f'<article class="{cls}">{photo(slot, alt)}<div class="card-body">{icon(ic)}<h3>{title}</h3><p>{text}</p>{extra}</div></article>'

def ticks(items):
    return '<ul class="ticks">' + "".join(f"<li>{x}</li>" for x in items) + "</ul>"

def faq(items):
    return '<div class="faq">' + "".join(f"<details><summary>{q}</summary><div><p>{a}</p></div></details>" for q, a in items) + "</div>"

def faq_ld(items):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in items]}

def ld(obj):
    return f'<script type="application/ld+json">{json.dumps(obj)}</script>\n'

# ---- Things to fill in. Anything left as None simply isn't shown. ----------
# Lesson prices, e.g. "$40 per person" or "from $80 / hour".
PRICES = {"first-rally": None, "clinic": None, "road": None, "private": None, "group": None, "development": None, "drilling": None}
# Session lengths, shown with a clock on Lessons. None = not shown yet.
DURATIONS = {"first-rally": "1 hour", "clinic": "4 weeks &middot; 1 hour a week", "road": "One 2&#8209;hour session", "private": "1 hour", "group": None, "development": None, "drilling": None}
def length(key):
    return f'<p class="meta-line">{ICON["clock"]}<span>{DURATIONS[key]}</span></p>' if DURATIONS.get(key) else ""
# The Lotus path on the Lessons page: (anchor id, icon, stage label, name, program, one-line description, detail, button)
LOTUS_PATH = [
    ("first-rally", "seed", "Stage 1 &middot; Try it", "Seed", "First Rally",
     "Never played? Learn the basics and play real games in a relaxed first hour.", DURATIONS["first-rally"],
     '<a class="btn sm" href="/first-rally/">Try First Rally</a>', "first-rally"),
    ("beginner-clinic", "sprout", "Stage 2 &middot; Build skills", "Sprout", "Beginner Clinic",
     "Four weekly small&#8209;group sessions that turn first rallies into real games.", "4 weeks &middot; 1 hr/week",
     f'<a class="btn sm" href="{CLINIC_PAGE}">See the Clinic</a>', "clinic"),
    ("road-to-open-play", "bud", "Stage 3 &middot; Get game&#8209;ready", "Bud", "Prepare for Open Play",
     "How open play really works: rotations, calling the score and etiquette.", DURATIONS["road"],
     f'<a class="btn sm" href="{ROAD_PAGE}">See Bud</a>', "road"),
    ("bloom", "bloom", "Stage 4 &middot; Play on your own", "Bloom", "Ready for Open Play",
     "You&rsquo;re ready! Join drop&#8209;in games at our recommended clubs or Lotus Social Play.", "Drop&#8209;in, anytime",
     '<a class="btn sm" href="#open-play">Find open play</a>', None),
    ("grow", "grow", "Stage 5 &middot; Keep rising", "Grow", "Player Development",
     "A structured plan tailored to you, to take your game to the next level.", "Tailored to you",
     '<a class="btn sm" href="#grow-in-action">See Grow</a>', "development"),
]
def lotus_path_stage(sid, ico, step, name, prog, desc, detail, button, price_key):
    num, tag = step.split(" &middot; ", 1)
    step_html = f'{num}<span class="lp-tag"> &middot; {tag}</span>'
    return (f'<li id="{sid}" class="lp-{ico}"><span class="lp-node">{ICON[ico]}</span>'
            f'<div class="lp-card"><p class="path-step">{step_html}</p><h3>{name} <span class="path-prog">{prog}</span></h3>'
            f'<p class="lp-desc">{desc}</p><p class="meta-line">{ICON["clock"]}<span>{detail}</span></p>'
            f'{price(price_key) if price_key else ""}{button}</div></li>')

def rates_note():
    if all(PRICES.values()):
        return ""
    return f'<p class="note" style="margin-top:20px">Ask us about rates and availability: <a href="{DM}" target="_blank" rel="noopener">send us a message</a> and we\'ll get back to you.</p>'
def price(key):
    return f'<p class="price">{PRICES[key]}</p>' if PRICES.get(key) else ""
# Event dates, e.g. "Saturday, February 6 · 7–10pm".
# (ISO date, day as shown, time). Once the date has passed, the card says
# "Last held <day>" instead (at build time, and in the browser via site.js).
NOV21 = ("2026-11-21", "Saturday, November 21, 2026", "2&ndash;5 pm")
EVENT_DATES = {"purple-rally": NOV21, "ramen-cup": NOV21}
PURPLE_TITLE = 'Purple Rally: K&#8209;Pop Pickleball Party'
PURPLE_PAGE = "/events/purple-rally/"
PURPLE_REEL = "https://www.instagram.com/reel/DgIY51kxANk/"  # the recap video on Instagram
RAMEN_PAGE = "/events/ramen-cup/"
SPECIAL_PAGE = "/events/special-events/"
SPECIAL_EVENT = "Malaysians in Toronto Community &ndash; First Rally"
SPECIAL_REEL = "https://www.instagram.com/reel/Ddh6tKPvd1K1oP0CQSf5n8o5ZhyTuWSC1RuVKc0/"
# The Lotus Championship Wall on the Events page (newest first). Each entry:
#   {"event": "Ramen Cup", "when": "Fall 2026" or None, "photo": slot in SHOTS,
#    "alt": "...", "players": [("Name", "Home club"), ...]}
CHAMPIONS = [
    {"event": "Ramen Cup", "when": None, "photo": "champ-ramen-cup",
     "alt": "Ramen Cup champions Carl X and Adrian L holding their paddles beside the Lotus Championship Wall board",
     "players": [("Carl X", "Pickleplex Social Club &ndash; Downsview"), ("Adrian L", "Vaughan Pickleball")]},
]
def champion_wall():
    if not CHAMPIONS:
        return ""
    def entry(c):
        names = "".join(f'<li><b>{n}</b><span>{club}</span></li>' for n, club in c["players"])
        when_ = f'<p class="champ-when">{c["when"]}</p>' if c.get("when") else ""
        return f'''<article class="champ">
      {photo(c["photo"], c["alt"])}
      <div class="champ-plaque">
        {icon("trophy")}
        <p class="champ-event">{c["event"]}</p>
        <h3>Champions</h3>{when_}
        <ul class="champ-names">{names}</ul>
      </div>
    </article>'''
    return f'''<section class="deep champions" id="champions">
  <div class="wrap">
    <div class="section-head"><p class="kicker">Hall of fame</p><hr class="rule"><h2>Lotus Championship Wall</h2>
      <p class="muted">Celebrating the players who've taken home a Lotus title. Could you be next?</p></div>
    {"".join(entry(c) for c in CHAMPIONS)}
  </div>
</section>
'''
# Event venues, shown with a pin under the event name.
EVENT_VENUES = {"purple-rally": "Pickleplex Social Club &ndash; Downsview", "ramen-cup": "Pickleplex Social Club &ndash; Downsview",
               "malaysia-first-rally": "Pickleplex Social Club &ndash; Downsview"}
def when(key):
    out = ""
    if EVENT_DATES.get(key):
        iso, day, time_ = EVENT_DATES[key]
        upcoming, past = f"{day} &middot; {time_}" if time_ else day, f"Last held {day}"
        shown = past if iso < datetime.date.today().isoformat() else upcoming
        out = f'<p class="when" data-date="{iso}" data-past="{past}">{shown}</p>'
    if EVENT_VENUES.get(key):
        out += f'<p class="when venue"><span class="pin" aria-hidden="true">{ICON["pin"]}</span>{EVENT_VENUES[key]}</p>'
    return out
# The "Next up" strip at the top of the home and events pages, e.g.
#   NEXT_UP = {"title": "Purple Rally", "when": "Sat, Mar 14", "href": "/events/", "cta": "Get notified"}
NEXT_UP = None
def next_up():
    if not NEXT_UP:
        return ""
    n = NEXT_UP
    return (f'<div class="next-up"><div class="wrap"><span class="nu-label">Next up</span>'
            f'<span class="nu-text"><b>{n["title"]}</b> · {n["when"]}</span>'
            f'<a class="nu-link" href="{n["href"]}">{n.get("cta", "Learn more")}</a></div></div>')
# Testimonials for Home and First Rally; the section appears once there's at least one.
#   {"quote": "Came to First Rally knowing nobody, now I play every week.", "name": "Mia", "detail": "Started in 2026"}
#   "stars": 5 (optional) shows a star rating; "featured": True also shows it under the First Rally photo on Home.
TESTIMONIALS = [
    {"quote": "Derek was awesome! He&rsquo;s super patient and really takes the time to listen. He&rsquo;s pretty funny too, especially with his jokes about durian and lumpia! Had a lot of fun at my First Rally session!",
     "name": "Kiran", "detail": "First Rally graduate", "stars": 5, "featured": True, "program": "first-rally"},
    {"quote": "I was pretty nervous about trying pickleball since I&rsquo;d never played before, but Derek was so friendly, supportive and encouraging. He made it really fun and easy to learn! I enjoyed it so much that I ended up organizing a few more lessons with him and inviting friends who had never played before. I even went out and bought my own pickleball paddles!",
     "name": "Andrea", "detail": "First Rally graduate", "stars": 5, "program": "first-rally"},
    {"quote": "Did a couple of Grow sessions with Lotus and noticed a difference in my game. My dinks are more consistent, my speed&#8209;ups are better and I&rsquo;m getting more comfortable moving up to the kitchen. Definitely worth it if you&rsquo;ve been playing for a while and want to get better.",
     "name": "Ralph", "detail": "Player Development graduate", "stars": 5, "program": "grow"},
    {"quote": "Derek makes an already fun sport even more fun and accessible. He brings an infectious passion to the game and organizes great events. I made great friends and memories because of him.",
     "name": "Elson", "detail": "First Rally graduate", "stars": 5, "program": ("first-rally", "social")},
    {"quote": "You can tell how much Derek loves pickleball and genuinely enjoys helping others. His energy really rubs off on you and he makes it so much fun, especially when you&rsquo;re just starting out. I&rsquo;ve also made so many new friends through Lotus, which has been one of the best parts for me!",
     "name": "Kelly", "detail": "Prepare for Open Play graduate", "stars": 5, "program": ("road", "social")},
    {"quote": "What I really liked about Derek&rsquo;s lesson was that he didn&rsquo;t just teach us how to hit the ball. He explained the mechanics of the game, why we should play certain shots and how to actually strategize. We ended up using what he taught us during open play and won a game! It was pretty cool to see what we learned actually work in a real game.",
     "name": "Kevin", "detail": "First Rally graduate", "stars": 5, "program": ("first-rally", "road")},
]
def stars(n):
    return f'<p class="stars" aria-label="{n} out of 5 stars">' + "&#9733;" * n + "</p>" if n else ""
def quote_html(t, cls="quote"):
    if t.get("placeholder"):  # a review we're still waiting on: an empty, dashed card
        return (f'<figure class="{cls} quote-soon"><p class="stars" aria-hidden="true">&#9733;&#9733;&#9733;&#9733;&#9733;</p>'
                f'<blockquote>Review coming soon.</blockquote><figcaption><b>A Lotus player</b></figcaption></figure>')
    return (f'<figure class="{cls}">{stars(t.get("stars"))}<blockquote>&ldquo;{t["quote"]}&rdquo;</blockquote>'
            f'<figcaption><b>{t["name"]}</b>{(" &middot; " + t["detail"]) if t.get("detail") else ""}</figcaption></figure>')
def featured_quote():
    t = next((t for t in TESTIMONIALS if t.get("featured")), None)
    return quote_html(t, "quote featured-quote") if t else ""
def testimonials(title="What players say", skip_featured=False, program=None, fill=0, intro="", show=None):
    """program: only show reviews for that program (e.g. "first-rally").
    fill: top up with "Review coming soon" cards until there are this many (drop it once real reviews arrive).
    intro: extra HTML under the heading (Home uses it for the stats strip)."""
    shown = [t for t in TESTIMONIALS if not (skip_featured and t.get("featured"))
             and (program is None or program in (t.get("program") if isinstance(t.get("program"), tuple) else (t.get("program"),)))]
    shown += [{"placeholder": True}] * max(0, fill - len(shown))
    if not shown:
        return ""
    more = ""
    if show and len(shown) > show:  # show the first few; the rest open under "See more reviews"
        rest = shown[show:]; shown = shown[:show]
        more = (f'<details class="more-reviews"><summary><span class="mr-open">See more reviews ({len(rest)})</span><span class="mr-close">Show fewer reviews</span></summary>'
                f'<div class="grid three">{"".join(quote_html(t) for t in rest)}</div></details>')
    items = "".join(quote_html(t) for t in shown)
    cols = "two" if len(shown) in (2, 4) else ("three" if len(shown) >= 3 else "one")  # 4 reviews: 2 x 2, no lone card
    return f'''<section class="testimonials">
  <div class="wrap">
    <div class="section-head"><p class="kicker">In their words</p><hr class="rule"><h2>{title}</h2></div>{intro}
    <div class="grid {cols}">{items}</div>{more}
  </div>
</section>
'''
# Coaches: "Meet your coach" on Lessons and About; the section appears once there's at least one.
#   {"name": "...", "role": "Head coach", "bio": "...", "slot": "coach-name" (photo slot in SHOTS), "alt": "...",
#    "slot2": "coach-name-2", "alt2": "..."  (optional second photo),
#    "highlights": ["...", "..."]}  (optional ticked list: experience, certifications)
COACHES = [
    {"name": "Derek", "role": "Founder &amp; One&#8209;Man Team", "slot": "coach-derek",
     "alt": "Derek, founder and one-man team behind Lotus, in a ready position on court with a paddle and ball",
     "slot2": "coach-derek-2",
     "alt2": "A Lotus coaching session: Derek explains a shot at the net while players listen",
     "byline": "Certified coach &middot; 100+ beginners taught",
     "highlights": ["Introduced and taught 100+ brand&#8209;new beginner students how to play pickleball",
                    "Planned and hosted 5+ community events",
                    "Pickleball Canada NCCP Instructor 1: Instructing Beginners"],
     "about": "After seeing how pickleball brought people together in Malaysia, Derek started Lotus to bring that same feeling home to Toronto. He coaches every session, plans every event and still answers every message himself, so everyone who steps on the court feels welcome.",
     "short": "Derek is very passionate about pickleball and cares deeply about his students improving. His goal: help every beginner feel confident joining open play on their own, even against the hardest hitters.",
     "bio": "Derek is very passionate about pickleball and cares deeply about his students improving. His goal is simple: help brand&#8209;new players feel confident joining open play on their own, and even hold their ground against the hardest hitters, the &ldquo;bangers&rdquo;. Expect relaxed, encouraging lessons, simple tips you can use right away and lots of rallies."},
]
def coach_eval(c):
    if not c.get("evaluation"):
        return ""
    q, who = c["evaluation"]
    return f'<figure class="coach-eval"><blockquote>&ldquo;{q}&rdquo;</blockquote><figcaption>{who}</figcaption></figure>'
def coach_feature(c, button="", short=False, only=None, about=False):
    """only="slot" or "slot2": show just that photo, so About and Lessons don't repeat the same pair."""
    if only == "slot2" and c.get("slot2") and has_photo(c["slot2"]):
        c = dict(c, slot=c["slot2"], alt=c["alt2"], slot2=None)
    elif only:
        c = dict(c, slot2=None)
    second = photo(c["slot2"], c["alt2"], "coach-photo-2") if c.get("slot2") and has_photo(c["slot2"]) else ""
    cls = "coach-feature two-photos" if second else "coach-feature"
    return f"""<article class="{cls}">
      {photo(c["slot"], c["alt"], "coach-photo-1")}{second}
      <div class="coach-text">
        <div class="ct-main"><h3>{c["name"]}</h3>
        <p class="role">{c["role"]}</p>
        <p>{c["about"] if about and c.get("about") else c["short"] if short and c.get("short") else c["bio"]}</p></div>
        <div class="ct-side">{ticks(c["highlights"]) if c.get("highlights") else ""}{coach_eval(c)}{button}</div>
      </div>
    </article>"""
def coach_byline():
    """Small "Coached by ..." line for the top of Lessons; links to the full profile."""
    if not COACHES:
        return ""
    c = COACHES[0]
    meta = ""
    if c.get("byline"):
        meta = '<span class="cb-meta">' + " &middot; ".join(f'<span class="nowrap">{x.strip()}</span>' for x in c["byline"].split("&middot;")) + "</span>"
    return f'\n    <a class="coach-byline" href="/lessons/#coach">{ICON["medal"]}<span class="cb-text"><b>Coached by {c["name"]}</b>{meta}</span></a>'

# About: Lotus milestones, oldest first. (date, title, one line, optional (link, label))
MILESTONES = [  # (date, title, one line, optional (link, label), optional (photo slot, alt))
    ("June 2025", "Our first outdoor event", "Where it all began: our very first Lotus First Rally session was played outdoors under the lights.", None,
     ("home-moment-1", "Players laughing on an outdoor court at night with practice balls everywhere, at the first Lotus First Rally session")),
    ("October 2026", "BTS ARMY Lessons", "First Rally sessions for BTS ARMY Toronto fans, with a Lucky Draw at each one.", ("/lucky-draw/", "See the winners"),
     ("lucky-army-3", "A BTS ARMY Lessons Lucky Draw winner holding her red ball and Canada maple plush beside the prize box")),
    ("November 2026", "Purple Rally: K&#8209;Pop Pickleball Party", "Music, karaoke, Korean&#8209;inspired snacks and our very first Ramen Cup.", ("/events/purple-rally/", "Relive the party"),
     ("about-purple-rally", "Players with paddles under a purple balloon arch at Purple Rally")),
    ("December 2026", "The Social Rally, hosted by PB&amp;JAM", "Derek led the beginner coaching and taught 12 new players their first steps in pickleball.", ("/events/special-events/#social-rally", "See the photos"),
     ("about-social-rally", "New players with paddles and name tags around the Lotus banner at The Social Rally")),
]
def milestones():
    items = "".join(
        f'<li><p class="tl-date">{d}</p>' + (photo(ph[0], ph[1], "tl-photo") if ph and has_photo(ph[0]) else "")
        + f'<h3>{t}</h3><p>{x}</p>'
        + (f'<a class="text-link" href="{l[0]}">{l[1]}</a>' if l else "") + "</li>"
        for d, t, x, l, ph in MILESTONES)
    return f"""<section class="milestones" aria-labelledby="milestones-h">
  <div class="wrap">
    <div class="section-head"><p class="kicker">Our story so far</p><hr class="rule"><h2 id="milestones-h">Lotus milestones</h2></div>
    <ol class="timeline">{items}</ol>
  </div>
</section>
"""
def booking_card(button, facts):
    """'How booking works' beside a program page's FAQ, with the key facts and the booking button."""
    return f'''<aside class="how-book" aria-labelledby="hb-h">
      <h2 id="hb-h">How booking works</h2>
      <ol class="mini-steps">
        <li><b>Send a request.</b> Tell us when you&rsquo;re free. No payment needed yet.</li>
        <li><b>We confirm by email</b> within 24 hours, with the time, place and price.</li>
        <li><b>Show up and play.</b> Paddles provided.</li>
      </ol>
      <p class="hb-facts">{facts}</p>
      {button}
    </aside>'''
# Everything Derek does at Lotus, shown as chips in "Meet the one-man team behind Lotus".
ONE_MAN_ROLES = ["Head Beginner Coach", "Event Planner", "Photographer", "Social Media Specialist",
                 "Vibe Coder", "AI Expert", "Snack Buyer", "Creator of Danny &amp; Lou"]
def coaches_section(kicker, button="", short=False, only=None, about=False, quote=None, compact=False):
    if not COACHES:
        return ""
    items = "".join(coach_feature(c, button, short, only, about) for c in COACHES)
    if quote:  # one player's words right under the card
        items += f'<div class="coach-quote">{quote_html(quote)}</div>'
    roles = '<p class="roles">' + '<span aria-hidden="true">&nbsp;&nbsp;&middot;</span>&nbsp; '.join(f"<span>{r}</span>" for r in ONE_MAN_ROLES) + "</p>"
    if len(COACHES) == 1 and compact:  # Lessons: a short "Your coach" heading, the full story lives on About
        head = '<p class="kicker">Your coach</p><hr class="rule"><h2>Meet your coach</h2>' + roles
    elif len(COACHES) == 1:  # Derek runs Lotus on his own: say so
        head = ('<p class="kicker">Founder, coach and everything in between</p><hr class="rule"><h2>Meet the one&#8209;man team behind Lotus</h2>'
                '<p class="muted">Derek does it all at Lotus, from every lesson to this website.</p>'
                '<p class="roles">' + '<span aria-hidden="true">&nbsp;&nbsp;&middot;</span>&nbsp; '.join(f"<span>{r}</span>" for r in ONE_MAN_ROLES) + "</p>")
    else:
        head = f'<p class="kicker">{kicker}</p><hr class="rule"><h2>Meet the coaches</h2>'
    return f"""<section class="coaches" id="coach">
  <div class="wrap">
    <div class="section-head">{head}</div>
    {items}
  </div>
</section>
"""
def coach_card(c):
    if c.get("photo"):
        pic = f'<img src="{c["photo"]}" alt="" width="128" height="128" loading="lazy">'
    else:
        pic = "".join(w[0] for w in c["name"].split()[:2]).upper()
    return f'<article class="card coach"><div class="avatar">{pic}</div><div><h3>{c["name"]}</h3><p class="role">{c["role"]}</p><p>{c["bio"]}</p></div></article>'

CONSENT = "Yes, email me Lotus news, events and openings. I can unsubscribe at any time."
INTERESTS = [("first-rally", "First Rally"), ("lessons", "Lessons"), ("socials", "Social Play"), ("events", "Events")]
# Spam trap: a hidden field only bots fill. Its name and label mean nothing to browser autofill,
# and forms.js only drops a submission if it's filled AND sent within seconds of the page opening.
HONEYPOT = '<div class="hp" aria-hidden="true"><label>Leave this empty <input name="lpa_hp" tabindex="-1" autocomplete="off" data-lpignore="true" data-1p-ignore></label></div>'

def signup_form(source, title, text, checked=()):
    boxes = "".join(f'<label class="chip"><input type="checkbox" name="interest" value="{v}"{" checked" if v in checked else ""}><span>{t}</span></label>' for v, t in INTERESTS)
    return f'''<section id="notify">
  <div class="wrap">
    <div class="form-card">
      <div class="form-intro">
        <p class="kicker">Stay in the loop</p>
        <hr class="rule">
        <h2>{title}</h2>
        <p class="muted">{text}</p>
      </div>
      <form class="form" data-form="signup" data-source="{source}" data-done="You're on the list. We'll email you when there's something new." novalidate>
        <div class="field-row">
          <label class="field">Email<input type="email" name="email" autocomplete="email" required maxlength="254" placeholder="you@example.com"></label>
          <label class="field">First name <span class="opt">(optional)</span><input type="text" name="name" autocomplete="given-name" maxlength="80"></label>
        </div>
        <fieldset class="chips"><legend>I'm interested in</legend>{boxes}</fieldset>
        <label class="check"><input type="checkbox" name="consent" required data-text="{CONSENT}"><span>{CONSENT}</span></label>
        {HONEYPOT}
        <button class="btn" type="submit">Get notified</button>
        <p class="form-status" role="status" aria-live="polite"></p>
        <p class="fine">We only use your email for Lotus updates. See our <a href="/privacy/">privacy notice</a>.</p>
      </form>
    </div>
  </div>
</section>'''

def enquiry_form(kind, title, text, fields, button, extra=""):
    """kind: corporate | partnership | general (general shows a topic picker). extra: HTML under the intro."""
    rows = []
    if kind == "general":
        rows.append('<label class="field">What is it about?<select name="kind">'
                    '<option value="general">General question</option>'
                    '<optgroup label="Lessons">'
                    '<option value="first-rally">Seed &middot; First Rally</option>'
                    '<option value="clinic">Sprout &middot; Beginner Clinic</option>'
                    '<option value="road">Bud &middot; Prepare for Open Play</option>'
                    '<option value="development">Grow &middot; Player Development</option>'
                    '<option value="private">Omakase &middot; Private Lessons</option>'
                    '<option value="group">Nakama &middot; Private Group Lessons</option>'
                    '<option value="drilling">Dojo &middot; Drilling Sessions</option>'
                    '</optgroup>'
                    '<option value="social">Social Play (Day or Night Play)</option>'
                    '<option value="corporate">Lotus for Teams (team building)</option>'
                    '<option value="partnership">Partnership or sponsorship</option>'
                    '</select></label>')
    else:
        rows.append(f'<input type="hidden" name="kind" value="{kind}">')
    rows.append('<div class="field-row"><label class="field">Your name<input type="text" name="name" autocomplete="name" required maxlength="80"></label><label class="field">Email<input type="email" name="email" autocomplete="email" required maxlength="254"></label></div>')
    if "organisation" in fields or "groupSize" in fields:
        org = '<label class="field">Organization <span class="opt">(optional)</span><input type="text" name="organisation" autocomplete="organization" maxlength="120"></label>' if "organisation" in fields else ""
        size = '<label class="field">Group size <span class="opt">(approx.)</span><input type="text" name="groupSize" inputmode="numeric" maxlength="40" placeholder="e.g. 20"></label>' if "groupSize" in fields else ""
        rows.append(f'<div class="field-row">{org}{size}</div>')
    if "dates" in fields:
        rows.append('<label class="field">Preferred dates <span class="opt">(optional)</span><input type="text" name="dates" maxlength="120" placeholder="e.g. a weekday evening in March"></label>')
    rows.append('<label class="field">Message<textarea name="message" rows="5" required maxlength="2000"></textarea></label>')
    return f'''<section id="enquire">
  <div class="wrap">
    <div class="form-card">
      <div class="form-intro">
        <p class="kicker">Get in touch</p>
        <hr class="rule">
        <h2>{title}</h2>
        <p class="muted">{text}</p>
        {extra or f'<p class="muted">Prefer Instagram? <a href="{DM}" target="_blank" rel="noopener">Send us a message</a>.</p>'}
      </div>
      <form class="form" data-form="enquiry" data-done="Thanks! We've got your message and will reply by email." novalidate>
        {"".join(rows)}
        {HONEYPOT}
        <button class="btn" type="submit">{button}</button>
        <p class="form-status" role="status" aria-live="polite"></p>
        <p class="fine">We use your details only to reply to you. See our <a href="/privacy/">privacy notice</a>.</p>
      </form>
    </div>
  </div>
</section>'''


# ---- Preview password ("Coming soon" screen) --------------------------------
# While GATE_SHA256 is set, the pages in GATE_PAGES ask for a password first, remembers it in
# that browser, and the site tells search engines not to list it. At launch, set
# GATE_SHA256 = None and rebuild. To change the password, put the SHA-256 of the
# new one here:  python3 -c "import hashlib;print(hashlib.sha256(b'NEW').hexdigest())"
# It's a "please don't look yet" screen, not real security: it keeps casual
# visitors and forwarded links out, but the pages themselves are still public.
GATE_SHA256 = None  # launched December 13, 2026 (was the lotus2026 preview password)
GATE_PAGES = ["/"]  # only the home page is password protected; every other page is open
def gate_head(path):
    if not GATE_SHA256 or path not in GATE_PAGES:
        return ""
    return ('\n<meta name="robots" content="noindex, nofollow">'
            '\n<style>html.gate-locked body > *{display:none !important}html.gate-locked body > #lotus-gate{display:flex !important}</style>'
            f'\n<script>(function(){{var h="{GATE_SHA256}";window.LOTUS_GATE=h;try{{if(localStorage.getItem("lpa-gate")===h)return}}catch(e){{}}document.documentElement.classList.add("gate-locked")}})();</script>')

def smart_quotes(html):
    """Typographic apostrophes and quotes in visible text only (tags, scripts and styles are left alone)."""
    parts = re.split(r"(<script\b.*?</script>|<style\b.*?</style>|<[^>]+>)", html, flags=re.S)
    for i in range(0, len(parts), 2):
        t = re.sub(r"(?<=\w)'(?=\w)", "\u2019", parts[i])
        t = re.sub(r'"([^"<>]+)"', "\u201c\\1\u201d", t)
        parts[i] = t
    html = "".join(parts)
    # Form thank-you messages live in an attribute but are shown as text.
    return re.sub(r'data-done="([^"]*)"', lambda m: 'data-done="' + re.sub(r"(?<=\w)'(?=\w)", "\u2019", m.group(1)) + '"', html)

def page(path, title, desc, body, extra_head="", forms=False, sticky="rally", minimal=False, robots="", seo_title=""):
    cur = ' aria-current="page"'
    def nav_link(h, t):
        hint = f'<span class="nav-hint">{NAV_HINTS[h]}</span>' if h in NAV_HINTS else ""
        cls = ' class="nav-sub"' if h in NAV_SUB else ""
        return f'<a href="{h}"{cls}{cur if h == path else ""}><span class="nav-t">{t}</span>{hint}</a>'
    chev = '<svg class="nav-chev" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg>'
    def nav_drop(drop):
        top, label, items = drop
        on = " is-current" if path in [h for h, _ in items] else ""
        return (f'<div class="nav-drop{on}"><a class="nav-drop-t" href="{top}">{label}{chev}</a>'
                f'<span class="nav-group" aria-hidden="true">{label}{chev}</span>'
                f'<div class="nav-drop-menu" role="group" aria-label="{label}">'
                + "".join(nav_link(h, t) for h, t in items) + '</div></div>')
    drops = {d[0]: d for d in NAV_DROPS}
    in_drop = {h for d in NAV_DROPS for h, _ in d[2]}
    links = "".join(nav_drop(drops[h]) if h in drops else ("" if h in in_drop else nav_link(h, t)) for h, t in PRIMARY)
    more = '<span class="nav-label">For organizations</span>' + "".join(
        f'<a class="nav-more" href="{h}"{cur if h == path else ""}><span class="nav-t">{t}</span>'
        + (f'<span class="nav-hint">{NAV_HINTS[h]}</span>' if h in NAV_HINTS else "") + '</a>' for h, t in ORGS)
    full_title = seo_title or (title if path == "/" else f"{title} · Lotus Pickleball Academy")
    # Business details for Google on every page (Home already passes them in extra_head).
    if path != "/" and "ORG_LD" in globals() and '"SportsOrganization"' not in extra_head:
        extra_head = ld(ORG_LD) + extra_head
    slug = "home" if path == "/" else path.strip("/").replace(".html", "") or "home"
    # On the First Rally page, the header button books instead of reloading the page (same label so the menu never shifts).
    head_btn = ('<a class="btn{x}" href="/book/?for=first-rally">Try pickleball</a>' if path == "/first-rally/"
                else '<a class="btn{x}" href="/first-rally/">Try pickleball</a>')
    foot = lambda items: "".join(f'<li><a href="{h}">{t}</a></li>' for h, t in items)
    menu_icon = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>'
    # The phone menu's button also names the session it leads to.
    menu_btn = (head_btn if path == "/first-rally/"
                else '<a class="btn{x}" href="/first-rally/">Try pickleball <span class="btn-sub">&middot; First Rally</span></a>')
    head_tools = "" if minimal else (
        f'<nav class="nav" id="site-nav" aria-label="Main">{links}{more}{menu_btn.format(x="")}</nav>'
        + head_btn.format(x=" sm head-book")
        + f'<a class="head-ig" href="{IG}" target="_blank" rel="noopener" aria-label="Follow Lotus on Instagram" title="Follow us on Instagram">{ICON["instagram"]}</a>'
        + f'<button class="menu-btn" type="button" aria-controls="site-nav" aria-expanded="false" aria-label="Open menu">{menu_icon}</button>')
    # Phones: a bar that slides up once the visitor scrolls past the top.
    sticky_bar = {
        "rally": '<aside class="sticky-cta" aria-label="Get started" hidden><span>New here?</span><a class="btn sm gold" href="/first-rally/">Try pickleball</a></aside>',
        "book": '<aside class="sticky-cta" aria-label="Get started" hidden><span>Never played?</span>' + cta("Book your First Rally", "lesson", "btn sm gold", "first-rally") + '</aside>',
    }.get(sticky, "")
    scripts = f'<script src="/assets/site.js?v={V}" defer></script>' + (f'\n<script src="/assets/forms.js?v={V}" defer></script>' if forms else "")
    html = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{full_title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{SITE}{path}">{robots}{gate_head(path)}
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
<body data-page="{slug}">
<a class="skip" href="#main">Skip to content</a>
<header class="site-head">
  <div class="wrap head-in">
    <a class="brand" href="/"><img src="/assets/logo-160.webp" alt="" width="160" height="124"><span><b>Lotus</b>Pickleball Academy</span></a>
    {head_tools}
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="site-foot">
  <div class="wrap">
    <div class="foot-in">
      <div class="foot-main">
        <div class="foot-brand"><img src="/assets/logo-160.webp" alt="" width="160" height="124"><span><b>Lotus</b>Pickleball Academy</span></div>
        <p class="foot-motto">Bringing people together through pickleball.</p>
        <p class="foot-loc">{ICON["pin"]}Toronto, Ontario</p>
        <div class="ctas foot-ctas"><a class="btn sm gold" href="/first-rally/">Try pickleball</a><a class="btn sm ghost" href="/book/">Book a session</a></div>
        <div class="foot-social"><a class="foot-ig" href="{IG}" target="_blank" rel="noopener">{ICON["instagram"]}@lotuspickleballacademy_to</a><a class="foot-ig" href="{WA}" target="_blank" rel="noopener">{ICON["whatsapp"]}WhatsApp community</a><a class="foot-ig foot-mail" href="mailto:{EMAIL}">{ICON["mail"]}<span>{EMAIL.replace("@", "@<wbr>")}</span></a><a class="foot-dm" href="{DM}" target="_blank" rel="noopener">Message us</a></div>
      </div>
      <div class="foot-links">
        <div>
          <h2>Learn&nbsp;· Play&nbsp;· Experience</h2>
          <ul>{foot(PLAY_LINKS)}<li><a href="/pickleball/">What is pickleball?</a></li><li><a href="{PHRASE_PAGE}">Phrase of the Month</a></li><li><a href="/first-rally/">First Rally</a></li><li><a href="/book/">Book a session</a></li></ul>
        </div>
        <div>
          <h2>About</h2>
          <ul>{foot([("/about/", "About"), (MASCOTS_PAGE, "Our Happiness Managers"), ("/corporate/", "Lotus for Teams"), ("/partnerships/", "Partnerships"), ("/contact/", "Contact")])}</ul>
        </div>
      </div>
    </div>
    <div class="foot-bottom"><p class="copy">&copy; <span id="year">2026</span> Lotus Pickleball Academy</p><a href="/privacy/">Privacy</a></div>
  </div>
</footer>
{sticky_bar}
{scripts}
</body>
</html>
'''
    html = re.sub(r"<(h1|h2)(?![^>]*keep-em)([^>]*)>(.*?)</\1>",
                  lambda m: f"<{m.group(1)}{m.group(2)}>" + m.group(3).replace("<em>", "").replace("</em>", "") + f"</{m.group(1)}>",
                  html, flags=re.S)
    out = ROOT + (path if path.endswith(".html") else path + "index.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    # A field label with an "(optional)" note keeps both on one line (labels are grids).
    html = re.sub(r'(<label class="field">)([^<]+ <span class="opt">[^<]*</span>)', r'\1<span>\2</span>', html)
    html = smart_quotes(html)
    open(out, "w").write(html)

# ================================================================= Home
org = {"@context": "https://schema.org", "@type": "SportsOrganization", "name": "Lotus Pickleball Academy",
       "url": SITE + "/", "logo": SITE + "/assets/logo-480.png", "sport": "Pickleball",
       "slogan": "Bringing people together through pickleball",
       "description": "A Toronto pickleball community: lessons, Social Play and signature cultural events.",
       "areaServed": "Toronto, Ontario", "email": EMAIL, "sameAs": [IG],
       "address": {"@type": "PostalAddress", "addressLocality": "Toronto", "addressRegion": "ON", "addressCountry": "CA"},
       "founder": {"@type": "Person", "name": "Derek"}}
ORG_LD = org
# Home: a few facts above the reviews
HOME_STATS = ('<ul class="stats-strip">'
    + "".join(f'<li><b>{n}</b><span>{t}</span></li>' for n, t in [
        ("100+", "beginners taught"), ("2025", "playing together since"),
        ("5", "stages on the Lotus path"), ("NCCP", "certified coaching")])
    + "</ul>")
page("/", "Lotus Pickleball Academy · Pickleball in Toronto",
     "Asian-inspired pickleball in Toronto: beginner lessons, Social Play and cultural events like K-pop parties and ramen round robins, with warm hospitality. Everyone's welcome.",
next_up() + f'''<section class="hero">
  <div class="wrap hero-grid">
    <div class="hero-copy">
      <h1 class="keep-em">Your <em>pickleball</em> journey <span class="nowrap">starts here.</span></h1>
      <p class="lede">Never played? Start with <a class="lede-link" href="/first-rally/">First Rally</a>, a relaxed one&#8209;hour intro. From there, the <a class="lede-link" href="/lessons/#lessons">Lotus path</a> takes you all the way to joining games on your own.</p>
      <div class="ctas hero-ctas"><a class="btn" href="/first-rally/">Try pickleball</a><a class="text-link" href="/socials/">or join Social Play</a></div>
      <ul class="reassure">
        <li>No experience needed</li>
        <li>Paddles provided</li>
      </ul>
      <p class="hero-trust">{ICON["pin"]}<span><span class="nowrap"><b>Toronto</b> &middot; Certified coach</span><span class="ht-sep"> &middot; </span><span class="ht-3 nowrap">100+ beginners taught</span></span></p>
    </div>
    {photo("home-hero", "Eleven smiling players with paddles lined up at the net during Social Play at Picktopia Racquet Sports in Scarborough", "hero-photo", eager=True, caption="Social Play at Picktopia Racquet Sports &ndash; Scarborough")}
  </div>
</section>

<section class="newbie">
  <div class="wrap split">
    <div class="newbie-media">
      {photo("home-first-rally", "A coach showing two new players how to hold a paddle and hit their first shots at a First Rally on an indoor court", caption="First Rally with the Malaysians in Toronto community")}
      {featured_quote()}
    </div>
    <div>
      <p class="kicker">Learn with Lotus Academy</p>
      <hr class="rule">
      <p class="newbie-q">New to pickleball?</p>
      <h2>Start with First Rally</h2>
      <p class="muted"><b>What's pickleball?</b> Think tennis meets ping‑pong on a smaller court: easy to learn and social from day one. <a class="text-link inline-link" href="/pickleball/">Learn more about pickleball</a></p>
      <p class="mini-path-label">Your journey &middot; The Lotus path</p>
      <ol class="mini-path">
        <li class="on"><a href="/first-rally/">{icon("seed", "mp-ico")}<span><b>Seed</b> &middot; First Rally <span class="mp-tag">You start here</span></span></a></li>
        <li><a href="{CLINIC_PAGE}">{icon("sprout", "mp-ico")}<span><b>Sprout</b> &middot; Beginner Clinic</span></a></li>
        <li><a href="{ROAD_PAGE}">{icon("bud", "mp-ico")}<span><b>Bud</b> &middot; Prepare for Open Play</span></a></li>
        <li><a href="/lessons/#bloom">{icon("bloom", "mp-ico")}<span><b>Bloom</b> &middot; Ready for Open Play</span></a></li>
        <li><a href="/lessons/#grow">{icon("grow", "mp-ico")}<span><b>Grow</b> &middot; Player Development</span></a></li>
      </ol>
      <div class="ctas"><a class="btn" href="/first-rally/">See how First Rally works</a></div>
      <p class="already">Already playing? <a href="/socials/">Join Social Play</a> or <a href="/private-lessons/">book a private lesson</a>.</p>
    </div>
  </div>
</section>


{moments()}
<section class="deep">
  <div class="wrap">
    <div class="section-head">
      <p class="kicker">Experience with Lotus Events</p>
      <hr class="rule">
      <h2>Pickleball, but make it a celebration</h2>
    </div>
    <div class="grid three ev-scroll">
      {photo_card("event-purple-rally", "Players with paddles in front of a purple balloon arch at Purple Rally", "music", PURPLE_TITLE, "A K&#8209;pop&#8209;inspired pickleball gathering with music, karaoke and Korean&#8209;inspired snacks.", when("purple-rally"), theme="purple", link=(PURPLE_PAGE, "See photos &amp; video"))}
      {photo_card("event-ramen-cup", "A Ramen Cup player in a purple shirt lunging for a low shot while his partner watches", "bowl", "Ramen Cup", "A friendly, themed round robin with a competitive edge and a delicious twist.", when("ramen-cup"), theme="ink", link=(RAMEN_PAGE, "See photos &amp; video"))}
      {photo_card("event-special", "Smiling players with paddles holding a Malaysian flag at the net during a Lotus special event", "spark", "Special Events", "Seasonal celebrations, tournaments and collaborations with partners we love.", theme="gold", link=(SPECIAL_PAGE, "See our special events"))}
    </div>
    <div class="ctas" style="margin-top:28px"><a class="btn gold" href="/events/">Explore our events</a>{'<a class="btn ghost" href="/events/#champions">See the Championship Wall</a>' if CHAMPIONS else ""}</div>
  </div>
</section>


{testimonials(skip_featured=True, fill=3, intro=HOME_STATS)}<section class="orgs-row">
  <div class="wrap">
    <p class="kicker">For organizations</p>
    <div class="org-links">
      <a href="/corporate/">{icon("corporate")}<span><b>Lotus for Teams</b>Team building and company events on the court</span></a>
      <a href="/partnerships/">{icon("partner")}<span><b>Partnerships</b>Sponsorships, activations and co-branded experiences</span></a>
    </div>
  </div>
</section>

''' + signup_form("home", "Join the Lotus community", "Hear about new First Rallies, Social Play and events first."), ld(org), forms=True)

# ================================================================= Lessons
lesson_faq = [
 ("I've never played. Where do I start?", "First Rally. It's made for people who have never played, and it's the easiest way to try pickleball and meet other new players."),
 ("Which lesson is right for me?", "Follow the Lotus path: Seed (First Rally) if you've never played, Sprout (the 4&#8209;week Beginner Clinic) to build real skills, Bud (Prepare for Open Play) to learn how open play works, Bloom when you're ready to join open play on your own and Grow (Player Development) to keep improving. Omakase (Private Lessons), Nakama (Private Group Lessons) and Dojo (Drilling Sessions) are extra ways to learn alongside the path: see <a href='/private-lessons/'>Opportunities Beyond the Path</a>. Not sure? Send us a message and we'll recommend one."),
 ("What should I bring?", "Just sport shoes and a water bottle. Paddles are provided, or bring your own if you have one."),
 ("How long is a lesson?", "Seed (First Rally) and Omakase (Private Lessons) are 1 hour. Sprout (Beginner Clinic) is 4 weekly 1&#8209;hour sessions, and Bud (Prepare for Open Play) is one 2&#8209;hour session. For other programs, ask us when you book."),
 ("How much do lessons cost?", "Rates depend on the program and group size. Send us a booking request or a message and we'll share current pricing."),
]
PATH_STAGES = [("seed", "Seed"), ("sprout", "Sprout"), ("bud", "Bud"), ("bloom", "Bloom"), ("grow", "Grow")]
def path_tracker(i):
    """Small 'You're here' strip for a program page: the four Lotus path stages, the current one highlighted."""
    steps = "".join(
        f'<span class="pt-step{" on" if n == i else ""}"><span class="pt-node">{ICON[k]}</span><span class="pt-name">{name}</span></span>'
        for n, (k, name) in enumerate(PATH_STAGES))
    return (f'\n    <a class="path-track" href="/lessons/#lessons">'
            f'<span class="pt-steps" aria-hidden="true">{steps}</span>'
            f'<span class="pt-note">You&rsquo;re here: stage {i + 1} of the Lotus path <span class="sr-only">({PATH_STAGES[i][1]}). See the full path</span></span></a>')

LW_TEASER = f'''
    <figure class="lw-quote-mini">
      <blockquote><p>&ldquo;Kindness is costless but priceless.&rdquo;</p></blockquote>
      <figcaption>The Lotus Way &middot; <a href="/about/#lotus-way">How we coach</a></figcaption>
    </figure>'''
page("/lessons/", "The Lotus Path for Beginners",
     "Pickleball lessons in Toronto on the Lotus path, from seed to bloom: Seed (First Rally), Sprout (Beginner Clinic), Bud (Prepare for Open Play), Bloom (Ready for Open Play) and Grow (Player Development).",
head_block("The Lotus Path for Beginners", "Learn pickleball,<br>one stage at a time.",
           "A step&#8209;by&#8209;step program that takes you from your very first rally to joining open play with confidence. Start wherever fits your level.", "lessons-hero", "Derek coaching two players on an outdoor court on a sunny day",
           ctas=cta("Book a lesson", "lesson", "btn") + '<a class="text-link" href="#lessons">or browse lessons</a>',
           after='<a class="new-start" href="/first-rally/"><b>New to pickleball?</b> Start with First Rally, our one&#8209;hour intro for first&#8209;timers</a>') + f'''
<nav class="jump-nav" aria-label="On this page">
  <div class="wrap"><span class="jn-label">On this page</span><a href="#lessons">The Lotus Path</a><a href="#open-play">Open play</a><a href="#grow-in-action">Grow</a><a href="#beyond">Beyond the Path</a><a href="#coach">Your coach</a><a href="#lesson-faq">FAQ</a></div>
</nav>
<section class="path-sec" id="lessons" style="padding-top:12px">
  <div class="wrap">
    <div class="section-head"><p class="kicker">The Lotus path</p><hr class="rule"><h2>From seed to bloom, and beyond</h2>
      <p class="muted">Every player starts as a seed. Start wherever fits you, and grow one stage at a time.</p></div>
    <ol class="lpath">
      {"".join(lotus_path_stage(*st) for st in LOTUS_PATH)}
    </ol>
  </div>
</section>
{open_play_section()}<section class="grow-sec" id="grow-in-action" style="padding-top:0">
  <div class="wrap">
    <div class="section-head"><p class="kicker">Stage 5 &middot; Grow</p><hr class="rule"><h2>Grow in action</h2>
      <p class="muted">A look inside Player Development: focused drills, real feedback and lots of reps.</p></div>
    <div class="grow-media">
      {head_video("/assets/video/grow-drill.mp4", "grow-video", "Player Development drill: a player returns balls fed by the coach on an indoor court")}
      {photo("grow-2", "A coach and three players smiling on an indoor court, two of them holding up pickleballs")}
    </div>
    <div class="ctas grow-ctas">{cta("Book Grow", "lesson", "btn", "development")}</div>
  </div>
</section>
<section class="beyond-sec" id="beyond" style="padding-top:0">
  <div class="wrap">
    <div class="section-head"><p class="kicker">Beyond the path</p><hr class="rule"><h2>Opportunities Beyond the Path</h2>
      <p class="muted">Want coaching built around you? Book on its own or alongside the path.</p></div>
    <div class="beyond-tiles">
      <a href="/private-lessons/#options">{icon("private")}<span><b>Omakase</b><small>Private Lessons</small>One&#8209;on&#8209;one coaching built around your goals.</span></a>
      <a href="/private-lessons/#options">{icon("group")}<span><b>Nakama</b><small>Private Group Lessons</small>A private session for your own group of 2&ndash;6.</span></a>
      <a href="/private-lessons/#options">{icon("drill")}<span><b>Dojo</b><small>Drilling Sessions</small>Lots of reps on one skill: dinks, drives, drops or resets.</span></a>
    </div>
    <p class="beyond-more"><a class="text-link" href="/private-lessons/">See all three</a></p>
  </div>
</section>
{coaches_section("Coaching", cta("Book a private lesson", "lesson", "btn", "private"), short=True, only="slot2", compact=True)}<div class="wrap lw-after-coach">{LW_TEASER}</div>
{testimonials(show=3)}
<section id="lesson-faq">
  <div class="wrap faq-book">
    <div class="faq-col">
      <div class="section-head"><p class="kicker">Questions</p><hr class="rule"><h2>Lesson FAQ</h2></div>
      {faq(lesson_faq)}
    </div>
    <div class="how-book">
      <h2>How booking works</h2>
      <ol class="mini-steps">
        <li><b>Send a request.</b> Pick a lesson and tell us when you're free. No payment needed yet.</li>
        <li><b>We confirm by email</b> within 24 hours, with the time, place and price.</li>
        <li><b>Show up and play.</b> Paddles provided.</li>
      </ol>
    </div>
  </div>
</section>
''' + band("Not sure where to start?", "Tell us your level and what you'd like to work on. We'll point you to the right lesson.", cta("Book a lesson", "lesson", "btn gold") + '<a class="btn ghost" href="/socials/">Or join Social Play</a>'),
ld(faq_ld(lesson_faq)), seo_title="The Lotus Path for Beginners · Pickleball Lessons in Toronto")

# ================================================================= Private Lessons (Beyond the Path)
private_faq = [
 ("Who are private lessons for?", "Anyone who wants coaching built around them: brand&#8209;new players who&rsquo;d rather learn one&#8209;on&#8209;one, players on the Lotus path who want extra help and anyone working on a specific shot."),
 ("Can I bring friends?", "Yes. Nakama (Private Group Lessons) is a private session for your own group of 2&ndash;6 friends, family or coworkers."),
 ("What should I bring?", "Just sport shoes and a water bottle. Paddles are provided, or bring your own if you have one."),
 ("How long is a session?", "Omakase (Private Lessons) is 1 hour. For Nakama and Dojo, tell us what you&rsquo;d like when you book and we&rsquo;ll suggest a length."),
 ("How much does it cost?", "Rates depend on the session and group size. Send us a booking request or a message and we&rsquo;ll share current pricing."),
]
page("/private-lessons/", "Opportunities Beyond the Path",
     "Private pickleball lessons in Toronto with Lotus Pickleball Academy: Omakase one-on-one lessons, Nakama private group lessons for 2-6 and Dojo drilling sessions.",
head_block("Opportunities Beyond the Path", "Coaching built <em>around you</em>.",
           "One&#8209;on&#8209;one, with your own crew or focused drills on one skill. Book on its own or alongside the Lotus path.",
           "coach-derek", "Derek, founder and head coach, in a ready position on court with a paddle and ball",
           ctas=cta("Book a private lesson", "lesson", "btn", "private") + '<a class="text-link" href="#options">or see all three</a>',
           after='<a class="new-start" href="/lessons/"><b>Prefer a step&#8209;by&#8209;step plan?</b> Follow the Lotus path, from First Rally to Grow</a>') + f'''
<section class="improve-sec" id="options" style="padding-top:12px">
  <div class="wrap">
    <div class="section-head"><p class="kicker">Beyond the path</p><hr class="rule"><h2>Three ways to train</h2>
      <p class="muted">One&#8209;on&#8209;one, with your own group or focused drills.</p></div>
    <div class="grid two lesson-grid">
      {photo_card("lessons-private", "A coach and a player smiling for a selfie on an outdoor court, with paddles and a bag of practice balls", "private", 'Omakase <span class="prog-name">Private Lessons</span>', "&ldquo;Leave it to the coach.&rdquo; One&#8209;on&#8209;one coaching built around your goals.", length("private") + best("beginner and low&#8209;intermediate players") + price("private") + cta("Book a private lesson", "lesson", "btn sm", "private"))}
      {photo_card("lessons-group", "Two smiling players in Lotus shirts holding their paddles on an outdoor court", "group", 'Nakama <span class="prog-name">Private Group Lessons</span>', "&ldquo;Your crew.&rdquo; A private session for your own friends, family or coworkers.", best("groups of 2&ndash;6") + price("group") + cta("Book a group lesson", "lesson", "btn sm", "group"))}
      {photo_card("lessons-drilling", "A coach and a player smiling on an indoor court, with paddles and a full bag of practice balls", "drill", 'Dojo <span class="prog-name">Drilling Sessions</span>', "&ldquo;The practice hall.&rdquo; Lots of reps on one skill: dinks, drives, drops or resets.", best("sharpening a specific shot") + price("drilling") + cta("Book a drilling session", "lesson", "btn sm", "drilling"))}
    </div>
  </div>
</section>
{coaches_section("Coaching", cta("Book a private lesson", "lesson", "btn", "private"), short=True, only="slot2")}
<section id="private-faq">
  <div class="wrap faq-book">
    <div class="faq-col">
      <div class="section-head"><p class="kicker">Questions</p><hr class="rule"><h2>Private lesson FAQ</h2></div>
      {faq(private_faq)}
    </div>
    <div class="how-book">
      <h2>How booking works</h2>
      <ol class="mini-steps">
        <li><b>Send a request.</b> Pick a session and tell us when you're free. No payment needed yet.</li>
        <li><b>We confirm by email</b> within 24 hours, with the time, place and price.</li>
        <li><b>Show up and play.</b> Paddles provided.</li>
      </ol>
    </div>
  </div>
</section>
''' + band("Not sure which one fits?", "Tell us your level and what you'd like to work on. We'll point you to the right session.", cta("Book a lesson", "lesson", "btn gold", "private") + '<a class="btn ghost" href="/lessons/">See the Lotus Path</a>'),
ld(faq_ld(private_faq)), seo_title="Private Pickleball Lessons in Toronto · Lotus Pickleball Academy")

# ================================================================= The Greater Community (coming soon)
page("/community/", "The Greater Community",
     "The Greater Community: what's happening in the world of pickleball in Toronto. Coming soon from Lotus Pickleball Academy.",
f'''<section class="uc-page">
  <div class="wrap">
    <h1>The Greater Community</h1>
    {photo("community-under-construction", "Durian Danny in a yellow hard hat and safety vest, winking and giving a thumbs up beside an Under Construction sign and a traffic cone", "uc-art", eager=True)}
    <p class="uc-text">This page is currently under construction. Come back soon to see what&rsquo;s happening in the world of pickleball in Toronto.</p>
  </div>
</section>
''', robots='\n<meta name="robots" content="noindex">')

# ================================================================= Lotus Beginner Clinic
CLINIC_WEEKS = [
    ("Week 1", "Grip, serve and your first rallies",
     "Rules and scoring made simple, how to hold the paddle, a ready position that sets you up and serves and returns that land. We finish with forehand and backhand rallies."),
    ("Week 2", "Life at the kitchen line",
     "Why the kitchen matters and how to play near it: soft dinks, simple volleys and what to do in the space between the baseline and the net."),
    ("Week 3", "Moving as a team",
     "Footwork, where to stand in doubles, moving up to the net together and your first drop shots and resets to slow the game down."),
    ("Week 4", "Putting it all together",
     "Coached games where you use everything you've learned, plus simple doubles strategy: talking with your partner, choosing the right shot and building a point."),
]
CLINIC_FAQ = [
    ("Do I need to have played before?", "No. The clinic starts from the very beginning. If you'd like a taste first, <a href='/first-rally/'>Seed &middot; First Rally</a> is a relaxed one&#8209;hour try."),
    ("Do I have to come to all four weeks?", "Yes, please. Each week builds on the one before, so the clinic works best when you join all four."),
    ("What should I bring?", "Sport shoes, comfortable athletic clothing and a water bottle. Paddles are provided, or bring your own."),
    ("How much does it cost?", "Rates depend on the group size. Send us a booking request or a message and we'll share current pricing and the next start date."),
]
page(CLINIC_PAGE, "Sprout · Beginner Clinic",
     "Sprout · Beginner Clinic: a 4-week small-group pickleball program in Toronto, stage 2 of the Lotus path. Learn the serve, the kitchen, doubles movement and strategy, one week at a time.",
head_block("Beginner Clinic &middot; 4 weeks", "Beginner Clinic",
           "A 4&#8209;week small&#8209;group program that takes you from first rallies to playing a full doubles game with confidence. Each week builds on the last, in a relaxed and supportive group.",
           slot="clinic-hero", alt="Four smiling Beginner Clinic players touching paddles over the net on an indoor court",
           ctas=cta("Book the clinic", "lesson", "btn", "clinic") + '<a class="text-link" href="#weeks">or see the 4 weeks</a>',
           after=f'<div class="clinic-facts">{length("clinic")}{price("clinic")}</div>' + path_tracker(1) + coach_byline()) + f"""
<section id="weeks" style="padding-top:12px">
  <div class="wrap">
    <div class="section-head"><p class="kicker">The program</p><hr class="rule"><h2>What you'll learn, week by week</h2></div>
    <ol class="steps grid two clinic-weeks">
      {"".join(f'<li><h3><span class="sr-only">{w}: </span>{t}</h3><p>{d}</p></li>' for w, t, d in CLINIC_WEEKS)}
    </ol>
  </div>
</section>
<section style="padding-top:0">
  <div class="wrap">
    <div class="grid two org">
      <article class="card">{icon("first", "icon light")}<div><h3>Who it's for</h3><p>New players and anyone who has played a few times and wants a solid foundation. Ages 15+, all backgrounds.</p></div></article>
      <article class="card">{icon("group", "icon light")}<div><h3>How it works</h3><p>No more than 6 players per court, one coached hour a week for 4 weeks, with lots of rallies and games. Paddles provided.</p></div></article>
    </div>
  </div>
</section>
<section class="clinic-photos" style="padding-top:0">
  <div class="wrap">
    <div class="section-head"><p class="kicker">Inside the clinic</p><hr class="rule"><h2>Real rallies from week one</h2></div>
    <div class="grid two">
      {photo("clinic-1", "Two Beginner Clinic players smiling and ready at the kitchen line, seen from across the net on an indoor court")}
      {photo("clinic-2", "Two Beginner Clinic partners in a ready position with paddles up, watching the ball")}
    </div>
  </div>
</section>
{testimonials("What clinic players say", program="clinic")}<section id="faq" style="padding-top:0">
  <div class="wrap faq-book">
    <div class="faq-col">
      <div class="section-head"><p class="kicker">Questions</p><hr class="rule"><h2>Clinic FAQ</h2></div>
      {faq(CLINIC_FAQ)}
    </div>
    {booking_card(cta("Book the clinic", "lesson", "btn", "clinic"), "4 weeks &middot; Up to 6 players per court &middot; Ages 15+")}
  </div>
</section>
""" + band("Ready to build your game?", "Tell us when you're free and we'll save your spot in the next Beginner Clinic.",
           cta("Book the clinic", "lesson", "btn gold", "clinic") + '<a class="btn ghost" href="/first-rally/">Try First Rally first</a>'),
     ld(faq_ld(CLINIC_FAQ)), seo_title="Sprout · Beginner Clinic: 4-Week Pickleball Program in Toronto · Lotus Pickleball Academy")

# ================================================================= Lotus Prepare for Open Play
ROAD_TOPICS = [
    ("How open play works", "Paddle queues, rotations, how long games last and how to join a court full of strangers."),
    ("Calling the score", "Say the three numbers out loud with confidence and always know whose serve it is."),
    ("Court etiquette", "Line calls, calling &ldquo;ball on!&rdquo;, fetching stray balls and the paddle tap at the end of a game."),
    ("Playing with new partners", "Quick on&#8209;court talk like &ldquo;mine&rdquo;, &ldquo;yours&rdquo; and &ldquo;switch&rdquo;, and how to team up with someone you just met."),
    ("Handling harder hitters", "Blocks, resets and staying calm when the ball comes at you fast."),
    ("Practice open play", "Real rotating games with your coach watching, so your first drop&#8209;in isn&rsquo;t your first time."),
]
ROAD_OUTCOMES = ["Join a drop&#8209;in game and know how the rotation works", "Call the score and keep track of whose serve it is",
                 "Follow the etiquette regular players expect", "Talk with a new partner on court", "Stay calm against harder hitters"]
ROAD_FAQ = [
    ("What is open play?", "Drop&#8209;in sessions where players rotate in and out of doubles games with whoever is there. <a href='/socials/'>Lotus Day Play and Night Play</a> are a friendly place to start."),
    ("Is this for complete beginners?", "It's for players who know the basics: you can serve, return and keep a rally going. The <a href='/lessons/beginner-clinic/'>Beginner Clinic</a> or a few social games will get you there. Never played at all? Start with <a href='/first-rally/'>Seed &middot; First Rally</a>."),
    ("How is it different from the Beginner Clinic, and do I need it first?", "The <a href='/lessons/beginner-clinic/'>Beginner Clinic</a> teaches the skills: strokes, the kitchen and doubles movement over 4 weeks. Prepare for Open Play teaches you how to use them at a real drop&#8209;in: rotations, calling the score, etiquette and playing with strangers. That's why it comes next on the Lotus path. The clinic is the natural order on the Lotus path, but it isn&rsquo;t required: if you&rsquo;re already comfortable rallying, you can book this session directly."),
    ("What should I bring?", "Sport shoes, comfortable athletic clothing and a water bottle. Paddles are provided, or bring your own."),
    ("How much does it cost?", "Rates depend on the group size. Send us a booking request or a message and we'll share current pricing and the next date."),
]
page(ROAD_PAGE, "Bud · Prepare for Open Play",
     "Bud · Prepare for Open Play: one coached 2-hour small-group session in Toronto on how open play works: rotations, calling the score, etiquette and playing with new partners.",
head_block("Prepare for Open Play &middot; Get game&#8209;ready", "Prepare for Open Play",
           "The bridge from lessons to real open play. One coached 2&#8209;hour session on what happens at a drop&#8209;in: how games rotate, calling the score, the unwritten rules and holding your own with new partners.",
           slot="road-hero", alt="Four smiling players posing at the net on an orange indoor court, two making peace signs and one holding a paddle up high",
           ctas=cta("Book your spot", "lesson", "btn", "road") + '<a class="text-link" href="#cover">or see what we\'ll cover</a>',
           after=f'<div class="clinic-facts">{length("road")}{price("road")}</div>' + path_tracker(2) + coach_byline()) + f"""
<section id="cover" style="padding-top:12px">
  <div class="wrap">
    <div class="section-head"><p class="kicker">The session</p><hr class="rule"><h2>What we'll cover</h2></div>
    <ol class="steps grid two clinic-weeks">
      {"".join(f'<li><h3>{t}</h3><p>{d}</p></li>' for t, d in ROAD_TOPICS)}
    </ol>
  </div>
</section>
<section style="padding-top:0">
  <div class="wrap">
    <div class="road-goal">
      <div>
        <p class="kicker">You'll leave able to</p>
        {ticks(ROAD_OUTCOMES)}
      </div>
      <div class="road-goal-end">
        {icon("social", "icon light")}
        <p><b>The goal:</b> walk into your first open play feeling ready, not nervous.</p>
      </div>
    </div>
  </div>
</section>
<section class="clinic-photos" style="padding-top:0">
  <div class="wrap">
    <div class="section-head"><p class="kicker">Inside the session</p><hr class="rule"><h2>Reps before your first drop&#8209;in</h2></div>
    <div class="grid two">
      {photo("road-1", "A smiling player in a ready position on an outdoor court, surrounded by practice balls")}
      {photo("road-2", "A player waiting for the next ball on an outdoor court, beside a cart of practice balls")}
    </div>
  </div>
</section>
{testimonials("What players say", program="road", fill=1)}<section id="faq" style="padding-top:0">
  <div class="wrap faq-book">
    <div class="faq-col">
      <div class="section-head"><p class="kicker">Questions</p><hr class="rule"><h2>Prepare for Open Play FAQ</h2></div>
      {faq(ROAD_FAQ)}
    </div>
    {booking_card(cta("Book your spot", "lesson", "btn", "road"), "One 2&#8209;hour session &middot; Up to 6 players per court &middot; Ages 15+")}
  </div>
</section>
""" + band("Ready for your first public game?", "Tell us when you're free and we'll save your spot in the next Prepare for Open Play session.",
           cta("Book your spot", "lesson", "btn gold", "road") + '<a class="btn ghost" href="/lessons/beginner-clinic/">See the Beginner Clinic</a>'),
     ld(faq_ld(ROAD_FAQ)), seo_title="Bud · Prepare for Open Play: Get Ready for Public Pickleball in Toronto · Lotus Pickleball Academy")

# ================================================================= Socials
PLAY_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5.5v13l11-6.5z" fill="currentColor"/></svg>'
CHALLENGE_REEL = "https://www.instagram.com/reel/DfNBjyCRFiT/"  # Community Challenges video on Instagram
GATHER_POST = "https://www.instagram.com/p/DdmGl_ykUTl/"  # Community Gatherings photos on Instagram
RALLY_REEL = "https://www.instagram.com/reel/Dfqedr0xCGV/"  # First Rally video on Instagram
def reel_link(href, label, photo=False):
    lead = ICON["photo-cam"] if photo else PLAY_SVG
    return (f'<a class="reel-link" href="{href}" target="_blank" rel="noopener"><span class="rl-play">{lead}</span>'
            f'<span><b>{label}&nbsp;<span class="ig-only">{ICON["instagram"]}<span class="sr-only">Opens on Instagram</span></span></b></span></a>')
page("/socials/", "Social Play",
     "Lotus Day Play and Night Play, community challenges and gatherings in Toronto. Play regularly, meet new people and belong.",
head_block("Play with Lotus Community", 'Join a community with a touch of <em lang="ja">omotenashi</em>',
           "Social Play is drop&#8209;in doubles where everyone rotates partners: friendly games, new friends and a place to belong. <span class=\"lede-next\">Best if you can serve and keep a rally going. New to pickleball? Start with <a class=\"lede-link\" href=\"/first-rally/\">First Rally</a> to pick up the basics, <span class=\"nowrap\">then join us here.</span></span>", "socials-hero", "Two players jumping and laughing as they hold up the arms of a smiling friend holding paddles, on an indoor court",
           ctas='<a class="btn" href="#play">Find a game</a>',
           keep_em=True, under_title='<p class="h1-sub"><a href="/about/#lotus-way">What&rsquo;s omotenashi? See <span class="nowrap">The Lotus Way</span></a></p>') + f'''
<section style="padding-top:12px">
  <div class="wrap">
    <h2 class="sr-only">Ways to play</h2>
    <div class="play-duo" id="play">
      <article class="card play-card play-day">
        <img class="play-badge" src="/assets/photos/lotus-day-play.webp" alt="Lotus Day Play badge: a smiling red panda in a yellow headband hugging a pickleball" width="600" height="600" loading="lazy" decoding="async">
        <div>
          <h3>Lotus Day Play</h3>
          <p>Need your daytime pickleball fix? Join Social Play for doubles, snacks, laughter and plenty of balls flying off the court. Come solo or with friends!</p>
          <p class="play-note">{ICON["pin"]}<span>Pickleplex Social Club &ndash; Downsview</span></p>
          <a class="btn sm" href="{DAY_PLAY_WA}" target="_blank" rel="noopener">Join Day Play Community</a>
        </div>
      </article>
      {photo("socials-group", "Eleven smiling players with their paddles after Lotus Social Play, beside a table of snacks and water bottles", "play-photo")}
      <article class="card play-card play-night">
        <img class="play-badge" src="/assets/photos/lotus-night-play.webp" alt="Lotus Night Play badge: a smiling panda in a red headband hugging a pickleball" width="600" height="600" loading="lazy" decoding="async">
        <div>
          <h3>Lotus Night Play</h3>
          <p>Rough day at work? Come smash some balls and forget about it. Evening doubles, good people, lots of laughs. Come solo or bring friends!</p>
          <p class="play-note">{ICON["pin"]}<span>Pickleplex Social Club &ndash; Downsview</span></p>
          <a class="btn sm" href="{NIGHT_PLAY_WA}" target="_blank" rel="noopener">Join Night Play Community</a>
        </div>
      </article>
    </div>
    <div class="grid two" style="margin-top:16px">
      <article class="card comm-card"><div class="comm-head"><span class="comm-ico">{ICON["challenge"]}</span><h3>Community Challenges</h3></div><p>Earn points and prizes for showing up and playing.</p><a class="comm-link" href="{CHALLENGE_REEL}" target="_blank" rel="noopener"><span class="comm-link-ico">{PLAY_SVG}</span><span class="comm-link-t">Watch the award ceremony&nbsp;<span class="ig-only">{ICON["instagram"]}<span class="sr-only">Opens on Instagram</span></span></span></a></article>
      <article class="card comm-card"><div class="comm-head"><span class="comm-ico">{ICON["gather"]}</span><h3>Community Gatherings</h3></div><p>Shared food, drinks and good company. Get to know the Lotus crew off the court, too.</p><a class="comm-link" href="{GATHER_POST}" target="_blank" rel="noopener"><span class="comm-link-ico">{ICON["photo-cam"]}</span><span class="comm-link-t">See the last gathering&nbsp;<span class="ig-only">{ICON["instagram"]}<span class="sr-only">Opens on Instagram</span></span></span></a></article>
    </div>
    {whatsapp_callout("Lotus news, new Social Play dates and people to play with, all in one chat. To sign up for games, join the Day Play or Night Play group above.")}
  </div>
</section>
{testimonials("What players say", program="social")}<section class="social-moments" style="padding-top:0">
  <div class="wrap">
    <div class="section-head"><p class="kicker">Social Play</p><hr class="rule"><h2>Moments from Social Play</h2>
      <p class="muted">New faces, rotating partners and plenty of laughs.</p></div>
    <div class="social-gallery">
      {photo("socials-7", "Eight smiling players with paddles lined up on an outdoor court at dusk, the court lights just coming on")}
      {photo("socials-6", "Four friends smiling for a selfie at an indoor pickleball club, one holding up a paddle")}
      {photo("socials-5", "Nine players with paddles smiling together on an outdoor court under the night lights")}
      {photo("socials-4", "A night selfie of six smiling players with their paddles on an outdoor court, one making a peace sign")}
      {photo("socials-3", "Four friends grinning for a selfie between games at Lotus Social Play, one making a peace sign")}
      {photo("socials-1", "Five players behind the net holding up Lotus Pickleball Academy shirts and a big Lotus flag")}
    </div>
  </div>
</section>
''' + signup_form("socials", "Hear about the next Social Play", "Get an email when new Social Play dates are announced.", ("socials",)), forms=True, seo_title="Social Pickleball in Toronto · Lotus Pickleball Academy")

# ================================================================= Events
page("/events/", "Signature Events & Celebrations",
     "Lotus Experiences: Purple Rally, Ramen Cup and more. Signature Toronto pickleball events that mix sport, music, food and culture.",
next_up() + head_block("Experience &middot; Signature Events", "Signature Events &amp; Celebrations",
           "Our signature events combine pickleball with culture, music, food and entertainment. Bring friends who've never played, because everyone's welcome.", "events-hero", "A big group of smiling players with paddles and a pickle mascot at a Lotus night event") + f'''
<section style="padding-top:12px">
  <div class="wrap">
    <h2 class="sr-only">Signature events</h2>
    <div class="grid three">
      {photo_card("event-purple-rally", "Players with paddles in front of a purple balloon arch at Purple Rally", "music", PURPLE_TITLE, "A K&#8209;pop&#8209;inspired pickleball gathering with music, karaoke and Korean&#8209;inspired snacks.", when("purple-rally"), theme="purple", link=(PURPLE_PAGE, "See photos &amp; video"))}
      {photo_card("event-ramen-cup", "A Ramen Cup player in a purple shirt lunging for a low shot while his partner watches", "bowl", "Ramen Cup", "A friendly, themed round robin with a competitive edge and a delicious twist.", when("ramen-cup"), theme="ink", link=(RAMEN_PAGE, "See photos &amp; video"))}
      {photo_card("event-special", "Smiling players with paddles holding a Malaysian flag at the net during a Lotus special event", "spark", "Special Events", "Seasonal celebrations, tournaments and collaborations with partners we love.", theme="gold", link=(SPECIAL_PAGE, "See our special events"))}
    </div>
    <p class="note" style="margin-top:20px">New dates are announced by email and on Instagram first. <a href="#notify">Get notified</a> so you don't miss one.</p>
  </div>
</section>
{champion_wall()}<section>
  <div class="wrap">
    <div class="grid two org">
      <article class="card">{icon("corporate", "icon light")}<div><h3>Want a private event?</h3><p>We create custom pickleball experiences for teams and groups.</p><a href="/corporate/">Plan a corporate event</a></div></article>
      <article class="card">{icon("partner", "icon light")}<div><h3>Bring your brand to an event</h3><p>Sponsor or co-host a Lotus Experience.</p><a href="/partnerships/">Partner with Lotus</a></div></article>
    </div>
  </div>
</section>
''' + signup_form("events", "Be first to know", "Get an email as soon as dates for Purple Rally, Ramen Cup and other events are announced.", ("events",)), forms=True, seo_title="Signature Events & Celebrations · Pickleball Events in Toronto")

# ================================================================= Event pages
# Purple Rally, Ramen Cup and Special Events each have a page with a recap
# video link and a photo gallery. Gallery photos: <prefix>-1 ... <prefix>-6 in
# site/assets/photos/ (placeholders until added). Alt text per photo: EVENT_ALTS.
EVENT_ALTS = {  # e.g. "purple-rally-1": "Players singing karaoke at Purple Rally"
    "ramen-cup-1": "A player in a purple shirt lunging for a low forehand while his partner watches at Ramen Cup",
    "ramen-cup-2": "A player in glasses following through on a forehand at Ramen Cup",
    "ramen-cup-3": "The Ramen Cup prize table: a YOU Ramen Cup Champion sign, Lotus ramen cups and ramen packs",
    "ramen-cup-4": "The Ramen Cup whiteboard with each round's matchups and scores",
    "ramen-cup-5": "A player crouching low to hit a soft shot as his partner waits at the baseline at Ramen Cup",
    "ramen-cup-6": "A player in purple shorts watching a ball come in at Ramen Cup",
    "special-malaysia-1": "Four smiling players touching paddles over the net at the Malaysians in Toronto First Rally",
    "special-malaysia-2": "A coach showing two new players how to serve, with Malaysian flag bunting behind them",
    "special-malaysia-3": "A player hitting a forehand as his partner gets ready behind him",
    "special-malaysia-4": "New players gathered in a circle on court while a coach demonstrates a serve",
    "special-malaysia-5": "Players sharing fruit and juice around a table between games",
    "special-malaysia-6": "A toddler in a pink tennis shirt holding a pickleball",
}

def ev_recap(theme, name, reel, kicker="The recap", title=None, text=None, thumb=None):
    """thumb=(photo slot, alt): show the link as a video-style thumbnail with a play button."""
    title = title or f"Watch {name}"
    if reel and thumb and has_photo(thumb[0]):
        text = text or f"Relive the day in our {name} recap video."
        card = (f'<a class="reel-thumb" href="{reel}" target="_blank" rel="noopener">{photo(thumb[0], thumb[1])}'
                f'<span class="reel-thumb-play">{PLAY_SVG}</span>'
                f'<span class="reel-thumb-cap">Watch the {name} recap&nbsp;{ICON["instagram"]}<span class="sr-only">Opens on Instagram</span></span></a>')
    elif reel:
        text = text or f"Relive the day in our {name} recap video."
        card = (f'<a class="reel-card" href="{reel}" target="_blank" rel="noopener"><span class="reel-play">{PLAY_SVG}</span>'
                f'<span class="reel-text"><b>Watch the {name} recap&nbsp;<span class="ig-only">{ICON["instagram"]}<span class="sr-only">Opens on Instagram</span></span></b></span></a>')
    else:
        text = text or "Our recap video is on its way. Follow along on Instagram so you don't miss it."
        card = (f'<a class="reel-card soon" href="{IG}" target="_blank" rel="noopener"><span class="reel-play">{PLAY_SVG}</span>'
                f'<span class="reel-text"><b>Recap video coming soon</b><span>{ICON["instagram"]}Follow us on Instagram</span></span></a>')
    return f"""<section class="ev-recap ev-{theme}" id="recap">
  <div class="wrap">
    <div class="section-head"><p class="kicker">{kicker}</p><hr class="rule"><h2>{title}</h2>
      <p class="muted">{text}</p></div>
    {card}
  </div>
</section>
"""

def ev_gallery(theme, prefix, title, n=6, alt="A moment from a Lotus event", order=None):
    """order: the photo numbers in the order to show them, e.g. [2, 4, 3, 5, 6, 1]."""
    tiles = "".join(photo(f"{prefix}-{i}", EVENT_ALTS.get(f"{prefix}-{i}", alt)) for i in (order or range(1, n + 1)))
    return f"""<section class="ev-photos ev-{theme}" id="photos">
  <div class="wrap">
    <div class="section-head"><p class="kicker">Photos</p><hr class="rule"><h2>{title}</h2>
      <p class="muted">More on <a href="{IG}" target="_blank" rel="noopener">Instagram</a>.</p></div>
    <div class="gallery">{tiles}</div>
  </div>
</section>
"""

def ev_clip(src, poster_slot, label, caption="", side=""):
    """A silent looping highlight clip in its own band. Shows nothing until the video file and its poster exist."""
    if not (os.path.exists(os.path.join(ROOT, src.lstrip("/"))) and has_photo(poster_slot)):
        return ""
    cap = f'<p class="ev-clip-cap">{caption}</p>' if caption else ""
    clip = f'<div class="ev-clip-media">{head_video(src, poster_slot, label)}{cap}</div>'
    if side:  # text beside the clip
        return f'''<section class="ev-clip ev-clip-side" style="padding-top:0">
  <div class="wrap ev-clip-grid">{side}{clip}</div>
</section>
'''
    return f'''<section class="ev-clip" style="padding-top:0">
  <div class="wrap ev-clip-wrap">{clip}</div>
</section>
'''

def ev_feature(theme, slot, alt, kicker, title, text):
    """A single standout image (like a champion card) on the event's dark band, with a few lines beside it."""
    return f"""<section class="ev-recap ev-feature ev-{theme}" id="feature">
  <div class="wrap ev-feature-grid">
    {photo(slot, alt, "ev-feature-img")}
    <div class="section-head"><p class="kicker">{kicker}</p><hr class="rule"><h2>{title}</h2>
      <p class="muted">{text}</p></div>
  </div>
</section>
"""

def ev_links(cards):
    """cards: [(icon, title, text, href, link label)]"""
    inner = "".join(f'<article class="card">{icon(ic, "icon light")}<div><h3>{t}</h3><p>{x}</p><a href="{h}">{l}</a></div></article>' for ic, t, x, h, l in cards)
    return f'<section style="padding-top:0">\n  <div class="wrap">\n    <div class="grid two org">{inner}</div>\n  </div>\n</section>\n'

def ev_meta(theme, key):
    m = when(key)
    return f'<div class="event-meta ev-{theme}">{m}</div>' if m else ""

def event_ld(key, name, desc):
    out = {"@context": "https://schema.org", "@type": "Event", "name": name,
           "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode", "description": desc,
           "organizer": {"@type": "Organization", "name": "Lotus Pickleball Academy", "url": SITE}}
    if EVENT_DATES.get(key):
        out["startDate"] = EVENT_DATES[key][0]
        out["eventStatus"] = "https://schema.org/EventScheduled"
    venue = EVENT_VENUES.get(key)
    out["location"] = {"@type": "Place", "name": html_lib.unescape(venue) if venue else "Toronto",
                       "address": {"@type": "PostalAddress", "addressLocality": "Toronto", "addressRegion": "ON", "addressCountry": "CA"}}
    return out if EVENT_DATES.get(key) else None

MORE_EVENTS = ("music", "More Lotus Experiences", "Purple Rally, Ramen Cup, special events and what's coming next.", "/events/", "See all events")

# ---- Purple Rally
_ld = event_ld("purple-rally", "Purple Rally: K-Pop Pickleball Party", "A K-pop-inspired pickleball gathering in Toronto with music, karaoke and Korean-inspired snacks.")
page(PURPLE_PAGE, "Purple Rally: K-Pop Pickleball Party",
     "Purple Rally, the Lotus K-pop pickleball gathering in Toronto: games, music, karaoke and Korean-inspired snacks. Watch the recap and see the photos.",
head_block("Experience with Lotus Events", PURPLE_TITLE,
           "Our K&#8209;pop&#8209;inspired pickleball gathering: games, music, karaoke and Korean&#8209;inspired snacks, all under one purple balloon arch. Here's how it went.",
           "event-purple-rally", "A big group of smiling players with paddles under a purple balloon arch at Purple Rally",
           ctas='<a class="btn" href="#recap">Watch the recap</a><a class="text-link" href="#notify">or hear about the next one</a>',
           after=ev_meta("purple", "purple-rally"))
+ f"""<section class="pr-inside">
  <div class="wrap">
    <div class="section-head"><p class="kicker">Inside the party</p><hr class="rule"><h2>Karaoke, snacks and missions</h2>
      <p class="muted">Everyone got a mission stamp card. Complete 3 of 4 missions to earn a Lucky Draw entry, with BTS concert screening tickets as the grand prize.</p></div>
    <div class="pr-designs">
      {photo("purple-rally-poster", "Purple Rally poster: a K-pop pickleball party with K-pop karaoke, snacks and a Lucky Draw, Saturday November 21, 2 to 5 pm at Pickleplex Downsview. Beginner-friendly, paddles provided, K-pop inspired outfits encouraged", caption="The poster")}
      {photo("purple-rally-missions", "Purple Rally mission stamp card: meet a new friend, play pickleball, sing a karaoke song and post a photo on social media. Complete 3 of 4 missions to receive a raffle ticket", caption="The mission stamp card")}
      {photo("purple-rally-grand-prize", "Grand prize poster: pick the red pickleball and win two tickets to the BTS Movie Party Screening in Toronto. Lumpia Lou cheers while a fan holds up two tickets in front of a BTS concert movie screen.", caption="The grand prize: BTS concert screening tickets")}
    </div>
  </div>
</section>
"""
+ ev_recap("purple", "Purple Rally", PURPLE_REEL, text="Relive the music, the rallies and the karaoke in our recap video.",
           thumb=("event-purple-rally", "Watch the Purple Rally recap: the group under the purple balloon arch"))
+ f"""<section class="ev-photos ev-purple" id="photos">
  <div class="wrap">
    <div class="section-head"><p class="kicker">Photos</p><hr class="rule"><h2>Purple Rally moments</h2>
      <p class="muted">More on <a href="{IG}" target="_blank" rel="noopener">Instagram</a>.</p></div>
    <div class="pr-moments">
      {photo("purple-rally-1", "The Purple Rally prize table in front of a Lotus Pickleball Academy banner: BTS concert screening tickets, Canada plushies, Jin ramen, K-pop drinks and the Lotus Lucky Draw box", caption="All the prizes")}
      {photo("purple-rally-2", "A snack table covered in BT21 stickers with Pepero, Choco Pie, BTS Oreos and more", caption="Korean snacks and BTS Oreos")}
      {photo("purple-rally-3", "A chocolate party cake topped with purple, blue and white icing flowers", caption="Party cake in Purple Rally colours")}
      {photo("purple-rally-4", "The Pickleball Debut Studio photo board with Durian Danny and Lumpia Lou, beside a purple balloon column", caption="The Pickleball Debut Studio")}
      {photo("purple-rally-5", "The Lotus Community World Map, where players added a sticker to show where home is", caption="Lotus Community World Map")}
    </div>
  </div>
</section>
"""
+ ev_links([("star", "Lucky Draw winners", "BTS concert screening tickets were won at Purple Rally.", "/lucky-draw/", "See the winners"), MORE_EVENTS])
+ signup_form("events", "Be at the next Purple Rally", "Get an email as soon as the next Purple Rally date is announced.", ("events",)),
     extra_head=ld(_ld) if _ld else "", forms=True, seo_title="Purple Rally: K-Pop Pickleball Party in Toronto · Lotus Pickleball Academy")

# ---- Ramen Cup
_ld = event_ld("ramen-cup", "Ramen Cup", "A friendly, themed pickleball round robin in Toronto with a competitive edge and a delicious twist.")
_champs = next((c for c in CHAMPIONS if c["event"] == "Ramen Cup"), None)
_champ_card = ("trophy", "Ramen Cup champions",
               (" and ".join(n for n, _ in _champs["players"]) + " took home the title.") if _champs else "See who took home the title.",
               "/events/#champions", "See the Championship Wall")
page(RAMEN_PAGE, "Ramen Cup",
     "Ramen Cup, the Lotus themed pickleball round robin in Toronto with a delicious twist. Meet the champions and see the photos.",
head_block("Experience with Lotus Events", "Ramen Cup",
           "Our friendly, themed round robin with a competitive edge and a delicious twist: real matches, ramen prizes and a title worth slurping for. Here's how it went.",
           "ramen-hero", "A Ramen Cup player in purple shorts watching the ball as he lines up a shot",
           ctas='<a class="btn" href="#photos">See the photos</a><a class="text-link" href="#notify">or hear about the next one</a>',
           after=ev_meta("ink", "ramen-cup"))
+ ev_clip("/assets/video/ramen-cup.mp4", "ramen-cup-video", "Ramen Cup highlight: a player in purple shorts lunges wide to hit an around-the-post shot",
          "Ramen Cup &ndash; Pickleplex Social Club &ndash; Downsview",
          side='<div class="section-head"><p class="kicker">On court</p><hr class="rule"><h2>Real matches, real rallies</h2>'
               '<p class="muted">Rotating doubles in the qualifying rounds, then one championship final for the title and the ramen. Friendly, but every point counts.</p></div>')
+ ev_feature("ink", "ramen-cup-card", "The Ramen Cup Champions card: Lumpia Lou and Durian Danny in purple Team Downsview jerseys raising a Lotus ramen bowl, marked K-Pop Pickleball Party, November 21, 2026, RC-001 Champion Edition",
             "Champion Edition &middot; RC&#8209;001", "Ramen Cup Champions",
             "Our first Ramen Cup was served on November 21, 2026, at the K&#8209;Pop Pickleball Party. Nine players, five qualifying rounds and one championship final, won by Carl X and Adrian L. We celebrated with a Champion Edition card starring Lumpia Lou and Durian Danny.")
+ ev_gallery("ink", "ramen-cup", "Ramen Cup moments", alt="A moment from Ramen Cup", order=[1, 2, 5, 3])  # 4 (scoreboard) out; 6 is the top photo
+ ev_links([_champ_card, MORE_EVENTS])
+ signup_form("events", "Play in the next Ramen Cup", "Get an email as soon as the next Ramen Cup date is announced.", ("events",)),
     extra_head=ld(_ld) if _ld else "", forms=True, seo_title="Ramen Cup Pickleball Round Robin in Toronto · Lotus Pickleball Academy")

# ---- Special Events (one section per event; newest first)
page(SPECIAL_PAGE, "Special Events",
     "Lotus Special Events in Toronto: seasonal celebrations, tournaments and community collaborations, like our First Rally with the Malaysians in Toronto community and The Social Rally hosted by PB&amp;JAM.",
head_block("Experience with Lotus Events", "Special Events",
           "Seasonal celebrations, tournaments and collaborations with communities and partners we love.",
           "special-social-rally", "New players with paddles and name tags gathered around the Lotus Pickleball Academy banner at The Social Rally hosted by PB&JAM",
           ctas='<a class="btn" href="#social-rally">See the latest</a><a class="text-link" href="#notify">or hear about the next one</a>')
+ """<nav class="jump-nav" aria-label="Events on this page">
  <div class="wrap"><span class="jn-label">On this page</span><a href="#social-rally">The Social Rally</a><a href="#malaysia-first-rally">Malaysians in Toronto First Rally</a></div>
</nav>
"""
+ f"""<section class="ev-intro ev-more" id="social-rally">
  <div class="wrap ev-more-grid ev-more-one">
    <div class="section-head"><p class="kicker">Community collaboration &middot; Hosted by PB&amp;JAM</p><hr class="rule"><h2>The Social Rally</h2>
      <p class="muted">PB&amp;JAM hosted The Social Rally, and Lotus Pickleball Academy led the beginner coaching, teaching 12 new players their first steps in pickleball.</p></div>
    {photo("special-social-rally-2", "A big group of smiling players with name tags sitting and standing together on turf at The Social Rally hosted by PB&JAM", "ev-more-photo")}
  </div>
</section>
"""
+ f"""<section class="ev-intro" id="malaysia-first-rally">
  <div class="wrap">
    <div class="section-head"><p class="kicker">Community collaboration</p><hr class="rule"><h2>{SPECIAL_EVENT}</h2>
      <p class="muted">We teamed up with the Malaysians in Toronto community for a First Rally: a relaxed introduction to pickleball for people who had never played, with coaching, real games and snacks between rounds.</p>
      <div class="event-meta ev-gold">{when("malaysia-first-rally")}</div></div>
  </div>
</section>
"""
+ ev_recap("gold", "First Rally", SPECIAL_REEL, kicker="Malaysians in Toronto &middot; Recap", title="Watch the recap",
           thumb=("event-special", "Watch the First Rally recap: players holding a Malaysian flag at the net"))
+ ev_gallery("gold", "special-malaysia", "Malaysians in Toronto First Rally moments", alt="A moment from the Malaysians in Toronto Community First Rally",
             order=[2, 4, 3, 5, 6])  # coaching, then action, then the toddler (the group shot is the About page photo)
+ ev_links([("partner", "Bring Lotus to your community", "Want a First Rally or special event for your group? Let's plan it together.", "/partnerships/", "Partner with Lotus"), MORE_EVENTS])
+ signup_form("events", "Be first to know", "Get an email when new special events are announced.", ("events",)),
     forms=True, seo_title="Special Events · Lotus Pickleball Academy")

# ================================================================= Corporate
page("/corporate/", "Lotus for Teams",
     "Pickleball team building, employee wellness and private group experiences in Toronto, customized for your organization.",
head_block("Lotus for Teams &middot; Team building", "Bring your team <em>together</em>",
           "Pickleball is easy to learn, fun to play and naturally social. That makes it a great way to bring colleagues together. We plan the experience, you enjoy it.", "special-social-rally", "A group of new players with paddles and name tags gathered around the Lotus Pickleball Academy banner at The Social Rally hosted by PB&JAM") + f'''
<section style="padding-top:12px">
  <div class="wrap">
    <h2 class="sr-only">What we offer</h2>
    <div class="grid three compact-cards">
      {card("group", "Team-building events", "Friendly competition and coached play that gets everyone involved, whatever their level.")}
      {card("develop", "Employee wellness", "Active, social sessions that support your team's wellbeing.")}
      {card("gather", "Private group experiences", "Celebrations, offsites and outings for your group.")}
      {card("chat", "Networking events", "Pickleball as an icebreaker for clients, partners and communities.")}
      {card("spark", "Custom experiences", "Themed events built around your organization and your goals.")}
      {card("lantern", "Lotus touches", "Add a Lucky Draw, Asian&#8209;inspired snacks or music to make it feel like a Lotus event.")}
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
<section class="groups-sec" style="padding-top:0">
  <div class="wrap">
    <div class="section-head"><p class="kicker">Groups we&rsquo;ve played with</p><hr class="rule"><h2>Built for groups, from day one</h2>
      <p class="muted">We plan and coach sessions for organizations and communities, many of them full of people who&rsquo;ve never played.</p></div>
    <div class="grid three groups-grid">
      <a class="group-card" href="/events/special-events/#social-rally">{photo("special-social-rally-2", "A big group of smiling players with name tags at The Social Rally hosted by PB&JAM")}<span class="gc-body"><span class="gc-tag">Hosted by PB&amp;JAM</span><b>The Social Rally</b><span>We led the beginner coaching and taught 12 new players their first steps in pickleball.</span><span class="gc-link">See the photos</span></span></a>
      <a class="group-card" href="/events/special-events/#malaysia-first-rally">{photo("special-malaysia-2", "A Lotus coach showing new players how to hit at the Malaysians in Toronto Community First Rally")}<span class="gc-body"><span class="gc-tag">Community group</span><b>Malaysians in Toronto</b><span>A First Rally for a community group: coaching, real games and snacks between rounds.</span><span class="gc-link">See the recap</span></span></a>
      <a class="group-card" href="/lucky-draw/#winners">{photo("lucky-army-1", "A BTS ARMY Lessons player smiling with her Lucky Draw prize")}<span class="gc-body"><span class="gc-tag">Fan community</span><b>BTS ARMY Lessons</b><span>First Rally sessions for BTS ARMY Toronto fans, with a Lucky Draw at each one.</span><span class="gc-link">Meet the winners</span></span></a>
    </div>
  </div>
</section>
<section class="agenda-sec" style="padding-top:0">
  <div class="wrap agenda-grid">
    <div class="section-head"><p class="kicker">Sample agenda</p><hr class="rule"><h2>A 2&#8209;hour team event</h2>
      <p class="muted">Here&rsquo;s how a typical session flows. We tailor the length, format and extras to your group.</p>
      <ul class="ticks agenda-notes"><li>No experience needed</li><li>Paddles and balls provided</li><li>Coached by a certified coach</li></ul></div>
    <ol class="agenda">
      <li><span class="ag-time">0:00</span><div><h3>Welcome and warm&#8209;up</h3><p>Name tags, paddles in hand and a quick warm&#8209;up to get everyone moving.</p></div></li>
      <li><span class="ag-time">0:15</span><div><h3>Coached basics</h3><p>The serve, the return and the kitchen. Everyone is rallying within minutes.</p></div></li>
      <li><span class="ag-time">0:45</span><div><h3>Round robin</h3><p>Friendly doubles games with rotating partners, so everyone plays with everyone.</p></div></li>
      <li><span class="ag-time">1:30</span><div><h3>Lucky Draw and treats</h3><p>Blindfold on, pull a ball from the box and win the prize for that colour.</p></div></li>
      <li><span class="ag-time">1:50</span><div><h3>Wrap&#8209;up</h3><p>A group photo and a team paddle tap to finish.</p></div></li>
    </ol>
  </div>
</section>
''' + enquiry_form("corporate", "Plan a corporate event", "Tell us about your group, your goals and when you'd like to play. We'll come back with ideas.", ["organisation", "groupSize", "dates"], "Send inquiry"), forms=True, seo_title="Lotus for Teams: Pickleball Team Building in Toronto · Lotus Pickleball Academy")

# Where Lotus has shown up in the wider pickleball community (Partnerships page), newest first.
#   {"role": "Booth vendor", "event": "...", "host": "...", "text": "..."}
COMMUNITY = [
    {"role": "Booth vendor &amp; volunteer photographer", "event": "The Crown &middot; Apex Series", "host": "Apex Pickleball Club tournament, GTA",
     "slot": "community-crown-booth", "alt": "The Lotus Pickleball Academy booth: a branded tablecloth, a Purple Rally K-pop board with the Lucky Draw prizes and photos, and Korean snacks and drinks",
     "text": "We brought a Lotus booth to the tournament, with our Lucky Draw, treats for players and easy ways to connect with the community. "
             "We also volunteered as one of the event's photographers."},
    {"role": "Volunteer", "event": "Pickleball Canada National Championships", "host": "August 2026",
     "icon": "heart", "reel": ("https://www.instagram.com/reel/DcpvH7kIUca/", "Watch the reel"),
     "text": "We volunteered at the national championships, helping the event run smoothly and cheering on players from across the country."},
]
def community_section():
    if not COMMUNITY:
        return ""
    pic = lambda c: photo(c["slot"], c["alt"], "cm-photo") if c.get("slot") and has_photo(c["slot"]) else ""
    reel = lambda c: reel_link(*c["reel"]) if c.get("reel") else ""
    items = "".join(f'''<li><div class="cm-body">{icon(c.get("icon", "partner"))}<div><p class="cm-role">{c["role"]}</p><h3>{c["event"]}</h3><p class="cm-host">{c["host"]}</p><p class="cm-text">{c["text"]}</p>{reel(c)}</div></div>{pic(c)}</li>''' for c in COMMUNITY)
    return f'''<section class="community-sec">
  <div class="wrap">
    <div class="section-head"><p class="kicker">In the community</p><hr class="rule"><h2>Where you'll find Lotus</h2>
      <p class="muted">Beyond our own events, we show up across the Toronto pickleball scene.</p></div>
    <ul class="involve">{items}</ul>
  </div>
</section>
'''

# ================================================================= Partnerships
page("/partnerships/", "Partnerships",
     "Partner with Lotus Pickleball Academy: event sponsorships, brand activations, venue partnerships and co-branded experiences in Toronto.",
head_block("Lotus Partnerships · Collaborate", "Let's create <em>something together</em>",
           "We collaborate with businesses, pickleball facilities, community organizations, cultural groups and brands that share our values.", "partnerships-hero", "A Lotus Pickleball Academy banner hanging on the net of an indoor court at Pickleplex Social Club") + f'''
<section style="padding-top:12px">
  <div class="wrap">
    <h2 class="sr-only">Partnership opportunities</h2>
    <div class="grid three compact-cards">
      {card("experience", "Event sponsorships", "Support our signature events and reach an engaged community.")}
      {card("spark", "Brand activations", "Bring your brand to life on and around the court.")}
      {card("pin", "Venue partnerships", "Host Lotus lessons, Social Play and events at your facility.")}
      {card("play", "Community collaborations", "Team up with us on programs that bring people together.")}
      {card("learn", "Product partnerships", "Get your products into the hands of active, curious players.")}
      {card("partner", "Co-branded experiences", "Create a one-of-a-kind event together.")}
    </div>
  </div>
</section>
{community_section()}<section>
  <div class="wrap split">
    <div>
      <p class="kicker">Why Lotus</p>
      <hr class="rule">
      <h2>A community people <em>want to belong to</em></h2>
      <p class="muted">Lotus sits where sport, culture and community meet. Our audience includes young professionals, people new to pickleball, players at every level and people who love Asian culture.</p>
    </div>
    <div class="panel">
      <ul class="values">
        <li><b>Engaged community</b><span>Players who show up, week after week.</span></li>
        <li><b>Culturally distinctive</b><span>Events like Purple Rally and Ramen Cup that people remember and share.</span></li>
        <li><b>Beyond pickleball</b><span>Our events attract people who've never played.</span></li>
      </ul>
      <ul class="stats-strip stats-3">
        <li><b>100+</b><span>beginner students taught</span></li>
        <li><b>25+</b><span>lessons coached</span></li>
        <li><b>5+</b><span>events hosted</span></li>
      </ul>
    </div>
  </div>
</section>
''' + enquiry_form("partnership", "Partner with Lotus", "Tell us about your organization and what you'd like to create together. We'd love to hear from you.", ["organisation"], "Send inquiry"), forms=True)

OMO_V = hashlib.sha1(open(os.path.join(ROOT, "assets", "omotenashi-badge.webp"), "rb").read()).hexdigest()[:8]  # new address when the badge changes
# ================================================================= About
page("/about/", "About",
     "Lotus Pickleball Academy is a Toronto pickleball community where sport, culture and community meet. Our vision, mission and story.",
head_block("About &middot; Our Story", "Bringing people <em>together</em> through pickleball.",
           "Lotus Pickleball Academy was inspired by Derek&rsquo;s trip to Malaysia, where he saw first&#8209;hand how pickleball, community and culture thrive together in everyday life. He brought that recipe home to Toronto: learn the game, make real friends and enjoy culture on and off the court, from K&#8209;Pop Pickleball Karaoke Parties to Ramen Cup Pickleball Tournaments.", "about-story", "Four smiling players touching paddles over the net at a First Rally session at Pickleplex Social Club in Downsview", keep_em=True,
           caption="First Rally session at <span class=\"nowrap\">Pickleplex Social Club &ndash; Downsview</span>") + f'''
<section style="padding-top:12px">
  <h2 class="sr-only">Vision and mission</h2>
  <div class="wrap grid two vision-mission">
    <article class="card"><p class="kicker">Our vision</p><p class="statement">A world where pickleball brings people and cultures together into thriving communities.</p></article>
    <article class="card"><p class="kicker">Our mission</p><p class="statement">To make pickleball welcoming and accessible to everyone through learning, community and experiences that celebrate Asian&#8209;inspired culture.</p></article>
  </div>
</section>
<section class="lotus-way-sec" id="lotus-way">
  <div class="wrap">
    <div class="lotus-way">
      <header class="lw-head">
        <p class="lw-eyebrow">Our philosophy</p>
        <h2>The Lotus Way</h2>
        <hr class="rule lw-rule">
      </header>
      <div class="lw-quote">
        <img class="lw-badge" src="/assets/omotenashi-badge.webp?v={OMO_V}" width="900" height="561" loading="lazy" decoding="async" alt="Omotenashi (おもてなし): a little hospitality, from Lotus Pickleball Academy">
        <p class="lw-intro">The Japanese art of thoughtful hospitality. We care about the little details so everyone feels genuinely welcome.</p>
        <p class="lw-close">At Lotus, how you feel matters just as much as how you play.</p>
      </div>
      <ul class="lw-points">
        <li><b>Patience first.</b> Every question is a good question, especially your first one.</li>
        <li><b>Celebrate small wins.</b> Your first rally, your first dink, your first point.</li>
        <li><b>Encouragement over criticism.</b> We show you what to try next, not what you did wrong.</li>
        <li><b>Everyone plays.</b> Equal court time, whatever your level.</li>
      </ul>
    </div>
  </div>
</section>
''' + milestones() + coaches_section("Coaching", only="slot", about=True, quote=next(t for t in TESTIMONIALS if t["name"] == "Elson")) + f'''
<section class="mascot-teaser-sec crew-strip" style="padding-top:0">
  <div class="wrap">
    <a class="mascot-teaser" href="{MASCOTS_PAGE}">
      <img src="/assets/photos/mascots-duo.webp" alt="" loading="lazy" decoding="async" width="900" height="791">
      <span><span class="potm-kicker">Meet the Lotus crew</span><b>Durian Danny &amp; Lumpia Lou</b><span>Two snacks with big personalities. Our Happiness Managers bring the playful side of Lotus to every event.</span><span class="text-link">Meet the crew</span></span>
    </a>
  </div>
</section>
''' + band("Come be part of it", "Start with First Rally, join Social Play or come celebrate at one of our events.", '<a class="btn gold" href="/first-rally/">Try pickleball</a><a class="btn ghost" href="/events/">Explore our events</a>'))

# ================================================================= Contact
general_faq = [
 ("Who is Lotus for?", "Everyone. People who have never played, recreational players at every level, people looking to make new friends and anyone interested in culture and community. Lotus draws inspiration from Asian culture and welcomes everyone."),
 ("Where do you play?", "At pickleball clubs across Toronto. We confirm the court and time when you book or sign up."),
 ("How do I book or sign up?", "Use our <a href=\"/book/\">booking form</a>, or message us on Instagram or by email with what you're interested in."),
 ("I don't have a paddle. Can I still come?", "Yes. Paddles are provided, so just bring sport shoes and a water bottle."),
 ("Do you run private or corporate events?", "Yes. See <a href='/corporate/'>Lotus for Teams</a>, or send us a message with your group size and dates."),
]
page("/contact/", "Contact",
     "Get in touch with Lotus Pickleball Academy in Toronto: lessons, Social Play, events, corporate team building and partnerships.",
head_block("Contact", "We'd love to <em>hear from you</em>",
           "Questions about lessons, Social Play or events? Planning something for your team? We reply within 24 hours.")
+ enquiry_form("general", "Write to us", "Send us a message here and we'll reply by email. Or reach us the way that suits you:", ["organisation"], "Send message",
               extra=f'''<ul class="quick-links">
          <li><a href="{DM}" target="_blank" rel="noopener">{ICON["instagram"]}<span><b>Message us on Instagram</b>@lotuspickleballacademy_to</span></a></li>
          <li><a href="mailto:{EMAIL}">{ICON["mail"]}<span><b>Email us</b>{EMAIL.replace("@", "@<wbr>")}</span></a></li>
          <li><a href="{WA}" target="_blank" rel="noopener">{ICON["whatsapp"]}<span><b>Join our WhatsApp community</b>Announcements and people to play with</span></a></li>
        </ul>''') + f'''
<section style="padding-bottom:0">
  <div class="wrap">
    <div class="grid two org">
      <article class="card">{icon("corporate", "icon light")}<div><h3>Lotus for Teams</h3><p>Team building and company events. Group size, dates and goals: tell us and we'll plan it.</p><a class="btn sm" href="/corporate/#enquire">Plan a corporate event</a></div></article>
      <article class="card">{icon("partner", "icon light")}<div><h3>Partnerships &amp; sponsorships</h3><p>Brands, venues and community groups.</p><a class="btn sm" href="/partnerships/#enquire">Partner with Lotus</a></div></article>
    </div>
  </div>
</section>
<section id="faq">
  <div class="wrap faq-book">
    <div class="faq-col">
      <div class="section-head"><p class="kicker">FAQ</p><hr class="rule"><h2>Common questions</h2></div>
      {faq(general_faq)}
    </div>
    <aside class="how-book" aria-labelledby="wh-h">
      <h2 id="wh-h">Good to know</h2>
      <ul class="ticks">
        <li><b>We reply within 24 hours</b>, by email or Instagram.</li>
        <li><b>Toronto, Ontario.</b> We confirm the court and time when you book.</li>
        <li><b>Social Play</b> happens at Pickleplex Social Club &ndash; Downsview.</li>
        <li><b>Paddles provided</b> at every session.</li>
      </ul>
      <a class="btn" href="/book/" data-cta="lesson">Book a session</a>
    </aside>
  </div>
</section>''', ld(faq_ld(general_faq)), forms=True)

# ================================================================= First Rally
rally_faq = [
 ("I've never played any racket sport. Is that OK?", "Absolutely. First Rally is made for complete beginners. Pickleball is one of the easiest sports to pick up, and you'll be playing real games on your very first day."),
 ("Do I need to be fit or sporty?", "No. Pickleball is easy on the body and easy to pick up. Play at your own pace and take a break whenever you like."),
 ("Can I come on my own, or bring a friend?", "Both work. Lots of people come on their own, and First Rally is a great way to meet other people who are new to the game. Bringing a friend? Tell us when you book so we can save you both a spot."),
 ("What happens after First Rally?", "Most people jump into Lotus Day Play or Night Play with the friends they've made. If you'd like to build real skills, <a href='/lessons/beginner-clinic/'>Sprout &middot; Beginner Clinic</a>, our 4&#8209;week program, is the natural next step."),
 ("How much does it cost?", "Rates depend on the session and group size. Send us a booking request or a message and we'll share current pricing."),
]
page("/first-rally/", "First Rally: pickleball for first-timers",
     "Never played pickleball? First Rally is a relaxed introduction in Toronto. Learn the basics, play real games and meet other new players.",
head_block("First Rally &middot; New to pickleball", "Never played? <em>Start here.</em>",
           "First Rally is a relaxed, welcoming introduction to pickleball. Learn the basics, play real games and meet people who are starting out just like you.", "first-rally-hero", "Six smiling First Rally players with paddles on a winners' podium under a colourful balloon arch at The Dill Pickleball Club",
           cta("Book your First Rally", "lesson", "btn", "first-rally") + '<a class="text-link" href="#notify">or get the next date by email</a>', caption="First Rally at The Dill Pickleball Club",
           after=f'<div class="clinic-facts">{length("first-rally")}<p class="meta-line">{ICON["pin"]}<span>Toronto. We confirm the court when you book.</span></p></div>' + path_tracker(0)) + f'''
<section>
  <div class="wrap">
    <div class="section-head"><p class="kicker">How it works</p><hr class="rule"><h2>What to expect at First Rally</h2></div>
    <div class="split rally-expect">
    <ol class="steps grid">
      <li><h3>Arrive and meet the group</h3><p>We'll greet you, hand you a paddle and introduce you to everyone. Just bring sport shoes and a water bottle.</p></li>
      <li><h3>Learn the basics</h3><p>Grip, serve, gameplay, scoring and the rules of the &ldquo;kitchen&rdquo;, the zone right next to the net.</p></li>
      <li><h3>Play real games</h3><p>Less talking, more playing. You'll be in your first game before you know it.</p></li>
      <li><h3>Keep playing</h3><p>Come back anytime for Social Play with the friends you've made, and join our <a href="{WA}" target="_blank" rel="noopener">WhatsApp community</a> to hear about the next one.</p></li>
    </ol>
    {photo("first-rally-play", "Six smiling players tapping their paddles together over the net")}
    </div>
    <div class="rally-reel">{reel_link(RALLY_REEL, "See a First Rally in action")}</div>
  </div>
</section>
<section style="padding-top:0">
  <div class="wrap grid two">
    <article class="card">{icon("first")}<h3>Who it's for</h3>{ticks(["People who have never played", "Anyone curious about pickleball", "People looking to meet new friends", "Ages 15+, all backgrounds"])}</article>
    <article class="card">{icon("gather")}<h3>What to bring</h3>{ticks(["Sport shoes", "Water bottle", "Comfortable athletic clothing"])}{price("first-rally")}</article>
  </div>
</section>
<section class="fr-moments-sec" style="padding-top:0">
  <div class="wrap">
    <div class="section-head"><p class="kicker">First Rally moments</p><hr class="rule"><h2>Every First Rally ends with a paddle tap</h2>
      <p class="muted">First&#8209;timers who came to try pickleball and left with new friends.</p></div>
    <div class="fr-moments">
      {photo("fr-moment-1", "Four smiling First Rally players tapping paddles over the net on an orange indoor court")}
      {photo("fr-moment-2", "Four First Rally players, one in Halloween face paint, tapping paddles over the net")}
      {photo("fr-moment-3", "Five smiling First Rally players, including a young player, tapping paddles over the net")}
      {photo("fr-moment-4", "Four smiling First Rally players tapping paddles over the net, one holding a pickleball")}
    </div>
  </div>
</section>
{testimonials("What first-timers say", program="first-rally")}<section id="faq">
  <div class="wrap faq-book">
    <div class="faq-col">
      <div class="section-head"><p class="kicker">Questions</p><hr class="rule"><h2>First Rally FAQ</h2></div>
      {faq(rally_faq)}
    </div>
    {booking_card(cta("Book your First Rally", "lesson", "btn", "first-rally"), "1 hour &middot; Up to 6 players per court &middot; Ages 15+ &middot; Paddles provided")}
  </div>
</section>
''' + signup_form("first-rally", "Tell me about the next First Rally", "Leave your email and we'll let you know when the next First Rally is scheduled.", ("first-rally",)),
ld(faq_ld(rally_faq)), forms=True, sticky="book", seo_title="Seed · First Rally: Beginner Pickleball in Toronto · Lotus Pickleball Academy")

# ================================================================= Link in bio (for Instagram)
LINK_ITEMS = [
    ('<a class="link-btn primary" href="/first-rally/">', "Try pickleball", "Seed &middot; First Rally, our beginner session"),
    ('<a class="link-btn" href="/book/" data-cta="lesson">', "Book a session", "Lessons on the Lotus path, plus Social Play"),
    ('<a class="link-btn" href="/socials/">', "Join Social Play", "Lotus Day Play, Night Play and community challenges"),
    ('<a class="link-btn" href="/events/">', "Our events", "Purple Rally, Ramen Cup and more"),
    (f'<a class="link-btn" href="{WA}" target="_blank" rel="noopener">', "Join our WhatsApp community", "Announcements, games and community chat"),
    ('<a class="link-btn" href="/corporate/">', "Lotus for Teams", "Team building and company events"),
    ('<a class="link-btn" href="/">', "Visit our website", "lotuspickleballacademy.com"),
]
links_html = "".join(f'{a}<b>{t}</b><span>{d}</span></a>' for a, t, d in LINK_ITEMS)
page("/links/", "Links",
     "Lotus Pickleball Academy: First Rally, lessons, Social Play, events and more, all in one place.",
f'''<section class="links-page">
  <div class="wrap">
    <picture class="links-logo"><source srcset="/assets/logo-480.webp" type="image/webp"><img src="/assets/logo-480.png" alt="" width="480" height="371"></picture>
    <h1>Lotus Pickleball Academy</h1>
    <p class="muted">Bringing people together through pickleball · Toronto</p>
    <nav class="link-list" aria-label="Quick links">{links_html}</nav>
  </div>
</section>
''' + signup_form("links", "Get email updates", "New First Rallies, Social Play and events, straight to your inbox."),
forms=True, sticky="", minimal=True)

# ================================================================= Lucky Draw
# Ball colours for the Lucky Draw game (decorative).
BALL = {"red": "#D7262E", "yellow": "#F2C230", "blue": "#2F6FD6", "green": "#3A9A4A"}
def ball(colour, size=56):
    c = BALL[colour]
    holes = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="rgba(0,0,0,.22)"/>' for x, y, r in
                    [(32, 32, 3.4), (32, 18, 3), (32, 46, 3), (19, 25, 3), (45, 25, 3), (19, 39, 3), (45, 39, 3),
                     (32, 7, 2), (32, 57, 2), (10, 32, 2), (54, 32, 2)])
    return (f'<svg class="ball" width="{size}" height="{size}" viewBox="0 0 64 64" aria-hidden="true">'
            f'<circle cx="32" cy="32" r="29" fill="{c}"/><circle cx="24" cy="21" r="9" fill="rgba(255,255,255,.18)"/>{holes}</svg>')
# Lucky Draw prizes given out, newest first. Each: prize, how many, the ball colour, and winners
# (first name + last initial; "slot" = an optional photo in SHOTS, e.g. holding the prize and the ball).
LUCKY_PRIZES = [
    {"prize": "BTS concert screening tickets", "count": "4 tickets", "ball": "red", "grand": True,
     "event": "Purple Rally: K&#8209;Pop Pickleball Party", "venue": "Pickleplex Social Club &ndash; Downsview",
     "winners": [{"name": "Hanny C", "slot": "lucky-hanny"}, {"name": "Salomon P", "slot": "lucky-salomon"}]},
]
# Lucky Draw rounds at a single event: every winner's photo with the ball they pulled and their prize.
#   {"event": "...", "winners": [{"slot": "lucky-...", "ball": "red", "prize": "...", "name": "optional"}]}
LUCKY_EVENTS = [
    {"event": "BTS ARMY Lessons", "sub": "First Rally sessions we held for BTS ARMY Toronto fans.", "venue": "Pickleplex Social Club &ndash; Downsview", "winners": [
        {"slot": f"lucky-army-{i + 1}", "ball": b, "prize": pz} for i, (b, pz) in enumerate([
            ("yellow", "Goldfish crackers"), ("blue", "Jin ramen"), ("red", "Canada maple plush"), ("blue", "Jin ramen"),
            ("yellow", "Goldfish crackers"), ("red", "Canada maple plush"), ("red", "Canada maple plush"),
            ("red", "Canada maple plush"), ("blue", "Jin ramen"), ("red", "Canada maple plush")])]},
    {"event": "Lotus Gachapon", "tag": "Lucky Draw &middot; Series 01", "keep_order": True, "sub": "Blindfold on, reach into the box and pull a keychain ball. Which colour will you get?", "winners": [
        {"slot": "lucky-gacha-8", "caption": "Ready to draw",
         "alt": "A smiling player in a cap holding out the Lotus Gachapon box"},
        {"slot": "lucky-gacha-7", "caption": "Which colour will you pull?",
         "alt": "A smiling player holding the Lotus Gachapon box with its red, yellow, blue and green keychain balls"},
        {"slot": "lucky-gacha-6", "caption": "No peeking!",
         "alt": "A blindfolded, smiling player holding the Lotus Gachapon box"},
        {"slot": "lucky-gacha-5", "ball": "blue", "caption": "The big reveal",
         "alt": "A blindfolded player raising the blue keychain ball he just pulled while a friend holds the Gachapon box"},
        {"slot": "lucky-gacha-2", "ball": "yellow", "prize": "Matcha snacks",
         "alt": "A player holding a box of matcha snacks, a yellow keychain ball and the blindfold"},
        {"slot": "lucky-gacha-3", "ball": "yellow", "prize": "Hi-Chew",
         "alt": "Two smiling players, one holding a bag of Hi-Chew and a yellow keychain ball"},
        {"slot": "lucky-gacha-1", "ball": "blue", "prize": "Konjac jelly yogurt",
         "alt": "A smiling player with her blindfold pushed up, holding a konjac jelly yogurt and a blue keychain ball beside the Lotus Gachapon box"},
        {"slot": "lucky-gacha-4", "ball": "green", "prize": "Takoyaki snacks",
         "alt": "A smiling player holding a bag of takoyaki snacks he won with the green ball, beside the courts"},
    ]},
]
def lucky_where(d):
    """'Won at Purple Rally' / venue line with a pin, for prize and event cards."""
    bits = []
    if d.get("won_at"):
        bits.append(f'<span class="pw-event">{d["won_at"]}</span>')
    if d.get("venue"):
        bits.append(f'<span class="pw-venue">{ICON["pin"]}<span>{d["venue"]}</span></span>')
    return f'<p class="prize-where">{"".join(bits)}</p>' if bits else ""

def lucky_event(ev):
    """One Lucky Draw round. Each photo: slot, plus ball and prize for a winner, or a caption for a moment
    from the draw (ball optional). Winners are grouped by ball colour (red, yellow, blue, green);
    photos without a ball keep their order at the end."""
    order = list(BALL)
    ws = [w for w in ev["winners"] if has_photo(w["slot"])]
    if not ws:
        return ""
    if not ev.get("keep_order"):
        ws.sort(key=lambda w: (0, order.index(w["ball"])) if w.get("ball") and w.get("prize") else (1, 0))
    def alt(w):
        if w.get("alt"):
            return w["alt"]
        return f'A {ev["event"]} Lucky Draw winner holding the {w["ball"]} ball and their prize: {w["prize"]}'
    def cap(w):
        text = w.get("prize") or w.get("caption", "")
        name = (w["name"] + " &middot; ") if w.get("name") else ""
        return f'{ball(w["ball"], 22) if w.get("ball") else ""}<span>{name}{text}</span>'
    tile = lambda w: f'''<figure class="winner-photo small">{photo(w["slot"], alt(w))}<figcaption class="ball-cap">{cap(w)}</figcaption></figure>'''
    grid = lambda lst: f'<div class="winner-photos many{" four" if len(lst) % 4 == 0 and len(lst) % 5 else ""}">' + "".join(tile(w) for w in lst) + "</div>"
    won = [w for w in ws if w.get("prize")]
    moments = [w for w in ws if not w.get("prize")]
    count = ev.get("count") or f"{len(won)} winner{'' if len(won) == 1 else 's'}"
    sub = f'<p class="prize-sub">{ev["sub"]}</p>' if ev.get("sub") else ""
    top = f'<div class="prize-top"><div><p class="prize-tag">{ev.get("tag", "Lucky Draw at")}</p><h3>{ev["event"]}</h3>{sub}{lucky_where(ev)}'
    if moments and won:  # photos of the draw first, then the winners under their own heading
        body = (top + "</div></div>"
                + f'<p class="draw-h">How it works</p>{grid(moments)}'
                + f'<p class="draw-h">{count}</p>{grid(won)}')
    else:
        body = top + f'<p class="prize-count">{count}</p></div></div>' + grid(ws)
    return f"""<article class="prize-card event-draw">
      {body}
    </article>"""

def lucky_prize(pz):
    tag = "Grand prize &middot; Red ball" if pz.get("grand") else f'{pz["ball"].title()} ball'
    ws = [w if isinstance(w, dict) else {"name": w} for w in pz["winners"]]
    shots = [w for w in ws if w.get("slot") and has_photo(w["slot"])]
    if shots:
        tiles = "".join(f'''<figure class="winner-photo">{photo(w["slot"], f'{w["name"]} holding the {pz["prize"]} and the {pz["ball"]} ball from the Lucky Draw')}<figcaption>{icon("star")}<span>{w["name"]}</span></figcaption></figure>''' for w in shots)
        rest = [w for w in ws if w not in shots]
        extra = ('<ul class="winners">' + "".join(f'<li>{icon("star")}<span>{w["name"]}</span></li>' for w in rest) + "</ul>") if rest else ""
        return f"""<article class="prize-card">
      <div class="prize-top">{ball(pz["ball"], 64)}<div><p class="prize-tag">{"Grand prize &middot; Red ball" if pz.get("grand") else pz["ball"].title() + " ball"}</p><h3>{pz["prize"]}</h3><p class="prize-count">{pz["count"]} given away</p>{lucky_where(dict(won_at=("Won at <b>" + pz["event"] + "</b>") if pz.get("event") else "", venue=pz.get("venue")))}</div></div>
      <p class="prize-won">Won by</p>
      <div class="winner-photos">{tiles}</div>{extra}
    </article>"""
    names = "".join(f'<li>{icon("star")}<span>{w["name"]}</span></li>' for w in ws)
    return f"""<article class="prize-card">
      <div class="prize-top">{ball(pz["ball"], 64)}<div><p class="prize-tag">{tag}</p><h3>{pz["prize"]}</h3><p class="prize-count">{pz["count"]} given away</p>{lucky_where(dict(won_at=("Won at <b>" + pz["event"] + "</b>") if pz.get("event") else "", venue=pz.get("venue")))}</div></div>
      <p class="prize-won">Won by</p>
      <ul class="winners">{names}</ul>
    </article>"""
LUCKY_FAQ = [
    ("Is it free?", "Yes. The Lucky Draw is always free."),
    ("Who gets to play?", "At each Lotus Social Play or event, we pick a few lucky players to take a turn. Come along and it could be you."),
    ("How many pulls do I get?", "One. Put on the blindfold, reach into the box and pull out a single ball."),
    ("What can I win?", "Red is always the grand prize, like BTS concert screening tickets. Every other colour wins a prize too, from Goldfish crackers to Jin ramen."),
    ("How do I get a chance?", "Come to Lotus <a href='/socials/'>Social Play</a> or an <a href='/events/'>event</a>. That's where the Lucky Draw happens."),
]
def colour_prizes():
    """'What each colour wins': prizes from the winners lists, grouped under each ball colour."""
    by = {c: [] for c in BALL}
    for pz in LUCKY_PRIZES:
        if pz["prize"] not in by[pz["ball"]]:
            by[pz["ball"]].append(pz["prize"])
    for ev in LUCKY_EVENTS:
        for w in ev["winners"]:
            if w.get("prize") and w.get("ball") in by and w["prize"] not in by[w["ball"]]:
                by[w["ball"]].append(w["prize"])
    rows = ""
    for c in BALL:
        if not by[c] and c != "red":
            continue
        label = f'<b>{c.title()}</b>' + (' <span class="cp-grand">Grand prize</span>' if c == "red" else "")
        # Mid-list, everyday words start lower case (brand names keep their capitals).
        mid = lambda i, x: x[0].lower() + x[1:] if i and x.split()[0] in ("Matcha", "Konjac", "Takoyaki") else x
        prizes = ", ".join(mid(i, x) for i, x in enumerate(by[c])) if by[c] else "A prize every time"
        rows += f'<li class="cp-{c}">{ball(c, 40 if c == "red" else 32)}<div><p class="cp-name">{label}</p><p class="cp-list">{prizes}</p></div></li>'
    return f'<div class="colour-prizes"><p class="kicker">What each colour wins</p><ul>{rows}</ul><p class="cp-note">Past prizes. Every colour wins something.</p></div>'
page("/lucky-draw/", "Lucky Draw",
     "The Lucky Draw: a free mini game at Lotus Social Play and events in Toronto. Blindfold on, pull one ball from the box and win the prize for that colour. Red is always the grand prize.",
head_block("Experience with Lotus Events", "Lucky Draw",
           "A free mini game at Lotus Social Play and events. A few lucky players are picked to put on a blindfold, pull one ball from the box and win the prize for that colour.",
           media=head_video("/assets/video/lucky-draw.mp4", "lucky-hero", "Video: a blindfolded player reaches into the Lucky Draw box, pulls out the red ball and celebrates winning the grand prize"),
           ctas='<a class="btn" href="#how">See how it works</a><a class="text-link" href="#winners">or meet the winners</a>',
           after='<ul class="reassure"><li>Free to play</li><li>At Lotus Social Play and events</li><li>Red is always the grand prize</li></ul>') + f"""
<section style="padding-top:8px" id="how">
  <div class="wrap">
    <div class="lucky-how">
      <div>
        <p class="kicker">How it works</p>
        <hr class="rule">
        <h2>Four steps to a prize</h2>
        <ol class="mini-steps">
          <li><b>Get picked.</b> At each Social Play or event, a few lucky players are chosen.</li>
          <li><b>Put on the blindfold.</b> No peeking!</li>
          <li><b>Pull one ball</b> from the box.</li>
          <li><b>Win the prize</b> for that colour.</li>
        </ol>
      </div>
      {colour_prizes()}
    </div>
  </div>
</section>
<section class="deep lucky-winners" id="winners">
  <div class="wrap">
    <div class="section-head"><p class="kicker">Winners wall</p><hr class="rule"><h2>Lucky Draw winners</h2>
      <p class="muted">Congratulations to everyone who pulled a winner. Could you be next?</p></div>
    <div class="prizes">{"".join(lucky_prize(pz) for pz in LUCKY_PRIZES)}{"".join(lucky_event(ev) for ev in LUCKY_EVENTS)}</div>
  </div>
</section>
<section>
  <div class="wrap">
    <div class="section-head"><p class="kicker">Questions</p><hr class="rule"><h2>Lucky Draw FAQ</h2></div>
    {faq(LUCKY_FAQ)}
  </div>
</section>
""" + band("Want your turn?", "The Lucky Draw happens at Lotus Social Play and events. Come play, and you could be picked.",
           cta("Join Social Play", "social", "btn gold") + '<a class="btn ghost" href="/events/">Explore our events</a>'),
     ld(faq_ld(LUCKY_FAQ)), seo_title="Lucky Draw: Free Prize Game and Winners · Lotus Pickleball Academy")

# ================================================================= Our Happiness Managers
def mascot_facts(items):
    return '<ul class="mascot-facts-list">' + "".join(f'<li><span>{k}</span><b>{v}</b></li>' for k, v in items) + '</ul>'

page(MASCOTS_PAGE, "Our Happiness Managers",
     "Meet Durian Danny and Lumpia Lou, the Lotus Pickleball Academy Happiness Managers, inspired by two favourite foods from Southeast Asia.",
head_block("About &middot; Our Happiness Managers", "Meet the <em>Lotus crew</em>",
           "Durian Danny and Lumpia Lou bring the playful side of Lotus to life. Inspired by two favourite foods from Southeast Asia, they cheer on our players at every event.",
           keep_em=True) + f'''
<section class="danny-intro mascot-intro" style="padding-top:12px">
  <div class="wrap split">
    {photo("mascot-danny-intro", "Durian Danny in a yellow cap and explorer outfit with a Malaysian flag badge, giving a thumbs up and holding a paddle beside a sign that reads My First Day at Lotus Pickleball Academy")}
    <div>
      <p class="kicker">His story</p>
      <hr class="rule">
      <h2>Who is Durian Danny?</h2>
      <p class="lede-sm">Back home in Malaysia, pickleball is everywhere. Durian Danny&rsquo;s friends play it every week, and their communities are full of laughter, food and friendship. Danny wanted in on the fun, so he picked up a paddle and joined Lotus Pickleball Academy.</p>
      <p class="muted">Like the durian, Malaysia&rsquo;s king of fruits, Danny is spiky on the outside and sweet on the inside. He looks fierce, but he&rsquo;s always the first to welcome a new player, and he never turns down a soft, patient dink rally.</p>
      {mascot_facts([("From", "Malaysia"), ("Known as", "King of the Dink"), ("Superpower", "Sharing snacks"), ("Favourite shot", "The dink")])}
      <a class="btn" href="/first-rally/">Start your first day too</a>
    </div>
  </div>
</section>
<section class="danny-intro mascot-intro flip" style="padding-top:0">
  <div class="wrap split">
    {photo("mascot-lou-intro", "Lumpia Lou in sunglasses, a red bandana and a red Raptors jersey, with a Philippine flag on a belt bag, making a peace sign and holding a paddle beside a sign that reads My First Day at Lotus Pickleball Academy")}
    <div>
      <p class="kicker">His story</p>
      <hr class="rule">
      <h2>Who is Lumpia Lou?</h2>
      <p class="lede-sm">Lumpia Lou has always been a competitor. He grew up playing competitive basketball and is a die&#8209;hard Raptors fan (yes, that&rsquo;s his jersey). When a major injury cut his basketball career short, Lou picked up pickleball to help him rehab, and he was hooked from the very first rally. Now he&rsquo;s at Lotus Pickleball Academy to keep getting better.</p>
      <p class="muted">Like lumpia, the crispy Filipino spring roll, Lou is crispy on the outside and calm on the inside. He brings that basketball focus to every point: even in the fastest hand battle at the kitchen line, he never panics. He slips into flow state and lets the game come naturally.</p>
      {mascot_facts([("From", "Philippines"), ("Known as", "The Banger"), ("Superpower", "Wingspan"), ("Favourite shot", "Forehand drive")])}
      <a class="btn" href="/lessons/">Level up your game</a>
    </div>
  </div>
</section>
<section class="mascot-spot" style="padding-top:0">
  <div class="wrap">
    <div class="section-head"><p class="kicker">Spot them</p><hr class="rule"><h2>Where you&rsquo;ll find them</h2></div>
    <div class="grid three spot-grid">
      <a class="spot" href="{PHRASE_PAGE}"><img src="/assets/photos/phrase-kitchen.webp" alt="" loading="lazy" decoding="async"><b>Phrase of the Month</b><span>A new illustrated pickleball word every month.</span><span class="spot-go">See this month&rsquo;s phrase</span></a>
      <a class="spot" href="{RAMEN_PAGE}#feature"><img src="/assets/photos/ramen-cup-card.webp" alt="" loading="lazy" decoding="async"><b>Ramen Cup Champions card</b><span>Champion Edition RC&#8209;001.</span><span class="spot-go">See the card</span></a>
      <a class="spot" href="{PURPLE_PAGE}#photos"><img src="/assets/photos/purple-rally-4.webp" alt="" loading="lazy" decoding="async"><b>Purple Rally photo board</b><span>The Pickleball Debut Studio.</span><span class="spot-go">See the photos</span></a>
    </div>
  </div>
</section>
''' + band("Are you a Danny or a Lou?", "Patient dinker or calm in the chaos? Come to First Rally and find out.", '<a class="btn gold" href="/first-rally/">Try pickleball</a><a class="btn ghost" href="/about/">About Lotus</a>'))

# ================================================================= What is pickleball? (FAQ)
# Edit, add or remove questions here; each is (question, answer). Answers can use simple HTML links.
PICKLEBALL_FAQ = [
 ("What is pickleball?", "A paddle sport that mixes elements of tennis, badminton and ping-pong. You play with a solid paddle and a light plastic ball with holes, over a low net, usually in doubles."),
 ("Why is it so popular?", "It's easy to learn, quick to get playing and very social. Games are short, rallies are fun from day one and people of all ages and fitness levels can play together."),
 ("How big is the court?", "The same size as a badminton court: 20 by 44 feet. The net is 36 inches high at the sides and 34 inches in the middle."),
 ("What is the &ldquo;kitchen&rdquo;?", "The 7-foot zone on each side of the net, officially the non-volley zone. You can't hit the ball out of the air (a volley) while standing in it, but you can step in to play a ball that has bounced."),
 ("How do you serve?", "Underhand, from behind the baseline, diagonally across the court. The serve has to clear the kitchen and land in the opposite service box."),
 ("What is the two-bounce rule?", "After the serve, the ball must bounce once on each side before anyone can volley it. So the serve bounces, the return bounces and then the rally is open."),
 ("How does scoring work?", "Games are usually played to 11, and you have to win by 2. In the most common format, only the serving team can score a point. In doubles the score is called as three numbers: your score, their score and which partner is serving (1 or 2)."),
 ("What do I need to play?", "Comfortable athletic clothing, sport shoes with good grip and a water bottle. At Lotus, paddles and balls are provided, so you don't need your own to start."),
 ("I've never played any racket sport. Can I still learn?", "Absolutely. Pickleball is one of the easiest sports to pick up. <a href='/first-rally/'>Seed &middot; First Rally</a>, the first stage of our Lotus path, is made for complete beginners."),
]
# The video on this page: a YouTube video ID (from youtu.be/<ID>). None hides the section.
PICKLEBALL_VIDEO = "pDDwZgepQeE"
PICKLEBALL_VIDEO_TITLE = "How to play pickleball in 5 minutes"
PICKLEBALL_VIDEO_BY = "PlayPickleball.com"  # credit shown under the video
def yt_embed(vid, label, by=""):
    """Click-to-play: only the preview image comes from YouTube until play is pressed;
    the video then loads in YouTube's privacy-enhanced (no-cookie) mode. Without JS it opens YouTube."""
    return (f'<div class="yt"><a class="yt-play" href="https://www.youtube.com/watch?v={vid}" data-yt="{vid}" data-title="{label}" target="_blank" rel="noopener">'
            f'<img src="https://i.ytimg.com/vi/{vid}/hqdefault.jpg" alt="" loading="lazy" decoding="async">'
            f'<span class="yt-btn">{PLAY_SVG}</span><span class="sr-only">Play video: {label}</span></a></div>'
            + (f'<p class="yt-note">Video by {by}</p>' if by else ""))
# ================================================================= Phrase of the Month
# Newest first: add each new month at the TOP and the previous one moves into "Past phrases".
# Images go in site/assets/photos/ as phrase-YYYY-MM-<word>.webp (illustration, square)
# and phrase-YYYY-MM-<word>-card.webp (the phrase card, square). "card" is optional.
PHRASES = [
    {"id": "2026-12", "month": "December 2026", "phrase": "Dink",
     "desc": "A soft shot that rewards patience, touch, and control.",
     "more": "A dink is a gentle shot, usually hit from near the net, that drops into the kitchen (the non‑volley zone) on the other side. "
             "It's hard to attack, so dink rallies become a test of patience: keep it low, stay calm and wait for the right ball.",
     "img": "phrase-2026-12-dink",
     "alt": "Durian Danny, a Lotus Happiness Manager, on a golden dragon throne in red royal robes and sunglasses, raising a paddle beside a banner that reads King of the Dink",
     "card": "phrase-2026-12-dink-card",
     "tag": "Durian Danny, King of the Dink"},
    {"id": "2026-11", "month": "November 2026", "phrase": "Reset",
     "desc": "Regain your control, refocus, and give yourself another chance.",
     "more": "On court, a reset is a soft shot that takes the speed out of a fast rally, usually dropping the ball low into the kitchen so you can get back into position. "
             "Off court it's the same idea: pause, breathe and start the next point fresh.",
     "img": "phrase-reset",
     "alt": "Split illustration: a stressed Durian Danny at a laptop surrounded by flames and sticky notes reading Work, Expectations and Overthinking, a big red Reset button, then a calm Danny sipping tea under red maple leaves",
     "card": "phrase-reset-card",
     "tag": "Durian Danny hits reset"},
    {"id": "2026-10", "month": "October 2026", "phrase": "Flow State",
     "desc": "When your brain activates auto-pilot mode on the pickleball court.",
     "more": "Flow state is when you're so absorbed in the rally that you stop overthinking: your feet move, your shots land and the game feels easy. "
             "It comes from lots of practice and a calm, focused mind.",
     "img": "phrase-flow-state",
     "alt": "Lumpia Lou in a red hoodie and headband, asleep with feet up in a self-driving car showing Auto Pilot Mode On, passing a highway sign that reads Keep Calm and Dink On",
     "card": "phrase-flow-state-card",
     "tag": "Lumpia Lou on auto-pilot"},
    {"id": "2026-09", "month": "September 2026", "phrase": "Kitchen",
     "desc": "Where things get heated, and someone's always cooking.",
     "more": "The kitchen is the non-volley zone: the 7-foot area on each side of the net. You can step into it any time, "
             "but you can't volley (hit the ball before it bounces) while you're standing in it. It's where the soft dinks and fast hand battles happen.",
     "img": "phrase-kitchen",
     "alt": "Durian Danny in a chef's hat and whites, stirring a steaming pot of Malaysian laksa with prawns and noodles beside a chalkboard listing the day's special",
     "card": "phrase-kitchen-card",
     "tag": "Chef Durian Danny cooks up laksa"},
]

def phrase_img(slot, alt, eager=False):
    for ext in ("webp", "jpg", "jpeg", "png"):
        f = os.path.join(PHOTO_DIR, f"{slot}.{ext}")
        if os.path.exists(f):
            ver = hashlib.sha1(open(f, "rb").read()).hexdigest()[:8]
            load = 'fetchpriority="high"' if eager else 'loading="lazy"'
            return f'<img src="/assets/photos/{slot}.{ext}?v={ver}" alt="{alt}" width="1254" height="1254" {load} decoding="async">'
    return '<span class="potm-ph" aria-hidden="true"></span>'

def phrase_teaser():
    """Small 'this month' card linking to the Phrase of the Month page."""
    if not PHRASES:
        return ""
    p = PHRASES[0]
    return f'''<a class="potm-teaser" href="{PHRASE_PAGE}">
      <span class="potm-teaser-img">{phrase_img(p["img"], "")}</span>
      <span class="potm-teaser-t"><span class="potm-kicker">Phrase of the Month &middot; {p["month"]}</span>
        <b>{p["phrase"]}</b><span>{p["desc"]}</span><span class="text-link">See all phrases</span></span>
    </a>'''

# Pickleball 101: a top-down court in Lotus colours. vertical=True draws it portrait for phones.
COURT_KEY = [
    ("Baseline", "The back line. Serve from behind it."),
    ("Sideline", "The long edges of the court."),
    ("Kitchen (non&#8209;volley zone)", "7 feet on each side of the net. No volleys while you&rsquo;re standing in it."),
    ("Kitchen line", "The front edge of the kitchen. It counts as part of the kitchen."),
    ("Centre line", "Splits the left and right service courts."),
    ("Net", "36 inches high at the sides, 34 inches in the middle."),
]
def court_svg(vertical=False):
    L, W, pad = 44, 20, 3
    s = 9 if vertical else 12
    m = 30
    cw, ch = (W * s, L * s) if vertical else (L * s, W * s)
    ox = oy = m + pad * s
    tw, th = cw + 2 * (m + pad * s), ch + 2 * (m + pad * s)
    def P(u, v):
        return (ox + v * s, oy + u * s) if vertical else (ox + u * s, oy + v * s)
    def rect(u0, v0, u1, v1, cls, rx=0):
        (x0, y0), (x1, y1) = P(u0, v0), P(u1, v1)
        return (f'<rect class="{cls}" x="{min(x0, x1):g}" y="{min(y0, y1):g}" width="{abs(x1 - x0):g}" height="{abs(y1 - y0):g}"'
                + (f' rx="{rx}"' if rx else "") + "/>")
    def line(u0, v0, u1, v1, cls="ct-line"):
        (x0, y0), (x1, y1) = P(u0, v0), P(u1, v1)
        return f'<line class="{cls}" x1="{x0:g}" y1="{y0:g}" x2="{x1:g}" y2="{y1:g}"/>'
    out = [rect(-pad, -pad, L + pad, W + pad, "ct-out", 16),
           rect(0, 0, 15, W, "ct-svc"), rect(29, 0, L, W, "ct-svc"),
           rect(15, 0, 22, W, "ct-kit"), rect(22, 0, 29, W, "ct-kit"),
           rect(0, 0, L, W, "ct-edge"),
           line(15, 0, 15, W), line(29, 0, 29, W), line(0, 10, 15, 10), line(29, 10, L, 10),
           line(22, -1.3, 22, W + 1.3, "ct-net")]
    for v in (-1.3, W + 1.3):
        x, y = P(22, v)
        out.append(f'<circle class="ct-post" cx="{x:g}" cy="{y:g}" r="4"/>')
    for u in (18.5, 25.5):  # "KITCHEN" written in each kitchen
        x, y = P(u, 10)
        rot = "" if vertical else f' transform="rotate(-90 {x:g} {y:g})"'
        out.append(f'<text class="ct-kt" x="{x:g}" y="{y:g}" dy=".35em"{rot}>KITCHEN</text>')
    # Lotus badge at centre court
    x, y = P(22, 10)
    r = 2.1 * s
    out.append(f'<circle class="ct-badge" cx="{x:g}" cy="{y:g}" r="{r:g}"/>'
               f'<image href="/assets/logo-160.webp" x="{x - r * .8:g}" y="{y - r * .62:g}" width="{r * 1.6:g}" height="{r * 1.24:g}"/>')
    # Dimensions
    (lx, ly), (rx_, ry) = P(0, -pad), P(L, -pad)
    (ax, ay), (bx, by) = P(-pad, 0), P(-pad, W)
    if vertical:
        out.append(f'<text class="ct-dim" x="{(ax + bx) / 2:g}" y="{m - 10:g}">20 ft</text>')
        out.append(f'<text class="ct-dim" x="{m - 10:g}" y="{(ly + ry) / 2:g}" transform="rotate(-90 {m - 10:g} {(ly + ry) / 2:g})">44 ft</text>')
    else:
        out.append(f'<text class="ct-dim" x="{(lx + rx_) / 2:g}" y="{m - 10:g}">44 ft</text>')
        out.append(f'<text class="ct-dim" x="{m - 10:g}" y="{(ay + by) / 2:g}" transform="rotate(-90 {m - 10:g} {(ay + by) / 2:g})">20 ft</text>')
    # Numbered markers that match the key
    for i, (u, v) in enumerate([(0, 15.5), (7.5, W), (18.5, 3.2), (29, 15.5), (36.5, 10), (22, 16.2)], 1):
        x, y = P(u, v)
        out.append(f'<g class="ct-mark"><circle cx="{x:g}" cy="{y:g}" r="12"/><text x="{x:g}" y="{y:g}" dy=".35em">{i}</text></g>')
    cls = "court court-v" if vertical else "court court-h"
    tid = "court-t-v" if vertical else "court-t-h"
    return (f'<svg class="{cls}" viewBox="0 0 {tw:g} {th:g}" role="img" aria-labelledby="{tid}">'
            f'<title id="{tid}">A pickleball court from above: 44 by 20 feet, with a 7-foot kitchen on each side of the net</title>'
            + "".join(out) + "</svg>")
PB_FACTS = [("Court", "20 &times; 44 ft, the size of a badminton court"), ("Net", "36 in at the sides, 34 in in the middle"),
            ("Kitchen", "7 ft from the net on each side"), ("Games", "To 11, win by 2"),
            ("Serve", "Underhand and diagonal"), ("Usually played", "Doubles"),
            ("Bring", "Sport shoes and water. Paddles are provided at Lotus.")]
def pickleball_video():
    if not PICKLEBALL_VIDEO:
        return ""
    return (f'<div class="yt-lead"><p>Watch the video below to learn the basics in 5 minutes.</p>'
            f'{yt_embed(PICKLEBALL_VIDEO, PICKLEBALL_VIDEO_TITLE, PICKLEBALL_VIDEO_BY)}</div>')
def phrase_feature(p):
    card = ""
    if p.get("card"):
        card = (f'<a class="potm-card-link" href="/assets/photos/{p["card"]}.webp" target="_blank" rel="noopener">'
                f'{phrase_img(p["card"], "")}<span>See the phrase card<span class="sr-only"> for {p["phrase"]} (opens the image)</span></span></a>')
    return f'''<article class="potm-feature" id="{p["id"]}">
      <figure class="potm-art">{phrase_img(p["img"], p["alt"], eager=True)}<figcaption>{p.get("tag", "")}</figcaption></figure>
      <div class="potm-text">
        <p class="potm-kicker">This month &middot; {p["month"]}</p>
        <h2 class="potm-word">{p["phrase"]}</h2>
        <p class="potm-desc">{p["desc"]}</p>
        {f'<p class="muted">{p["more"]}</p>' if p.get("more") else ""}
        {card}
      </div>
    </article>'''

def phrase_past(p):
    return f'''<article class="potm-past" id="{p["id"]}">
      <figure class="potm-thumb">{phrase_img(p["img"], p["alt"])}</figure>
      <p class="potm-kicker">{p["month"]}</p>
      <h3>{p["phrase"]}</h3>
      <p>{p["desc"]}</p>
      {f'<details><summary>Read more</summary><p class="muted">{p["more"]}</p></details>' if p.get("more") else ""}
      {f'<a class="potm-card-mini" href="/assets/photos/{p["card"]}.webp" target="_blank" rel="noopener">Phrase card<span class="sr-only"> for {p["phrase"]} (opens the image)</span></a>' if p.get("card") else ""}
    </article>'''

past = PHRASES[1:]
past_html = (f'<div class="grid three potm-grid">{"".join(phrase_past(p) for p in past)}</div>' if past else
    f'<p class="potm-empty">This is our very first phrase! Each month, the previous phrase moves down here so you can look back on them all. '
    f'New phrases are posted on <a href="{IG}" target="_blank" rel="noopener">Instagram</a> first.</p>')
PHRASE_LD = {"@context": "https://schema.org", "@type": "DefinedTermSet", "name": "Lotus Phrase of the Month",
             "url": SITE + PHRASE_PAGE,
             "hasDefinedTerm": [{"@type": "DefinedTerm", "name": p["phrase"], "description": p["desc"]} for p in PHRASES]}

page(PHRASE_PAGE, "Phrase of the Month",
     "One pickleball word a month, explained simply and brought to life by Durian Danny &amp; Lumpia Lou. Look back at every past Lotus Phrase of the Month.",
head_block("Learn &middot; Phrase of the Month", "Phrase of the <em>Month</em>",
           "One pickleball word a month, explained simply and brought to life by Durian Danny &amp; Lumpia Lou. Learn the lingo one phrase at a time.") + f"""
<section style="padding-top:12px">
  <div class="wrap">
    {phrase_feature(PHRASES[0])}
  </div>
</section>
<section class="potm-archive">
  <div class="wrap">
    <h2>Past phrases</h2>
    {past_html}
  </div>
</section>
""" + band("Hear the words on court", "The fastest way to learn the lingo is to play. First Rally is a relaxed first session for complete beginners. Paddles provided.",
           '<a class="btn gold" href="/first-rally/">Try pickleball</a><a class="btn ghost" href="/pickleball/">Pickleball 101</a>'),
     ld(PHRASE_LD))

page("/pickleball/", "What is pickleball?",
     "New to pickleball? Learn what it is, how the court and the kitchen work, how to serve and score and what you need to start playing in Toronto.",
head_block("Pickleball 101", "What is <em>pickleball</em>?",
           "Everything you need to know before your first game: the basics, the rules and the questions every beginner asks.",
           "pickleball-hero", "A player in a black t-shirt bending low to hit a forehand with an orange paddle on an indoor court") + f"""
<section class="pb-video" style="padding-top:0">
  <div class="wrap">{pickleball_video()}</div>
</section>
<section class="court-sec" id="court">
  <div class="wrap">
    <div class="section-head"><p class="kicker">The court</p><hr class="rule"><h2>Know your court</h2>
      <p class="muted">The same size as a badminton court: 20 by 44 feet, with a 7&#8209;foot kitchen on each side of the net.</p></div>
    <div class="court-grid">
      <figure class="court-fig">{court_svg()}{court_svg(True)}</figure>
      <ol class="court-key">{"".join(f"<li><b>{t}</b><span>{x}</span></li>" for t, x in COURT_KEY)}</ol>
    </div>
  </div>
</section>
<section id="faq">
  <div class="wrap faq-book">
    <div class="faq-col">
      <div class="section-head"><p class="kicker">Questions</p><hr class="rule"><h2>Pickleball FAQ</h2></div>
      {faq(PICKLEBALL_FAQ)}
    </div>
    <aside class="how-book quick-facts" aria-labelledby="qf-h">
      <h2 id="qf-h">Quick facts</h2>
      <dl>{"".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in PB_FACTS)}</dl>
    </aside>
  </div>
</section>
""" + band("Ready to try it?", "The best way to learn is to play. First Rally is a relaxed, beginner-friendly first session. Paddles provided.",
           '<a class="btn gold" href="/first-rally/">Try pickleball</a><a class="btn ghost" href="/lessons/">Explore lessons</a>'),
     ld(faq_ld(PICKLEBALL_FAQ)), seo_title="What Is Pickleball? Rules, Scoring and FAQ · Lotus Pickleball Academy")

# ================================================================= Privacy
page("/privacy/", "Privacy notice",
     "How Lotus Pickleball Academy collects and uses the information you share through this website.",
head_block("Privacy", "Privacy notice", "Plain and simple: what we collect through this website, why and how to have it removed.") + f'''
<section class="prose" style="padding-top:8px">
  <div class="wrap">
    <h2>What we collect</h2>
    <p>We only collect what you choose to send us through our forms:</p>
    <ul>
      <li><b>Email updates:</b> your email address, your first name if you give it, the things you're interested in and your consent to receive emails.</li>
      <li><b>Booking requests:</b> your name, email address, the session you'd like, and your phone number, level, group size, availability and message if you provide them.</li>
      <li><b>Inquiries:</b> your name, email address, organization, group size, preferred dates and message, if you provide them.</li>
    </ul>
    <h2>How we use it</h2>
    <p>We use your details to arrange your session or reply to your inquiry and, if you asked for them, to email you Lotus news, events and openings. We don't sell or share your information with anyone for their own marketing.</p>
    <h2>Where it's stored</h2>
    <p>Form submissions are stored securely in Google Firebase, which we use to run this website. Only the Lotus Pickleball Academy team can read them.</p>
    <h2>Cookies and tracking</h2>
    <p>This website doesn't use cookies. To see which pages are useful, it keeps simple anonymous counts, like how many times a page was viewed each day, which website a visit came from and which buttons were tapped. These counts contain nothing that identifies you. Your browser remembers which pages it has already counted that day so a visit isn't counted twice; that note stays on your device.</p>
    <p>Our <a href="/pickleball/">Pickleball 101</a> page has a YouTube video. Its preview image comes from YouTube, and the video itself only loads when you press play, using YouTube's privacy-enhanced mode. Once it plays, <a href="https://policies.google.com/privacy" target="_blank" rel="noopener">Google's privacy policy</a> applies.</p>
    <p>Our <a href="/lessons/#open-play">Lessons</a> page shows a Google Map of the clubs we recommend for open play. The map loads from Google when you scroll to it, and <a href="https://policies.google.com/privacy" target="_blank" rel="noopener">Google's privacy policy</a> applies to it.</p>
    <h2>Unsubscribing and removal</h2>
    <p>Every email we send lets you unsubscribe. To have your details removed at any time, email <a href="mailto:{EMAIL}">{EMAIL}</a>, <a href="{DM}" target="_blank" rel="noopener">send us a message on Instagram</a> or reply to any of our emails, and we'll delete them.</p>
    <p class="muted">Last updated: December 2026.</p>
  </div>
</section>''', sticky="")

# ================================================================= Book a session
BOOK_OPTIONS = [("first-rally", "Seed · First Rally (never played)"), ("clinic", "Sprout · Beginner Clinic (4 weeks)"), ("road", "Bud · Prepare for Open Play (one session)"), ("development", "Grow · Player Development"), ("private", "Omakase · Private Lessons"), ("group", "Nakama · Private Group Lessons"),
                ("drilling", "Dojo · Drilling Sessions"), ("day-play", "Lotus Day Play"), ("night-play", "Lotus Night Play"),
                ("unsure", "Not sure yet")]
LEVELS = [("", "Choose one (optional)"), ("new", "Never played"), ("beginner", "Beginner"), ("intermediate", "Intermediate"), ]
book_opts = "".join(f'<option value="{v}">{t}</option>' for v, t in BOOK_OPTIONS)
level_opts = "".join(f'<option value="{v}">{t}</option>' for v, t in LEVELS)
page("/book/", "Book a session",
     "Book a Lotus pickleball lesson in Toronto, from Seed (First Rally) to Grow, private and drilling sessions, or Social Play. Tell us what you'd like and when you're free.",
head_block("Book a session", "Tell us what you'd like",
           "Pick a session, tell us when you're free and we'll confirm your spot by email. It takes about a minute.") + f"""
<section style="padding-top:8px">
  <div class="wrap">
    <div class="form-card">
      <div class="form-intro">
        <p class="kicker">How it works</p>
        <hr class="rule">
        <ol class="mini-steps">
          <li><b>Send your request.</b> No payment needed now.</li>
          <li><b>We confirm by email</b> within 24 hours, with the time, place and price.</li>
          <li><b>Show up and play.</b> Paddles provided.</li>
        </ol>
        <p class="muted">Prefer Instagram? <a href="{DM}" target="_blank" rel="noopener">Send us a message</a>.</p>
      </div>
      <form class="form" data-form="booking" data-done="Thanks! We've got your request and will confirm by email." novalidate>
        <label class="field">What would you like?<select name="kind" required>{book_opts}</select></label>
        <div class="field-row">
          <label class="field">Your level<select name="level">{level_opts}</select></label>
          <label class="field">How many people? <span class="opt">(optional)</span><input type="text" name="people" maxlength="40" placeholder="e.g. Just me, or 2 friends"></label>
        </div>
        <div class="field-row">
          <label class="field">Your name<input type="text" name="name" autocomplete="name" required maxlength="80"></label>
          <label class="field">Email<input type="email" name="email" autocomplete="email" required maxlength="254"></label>
        </div>
        <div class="field-row">
          <label class="field">Phone <span class="opt">(optional)</span><input type="tel" name="phone" autocomplete="tel" maxlength="30"></label>
          <label class="field">When are you free?<input type="text" name="times" maxlength="200" placeholder="e.g. weekday evenings, Saturday mornings"></label>
        </div>
        <label class="field">Anything else? <span class="opt">(optional)</span><textarea name="message" rows="4" maxlength="1000"></textarea></label>
        {HONEYPOT}
        <button class="btn" type="submit">Send booking request</button>
        <p class="form-status" role="status" aria-live="polite"></p>
        <p class="fine">We use your details only to arrange your session. See our <a href="/privacy/">privacy notice</a>.</p>
      </form>
    </div>
  </div>
</section>""", forms=True, sticky="", seo_title="Book Pickleball Lessons in Toronto · Lotus Pickleball Academy")

# ================================================================= 404
page("/404.html", "Page not found", "This page doesn't exist.",
'''<section class="page-head">
  <div class="wrap" style="text-align:center">
    <picture><source srcset="/assets/logo-480.webp" type="image/webp"><img src="/assets/logo-480.png" alt="" width="480" height="371" style="width:140px;margin:0 auto 16px"></picture>
    <h1>Out of bounds</h1>
    <p class="lede" style="margin:0 auto 24px">We couldn't find that page.</p>
    <div class="ctas" style="justify-content:center"><a class="btn" href="/">Go to the home page</a></div>
  </div>
</section>''', sticky="")
shot_rows = "".join(f"| `{k}` | {v[0]} | {v[1]} | {v[2].replace('/', ':')} |\n" for k, v in SHOTS.items())
open(os.path.join(os.path.dirname(ROOT), "PHOTOS.md"), "w").write(
    "# Photo shot list\n\n"
    "Each slot on the website shows a gold court-line placeholder until its photo is added.\n"
    "Save a photo as `site/assets/photos/<slot>.webp` (or `.jpg`), about 1600px on the long side,\n"
    "then run `python3 academy/build_pages.py`. Add `?photos=1` to any page address to see the slots.\n\n"
    "Style: warm natural light, real candid moments (laughing, high-fives, first serves), a mix of ages\n"
    "and backgrounds, edited with the same warm look. Leave some empty space in the wide shots.\n\n"
    "| Slot | Where | What to shoot | Shape |\n|---|---|---|---|\n" + shot_rows)
PAGES = ["/", "/book/", "/pickleball/", "/first-rally/", "/lessons/", "/private-lessons/", CLINIC_PAGE, ROAD_PAGE, "/socials/", "/events/", PURPLE_PAGE, RAMEN_PAGE, SPECIAL_PAGE, "/lucky-draw/", PHRASE_PAGE, MASCOTS_PAGE, "/corporate/", "/partnerships/", "/about/", "/contact/", "/links/", "/privacy/"]
open(os.path.join(ROOT, "sitemap.xml"), "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"  <url><loc>{SITE}{p}</loc></url>\n" for p in PAGES) + "</urlset>\n")
open(os.path.join(ROOT, "robots.txt"), "w").write(
    f"User-agent: *\nDisallow: /admin/\n\nSitemap: {SITE}/sitemap.xml\n")
print("ok")
