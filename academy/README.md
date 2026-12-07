# Lotus Pickleball Academy website

The public website at **https://www.lotuspickleballacademy.com**. Plain HTML,
CSS and a little JavaScript, with no build tools or frameworks. Every merge to
`main` deploys it (Firebase Hosting site `lotuspickleballacademy`, target
`academy` in `firebase.json`, which serves only `academy/site/`).

## Preview password (before launch)

While `GATE_SHA256` in `build_pages.py` is set, the pages listed in
`GATE_PAGES` (currently just the home page) show a "Coming soon" screen and
ask for a password first (remembered in that browser after one correct
entry); that page is also marked noindex. Every other page is open. **At launch:** set `GATE_SHA256 = None`
and rebuild. This is a courtesy screen, not real security: the pages are
still public files, so don't put anything secret behind it.

## Pages

Motto: **Bringing people together through pickleball.** The home page
introduces the three customer experiences, **Learn. Play. Experience.**

| URL | File | Division |
|-----|------|----------|
| `/` | `site/index.html` | Home: Learn · Play · Experience |
| `/lessons/` | `site/lessons/index.html` | Lotus Academy: the Lotus path (Seed `#first-rally`, Sprout `#beginner-clinic`, Bud `#road-to-open-play`, Bloom `#bloom` = Ready for Open Play (links to `OPEN_PLAY_TO`), Grow `#grow` = player development, booking kind `development`), plus Omakase (private), Nakama (private group), Dojo (drilling) |
| `/socials/` | `site/socials/index.html` | Lotus Community: Social Play, Challenges, Gatherings |
| `/events/` | `site/events/index.html` | Lotus Experiences: Purple Rally, Ramen Cup, Special Events |
| `/corporate/` | `site/corporate/index.html` | Lotus Corporate: team building |
| `/partnerships/` | `site/partnerships/index.html` | Lotus Partnerships |
| `/about/` | `site/about/index.html` | Vision, mission, Sport · Culture · Community, Durian Danny & Lumpia Lou, coaches |
| `/contact/` | `site/contact/index.html` | Ways to reach us, enquiry form, general FAQ |
| `/book/` | `site/book/index.html` | Booking request form (every lesson, First Rally and social button leads here) |
| `/pickleball/` | `site/pickleball/index.html` | What is pickleball? Beginner FAQ (edit `PICKLEBALL_FAQ` in `build_pages.py`); linked from the Home "What's pickleball?" line |
| `/lucky-draw/` | `site/lucky-draw/index.html` | Lotus Lucky Draw: how the blindfold ball game works, and the winners wall |
| `/first-rally/` | `site/first-rally/index.html` | Landing page for first-timers (for Instagram and ads) |
| `/links/` | `site/links/index.html` | Link-in-bio page: put `lotuspickleballacademy.com/links` in the Instagram bio |
| `/privacy/` | `site/privacy/index.html` | Privacy notice for the forms |
| `/admin/` | `site/admin/index.html` | Booking requests, sign-ups, enquiries and visitor stats (academy account only; not linked or indexed) |
| anything else | `site/404.html` | |

The header shows the consumer pages (Lessons, Socials, Events, About,
Contact, and Try pickleball). Corporate and Partnerships are under "For
organizations" in the phone menu, in the footer, and in a small section at
the bottom of the home page, so they're easy to find without competing with
the consumer offers. The old `/programs/` and `/schedule/` links redirect to
`/lessons/` and `/contact/`.

The pages are written by **`build_pages.py`**, which holds all the text and
the shared header and footer. To change wording, prices, events, coaches or
FAQ answers, edit `build_pages.py` and run `python3 academy/build_pages.py`,
then commit the regenerated HTML with it. Don't edit the HTML files by hand;
the next run would overwrite them.

Look: the official Lotus palette, as CSS variables at the top of
`site/assets/site.css` (no other colours are used):

