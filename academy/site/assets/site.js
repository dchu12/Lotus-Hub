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

  var y = document.getElementById("year");
  if (y) y.textContent = new Date().getFullYear();
})();
