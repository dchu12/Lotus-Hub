# Email alerts: setup status

**Status (December 20, 2026): built and live on the website, waiting on Derek to deploy the Google Apps Script.**
Derek will do this later from a computer.

## What it does
Every booking request and inquiry from lotuspickleballacademy.com emails
lotuspickleballacademy@gmail.com with the details. Reply-to is set to the visitor.
Email-list sign-ups do **not** send alerts. Only Derek gets an email (no automatic email to the visitor).

## Derek's part (on a computer, signed in as lotuspickleballacademy@gmail.com, about 5 minutes)
1. Go to **script.google.com** → **New project**. Rename it "Lotus email alerts".
2. Select all the starter code, delete it, paste in the whole of `Code.gs` (this folder) → **Save**.
3. Pick **testAlert** in the drop-down next to **Run** → **Run** → **Review permissions** → choose the academy
   account → **Advanced** → **Go to Lotus email alerts (unsafe)** → **Allow**. A test email
   ("New booking request: Omakase · Private Lessons from Test Person") should arrive.
4. **Deploy** → **New deployment** → gear → **Web app**. Execute as: **Me**. Who has access: **Anyone**. → **Deploy**.
5. Copy the **Web app URL** (ends in `/exec`) and send it to Claude.

Troubleshooting: no "Advanced" link means the wrong Google account. No test email: check Spam.
After editing the script later: Deploy → Manage deployments → Edit → Version: New version → Deploy (URL stays the same).

## Claude's part once the URL arrives
1. In `academy/site/assets/forms.js`, set `var ALERT_URL = "<the /exec URL>";` (`ALERT_KEY` stays `lotus-alerts-v1`).
2. Update the privacy notice in `academy/build_pages.py` ("Where it's stored"): booking requests and inquiries
   are also emailed to the academy's Gmail through a Google Apps Script in the academy's Google account.
3. Bump `V` in `build_pages.py`, run `python3 academy/build_pages.py`, ship.
4. Send one real test booking through the live Book page and confirm with Derek that the email arrived;
   then delete that test request in /admin/.

## Related context
- A visitor (Abby, private lessons, around December 16) said her request never arrived. Likely cause: the old hidden
  anti-spam field ("Website") was autofilled by her browser, so the form showed "Thanks!" without saving.
  Fixed in PR #476. Derek was going to check /admin/ → Booking requests and reply to her.
- /admin/ has a password screen (set December 19) in front of the Google sign-in.
