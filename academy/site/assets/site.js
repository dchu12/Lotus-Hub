/* Lotus Pickleball Academy — small site script (no dependencies). */
(function () {
  // Where every "Book" button goes. While this is empty, they open an
  // Instagram DM to the academy (the href already in the HTML). When a booking
  // tool is ready (Calendly, Square, Acuity…), paste its link here, e.g.
  //   var BOOKING_URL = "https://calendly.com/lotuspickleballacademy";
  var BOOKING_URL = "";

  if (BOOKING_URL) {
    document.querySelectorAll("a[data-book]").forEach(function (a) { a.href = BOOKING_URL; });
  }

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

  var y = document.getElementById("year");
  if (y) y.textContent = new Date().getFullYear();
})();
