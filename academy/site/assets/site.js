/* Lotus Pickleball Academy — small site script (no dependencies). */
(function () {
  // Where each kind of button goes. While a link is empty, the button opens an
  // Instagram DM to the academy (the href already in the HTML). When a booking
  // or sign-up page is ready, paste its link here, e.g.
  //   lesson: "https://calendly.com/lotuspickleballacademy",
  var LINKS = {
    lesson: "",     // Book a lesson, Find your First Rally
    social: "",     // Join a social
    event: "",      // Event sign-ups ("Get notified")
    corporate: "",  // Plan a corporate event
    partner: "",    // Partner with Lotus
  };

  document.querySelectorAll("a[data-cta]").forEach(function (a) {
    var url = LINKS[a.getAttribute("data-cta")];
    if (url) a.href = url;
  });

  // Mobile menu
  var btn = document.querySelector(".menu-btn"), nav = document.getElementById("site-nav");
  if (btn && nav) {
    var set = function (open) {
      nav.classList.toggle("open", open);
      btn.setAttribute("aria-expanded", String(open));
      btn.setAttribute("aria-label", open ? "Close menu" : "Open menu");
    };
    btn.addEventListener("click", function () { set(!nav.classList.contains("open")); });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && nav.classList.contains("open")) { set(false); btn.focus(); }
    });
    document.addEventListener("click", function (e) {
      if (nav.classList.contains("open") && !nav.contains(e.target) && !btn.contains(e.target)) set(false);
    });
  }

  // Desktop "Learn" dropdown: Escape closes it until the pointer or focus leaves
  document.querySelectorAll(".nav-drop").forEach(function (d) {
    d.addEventListener("keydown", function (e) { if (e.key === "Escape") d.classList.add("esc"); });
    var reset = function () { d.classList.remove("esc"); };
    d.addEventListener("mouseleave", reset);
    d.addEventListener("focusout", function (e) { if (!d.contains(e.relatedTarget)) reset(); });
  });

  // Open play map: "Show on map" swaps which club the map shows
  document.querySelectorAll(".op-show").forEach(function (b) {
    b.addEventListener("click", function () {
      var f = document.querySelector(".op-map iframe");
      if (f) f.src = b.getAttribute("data-map");
      document.querySelectorAll(".op-show").forEach(function (o) { o.setAttribute("aria-pressed", String(o === b)); });
    });
  });

  // Header border once the page scrolls
  var head = document.querySelector(".site-head");
  if (head) {
    var onScroll = function () { head.classList.toggle("scrolled", window.scrollY > 4); };
    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();
  }

  // Phones: the call-to-action bar slides up after the first screen and
  // tucks away again at the footer (or near a form) so it never covers it.
  var bar = document.querySelector(".sticky-cta");
  if (bar) {
    bar.hidden = false;
    var past = false, blocked = false;
    var update = function () { bar.classList.toggle("show", past && !blocked); };
    window.addEventListener("scroll", function () { past = window.scrollY > window.innerHeight * 0.6; update(); }, { passive: true });
    if ("IntersectionObserver" in window) {
      var seen = new Set();
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (e) { if (e.isIntersecting) seen.add(e.target); else seen.delete(e.target); });
        blocked = seen.size > 0; update();
      });
      // ...and while the hero or "New to pickleball?" is on screen, which carry the same button.
      document.querySelectorAll(".site-foot, .form-card, .hero, .newbie").forEach(function (el) { io.observe(el); });
    }
  }

  // ?photos=1: label every photo placeholder with its slot and the shot it wants
  if (/[?&]photos=1\b/.test(location.search)) document.documentElement.classList.add("show-shots");

  // Preview password: while the site is in preview (window.LOTUS_GATE, set in
  // each page's <head>), show a "Coming soon" screen until the right password
  // is entered once in this browser.
  var gateLocked = !!window.LOTUS_GATE && document.documentElement.classList.contains("gate-locked");
  if (gateLocked) {
    var g = document.createElement("div");
    g.id = "lotus-gate";
    g.innerHTML = '<div class="gate-card">' +
      '<img class="gate-art" src="/assets/gate-danny.webp?v=1" alt="Lotus Pickleball Academy: Durian Danny in a hard hat and safety vest, giving a thumbs up beside an Under Construction sign" width="720" height="788">' +
      '<h1>Coming soon</h1>' +
      '<p class="gate-text">We&rsquo;re putting the finishing touches on our new website. Enter the password to take a peek.</p>' +
      '<form class="gate-form" novalidate><label class="field">Password<input type="password" name="pw" autocomplete="current-password" required></label>' +
      '<button class="btn" type="submit">Enter</button><p class="form-status" role="status" aria-live="polite"></p></form>' +
      '<p class="gate-ig">Follow along on <a href="https://www.instagram.com/lotuspickleballacademy_to/">Instagram</a></p></div>';
    document.body.insertBefore(g, document.body.firstChild);
    var gf = g.querySelector("form"), gi = gf.elements.pw, gs = gf.querySelector(".form-status");
    gi.focus();
    gf.addEventListener("submit", function (e) {
      e.preventDefault();
      if (!(window.crypto && crypto.subtle)) { gs.className = "form-status err"; gs.textContent = "Please open this page in an up-to-date browser."; return; }
      crypto.subtle.digest("SHA-256", new TextEncoder().encode(gi.value.trim())).then(function (buf) {
        var hex = Array.prototype.map.call(new Uint8Array(buf), function (b) { return ("0" + b.toString(16)).slice(-2); }).join("");
        if (hex === window.LOTUS_GATE) {
          try { localStorage.setItem("lpa-gate", hex); } catch (err) {}
          document.documentElement.classList.remove("gate-locked");
          g.remove();
          window.scrollTo(0, 0);
        } else {
          gs.className = "form-status err"; gs.textContent = "That password isn't right. Please try again.";
          gi.select();
        }
      });
    });
  }

  // Visitor counts: no cookies and nothing personal. Each page view (once per
  // page, per day, per browser) and each button click adds one to a daily
  // counter in Firestore, e.g. 2026-12-01_view_lessons_instagram. Add
  // ?src=flyer (any short name) to links you share to see where visits come
  // from. Only counts on the live site; the academy sees totals on /admin/.
  var STATS = "https://firestore.googleapis.com/v1/projects/lots-hub/databases/(default)/documents";
  var STATS_KEY = "AIzaSyC9b-VCWEG3K1yf7WZee6uo4az95VItJqc"; // public web key
  var slugify = function (t) { return String(t || "").toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "").slice(0, 40); };
  var pageSlug = slugify(document.body.getAttribute("data-page")) || "home";
  var tracking = /(^|\.)lotuspickleballacademy\.com$/.test(location.hostname) || window.LOTUS_TRACK === true;
  if (/bot|crawl|spider|slurp|lighthouse|headless|preview/i.test(navigator.userAgent) || pageSlug === "admin") tracking = false;
  if (gateLocked) tracking = false; // don't count visits that stop at the password screen
  var today = function () {
    var d = new Date(), p = function (n) { return (n < 10 ? "0" : "") + n; };
    return d.getFullYear() + "-" + p(d.getMonth() + 1) + "-" + p(d.getDate());
  };
  var stat = function (kind, what) {
    what = slugify(what) || "other";
    if (!tracking) return;
    var name = "projects/lots-hub/databases/(default)/documents/academyStats/" + today() + "_" + kind + "_" + pageSlug + "_" + what;
    try {
      fetch(STATS + ":commit?key=" + STATS_KEY, {
        method: "POST", keepalive: true, headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ writes: [{ update: { name: name, fields: {} }, updateMask: { fieldPaths: [] },
          updateTransforms: [{ fieldPath: "n", increment: { integerValue: "1" } }] }] }),
      }).catch(function () {});
    } catch (e) { /* counting must never break the page */ }
  };
  window.lotusStat = stat;

  // Where the visit came from: ?src=… if the link has one, else the referring site.
  var source = function () {
    var m = location.search.match(/[?&](?:src|utm_source)=([^&#]+)/);
    if (m) { try { return slugify(decodeURIComponent(m[1])); } catch (e) { return slugify(m[1]); } }
    var host = "";
    try { host = document.referrer ? new URL(document.referrer).hostname : ""; } catch (e) {}
    if (!host) return "direct";
    if (host === location.hostname || /lotuspickleballacademy\.com$/.test(host)) return "internal";
    var known = [["google", /(^|\.)google\./], ["instagram", /instagram\.com$/], ["facebook", /(facebook\.com|fb\.me)$/],
                 ["bing", /bing\.com$/], ["linktree", /linktr\.ee$/], ["tiktok", /tiktok\.com$/], ["duckduckgo", /duckduckgo\.com$/]];
    for (var i = 0; i < known.length; i++) if (known[i][1].test(host)) return known[i][0];
    return "other";
  };
  if (tracking) {
    var seenKey = "lpa-seen-" + today() + "-" + pageSlug, first = true;
    try { first = !localStorage.getItem(seenKey); localStorage.setItem(seenKey, "1"); } catch (e) {}
    if (first) stat("view", source());
  }

  // Button clicks: Instagram messages, booking, sign-ups and other buttons.
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest("a[href]");
    if (!a || !a.matches(".btn, [data-cta], .text-link, a[href*='ig.me'], a[href*='instagram.com']")) return;
    var href = a.getAttribute("href"), what;
    if (/ig\.me\//.test(href)) what = "instagram-dm";
    else if (/instagram\.com/.test(href)) what = "instagram";
    else if (/^mailto:/.test(href)) what = "email";
    else if (/^tel:/.test(href)) what = "phone";
    else if (href.charAt(0) === "#") what = href.slice(1);
    else {
      try {
        var u = new URL(href, location.href);
        if (u.hostname !== location.hostname) what = "external";
        else {
          var f = u.search.match(/[?&]for=([a-z-]+)/);
          what = (slugify(u.pathname) || "home") + (f ? "-" + f[1] : "") + (u.hash ? "-" + u.hash.slice(1) : "");
        }
      } catch (err) { what = "other"; }
    }
    stat("click", what);
  });

  // Event dates switch to "Last held …" the day after they happen, even before the site is rebuilt.
  (function () {
    var d = new Date(), p = function (n) { return (n < 10 ? "0" : "") + n; };
    var today = d.getFullYear() + "-" + p(d.getMonth() + 1) + "-" + p(d.getDate());
    document.querySelectorAll(".when[data-date][data-past]").forEach(function (el) {
      if (el.getAttribute("data-date") < today) el.innerHTML = el.getAttribute("data-past");
    });
  })();

  // Page-top video: silent loop with a pause button; stays still for people who prefer reduced motion.
  document.querySelectorAll(".head-video").forEach(function (fig) {
    var v = fig.querySelector("video"), btn = fig.querySelector(".vid-toggle");
    if (!v || !btn) return;
    v.removeAttribute("controls");
    btn.hidden = false;
    function sync() {
      var paused = v.paused;
      fig.classList.toggle("is-paused", paused);
      btn.setAttribute("aria-label", paused ? "Play video" : "Pause video");
    }
    v.addEventListener("play", sync); v.addEventListener("pause", sync);
    btn.addEventListener("click", function () { if (v.paused) { v.play(); } else { v.pause(); } });
    var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (!reduce) { v.preload = "auto"; var pr = v.play(); if (pr && pr.catch) pr.catch(sync); }
    sync();
  });

  // YouTube: click-to-play. Nothing but the preview image loads from YouTube until play is pressed.
  document.querySelectorAll(".yt-play[data-yt]").forEach(function (a) {
    a.addEventListener("click", function (e) {
      e.preventDefault();
      var f = document.createElement("iframe");
      f.src = "https://www.youtube-nocookie.com/embed/" + a.getAttribute("data-yt") + "?autoplay=1&rel=0&playsinline=1";
      f.title = a.getAttribute("data-title") || "Video";
      f.allow = "accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share";
      f.setAttribute("allowfullscreen", "");
      f.referrerPolicy = "strict-origin-when-cross-origin";
      a.parentNode.replaceChild(f, a);
      f.focus();
    });
  });

  var y = document.getElementById("year");
  if (y) y.textContent = new Date().getFullYear();
})();