| Colour | Hex | Used for |
|---|---|---|
| Lotus Burgundy (primary) | `#710811` | Buttons, links, kickers, the events section, the sign-up/enquiry band |
| Champagne Gold (secondary) | `#E4C477` | Hairlines, gold buttons and headings on burgundy, tags |
| Warm Ivory (background) | `#FFF5E1` | Page background, text on burgundy |
| Soft Charcoal | `#262626` | Body text |
| Pure White | `#FFFFFF` | Cards, forms, photo placeholders |
| Muted Gold | `#B89A56` | Icons, ticks, fine lines (never small text: too light) |
| Dark Burgundy | `#50060C` | Footer, button hover |

Each signature event card has its own colour, with champagne-gold icons and
ivory text (`theme=` on `photo_card`, styles in `site.css`):
Purple Rally `#6525A8` (royal purple), Ramen Cup `#A65316` (burnt orange,
`#B85C18` deepened slightly so ivory text passes contrast), Special Events
`#205B50` (jade green).

60-30-10: about 60% ivory (with white cards), 30% burgundy, 10% gold. No
gold gradients or metallic effects. Secondary text is a charcoal tint
(`#57524d`, 7:1 on ivory), and secondary text on burgundy is an ivory tint
(`#e0c1b3`). Every page passes WCAG AA contrast checks (axe). Headings use
Fraunces and body text Inter, both self-hosted in `site/assets/fonts/`.
Styles are in `site/assets/site.css`. After changing `site.css` or `site.js`,
bump `V` in `build_pages.py` so browsers fetch the new files.

## Buttons and sign-up links

Every call to action has a `data-cta` type, set by `cta()` in
`build_pages.py`:

- `lesson` and `social` buttons go to the booking form at `/book/`, with
  the program already picked (e.g. `/book/?for=private`; the options are
  `first-rally`, `private`, `group`, `development`, `drilling`, `social`).
- `event`, `corporate` and `partner` buttons, and "Message us", open an
  Instagram DM to @lotuspickleballacademy_to.

To send every button of one type somewhere else (say, an online booking
system later), put its link in `LINKS` at the top of `site/assets/site.js`.

The header button is **Try pickleball** (to `/first-rally/`); on the First
Rally page itself it's **Book your spot** (to `/book/?for=first-rally`).

## Forms, sign-ups and enquiries

- **"Get notified"** (Home, Socials, Events, First Rally, Links) saves the
  email, optional first name, interests, and the consent wording the person
  ticked to Firestore `academySignups`. Ticking consent is required, which is
  what Canada's anti-spam law (CASL) needs before you send marketing email.
- **Booking requests** (`/book/`) save the session they want, name, email,
  and optional phone, level, group size, availability and message to
  `academyBookings`. Reply by email to confirm a time, place and price.
- **Enquiry forms** (Corporate, Partnerships, Contact) save to
  `academyEnquiries`, with `kind` set to corporate, partnership or general.
- `site/assets/forms.js` writes them through the Firestore REST API (no
  Firebase library on public pages). A hidden "website" field catches spam
  bots. If a save fails, the form offers an Instagram DM instead.
- `firestore.rules` lets anyone create a submission of the right shape
  (server timestamp included). Only the academy account can read or delete
  them; nobody can edit them.
- **Reading them:** open `/admin/` and sign in with the academy Google
  account. Each tab can be downloaded as a CSV, e.g. to import the email list
  into Mailchimp. Firebase only allows Google sign-in on addresses it trusts,
  so add the website once: Firebase console, then **Authentication**, then
  **Settings**, then **Authorized domains**, then add
  `www.lotuspickleballacademy.com` and `lotuspickleballacademy.com`. (Until
  then, the same data is in the Firebase console under **Firestore
  Database**.)

## Visitor stats

`site/assets/site.js` keeps simple, anonymous counts in Firestore
`academyStats`, with no cookies and nothing personal. Each document is one
counter (`n`) named `day_kind_page_what`:

