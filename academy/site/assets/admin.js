/* /admin/: the academy account reads website booking requests, sign-ups,
   enquiries and visitor counts. firestore.rules only lets the academy
   account read or delete them. */
(function () {
  if (typeof firebase === "undefined") {
    document.getElementById("signedOut").hidden = false;
    document.getElementById("signInBtn").hidden = true;
    document.getElementById("authMsg").textContent = "Couldn't load sign-in. Check your connection and refresh.";
    return;
  }
  firebase.initializeApp({
    apiKey: "AIzaSyC9b-VCWEG3K1yf7WZee6uo4az95VItJqc",
    authDomain: "lots-hub.firebaseapp.com",
    projectId: "lots-hub",
    appId: "1:409895305585:web:30e93ab6598ddd389e36d0",
  });
  var auth = firebase.auth(), db = firebase.firestore();
  var $ = function (id) { return document.getElementById(id); };

  var TABS = {
    bookings: { col: "academyBookings", btn: "tabBookings", n: "nBookings" },
    signups: { col: "academySignups", btn: "tabSignups", n: "nSignups" },
    enquiries: { col: "academyEnquiries", btn: "tabEnquiries", n: "nEnquiries" },
    stats: { btn: "tabStats" },
  };
  var data = { bookings: [], signups: [], enquiries: [], stats: [] }, tab = "bookings", days = 30;
  var KIND = { corporate: "Corporate", partnership: "Partnership", general: "General" };
  var BOOK = { "first-rally": "Seed · First Rally", "clinic": "Sprout · Beginner Clinic", "road": "Bud · Prepare for Open Play", "private": "Omakase · Private Lessons", "group": "Nakama · Private Group Lessons", "development": "Grow · Player Development",
               "drilling": "Dojo · Drilling Sessions", "social": "Social Play", "day-play": "Lotus Day Play", "night-play": "Lotus Night Play", "unsure": "Not sure yet" };
  var LEVEL = { "new": "Never played", "beginner": "Beginner", "intermediate": "Intermediate", "advanced": "Advanced" };

  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function when(d) { return d && d.createdAt ? d.createdAt.toDate().toLocaleString("en-CA", { dateStyle: "medium", timeStyle: "short" }) : ""; }
  function mail(e) { return '<a href="mailto:' + esc(e) + '">' + esc(e) + "</a>"; }
  function del(r) { return '<button class="del" type="button" data-id="' + esc(r.id) + '">Delete</button>'; }

  var ROW = {
    bookings: function (d) {
      var bits = [mail(d.email)];
      if (d.phone) bits.push('<a href="tel:' + esc(d.phone) + '">' + esc(d.phone) + "</a>");
      if (d.level) bits.push(esc(LEVEL[d.level] || d.level));
      if (d.people) bits.push(esc(d.people));
      return '<div class="top"><b>' + esc(d.name) + ' <span class="pill">' + esc(BOOK[d.kind] || d.kind) + "</span></b><span class=\"when\">" + esc(when(d)) + "</span></div>" +
        '<div class="meta">' + bits.join(" · ") + "</div>" +
        (d.times ? '<div class="meta">Free: ' + esc(d.times) + "</div>" : "") +
        (d.message ? '<div class="msg">' + esc(d.message) + "</div>" : "");
    },
    signups: function (d) {
      return '<div class="top"><b>' + esc(d.email) + "</b><span class=\"when\">" + esc(when(d)) + "</span></div>" +
        '<div class="meta">' + (d.name ? esc(d.name) + " · " : "") + "from " + esc(d.source || d.page || "website") + "</div>" +
        "<div>" + (d.interests || []).map(function (i) { return '<span class="pill">' + esc(i) + "</span>"; }).join("") + "</div>";
    },
    enquiries: function (d) {
      return '<div class="top"><b>' + esc(d.name) + ' <span class="pill">' + esc(KIND[d.kind] || d.kind) + "</span></b><span class=\"when\">" + esc(when(d)) + "</span></div>" +
        '<div class="meta">' + mail(d.email) +
        (d.organisation ? " · " + esc(d.organisation) : "") + (d.groupSize ? " · group of " + esc(d.groupSize) : "") + (d.dates ? " · " + esc(d.dates) : "") + "</div>" +
        '<div class="msg">' + esc(d.message) + "</div>";
    },
  };

  // ---- Visitor stats: documents named YYYY-MM-DD_kind_page_what, each { n }.
  function since(n) {
    var d = new Date(); d.setDate(d.getDate() - (n - 1));
    var p = function (x) { return (x < 10 ? "0" : "") + x; };
    return d.getFullYear() + "-" + p(d.getMonth() + 1) + "-" + p(d.getDate());
  }
  function sum(list, key) {
    var m = {};
    list.forEach(function (s) { var k = key(s); m[k] = (m[k] || 0) + s.n; });
    return Object.keys(m).map(function (k) { return [k, m[k]]; }).sort(function (a, b) { return b[1] - a[1]; });
  }
  function table(title, rows, label) {
    if (!rows.length) return '<div class="stat-box"><h2>' + title + '</h2><p class="empty">Nothing yet.</p></div>';
    var max = rows[0][1];
    return '<div class="stat-box"><h2>' + title + "</h2><table><tbody>" + rows.slice(0, 15).map(function (r) {
      return "<tr><th scope=\"row\">" + esc(label ? label(r[0]) : r[0]) + '</th><td><span class="bar-fill" style="width:' + Math.max(4, Math.round(r[1] / max * 100)) + '%"></span></td><td class="num">' + r[1] + "</td></tr>";
    }).join("") + "</tbody></table></div>";
  }
  var PAGE = function (p) { return p === "home" ? "Home" : p.replace(/-/g, " ").replace(/^./, function (c) { return c.toUpperCase(); }); };
  function renderStats() {
    var start = since(days);
    var list = data.stats.filter(function (s) { return s.day >= start; });
    var views = list.filter(function (s) { return s.kind === "view"; }), clicks = list.filter(function (s) { return s.kind === "click"; });
    var total = views.reduce(function (a, s) { return a + s.n; }, 0);
    var books = clicks.filter(function (s) { return /^submit-/.test(s.what) && s.what !== "submit-signup" && s.what !== "submit-enquiry"; }).reduce(function (a, s) { return a + s.n; }, 0);
    var dms = clicks.filter(function (s) { return s.what === "instagram-dm"; }).reduce(function (a, s) { return a + s.n; }, 0);
    var range = [7, 30, 90].map(function (n) {
      return '<button type="button" class="btn sm' + (n === days ? "" : " ghost") + '" data-days="' + n + '" aria-pressed="' + (n === days) + '">' + n + " days</button>";
    }).join("");
    $("panel").innerHTML =
      '<div class="ctas" style="margin-bottom:14px">' + range + "</div>" +
      '<div class="stat-tiles"><div><b>' + total + "</b><span>page views</span></div><div><b>" + books + "</b><span>booking requests sent</span></div><div><b>" + dms + "</b><span>Instagram message taps</span></div></div>" +
      '<div class="stat-grid">' +
      table("Views by page", sum(views, function (s) { return s.page; }), PAGE) +
      table("Where visitors came from", sum(views, function (s) { return s.what; })) +
      table("Views by day", sum(views, function (s) { return s.day; }).sort(function (a, b) { return a[0] < b[0] ? 1 : -1; })) +
      table("Button clicks", sum(clicks, function (s) { return s.what; })) +
      table("Clicks by page", sum(clicks, function (s) { return s.page; }), PAGE) +
      "</div>" +
      '<p class="muted" style="font-size:.88rem;margin-top:18px">Each browser counts once per page per day. No cookies, nothing personal. Add <code>?src=name</code> to links you share (e.g. <code>?src=flyer</code>) to see them under "Where visitors came from".</p>';
  }

  function render() {
    Object.keys(TABS).forEach(function (k) {
      $(TABS[k].btn).setAttribute("aria-selected", String(tab === k));
      if (TABS[k].n) $(TABS[k].n).textContent = "(" + data[k].length + ")";
    });
    $("csvBtn").hidden = tab === "stats";
    if (tab === "stats") return renderStats();
    var list = data[tab];
    if (!list.length) { $("panel").innerHTML = '<p class="empty">Nothing yet.</p>'; return; }
    $("panel").innerHTML = list.map(function (r) { return '<div class="row">' + ROW[tab](r.d) + del(r) + "</div>"; }).join("");
  }

  function load() {
    $("loadMsg").textContent = "";
    var get = function (col) { return db.collection(col).orderBy("createdAt", "desc").limit(1000).get(); };
    var docs = function (q) { return q.docs.map(function (x) { return { id: x.id, d: x.data() }; }); };
    var stats = db.collection("academyStats").orderBy(firebase.firestore.FieldPath.documentId()).startAt(since(90)).limit(5000).get();
    Promise.all([get("academyBookings"), get("academySignups"), get("academyEnquiries"), stats]).then(function (res) {
      data.bookings = docs(res[0]); data.signups = docs(res[1]); data.enquiries = docs(res[2]);
      data.stats = res[3].docs.map(function (x) {
        var m = x.id.match(/^(\d{4}-\d{2}-\d{2})_(view|click)_([a-z0-9-]+)_([a-z0-9-]+)$/);
        return m ? { day: m[1], kind: m[2], page: m[3], what: m[4], n: Number(x.data().n) || 0 } : null;
      }).filter(Boolean);
      render();
    }).catch(function (e) {
      $("loadMsg").textContent = e && e.code === "permission-denied"
        ? "This account can't see submissions. Sign in with the academy Google account."
        : "Couldn't load submissions. Check your connection and refresh.";
    });
  }

  var CSV = {
    bookings: [["Session", "Name", "Email", "Phone", "Level", "People", "When free", "Message", "Sent"], function (d) {
      return [BOOK[d.kind] || d.kind, d.name, d.email, d.phone || "", LEVEL[d.level] || d.level || "", d.people || "", d.times || "", d.message || "", when(d)];
    }],
    signups: [["Email", "First name", "Interests", "From", "Signed up"], function (d) {
      return [d.email, d.name || "", (d.interests || []).join("; "), d.source || "", when(d)];
    }],
    enquiries: [["Type", "Name", "Email", "Organization", "Group size", "Dates", "Message", "Sent"], function (d) {
      return [KIND[d.kind] || d.kind, d.name, d.email, d.organisation || "", d.groupSize || "", d.dates || "", d.message, when(d)];
    }],
  };
  function csv() {
    if (!CSV[tab]) return;
    var rows = [CSV[tab][0]].concat(data[tab].map(function (r) { return CSV[tab][1](r.d); }));
    var text = rows.map(function (row) {
      return row.map(function (v) {
        v = String(v == null ? "" : v);
        if (/^[=+\-@]/.test(v)) v = "'" + v; // stop spreadsheets running it as a formula
        return '"' + v.replace(/"/g, '""') + '"';
      }).join(",");
    }).join("\r\n");
    var a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob(["﻿" + text], { type: "text/csv;charset=utf-8" }));
    a.download = "lotus-" + tab + "-" + new Date().toISOString().slice(0, 10) + ".csv";
    document.body.appendChild(a); a.click(); a.remove();
  }

  Object.keys(TABS).forEach(function (k) { $(TABS[k].btn).addEventListener("click", function () { tab = k; render(); }); });
  $("csvBtn").addEventListener("click", csv);
  $("panel").addEventListener("click", function (e) {
    var r = e.target.closest("[data-days]");
    if (r) { days = Number(r.getAttribute("data-days")); render(); return; }
    var b = e.target.closest(".del");
    if (!b || !TABS[tab].col || !window.confirm("Delete this entry? This can't be undone.")) return;
    db.collection(TABS[tab].col).doc(b.getAttribute("data-id")).delete().then(load).catch(function () { $("loadMsg").textContent = "Couldn't delete that entry."; });
  });
  $("signInBtn").addEventListener("click", function () {
    $("authMsg").textContent = "";
    auth.signInWithPopup(new firebase.auth.GoogleAuthProvider()).catch(function (e) {
      $("authMsg").textContent = e && e.code === "auth/unauthorized-domain"
        ? "Sign-in isn't enabled on this address yet. In Firebase: Authentication, Settings, Authorized domains, add " + location.hostname + "."
        : "Sign-in didn't complete. Please try again.";
    });
  });
  auth.onAuthStateChanged(function (user) {
    $("signedOut").hidden = !!user;
    $("signedIn").hidden = !user;
    $("userBox").innerHTML = user ? '<span class="muted" style="font-size:.88rem">' + esc(user.email) + '</span><button class="btn sm ghost" type="button" id="outBtn">Sign out</button>' : "";
    if (user) { $("outBtn").addEventListener("click", function () { auth.signOut(); }); load(); }
  });
})();
