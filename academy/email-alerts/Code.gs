/**
 * Lotus Pickleball Academy: email alerts for new website requests.
 *
 * The website's booking and inquiry forms save to Firebase as before, then also
 * send a copy here. This script emails it to the academy Gmail, with Reply set
 * to the visitor so you can answer straight from the email.
 *
 * Set up once (about 5 minutes), signed in as lotuspickleballacademy@gmail.com:
 *   1. Go to script.google.com and click "New project".
 *   2. Delete what's there, paste this whole file in, and click Save.
 *   3. Click Deploy > New deployment. Click the gear next to "Select type" and pick "Web app".
 *      Execute as: Me.   Who has access: Anyone.   Click Deploy.
 *   4. Google asks for permission to send email as you: click Authorize access,
 *      choose the academy account, then Advanced > Go to project > Allow.
 *   5. Copy the "Web app URL" (it ends in /exec) and send it to Claude.
 *
 * To test after setup: run the function testAlert once (select it at the top, click Run).
 */

var TO = "lotuspickleballacademy@gmail.com";
var KEY = "lotus-alerts-v1"; // must match ALERT_KEY in academy/site/assets/forms.js
var MAX_PER_HOUR = 40;       // guard against anyone flooding your inbox

var LABELS = {
  booking: {
    "first-rally": "Seed · First Rally", "clinic": "Sprout · Beginner Clinic", "road": "Bud · Prepare for Open Play",
    "development": "Grow · Player Development", "private": "Omakase · Private Lessons", "group": "Nakama · Private Group Lessons",
    "drilling": "Dojo · Drilling Sessions", "day-play": "Lotus Day Play", "night-play": "Lotus Night Play", "social": "Social Play", "unsure": "Not sure yet"
  },
  enquiry: { "corporate": "Lotus for Teams", "partnership": "Partnership or sponsorship", "general": "General question",
    "first-rally": "Seed · First Rally", "clinic": "Sprout · Beginner Clinic", "road": "Bud · Prepare for Open Play", "development": "Grow · Player Development",
    "private": "Omakase · Private Lessons", "group": "Nakama · Private Group Lessons", "drilling": "Dojo · Drilling Sessions", "social": "Social Play" },
  level: { "new": "Never played", "beginner": "Beginner", "intermediate": "Intermediate", "advanced": "Advanced" }
};

function doPost(e) {
  try {
    var d = JSON.parse(e.postData.contents);
    if (d.key !== KEY) return out("no");
    var cache = CacheService.getScriptCache();
    var n = Number(cache.get("n") || 0);
    if (n >= MAX_PER_HOUR) return out("busy");
    cache.put("n", String(n + 1), 3600);

    var f = d.fields || {}, type = d.type === "enquiry" ? "enquiry" : "booking";
    var clip = function (v, max) { return String(v == null ? "" : v).slice(0, max || 300); };
    var what = type === "booking" ? (LABELS.booking[f.kind] || clip(f.kind, 40)) : (LABELS.enquiry[f.kind] || clip(f.kind, 40));
    var name = clip(f.name, 80) || "Someone";
    var subject = (type === "booking" ? "New booking request: " : "New inquiry: ") + what + " from " + name.replace(/\n/g, " ");

    var rows = [["Name", f.name], ["Email", f.email], ["Phone", f.phone], ["Program", type === "booking" ? what : ""],
                ["Topic", type === "enquiry" ? what : ""], ["Level", LABELS.level[f.level] || f.level], ["How many", f.people],
                ["When they're free", f.times], ["Organization", f.organisation], ["Group size", f.groupSize], ["Dates", f.dates],
                ["Message", f.message], ["Sent from page", f.page]];
    var body = rows.filter(function (r) { return r[1]; }).map(function (r) { return r[0] + ": " + clip(r[1], 2000); }).join("\n\n");
    body += "\n\nReply to this email to answer them directly. All requests are also on lotuspickleballacademy.com/admin/";

    var opts = { to: TO, subject: subject.slice(0, 200), body: body, name: "Lotus website" };
    var email = String(f.email || "");
    if (/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email) && email.length <= 254) opts.replyTo = email;
    MailApp.sendEmail(opts);
    return out("ok");
  } catch (err) {
    return out("error");
  }
}

function out(s) { return ContentService.createTextOutput(s); }

// Run this once from the editor to check the email arrives.
function testAlert() {
  doPost({ postData: { contents: JSON.stringify({ key: KEY, type: "booking", fields: {
    kind: "private", name: "Test Person", email: TO, times: "Weekday evenings", message: "This is a test from the Lotus email alert script.", page: "/book/"
  } }) } });
}