- `2026-12-01_view_lessons_instagram`: page views. A browser counts each page
  once a day. "What" is where the visit came from: `google`, `instagram`,
  `facebook`, `bing`, `linktree`, `tiktok`, `direct`, `internal` (another
  page on this site) or `other`.
- `2026-12-01_click_lessons_book-private`: button taps (`instagram-dm`,
  `book-first-rally`, `notify`, ...). Sent forms count as `submit-<kind>`.

**Track your own links** by adding `?src=` with any short name, e.g.
`lotuspickleballacademy.com/first-rally/?src=flyer` on a printed QR code or
`/links/?src=ig-bio` in the Instagram bio. The name shows under "Where
visitors came from" on `/admin/` (Visitor stats tab: views by page, source
and day, and button clicks, for the last 7, 30 or 90 days).

Counting only runs on the live domain and skips search-engine bots. The
rules only allow adding one at a time, so anyone could nudge a count up, but
nobody can read, edit or delete the numbers except the academy account.

## Sticky "First Rally" bar (phones)

On phones, a bar with **Try pickleball** slides up after the first
screen and tucks away at forms and the footer. On the First Rally page it
says **Book your First Rally** instead. Pages can turn it off with
`sticky=""` in `build_pages.py` (Links, Privacy and 404 do).

## Still to fill in

These live at the top of `build_pages.py`. Anything left as `None` (or an
empty list) simply isn't shown, so the site never says "coming soon".

- **`PRICES`**: one per lesson type, e.g. `"private": "from $80 / hour"`.
  Each price shows on its card on Lessons; the page also explains how booking works (request, confirm by email, play).
- **`EVENT_DATES`**: `(ISO date, day, time)`, e.g. `"purple-rally": ("2027-03-14",
  "Saturday, March 14, 2027", "7–10 pm")`. Shows on that event's card; the day
  after, it reads "Last held Saturday, March 14, 2027" on its own (site.js
  updates it in the browser, so no rebuild is needed).
- **`EVENT_VENUES`**: e.g. `"purple-rally": "Pickleplex Social Club – Downsview"`. Shows
  with a map pin on that event's card (Home and Events).
- **`NEXT_UP`**: switches on the burgundy "Next up" strip at the top of
  Home and Events, e.g. `{"title": "Purple Rally", "when": "Sat, Mar 14",
  "href": "/events/", "cta": "Get notified"}`. Set it back to `None` after
  the event.
- **`COACHES`**: the "Meet your coach" section on Lessons (with a Book a
  private lesson button) and About. Each coach: `{"name": "Derek", "role":
  "Founder &amp; Head Coach", "bio": "...", "slot": "coach-derek", "alt":
  "..."}`, with the photo saved as `site/assets/photos/<slot>.webp` and the
  slot listed in `SHOTS`. With two or more it says "Meet the coaches".
  Optional `"slot2"`/`"alt2"` add a second photo: side by side with the
  main one on desktop, and after the bio on phones.
  The first coach's optional `"byline"` (e.g. "Certified coach &middot; 100+
  beginners taught") shows as a "Coached by" badge at the top of Lessons,
  linking to the profile (`#coach`).
- **`DURATIONS`**: session lengths shown with a clock on Lessons, e.g.
  `"private": "1 hour"`; `None` hides it.
