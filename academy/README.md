# Lotus Pickleball Academy website

The public website at **https://www.lotuspickleballacademy.com**. Plain HTML,
CSS and a little JavaScript, with no build tools or frameworks. Every merge to
`main` deploys it (Firebase Hosting site `lotuspickleballacademy`, target
`academy` in `firebase.json`, which serves only `academy/site/`).

## Pages

Positioning: **Where pickleball meets culture & community.** The home page
introduces the three customer experiences, **Learn. Play. Experience.**

| URL | File | Division |
|-----|------|----------|
| `/` | `site/index.html` | Home: Learn · Play · Experience |
| `/lessons/` | `site/lessons/index.html` | Lotus Academy: First Rally (`#first-rally`), Private, Group, Player Development, Drilling |
| `/socials/` | `site/socials/index.html` | Lotus Community: Social Play, Ranked Play, Challenges, Gatherings |
| `/events/` | `site/events/index.html` | Lotus Experiences: Purple Rally, Lunar Rally, Ramen Cup, Special Events |
| `/corporate/` | `site/corporate/index.html` | Lotus Corporate: team building |
| `/partnerships/` | `site/partnerships/index.html` | Lotus Partnerships |
| `/about/` | `site/about/index.html` | Vision, mission, Sport · Culture · Community, Durian Danny & Lumpia Lou, coaches |
| `/contact/` | `site/contact/index.html` | Ways to reach us and the general FAQ |
| anything else | `site/404.html` | |

The header shows the consumer pages (Lessons, Socials, Events, About,
Contact, and Book a lesson). Corporate and Partnerships are under "For
organisations" in the phone menu, in the footer, and in a small section at
the bottom of the home page, so they're easy to find without competing with
the consumer offers. The old `/programs/` and `/schedule/` links redirect to
`/lessons/` and `/contact/`.

The pages are written by **`build_pages.py`**, which holds all the text and
the shared header and footer. To change wording, prices, events, coaches or
FAQ answers, edit `build_pages.py` and run `python3 academy/build_pages.py`,
then commit the regenerated HTML with it. Don't edit the HTML files by hand;
the next run would overwrite them.

Look: deep burgundy `#710811`, champagne gold `#E4C477` and warm ivory
`#FFF5E1`, with gold line-art icons (the `ICON` set in `build_pages.py`).
Fraunces headings and Inter text are self-hosted in `site/assets/fonts/`.
Styles are in `site/assets/site.css`. After changing `site.css` or `site.js`,
bump `V` in `build_pages.py` so browsers fetch the new files.

## Buttons and sign-up links

Every call to action has a `data-cta` type: `lesson` (Book a lesson, Find your
First Rally), `social`, `event`, `corporate` or `partner`. They all open an
Instagram DM to @lotuspickleballacademy_to for now. When a booking or sign-up
page is ready for one of them, put its link in `LINKS` at the top of
`site/assets/site.js`, and every button of that type on every page switches
to it.

## Still to fill in

- **Prices** for lessons ("Pricing coming soon", `PRICE` in `build_pages.py`).
- **Event dates** ("Date to be announced" on the Events page).
- **Coaches**: one "Coach profiles coming soon" card on the About page. Copy
  the card once per coach (name, role, bio, and a photo in `site/assets/`).
- **Photos, testimonials and past event highlights.** There are none yet. Add
  real photos of players and events first; they'll do more for the site than
  anything else.
- **Durian Danny and Lumpia Lou artwork** for the About page.
- **Courts and regular times** once they're set.

## Growing later

The structure is meant to grow without a redesign. A new region (for example
Lotus Pickleball Academy Asia) would be its own section under
`/asia/` on this domain, with its own prices, links and Instagram, and a
Toronto / Asia switch in the menu. Membership, merchandise and online
payments would each be a new page plus a `LINKS` entry.

## Logo and images

`site/assets/logo-160.webp` / `logo-480.webp` / `logo-480.png` are the new logo cut
out of its cream background. `favicon-*.png`, `apple-touch-icon.png` and
`icon-512.png` are the app icons. `og-image.jpg` (1200×630) is the preview
shown when the link is shared.

## Old links

`/lotusoctoberchallenge`, `/lotus` and `/leaderboard` redirect to the home page,
on this domain and on lots-hub.web.app. `site/leaderboard/sw.js` stays on purpose:
it removes the old leaderboard's offline cache from phones that had it.

## Making www the main address (one-time, Firebase console)

Firebase decides which of `lotuspickleballacademy.com` and
`www.lotuspickleballacademy.com` is the main address. To make **www** the main
one, so the address bar always shows `www.lotuspickleballacademy.com`:

1. Open **console.firebase.google.com**, signed in with the academy Google
   account. Open the **lots-hub** project.
2. Go to **Build**, then **Hosting**. In the list of sites, open
   **lotuspickleballacademy** (not lots-hub).
3. Under **Custom domains**:
   - If `www.lotuspickleballacademy.com` is listed and says it redirects,
     open its menu (⋮), choose **Edit**, and turn the redirect **off**.
   - If it isn't listed, tap **Add custom domain**, type
     `www.lotuspickleballacademy.com`, leave the redirect **off**, and add the
     DNS record it shows in Squarespace (**Domains**, then
     **lotuspickleballacademy.com**, then **DNS Settings**, then **Add record**;
     the Host is `www`).
4. Open the menu (⋮) on `lotuspickleballacademy.com`, choose **Edit**, turn on
   **Redirect to an existing website**, and pick
   `www.lotuspickleballacademy.com`.
5. Wait until both show **Connected**. DNS changes can take a few hours, and
   the padlock certificate up to a day.

After that, both `lotuspickleballacademy.com` and
`lotuspickleballacademy.web.app` lead to the www address. The pages already
tell search engines that www is the main address.
