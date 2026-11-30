# Lotus Pickleball Academy website

The public website at **https://www.lotuspickleballacademy.com**. Plain HTML,
CSS and a little JavaScript, with no build tools or frameworks. Every merge to
`main` deploys it (Firebase Hosting site `lotuspickleballacademy`, target
`academy` in `firebase.json`, which serves only `academy/site/`).

## Pages

| URL | File |
|-----|------|
| `/` | `site/index.html`: Home |
| `/programs/` | `site/programs/index.html`: Programs & pricing |
| `/about/` | `site/about/index.html`: About & coaches |
| `/schedule/` | `site/schedule/index.html`: Schedule & FAQ |
| anything else | `site/404.html` |

The pages are written by **`build_pages.py`**, which holds all the text and
the shared header and footer. To change wording, prices, coaches or FAQ
answers, edit `build_pages.py` and run `python3 academy/build_pages.py`, then
commit the regenerated HTML with it. Don't edit the HTML files by hand; the
next run would overwrite them.

Styles are in `site/assets/site.css` ("Warm Studio": the logo's cream, Lotus red
and gold; Fraunces headings and Inter text, both self-hosted in
`site/assets/fonts/`). After changing `site.css` or `site.js`, bump `V` in
`build_pages.py` so browsers fetch the new files.

## The Book buttons

Every "Book" button links to an Instagram DM to @lotuspickleballacademy_to
for now. When a booking tool is ready (Calendly, Square, Acuity…), put its
link in `BOOKING_URL` at the top of `site/assets/site.js`. Every Book button on
every page then opens it.

## Still to fill in

- **Prices**: every program shows "Pricing coming soon" (`PRICE` in
  `build_pages.py`).
- **Coaches**: one "Coach profiles coming soon" card on the About page. Copy
  the card once per coach (name, role, bio, and a photo in `site/assets/`).
- **Where and when**: the Schedule page says sessions run in Toronto and are
  announced on Instagram. Add courts and regular times once they're set.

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
