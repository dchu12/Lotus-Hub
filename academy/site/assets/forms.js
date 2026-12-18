/* Website forms: "Get notified" sign-ups, booking requests and enquiries. Each submission is
   saved to the academy's Firebase project (Firestore) through its REST API,
   so no Firebase library has to load. firestore.rules decides what may be
   written; the academy reads submissions on /admin/. */
(function () {
  var PROJECT = "lots-hub";
  var API_KEY = "AIzaSyC9b-VCWEG3K1yf7WZee6uo4az95VItJqc"; // public web key (same as firebase-config.js)
  var DM = "https://ig.me/m/lotuspickleballacademy_to";
  var BASE = "https://firestore.googleapis.com/v1/projects/" + PROJECT + "/databases/(default)/documents";

  function id() {
    var c = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789", s = "";
    var r = new Uint8Array(20);
    (window.crypto || window.msCrypto).getRandomValues(r);
    for (var i = 0; i < 20; i++) s += c[r[i] % c.length];
    return s;
  }
  function value(v) {
    if (typeof v === "boolean") return { booleanValue: v };
    if (Array.isArray(v)) return { arrayValue: { values: v.map(value) } };
    return { stringValue: String(v) };
  }
  // One write that creates the document and stamps createdAt with the server
  // time (the rules check it), failing if the id somehow already exists.
  function save(collection, data) {
    var fields = {};
    Object.keys(data).forEach(function (k) { fields[k] = value(data[k]); });
    var name = "projects/" + PROJECT + "/databases/(default)/documents/" + collection + "/" + id();
    return fetch(BASE + ":commit?key=" + API_KEY, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ writes: [{
        update: { name: name, fields: fields },
        updateTransforms: [{ fieldPath: "createdAt", setToServerValue: "REQUEST_TIME" }],
        currentDocument: { exists: false },
      }] }),
    }).then(function (res) { if (!res.ok) throw new Error("HTTP " + res.status); });
  }

  function text(form, name) {
    var el = form.elements[name];
    return el ? String(el.value || "").trim() : "";
  }
  function status(form, msg, kind) {
    var s = form.querySelector(".form-status");
    s.className = "form-status" + (kind ? " " + kind : "");
    s.innerHTML = msg;
  }
  function setBusy(form, busy) {
    var b = form.querySelector("button[type=submit]");
    b.disabled = busy;
    b.setAttribute("aria-busy", String(busy));
  }
  var OPENED = Date.now();
  // Email alerts: after a booking request or inquiry is saved, a copy goes to the academy's
  // Google Apps Script (academy/email-alerts/Code.gs), which emails it to the academy Gmail.
  // Empty = alerts off. Paste the script's Web app URL (ends in /exec) here to turn them on.
  var ALERT_URL = "";
  var ALERT_KEY = "lotus-alerts-v1";
  function alertEmail(type, data) {
    if (!ALERT_URL) return;
    try {
      fetch(ALERT_URL, { method: "POST", mode: "no-cors", headers: { "Content-Type": "text/plain" }, keepalive: true,
        body: JSON.stringify({ key: ALERT_KEY, type: type, fields: data }) }).catch(function () {});
    } catch (e) {}
  }
  var EMAIL = /^[^@\s]+@[^@\s]+\.[^@\s]+$/;

  function onSubmit(e) {
    var form = e.target;
    if (!form.matches("form[data-form]")) return;
    e.preventDefault();
    // Bots fill the hidden field and submit instantly. A person (even one whose browser autofilled
    // that field) takes longer than a few seconds, so their request is always saved.
    if (text(form, "lpa_hp") && Date.now() - OPENED < 4000) { status(form, "Thanks!", "ok"); return; }
    if (!form.reportValidity()) return;
    var email = text(form, "email");
    if (!EMAIL.test(email)) { status(form, "Please check your email address.", "err"); form.elements.email.focus(); return; }

    var kind = form.getAttribute("data-form"), collection, data;
    var page = location.pathname.slice(0, 100);
    if (kind === "signup") {
      var interests = Array.prototype.slice.call(form.querySelectorAll("input[name=interest]:checked")).map(function (c) { return c.value; });
      var consent = form.elements.consent;
      collection = "academySignups";
      data = { email: email, consent: true, consentText: consent.getAttribute("data-text"), source: form.getAttribute("data-source") || "", page: page };
      if (text(form, "name")) data.name = text(form, "name").slice(0, 80);
      if (interests.length) data.interests = interests;
    } else if (kind === "booking") {
      collection = "academyBookings";
      data = { kind: text(form, "kind") || "unsure", name: text(form, "name").slice(0, 80), email: email, page: page };
      [["level", 20], ["people", 40], ["phone", 30], ["times", 200], ["message", 1000]].forEach(function (f) {
        var v = text(form, f[0]);
        if (v) data[f[0]] = v.slice(0, f[1]);
      });
    } else {
      collection = "academyEnquiries";
      data = { kind: text(form, "kind") || "general", name: text(form, "name").slice(0, 80), email: email, message: text(form, "message").slice(0, 2000), page: page };
      ["organisation", "groupSize", "dates"].forEach(function (k) {
        var v = text(form, k);
        if (v) data[k] = v.slice(0, k === "organisation" ? 120 : k === "dates" ? 120 : 40);
      });
    }
    setBusy(form, true);
    status(form, "Sending…");
    save(collection, data).then(function () {
      var what = kind === "booking" ? data.kind : kind;
      if (kind === "booking" || kind === "enquiry") alertEmail(kind, data);
      form.reset();
      if (window.lotusStat) window.lotusStat("click", "submit-" + what);
      var done = form.getAttribute("data-done") || "Thanks! We’ll be in touch.";
      status(form, done, "ok");
    }).catch(function () {
      status(form, 'Sorry, that didn’t go through. Please try again, or <a href="' + DM + '" target="_blank" rel="noopener">message us on Instagram</a>.', "err");
    }).then(function () { setBusy(form, false); });
  }
  document.addEventListener("submit", onSubmit);

  // /book/?for=private: start the booking form on the program the visitor came from.
  var pick = (location.search.match(/[?&]for=([a-z-]+)/) || [])[1];
  document.querySelectorAll('form[data-form="booking"] select[name=kind]').forEach(function (sel) {
    if (pick && sel.querySelector('option[value="' + pick + '"]')) sel.value = pick;
  });
})();
