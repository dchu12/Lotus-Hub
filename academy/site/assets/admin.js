/* /admin/: the academy account reads website sign-ups and enquiries.
   firestore.rules only lets the academy account read or delete them. */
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
  var data = { signups: [], enquiries: [] }, tab = "signups";
  var KIND = { corporate: "Corporate", partnership: "Partnership", general: "General" };

  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function when(d) { return d && d.createdAt ? d.createdAt.toDate().toLocaleString("en-CA", { dateStyle: "medium", timeStyle: "short" }) : ""; }

  function render() {
    $("tabSignups").setAttribute("aria-selected", String(tab === "signups"));
    $("tabEnquiries").setAttribute("aria-selected", String(tab === "enquiries"));
    $("nSignups").textContent = "(" + data.signups.length + ")";
    $("nEnquiries").textContent = "(" + data.enquiries.length + ")";
    var list = data[tab];
    if (!list.length) { $("panel").innerHTML = '<p class="empty">Nothing yet.</p>'; return; }
    $("panel").innerHTML = list.map(function (r) {
      var d = r.d, body;
      if (tab === "signups") {
        body = '<div class="top"><b>' + esc(d.email) + "</b><span class=\"when\">" + esc(when(d)) + "</span></div>" +
          '<div class="meta">' + (d.name ? esc(d.name) + " · " : "") + "from " + esc(d.source || d.page || "website") + "</div>" +
          '<div>' + (d.interests || []).map(function (i) { return '<span class="pill">' + esc(i) + "</span>"; }).join("") + "</div>";
      } else {
        body = '<div class="top"><b>' + esc(d.name) + ' <span class="pill">' + esc(KIND[d.kind] || d.kind) + "</span></b><span class=\"when\">" + esc(when(d)) + "</span></div>" +
          '<div class="meta"><a href="mailto:' + esc(d.email) + '">' + esc(d.email) + "</a>" +
          (d.organisation ? " · " + esc(d.organisation) : "") + (d.groupSize ? " · group of " + esc(d.groupSize) : "") + (d.dates ? " · " + esc(d.dates) : "") + "</div>" +
          '<div class="msg">' + esc(d.message) + "</div>";
      }
      return '<div class="row">' + body + '<button class="del" type="button" data-id="' + esc(r.id) + '">Delete</button></div>';
    }).join("");
  }

  function load() {
    $("loadMsg").textContent = "";
    var get = function (col) { return db.collection(col).orderBy("createdAt", "desc").limit(1000).get(); };
    Promise.all([get("academySignups"), get("academyEnquiries")]).then(function (res) {
      data.signups = res[0].docs.map(function (x) { return { id: x.id, d: x.data() }; });
      data.enquiries = res[1].docs.map(function (x) { return { id: x.id, d: x.data() }; });
      render();
    }).catch(function (e) {
      $("loadMsg").textContent = e && e.code === "permission-denied"
        ? "This account can't see submissions. Sign in with the academy Google account."
        : "Couldn't load submissions. Check your connection and refresh.";
    });
  }

  function csv() {
    var rows, list = data[tab];
    if (tab === "signups") {
      rows = [["Email", "First name", "Interests", "From", "Signed up"]].concat(list.map(function (r) {
        return [r.d.email, r.d.name || "", (r.d.interests || []).join("; "), r.d.source || "", when(r.d)];
      }));
    } else {
      rows = [["Type", "Name", "Email", "Organisation", "Group size", "Dates", "Message", "Sent"]].concat(list.map(function (r) {
        var d = r.d; return [KIND[d.kind] || d.kind, d.name, d.email, d.organisation || "", d.groupSize || "", d.dates || "", d.message, when(d)];
      }));
    }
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

  $("tabSignups").addEventListener("click", function () { tab = "signups"; render(); });
  $("tabEnquiries").addEventListener("click", function () { tab = "enquiries"; render(); });
  $("csvBtn").addEventListener("click", csv);
  $("panel").addEventListener("click", function (e) {
    var b = e.target.closest(".del");
    if (!b || !window.confirm("Delete this entry? This can't be undone.")) return;
    var col = tab === "signups" ? "academySignups" : "academyEnquiries";
    db.collection(col).doc(b.getAttribute("data-id")).delete().then(load).catch(function () { $("loadMsg").textContent = "Couldn't delete that entry."; });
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