- **Program names** (use these everywhere): Seed · First Rally, Sprout · Beginner Clinic, Bud · Prepare for Open Play, Bloom · Ready for Open Play, Grow · Player Development, Omakase · Private Lessons, Nakama · Private Group Lessons, Dojo · Drilling Sessions. In running text: "Sprout (Beginner Clinic)".
- **Sprout · Beginner Clinic** (`/lessons/beginner-clinic/`): weeks in `CLINIC_WEEKS`, questions in `CLINIC_FAQ`, price in `PRICES["clinic"]`, length in `DURATIONS["clinic"]`. Bookings use kind `clinic` (allowed in `firestore.rules`, labelled in admin).
- **Bud · Prepare for Open Play** (`/lessons/road-to-open-play/`): topics in `ROAD_TOPICS`, outcomes in `ROAD_OUTCOMES`, questions in `ROAD_FAQ`, price `PRICES["road"]`. Booking kind `road`.
- **Testimonials**: `TESTIMONIALS` in `build_pages.py` (`stars`, `featured`). The featured one shows under the First Rally photo on Home; all show on First Rally ("What first-timers say"); the Home section lists the non-featured ones.
- **Pickleball 101 video**: `PICKLEBALL_VIDEO` (a YouTube ID; None hides it). Click-to-play: only the preview image loads from YouTube until play is pressed, then the privacy-enhanced (youtube-nocookie) player.
- **WhatsApp community**: `WA` in `build_pages.py` (shown on Socials, Contact, First Rally, Links and the footer). The header has an Instagram button (`IG`) beside the menu.
- **Event pages**: `/events/purple-rally/`, `/events/ramen-cup/` and `/events/special-events/` (opened by the cards on Home and Events). Recap links: `PURPLE_REEL`, `RAMEN_REEL`, `SPECIAL_REEL` (None shows "Recap video coming soon"). Gallery photos go in `site/assets/photos/` as `purple-rally-1`…`6`, `ramen-cup-1`…`6`, `special-malaysia-1`…`6`; alt text in `EVENT_ALTS`. The Special Events page features `SPECIAL_EVENT` (Malaysians in Toronto Community – First Rally).
- **`CHAMPIONS`**: the **Lotus Championship Wall** on Events (`/events/#champions`,
  linked from the Home events section). Add each new title at the top, e.g.
  `{"event": "Ramen Cup", "when": "Fall 2026", "photo": "champ-ramen-cup",
  "alt": "...", "players": [("Carl X", "Pickleplex Downsview"), ...]}`, and
  put the photo in `site/assets/photos/` under a new slot in `SHOTS`.
- **`LUCKY_PRIZES`**: the winners wall on `/lucky-draw/`. Add each prize at
  the top, e.g. `{"prize": "BTS concert movie screening tickets", "count": "4
  tickets", "ball": "red", "grand": True, "event": "Purple Rally", "venue":
  "...", "winners": ["Hanny C", "Salomon
  P"]}`. A winner can be `{"name": "Hanny C", "slot": "lucky-hanny"}` to show
  their photo (add the slot to `SHOTS`; cover any ticket or booking codes
  first). Ball colours: red, yellow, blue, green. Use first name and last
  initial, with the winner's OK.
- **`LUCKY_EVENTS`**: a photo grid of every winner from one event's draw
  (e.g. BTS ARMY Lessons). Each winner: `{"slot": "lucky-army-1", "ball":
  "yellow", "prize": "Goldfish crackers"}`, plus an optional `"name"`.
- **`COMMUNITY`**: "Where you'll find Lotus" on Partnerships: booths,
  volunteering and pop-ups at other organizations' events, e.g. `{"role":
  "Booth vendor", "event": "The Crown &middot; Apex Series", "host": "Apex
  Pickleball Club tournament, GTA", "text": "...", "slot": "community-...",
  "alt": "..."}` (photo optional; shows under the text on phones, beside it
  on desktop). Name other
  organizations in text; only use their logos with written permission.
- **`TESTIMONIALS`**: a "What players say" section appears on Home (and
  "What first-timers say" on First Rally) once there's at least one, e.g.
  `{"quote": "Came knowing nobody, now I play every week.", "name": "Mia",
  "detail": "Started at First Rally"}`. Three reads best. Ask before using
  someone's words and first name.
- **Photos and past event highlights.** Real photos of players and events
  will do more for the site than anything else.
- **Durian Danny and Lumpia Lou artwork** for the About page.
- **Courts and regular times** once they're set.

## Growing later

The structure is meant to grow without a redesign. A new region (for example
Lotus Pickleball Academy Asia) would be its own section under
`/asia/` on this domain, with its own prices, links and Instagram, and a
Toronto / Asia switch in the menu. Membership, merchandise and online
payments would each be a new page plus a `LINKS` entry.

## Photos

Every page has photo slots (20 in all). Empty slots stay out of sight: a
page-top photo that's missing gives a text-only top, and the Home "Life at
Lotus" gallery (`home-moment-1` to `-6`) only appears once at least 3 of its
photos exist. Card photos that are missing show a court-line placeholder. **`PHOTOS.md`** lists every slot: where it is, what to shoot, and
its shape. To add one, save it as `site/assets/photos/<slot>.webp` (or
`.jpg`), about 1600px on the long side, and run the build; the slot switches
to the photo. Add **`?photos=1`** to any page address to see each slot's
name and the shot it wants. The slots are defined in `SHOTS` in
`build_pages.py`.

## Design notes

- The site uses the official full-colour red logo everywhere
  (`logo-160.webp`, `logo-480.webp`/`.png`). In the Dark Burgundy footer it
  sits on a Warm Ivory tile so the red stays vivid. The photo placeholders
  show it small in the middle.
- Only the home headline uses the burgundy italic accent ("*together*"). The
  build strips `<em>` from every other h1 and h2.
- Cards are kept for things you compare (lessons, events). Other sections
  are open: dividers, gold rules and photos instead of boxes.
- Icons are gold line art without tiles.
- For newcomers: the header button is "Try pickleball", and the home page
  goes hero, "New to pickleball?", Learn · Play · Experience, events, the
  Moments gallery, then email sign-up.

## Logo and images

`site/assets/logo-160.webp` / `logo-480.webp` / `logo-480.png` are the new logo cut
out of its cream background. `favicon-*.png`, `apple-touch-icon.png` and
`icon-512.png` are the app icons. `og-image.jpg` (1200×630) is the preview
shown when the link is shared.

## Old links

`/lotusoctoberchallenge`, `/lotus` and `/leaderboard` redirect to the home page,
on this domain and on lots-hub.web.app. `site/leaderboard/sw.js` stays on purpose:
it removes the old leaderboard's offline cache from phones that had it.

## Domains: making www the main address

**Where things stand:** `lotuspickleballacademy.com` is connected to the
**lotuspickleballacademy** Hosting site and shows this website.
`www.lotuspickleballacademy.com` is still connected to the **lots-hub** site
(the Lotus Hub apps). Until that's moved, a short script at the top of the
Lotus Hub page (`/index.html` in the repo root) forwards anyone on www to the
same page on `lotuspickleballacademy.com`. `SITE` in `build_pages.py` (the
address in search-engine tags and the sitemap) is the bare domain for now.

**To move www and make it the main address** (Firebase console, signed in
with the academy Google account, project **lots-hub**, then **Hosting**):

1. Open the **lots-hub** site, then **Custom domains**. On
   `www.lotuspickleballacademy.com`, open the menu (⋮) and remove it.
2. Open the **lotuspickleballacademy** site, tap **Add custom domain**, type
   `www.lotuspickleballacademy.com`, and leave "redirect" **off**.
3. Firebase lists DNS records for www. In Squarespace (**Domains**, then
   **lotuspickleballacademy.com**, then **DNS Settings**), make the `www`
   records match exactly: edit or delete the old `www` ones, and add any TXT
   record it asks for.
4. Wait until www shows **Connected** and its certificate is ready. That can
   take a few hours, and www may show a security warning in the meantime;
   the bare domain keeps working the whole time.
5. On `lotuspickleballacademy.com` (same site), open the menu (⋮), choose
   **Edit**, turn on **Redirect to an existing website**, and pick
   `www.lotuspickleballacademy.com`.
6. In the code: set `SITE` in `build_pages.py` to
   `https://www.lotuspickleballacademy.com` and rebuild, point the lots-hub
   redirects in `firebase.json` at www, and remove the forwarding script from
   the root `index.html`.
