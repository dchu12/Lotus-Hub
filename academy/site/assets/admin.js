/* /admin/: the academy dashboard. Only the academy Google account can read or
   write any of this (see firestore.rules): the website's booking requests,
   sign-ups, enquiries and visit counts, plus the session log kept here
   (who came, what it earned, what the court cost). Every number on the
   Dashboard tab is worked out from those, in the browser. */
(function () {
  // Wait behind the admin password screen (admin/index.html) before starting sign-in.
  if (document.documentElement.classList.contains("admin-locked")) { document.addEventListener("admin-unlock", start, { once: true }); return; }
  start();
  function start() {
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
  var SERVER_TIME = function () { return firebase.firestore.FieldValue.serverTimestamp(); };

  var TABS = {
    dash: { btn: "tabDash" },
    sessions: { col: "academySessions", btn: "tabSessions", n: "nSessions" },
    bookings: { col: "academyBookings", btn: "tabBookings", n: "nBookings" },
    signups: { col: "academySignups", btn: "tabSignups", n: "nSignups" },
    enquiries: { col: "academyEnquiries", btn: "tabEnquiries", n: "nEnquiries" },
    stats: { btn: "tabStats" },
  };
  var data = { sessions: [], bookings: [], signups: [], enquiries: [], stats: [], settings: { prices: {}, costs: {}, capacity: {}, venue: "" } };
  var settingsOpen = false;
  var tab = "dash", days = 30, period = "month", editing = null, formOpen = false;
  var KIND = { corporate: "Corporate", partnership: "Partnership", general: "General" };
  var BOOK = { "first-rally": "Seed · First Rally", "clinic": "Sprout · Beginner Clinic", "road": "Bud · Prepare for Open Play", "private": "Omakase · Private Lessons", "group": "Nakama · Private Group Lessons", "development": "Grow · Player Development",
               "drilling": "Dojo · Drilling Sessions", "social": "Social Play", "day-play": "Lotus Day Play", "night-play": "Lotus Night Play", "unsure": "Not sure yet" };
  var PROGRAM = { "first-rally": "Seed · First Rally", "clinic": "Sprout · Beginner Clinic", "road": "Bud · Prepare for Open Play", "development": "Grow · Player Development",
                  "private": "Omakase · Private Lesson", "group": "Nakama · Private Group", "drilling": "Dojo · Drilling", "day-play": "Lotus Day Play", "night-play": "Lotus Night Play",
                  "event": "Event (Purple Rally, Ramen Cup…)", "corporate": "Lotus for Teams", "other": "Other" };
  var SHORT = { "first-rally": "First Rally", "clinic": "Beginner Clinic", "road": "Prepare for Open Play", "development": "Player Development", "private": "Private lessons", "group": "Private groups",
                "drilling": "Drilling", "day-play": "Day Play", "night-play": "Night Play", "social": "Social Play", "event": "Events", "corporate": "Lotus for Teams", "other": "Other", "unsure": "Not sure yet" };
  var LEVEL = { "new": "Never played", "beginner": "Beginner", "intermediate": "Intermediate", "advanced": "Advanced" };
  var STATUS = [["new", "New"], ["replied", "Replied"], ["booked", "Booked"], ["lost", "Didn't book"]];

  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function ts(v) { return v && v.toDate ? v.toDate() : null; }
  function when(d) { var t = ts(d && d.createdAt); return t ? t.toLocaleString("en-CA", { dateStyle: "medium", timeStyle: "short" }) : ""; }
  function mail(e) { return '<a href="mailto:' + esc(e) + '">' + esc(e) + "</a>"; }
  function del(r) { return '<button class="del" type="button" data-id="' + esc(r.id) + '">Delete</button>'; }
  function money(n) { return "$" + Math.round(n).toLocaleString("en-CA"); }
  function pct(a, b) { return b ? Math.round(a / b * 100) + "%" : "–"; }
  function pad(x) { return (x < 10 ? "0" : "") + x; }
  function iso(d) { return d.getFullYear() + "-" + pad(d.getMonth() + 1) + "-" + pad(d.getDate()); }
  function since(n) { var d = new Date(); d.setDate(d.getDate() - (n - 1)); return iso(d); }
  function key(name) { return String(name).trim().toLowerCase().replace(/\s+/g, " "); }
  function sumBy(list, f) { return list.reduce(function (a, x) { return a + (Number(f(x)) || 0); }, 0); }

  // ---------------------------------------------------------------- periods
  var PERIODS = [["month", "This month"], ["3m", "Last 3 months"], ["year", "This year"], ["all", "All time"]];
  function periodStart() {
    var d = new Date();
    if (period === "month") return iso(new Date(d.getFullYear(), d.getMonth(), 1));
    if (period === "3m") return iso(new Date(d.getFullYear(), d.getMonth() - 2, 1));
    if (period === "year") return iso(new Date(d.getFullYear(), 0, 1));
    return "0000-00-00";
  }
  function inPeriodDate(dateStr) { return dateStr >= periodStart() && dateStr <= iso(new Date()); }
  function inPeriodTs(v) { var t = ts(v); return t ? inPeriodDate(iso(t)) : false; }

  // ---------------------------------------------------------------- players, from the session log
  function playersFrom(sessions) {
    var m = {};
    sessions.slice().sort(function (a, b) { return a.d.date < b.d.date ? -1 : 1; }).forEach(function (s) {
      (s.d.players || []).forEach(function (name) {
        var k = key(name); if (!k) return;
        var p = m[k] || (m[k] = { name: String(name).trim(), first: s.d.date, last: s.d.date, visits: 0, programs: {}, dates: [] });
        p.visits++; p.last = s.d.date; p.programs[s.d.program] = (p.programs[s.d.program] || 0) + 1; p.dates.push(s.d.date);
      });
    });
    return Object.keys(m).map(function (k) { return m[k]; });
  }
  function daysAgo(dateStr) { return Math.floor((new Date(iso(new Date())) - new Date(dateStr)) / 864e5); }

  // ---------------------------------------------------------------- charts (single series, burgundy)
  function columns(rows, fmt) { // rows: [label, value, tipLabel]
    var max = Math.max.apply(null, rows.map(function (r) { return r[1]; }).concat([1]));
    return '<div class="cols" role="img" aria-label="' + esc(rows.map(function (r) { return r[2] + ": " + fmt(r[1]); }).join(", ")) + '">' +
      rows.map(function (r) {
        var h = r[1] ? Math.max(3, Math.round(r[1] / max * 100)) : 2;
        return '<div class="col' + (r[1] ? "" : " zero") + '" tabindex="0"><span class="tip">' + esc(r[2] + ": " + fmt(r[1])) + '</span><i style="height:' + h + '%"></i></div>';
      }).join("") + '</div><div class="col-labels">' + rows.map(function (r) { return "<span>" + esc(r[0]) + "</span>"; }).join("") + "</div>";
  }
  function hbars(rows, fmt) { // rows: [label, value]
    if (!rows.length) return '<p class="empty">Nothing yet.</p>';
    var max = Math.max.apply(null, rows.map(function (r) { return r[1]; }).concat([1]));
    return '<div class="hbars">' + rows.map(function (r) {
      return '<div class="hbar"><span class="lbl" title="' + esc(r[0]) + '">' + esc(r[0]) + '</span><span class="trk"><i style="width:' + (r[1] ? Math.max(3, Math.round(r[1] / max * 100)) : 0) + '%"></i></span><span class="v">' + (fmt ? fmt(r[1]) : r[1]) + "</span></div>";
    }).join("") + "</div>";
  }
  function lastMonths(n) {
    var out = [], d = new Date();
    for (var i = n - 1; i >= 0; i--) {
      var m = new Date(d.getFullYear(), d.getMonth() - i, 1);
      out.push({ key: m.getFullYear() + "-" + pad(m.getMonth() + 1), short: m.toLocaleString("en-CA", { month: "short" }), long: m.toLocaleString("en-CA", { month: "long", year: "numeric" }) });
    }
    return out;
  }
  function kpi(value, label, note, alert) {
    return '<div class="kpi' + (alert ? " alert" : "") + '"><b>' + value + "</b><span>" + label + "</span>" + (note ? "<small>" + note + "</small>" : "") + "</div>";
  }

  // ---------------------------------------------------------------- the dashboard
  function renderDash() {
    var all = data.sessions, sess = all.filter(function (s) { return inPeriodDate(s.d.date); });
    var players = playersFrom(all);
    var revenue = sumBy(sess, function (s) { return s.d.revenue; }), cost = sumBy(sess, function (s) { return s.d.cost; });
    var visits = sumBy(sess, function (s) { return (s.d.players || []).length; });
    var withCap = sess.filter(function (s) { return s.d.capacity; });
    var fill = pct(sumBy(withCap, function (s) { return (s.d.players || []).length; }), sumBy(withCap, function (s) { return s.d.capacity; }));
    var start = periodStart();
    var newPlayers = players.filter(function (p) { return inPeriodDate(p.first); }).length;
    var seenInPeriod = players.filter(function (p) { return p.dates.some(inPeriodDate); }).length;
    var active = players.filter(function (p) { return daysAgo(p.last) <= 30; }).length;
    var settled = players.filter(function (p) { return daysAgo(p.first) >= 14; });
    var returned = settled.filter(function (p) { return p.visits >= 2; }).length;
    var frPlayers = players.filter(function (p) { return p.programs["first-rally"]; });
    var frNext = frPlayers.filter(function (p) { return p.dates.some(function (dt) { return dt > p.first; }); }).length;

    var bk = data.bookings.filter(function (b) { return inPeriodTs(b.d.createdAt); });
    var open = data.bookings.filter(function (b) { return !b.d.status || b.d.status === "new"; });
    var decided = bk.filter(function (b) { return b.d.status === "booked" || b.d.status === "lost"; });
    var booked = bk.filter(function (b) { return b.d.status === "booked"; }).length;
    var replied = bk.filter(function (b) { return b.d.repliedAt; });
    var fast = replied.filter(function (b) { return ts(b.d.repliedAt) - ts(b.d.createdAt) <= 864e5; }).length;
    var sign = data.signups.filter(function (s) { return inPeriodTs(s.d.createdAt); }).length;
    var enq = data.enquiries.filter(function (e) { return inPeriodTs(e.d.createdAt); }).length;
    var views = sumBy(data.stats.filter(function (s) { return s.kind === "view" && s.day >= start; }), function (s) { return s.n; });

    var months = lastMonths(6);
    var revByMonth = months.map(function (m) { return [m.short, sumBy(all.filter(function (s) { return s.d.date.slice(0, 7) === m.key; }), function (s) { return s.d.revenue; }), m.long]; });
    var visByMonth = months.map(function (m) { return [m.short, sumBy(all.filter(function (s) { return s.d.date.slice(0, 7) === m.key; }), function (s) { return (s.d.players || []).length; }), m.long]; });

    var path = [["Seed · First Rally", "first-rally"], ["Sprout · Clinic", "clinic"], ["Bud · Open Play prep", "road"], ["Grow · Development", "development"]]
      .map(function (st) { return [st[0], players.filter(function (p) { return p.programs[st[1]]; }).length]; });
    var byProgram = {};
    sess.forEach(function (s) { var k = SHORT[s.d.program] || s.d.program; byProgram[k] = (byProgram[k] || 0) + (Number(s.d.revenue) || 0); });
    var progRows = Object.keys(byProgram).map(function (k) { return [k, byProgram[k]]; }).sort(function (a, b) { return b[1] - a[1]; });
    var reqByProg = {};
    bk.forEach(function (b) { var k = SHORT[b.d.kind] || b.d.kind; reqByProg[k] = (reqByProg[k] || 0) + 1; });
    var reqRows = Object.keys(reqByProg).map(function (k) { return [k, reqByProg[k]]; }).sort(function (a, b) { return b[1] - a[1]; });
    var follow = frPlayers.filter(function (p) { return p.visits === 1 && daysAgo(p.last) >= 7; }).sort(function (a, b) { return a.last < b.last ? 1 : -1; }).slice(0, 10);
    var lapsed = players.filter(function (p) { return p.visits >= 3 && daysAgo(p.last) > 30; }).sort(function (a, b) { return b.visits - a.visits; }).slice(0, 10);
    var regulars = players.filter(function (p) { return p.dates.some(inPeriodDate); }).map(function (p) { return [p.name, p.dates.filter(inPeriodDate).length]; }).sort(function (a, b) { return b[1] - a[1]; }).slice(0, 8);

    var pLabel = PERIODS.filter(function (p) { return p[0] === period; })[0][1].toLowerCase();
    var noSessions = !all.length;
    $("panel").innerHTML =
      '<div class="range">' + PERIODS.map(function (p) { return '<button type="button" class="btn sm' + (p[0] === period ? "" : " ghost") + '" data-period="' + p[0] + '" aria-pressed="' + (p[0] === period) + '">' + p[1] + "</button>"; }).join("") + "</div>" +
      (noSessions ? '<div class="panel-box" style="margin-bottom:8px"><h2>Start by logging your sessions</h2><p class="sub">Revenue, players, return rate and the Lotus path numbers all come from the session log. Open the <b>Sessions</b> tab and add each session you run: date, program, who came, what it earned and the court cost.</p><button class="btn sm" type="button" data-go="sessions">Log a session</button></div>' : "") +

      '<p class="dash-h">Money · ' + esc(pLabel) + "</p>" +
      '<div class="kpis">' +
        kpi(money(revenue), "Revenue", sess.length + " sessions") +
        kpi(money(cost), "Court costs", revenue ? pct(cost, revenue) + " of revenue" : "") +
        kpi(money(revenue - cost), "Profit", revenue ? pct(revenue - cost, revenue) + " margin" : "Revenue minus court costs") +
        kpi(visits ? money(revenue / visits) : "–", "Revenue per player visit", "What each spot on court earns") +
      "</div>" +

      '<p class="dash-h">Players · ' + esc(pLabel) + "</p>" +
      '<div class="kpis">' +
        kpi(seenInPeriod, "Players coached", visits + " player visits in total") +
        kpi(newPlayers, "New players", "First session in this period") +
        kpi(fill, "Courts filled", withCap.length ? "Players ÷ spots, where capacity is logged" : "Add capacity to sessions to see this") +
        kpi(active, "Active players", "Came in the last 30 days") +
      "</div>" +

      '<p class="dash-h">Keeping players · all time</p>' +
      '<div class="kpis">' +
        kpi(pct(returned, settled.length), "Came back", returned + " of " + settled.length + " players returned for a 2nd session") +
        kpi(pct(frNext, frPlayers.length), "First Rally → next step", frNext + " of " + frPlayers.length + " First Rally players came back") +
        kpi(players.length, "Players all time", "Everyone in the session log") +
        kpi(follow.length, "To follow up", "First Rally players who haven't returned", follow.length > 0) +
      "</div>" +

      '<p class="dash-h">Bookings &amp; growth · ' + esc(pLabel) + "</p>" +
      '<div class="kpis">' +
        kpi(bk.length, "Booking requests", enq + " inquiries · " + sign + " email sign-ups") +
        kpi(pct(booked, decided.length), "Requests that booked", decided.length ? booked + " of " + decided.length + " with an outcome" : "Mark requests Booked or Didn't book") +
        kpi(pct(fast, replied.length), "Replied within 24 hours", replied.length ? fast + " of " + replied.length + " replies" : "Mark requests Replied to track this") +
        kpi(open.length, "Waiting for a reply", open.length ? "Open the Booking requests tab" : "All caught up", open.length > 0) +
      "</div>" +
      '<div class="kpis" style="margin-top:10px">' +
        kpi(views, "Website visits", "Page views, one per browser per page per day") +
        kpi(pct(bk.length, views), "Visits → booking request", "Share of visits that sent a request") +
        kpi(data.signups.length, "Email list", "Everyone who has signed up") +
        kpi(sign, "New email sign-ups", "In this period") +
      "</div>" +

      '<div class="cards2">' +
        '<div class="panel-box"><h2>Revenue by month</h2><p class="sub">Last 6 months. Hover or tap a bar for the amount.</p>' + columns(revByMonth, money) + "</div>" +
        '<div class="panel-box"><h2>Player visits by month</h2><p class="sub">Every player at every session, last 6 months.</p>' + columns(visByMonth, function (v) { return v + " player visits"; }) + "</div>" +
        '<div class="panel-box"><h2>The Lotus path</h2><p class="sub">Players who have done each stage, all time.</p>' + hbars(path) + "</div>" +
        '<div class="panel-box"><h2>Revenue by program</h2><p class="sub">' + esc(PERIODS.filter(function (p) { return p[0] === period; })[0][1]) + ".</p>" + hbars(progRows, money) + "</div>" +
        '<div class="panel-box"><h2>Follow up: First Rally players</h2><p class="sub">Came once, a week or more ago. Invite them to the Beginner Clinic or Social Play.</p>' +
          (follow.length ? '<ul class="list">' + follow.map(function (p) { return "<li>" + esc(p.name) + "<span>First Rally " + esc(p.first) + "</span></li>"; }).join("") + "</ul>" : '<p class="empty">No one to follow up right now.</p>') + "</div>" +
        '<div class="panel-box"><h2>Regulars we haven&rsquo;t seen</h2><p class="sub">3+ sessions, but nothing in the last 30 days.</p>' +
          (lapsed.length ? '<ul class="list">' + lapsed.map(function (p) { return "<li>" + esc(p.name) + "<span>" + p.visits + " sessions · last " + esc(p.last) + "</span></li>"; }).join("") + "</ul>" : '<p class="empty">Everyone&rsquo;s still coming. Nice.</p>') + "</div>" +
        '<div class="panel-box"><h2>Most sessions</h2><p class="sub">' + esc(PERIODS.filter(function (p) { return p[0] === period; })[0][1]) + ".</p>" + hbars(regulars) + "</div>" +
        '<div class="panel-box"><h2>What people request</h2><p class="sub">Booking requests by program, ' + esc(pLabel) + ".</p>" + hbars(reqRows) + "</div>" +
      "</div>" +
      '<p class="how"><b>How these work.</b> Money and player numbers come from the <b>Sessions</b> log. A player is matched by name, so type names the same way each time (tap a name under "Players" to reuse it). "Came back" counts players whose first session was at least 2 weeks ago. Booking numbers come from the status you set on each request. Website visits count each browser once per page per day.</p>';
  }

  // ---------------------------------------------------------------- session log
  // Booking requests marked Booked for this program, not yet logged at a session of it since they asked.
  function bookedFor(program) {
    var kinds = program === "day-play" ? ["day-play", "social"] : [program];
    var logged = {};
    data.sessions.forEach(function (x) { if (x.d.program === program) (x.d.players || []).forEach(function (n) { logged[key(n)] = (logged[key(n)] || []).concat(x.d.date); }); });
    var out = [], seen = {};
    data.bookings.forEach(function (b) {
      if (b.d.status !== "booked" || kinds.indexOf(b.d.kind) < 0 || !b.d.name) return;
      var k = key(b.d.name), asked = ts(b.d.createdAt) ? iso(ts(b.d.createdAt)) : "0000-00-00";
      if (seen[k] || (logged[k] || []).some(function (dt) { return dt >= asked; })) return;
      seen[k] = 1; out.push(b.d.name.trim());
    });
    return out;
  }
  function dflt(kind, program) { var v = (data.settings[kind] || {})[program]; return v == null || v === "" ? null : Number(v); }
  function bookedBox(program) {
    var list = bookedFor(program);
    return list.length ? '<p class="sub" style="margin:0 0 6px;font-size:.85rem;color:var(--muted)">Booked through the website for this program. Untick anyone who didn&rsquo;t come:</p><div class="known booked-list">' +
      list.map(function (n) { return '<label class="bk"><input type="checkbox" name="booked" value="' + esc(n) + '" checked> ' + esc(n) + "</label>"; }).join("") + "</div>" : "";
  }
  function sessionForm() {
    var s = editing ? editing.d : { date: iso(new Date()), program: "first-rally", players: [] };
    if (!editing) {  // start from the saved defaults for this program
      var c = dflt("capacity", s.program), co = dflt("costs", s.program);
      if (c != null) s.capacity = c;
      if (co != null) s.cost = co;
      if (data.settings.venue) s.venue = data.settings.venue;
    }
    var known = playersFrom(data.sessions).sort(function (a, b) { return b.visits - a.visits; }).slice(0, 40);
    return '<form class="sess-form" id="sessForm">' +
      "<h2 style=\"margin:0;font-size:1.2rem\">" + (editing ? "Edit session" : "Log a session") + "</h2>" +
      '<div class="grid-f">' +
        '<label>Date<input type="date" name="date" required value="' + esc(s.date) + '"></label>' +
        '<label>Program<select name="program">' + Object.keys(PROGRAM).map(function (k) { return '<option value="' + k + '"' + (k === s.program ? " selected" : "") + ">" + esc(PROGRAM[k]) + "</option>"; }).join("") + "</select></label>" +
        '<label>Venue <small>(optional)</small><input type="text" name="venue" maxlength="80" value="' + esc(s.venue || "") + '" placeholder="e.g. Pickleplex Downsview"></label>' +
        '<label>Spots available <small>(optional)</small><input type="number" name="capacity" min="0" max="200" step="1" inputmode="numeric" data-auto="' + (editing ? 0 : 1) + '" value="' + esc(s.capacity == null ? "" : s.capacity) + '" placeholder="e.g. 8"></label>' +
        '<label>Revenue $ <small id="revHint">(optional)</small><input type="number" name="revenue" min="0" max="100000" step="0.01" inputmode="decimal" data-auto="' + (editing ? 0 : 1) + '" value="' + esc(s.revenue == null ? "" : s.revenue) + '"></label>' +
        '<label>Court cost $ <small>(optional)</small><input type="number" name="cost" min="0" max="100000" step="0.01" inputmode="decimal" data-auto="' + (editing ? 0 : 1) + '" value="' + esc(s.cost == null ? "" : s.cost) + '"></label>' +
      "</div>" +
      '<div id="bookedBox">' + (editing ? "" : bookedBox(s.program)) + "</div>" +
      '<label>Players <small>(one per line, or separated by commas)</small><textarea name="players" id="playersBox" placeholder="Andrea&#10;Kevin&#10;Kelly">' + esc((s.players || []).join("\n")) + "</textarea></label>" +
      (known.length ? '<div><p class="sub" style="margin:0 0 6px;font-size:.85rem;color:var(--muted)">Tap to add a player you&rsquo;ve logged before:</p><div class="known">' + known.map(function (p) { return '<button type="button" data-add="' + esc(p.name) + '">' + esc(p.name) + "</button>"; }).join("") + "</div></div>" : "") +
      '<label>Notes <small>(optional)</small><textarea name="notes" maxlength="500" style="min-height:60px">' + esc(s.notes || "") + "</textarea></label>" +
      '<div class="ctas"><button class="btn" type="submit">' + (editing ? "Save changes" : "Save session") + '</button><button class="btn ghost" type="button" id="cancelSess">Cancel</button></div>' +
      '<p class="form-status" id="sessMsg" role="status"></p></form>';
  }
  function renderSessions() {
    var list = data.sessions.slice().sort(function (a, b) { return a.d.date < b.d.date ? 1 : -1; });
    var hasDefaults = Object.keys(data.settings.prices || {}).length > 0;
    var head = settingsOpen ? settingsPanel() : formOpen ? sessionForm() : '<div class="ctas" style="margin-bottom:14px"><button class="btn" type="button" id="newSess">+ Log a session</button><button class="btn ghost" type="button" id="openSet">' + (hasDefaults ? "Default prices &amp; court costs" : "Set your prices (fills in revenue for you)") + "</button></div>";
    var rows = list.length ? '<div class="rows">' + list.map(function (r) {
      var s = r.d, n = (s.players || []).length;
      var bits = [n + (n === 1 ? " player" : " players") + (s.capacity ? " of " + s.capacity + (s.capacity === 1 ? " spot" : " spots") : "")];
      if (s.revenue != null) bits.push(money(s.revenue) + " revenue");
      if (s.cost != null) bits.push(money(s.cost) + " court");
      if (s.venue) bits.push(esc(s.venue));
      return '<div class="row"><div class="top"><b>' + esc(new Date(s.date + "T12:00").toLocaleDateString("en-CA", { weekday: "short", month: "short", day: "numeric", year: "numeric" })) +
        ' <span class="pill">' + esc(PROGRAM[s.program] || s.program) + '</span></b></div><div class="meta">' + bits.join(" · ") + "</div>" +
        (n ? '<div class="meta">' + esc(s.players.join(", ")) + "</div>" : "") + (s.notes ? '<div class="msg">' + esc(s.notes) + "</div>" : "") +
        '<div class="acts"><button class="edit" type="button" data-edit="' + esc(r.id) + '">Edit</button>' + del(r) + "</div></div>";
    }).join("") + "</div>" : '<p class="empty">No sessions logged yet.</p>';
    $("panel").innerHTML = head + rows;
    if (formOpen && !settingsOpen && $("sessForm")) autoFill($("sessForm"), false);
  }
  function saveSession(form) {
    var f = form.elements, num = function (v, int) { if (v === "") return null; var n = int ? parseInt(v, 10) : Math.round(parseFloat(v) * 100) / 100; return isNaN(n) || n < 0 ? NaN : n; };
    var names = f.players.value.split(/[\n,]+/).concat(Array.prototype.slice.call(form.querySelectorAll("input[name=booked]:checked")).map(function (c) { return c.value; }))
      .map(function (x) { return x.trim().replace(/\s+/g, " ").slice(0, 60); }).filter(Boolean);
    var seen = {}; names = names.filter(function (x) { var k = key(x); if (seen[k]) return false; seen[k] = 1; return true; });
    var d = { date: f.date.value, program: f.program.value, players: names, updatedAt: SERVER_TIME() };
    var cap = num(f.capacity.value, true), rev = num(f.revenue.value), cost = num(f.cost.value);
    if (!/^\d{4}-\d{2}-\d{2}$/.test(d.date)) return $("sessMsg").textContent = "Pick a date.";
    if ([cap, rev, cost].some(function (v) { return v !== v; })) return $("sessMsg").textContent = "Numbers can't be negative.";
    if (cap != null) d.capacity = cap;
    if (rev != null) d.revenue = rev;
    if (cost != null) d.cost = cost;
    if (f.venue.value.trim()) d.venue = f.venue.value.trim().slice(0, 80);
    if (f.notes.value.trim()) d.notes = f.notes.value.trim().slice(0, 500);
    $("sessMsg").className = "form-status"; $("sessMsg").textContent = "Saving…";
    var ref = editing ? db.collection("academySessions").doc(editing.id) : db.collection("academySessions").doc();
    ref.set(d).then(function () { editing = null; formOpen = false; load(); })
      .catch(function () { $("sessMsg").className = "form-status err"; $("sessMsg").textContent = "Couldn't save. Check your connection and that you're signed in with the academy account."; });
  }

  function formCount(form) {
    var n = {};
    form.elements.players.value.split(/[\n,]+/).concat(Array.prototype.slice.call(form.querySelectorAll("input[name=booked]:checked")).map(function (c) { return c.value; }))
      .forEach(function (x) { if (x.trim()) n[key(x)] = 1; });
    return Object.keys(n).length;
  }
  // Revenue = price per player x players, until you type your own amount.
  function autoFill(form, programChanged) {
    var f = form.elements, prog = f.program.value;
    if (programChanged) {
      [["capacity", "capacity"], ["cost", "costs"]].forEach(function (x) {
        var el = f[x[0]]; if (el.getAttribute("data-auto") !== "1") return;
        var v = dflt(x[1], prog); el.value = v == null ? "" : v;
      });
      $("bookedBox").innerHTML = editing ? "" : bookedBox(prog);
    }
    var price = dflt("prices", prog), n = formCount(form), hint = $("revHint");
    if (price == null) { hint.textContent = "(optional)"; return; }
    if (f.revenue.getAttribute("data-auto") === "1") f.revenue.value = Math.round(price * n * 100) / 100;
    hint.textContent = f.revenue.getAttribute("data-auto") === "1" ? "(auto: " + n + " × " + money(price) + ")" : "(you set this)";
  }
  function settingsPanel() {
    var st = data.settings, cell = function (kind, k, step) {
      var v = (st[kind] || {})[k];
      return '<input type="number" min="0" max="' + (kind === "capacity" ? 200 : 100000) + '" step="' + step + '" inputmode="decimal" data-set="' + kind + '" data-prog="' + k + '" value="' + esc(v == null ? "" : v) + '" aria-label="' + esc(SHORT[k] + " " + kind) + '">';
    };
    return '<form class="sess-form" id="setForm"><h2 style="margin:0;font-size:1.2rem">Default prices &amp; court costs</h2>' +
      '<p class="sub" style="margin:0;color:var(--muted);font-size:.88rem">Fill in what you usually charge and pay. New sessions start with these, and revenue is worked out as price per player × players. You can still change any number on a session.</p>' +
      '<div class="set-table"><div class="set-h"><span>Program</span><span>Price per player $</span><span>Court cost $</span><span>Spots</span></div>' +
      Object.keys(PROGRAM).map(function (k) { return '<div class="set-r"><span>' + esc(SHORT[k] || k) + "</span>" + cell("prices", k, "0.01") + cell("costs", k, "0.01") + cell("capacity", k, "1") + "</div>"; }).join("") + "</div>" +
      '<label>Usual venue <small>(optional)</small><input type="text" name="venue" maxlength="80" value="' + esc(st.venue || "") + '" placeholder="e.g. Pickleplex Downsview"></label>' +
      '<div class="ctas"><button class="btn" type="submit">Save defaults</button><button class="btn ghost" type="button" id="closeSet">Close</button></div><p class="form-status" id="setMsg" role="status"></p></form>';
  }
  function saveSettings(form) {
    var out = { prices: {}, costs: {}, capacity: {}, venue: form.elements.venue.value.trim().slice(0, 80), updatedAt: SERVER_TIME() }, bad = false;
    form.querySelectorAll("[data-set]").forEach(function (el) {
      if (el.value === "") return;
      var kind = el.getAttribute("data-set"), v = kind === "capacity" ? parseInt(el.value, 10) : Math.round(parseFloat(el.value) * 100) / 100;
      if (isNaN(v) || v < 0) bad = true; else out[kind][el.getAttribute("data-prog")] = v;
    });
    if (bad) { $("setMsg").className = "form-status err"; $("setMsg").textContent = "Numbers can't be negative."; return; }
    $("setMsg").className = "form-status"; $("setMsg").textContent = "Saving…";
    db.collection("academySettings").doc("defaults").set(out).then(function () { settingsOpen = false; load(); })
      .catch(function () { $("setMsg").className = "form-status err"; $("setMsg").textContent = "Couldn't save the defaults. Check your connection and refresh."; });
  }

  // ---------------------------------------------------------------- website lists
  var ROW = {
    bookings: function (d, id) {
      var bits = [mail(d.email)];
      if (d.phone) bits.push('<a href="tel:' + esc(d.phone) + '">' + esc(d.phone) + "</a>");
      if (d.level) bits.push(esc(LEVEL[d.level] || d.level));
      if (d.people) bits.push(esc(d.people));
      var cur = d.status || "new";
      return '<div class="top"><b>' + esc(d.name) + ' <span class="pill">' + esc(BOOK[d.kind] || d.kind) + "</span></b><span class=\"when\">" + esc(when(d)) + "</span></div>" +
        '<div class="meta">' + bits.join(" · ") + "</div>" +
        (d.times ? '<div class="meta">Free: ' + esc(d.times) + "</div>" : "") +
        (d.message ? '<div class="msg">' + esc(d.message) + "</div>" : "") +
        '<div class="acts"><span class="st" role="group" aria-label="Status">' + STATUS.map(function (s) {
          return '<button type="button" data-s="' + s[0] + '" data-bid="' + esc(id) + '" aria-pressed="' + (cur === s[0]) + '">' + s[1] + "</button>";
        }).join("") + "</span>";
    },
    signups: function (d) {
      return '<div class="top"><b>' + esc(d.email) + "</b><span class=\"when\">" + esc(when(d)) + "</span></div>" +
        '<div class="meta">' + (d.name ? esc(d.name) + " · " : "") + "from " + esc(d.source || d.page || "website") + "</div>" +
        "<div>" + (d.interests || []).map(function (i) { return '<span class="pill">' + esc(i) + "</span>"; }).join("") + '</div><div class="acts">';
    },
    enquiries: function (d) {
      return '<div class="top"><b>' + esc(d.name) + ' <span class="pill">' + esc(KIND[d.kind] || BOOK[d.kind] || d.kind) + "</span></b><span class=\"when\">" + esc(when(d)) + "</span></div>" +
        '<div class="meta">' + mail(d.email) +
        (d.organisation ? " · " + esc(d.organisation) : "") + (d.groupSize ? " · group of " + esc(d.groupSize) : "") + (d.dates ? " · " + esc(d.dates) : "") + "</div>" +
        '<div class="msg">' + esc(d.message) + '</div><div class="acts">';
    },
  };
  function setStatus(id, s) {
    var b = data.bookings.filter(function (x) { return x.id === id; })[0]; if (!b) return;
    var upd = { status: s, statusAt: SERVER_TIME() };
    if (s !== "new" && !b.d.repliedAt) upd.repliedAt = SERVER_TIME();
    db.collection("academyBookings").doc(id).update(upd).then(load).catch(function () { $("loadMsg").textContent = "Couldn't update that request."; });
  }

  // ---- Website visits: documents named YYYY-MM-DD_kind_page_what, each { n }.
  function sum(list, k) {
    var m = {};
    list.forEach(function (s) { var x = k(s); m[x] = (m[x] || 0) + s.n; });
    return Object.keys(m).map(function (x) { return [x, m[x]]; }).sort(function (a, b) { return b[1] - a[1]; });
  }
  var PAGE = function (p) { return p === "home" ? "Home" : p.replace(/-/g, " ").replace(/^./, function (c) { return c.toUpperCase(); }); };
  function renderStats() {
    var start = since(days);
    var list = data.stats.filter(function (s) { return s.day >= start; });
    var views = list.filter(function (s) { return s.kind === "view"; }), clicks = list.filter(function (s) { return s.kind === "click"; });
    var total = sumBy(views, function (s) { return s.n; });
    var books = sumBy(clicks.filter(function (s) { return /^submit-/.test(s.what) && s.what !== "submit-signup" && s.what !== "submit-enquiry"; }), function (s) { return s.n; });
    var dms = sumBy(clicks.filter(function (s) { return s.what === "instagram-dm"; }), function (s) { return s.n; });
    var box = function (t, rows, lab) { return '<div class="panel-box"><h2>' + t + "</h2>" + hbars(rows.slice(0, 15).map(function (r) { return [lab ? lab(r[0]) : r[0], r[1]]; })) + "</div>"; };
    $("panel").innerHTML =
      '<div class="range">' + [7, 30, 90].map(function (n) { return '<button type="button" class="btn sm' + (n === days ? "" : " ghost") + '" data-days="' + n + '" aria-pressed="' + (n === days) + '">' + n + " days</button>"; }).join("") + "</div>" +
      '<div class="kpis">' + kpi(total, "Page views") + kpi(books, "Booking requests sent") + kpi(dms, "Instagram message taps") + kpi(pct(books, total), "Views → booking request") + "</div>" +
      '<div class="cards2">' +
        box("Views by page", sum(views, function (s) { return s.page; }), PAGE) +
        box("Where visitors came from", sum(views, function (s) { return s.what; })) +
        box("Views by day", sum(views, function (s) { return s.day; }).sort(function (a, b) { return a[0] < b[0] ? 1 : -1; })) +
        box("Button taps", sum(clicks, function (s) { return s.what; })) +
      "</div>" +
      '<p class="how">Each browser counts once per page per day. No cookies, nothing personal. Add <code>?src=name</code> to links you share (e.g. <code>?src=flyer</code>) to see them under "Where visitors came from".</p>';
  }

  function render() {
    Object.keys(TABS).forEach(function (k) {
      $(TABS[k].btn).setAttribute("aria-selected", String(tab === k));
      if (TABS[k].n) $(TABS[k].n).textContent = "(" + data[k].length + ")";
    });
    var open = data.bookings.filter(function (b) { return !b.d.status || b.d.status === "new"; }).length;
    $("nBookings").textContent = "(" + data.bookings.length + (open ? " · " + open + " new" : "") + ")";
    $("csvBtn").hidden = !CSV[tab];
    if (tab === "dash") return renderDash();
    if (tab === "stats") return renderStats();
    if (tab === "sessions") return renderSessions();
    var list = data[tab];
    if (!list.length) { $("panel").innerHTML = '<p class="empty">Nothing yet.</p>'; return; }
    $("panel").innerHTML = '<div class="rows">' + list.map(function (r) { return '<div class="row">' + ROW[tab](r.d, r.id) + del(r) + "</div></div>"; }).join("") + "</div>";
  }

  function load() {
    $("loadMsg").textContent = "";
    var get = function (col) { return db.collection(col).orderBy("createdAt", "desc").limit(2000).get(); };
    var docs = function (q) { return q.docs.map(function (x) { return { id: x.id, d: x.data() }; }); };
    var stats = db.collection("academyStats").orderBy(firebase.firestore.FieldPath.documentId()).startAt(since(400)).limit(10000).get();
    var sessions = db.collection("academySessions").orderBy("date", "desc").limit(3000).get();
    var settings = db.collection("academySettings").get().catch(function () { return { docs: [] }; });
    Promise.all([get("academyBookings"), get("academySignups"), get("academyEnquiries"), stats, sessions, settings]).then(function (res) {
      var st = res[5].docs.filter(function (x) { return x.id === "defaults"; })[0];
      data.settings = st ? Object.assign({ prices: {}, costs: {}, capacity: {}, venue: "" }, st.data()) : { prices: {}, costs: {}, capacity: {}, venue: "" };
      data.bookings = docs(res[0]); data.signups = docs(res[1]); data.enquiries = docs(res[2]); data.sessions = docs(res[4]);
      data.stats = res[3].docs.map(function (x) {
        var m = x.id.match(/^(\d{4}-\d{2}-\d{2})_(view|click)_([a-z0-9-]+)_([a-z0-9-]+)$/);
        return m ? { day: m[1], kind: m[2], page: m[3], what: m[4], n: Number(x.data().n) || 0 } : null;
      }).filter(Boolean);
      render();
    }).catch(function (e) {
      $("loadMsg").textContent = e && e.code === "permission-denied"
        ? "This account can't see the dashboard. Sign in with the academy Google account."
        : "Couldn't load the dashboard. Check your connection and refresh.";
    });
  }

  var CSV = {
    sessions: [["Date", "Program", "Players", "Player names", "Spots", "Revenue", "Court cost", "Venue", "Notes"], function (d) {
      return [d.date, PROGRAM[d.program] || d.program, (d.players || []).length, (d.players || []).join("; "), d.capacity == null ? "" : d.capacity, d.revenue == null ? "" : d.revenue, d.cost == null ? "" : d.cost, d.venue || "", d.notes || ""];
    }],
    bookings: [["Session", "Name", "Email", "Phone", "Level", "People", "When free", "Message", "Status", "Sent"], function (d) {
      return [BOOK[d.kind] || d.kind, d.name, d.email, d.phone || "", LEVEL[d.level] || d.level || "", d.people || "", d.times || "", d.message || "", (STATUS.filter(function (s) { return s[0] === (d.status || "new"); })[0] || [])[1], when(d)];
    }],
    signups: [["Email", "First name", "Interests", "From", "Signed up"], function (d) {
      return [d.email, d.name || "", (d.interests || []).join("; "), d.source || "", when(d)];
    }],
    enquiries: [["Type", "Name", "Email", "Organization", "Group size", "Dates", "Message", "Sent"], function (d) {
      return [KIND[d.kind] || BOOK[d.kind] || d.kind, d.name, d.email, d.organisation || "", d.groupSize || "", d.dates || "", d.message, when(d)];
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
    var t;
    if ((t = e.target.closest("[data-period]"))) { period = t.getAttribute("data-period"); return render(); }
    if ((t = e.target.closest("[data-days]"))) { days = Number(t.getAttribute("data-days")); return render(); }
    if ((t = e.target.closest("[data-go]"))) { tab = t.getAttribute("data-go"); formOpen = true; editing = null; return render(); }
    if (e.target.closest("#newSess")) { formOpen = true; editing = null; settingsOpen = false; return render(); }
    if (e.target.closest("#openSet")) { settingsOpen = true; formOpen = false; return render(); }
    if (e.target.closest("#closeSet")) { settingsOpen = false; return render(); }
    if (e.target.closest("#cancelSess")) { formOpen = false; editing = null; return render(); }
    if ((t = e.target.closest("[data-edit]"))) { editing = data.sessions.filter(function (x) { return x.id === t.getAttribute("data-edit"); })[0] || null; formOpen = !!editing; render(); window.scrollTo(0, 0); return; }
    if ((t = e.target.closest("[data-add]"))) {
      var box = $("playersBox"), name = t.getAttribute("data-add");
      var have = box.value.split(/[\n,]+/).map(key);
      if (have.indexOf(key(name)) < 0) box.value = (box.value.trim() ? box.value.replace(/\s+$/, "") + "\n" : "") + name;
      autoFill($("sessForm"), false);
      return;
    }
    if ((t = e.target.closest("[data-s]"))) return setStatus(t.getAttribute("data-bid"), t.getAttribute("data-s"));
    var b = e.target.closest(".del");
    if (!b || !TABS[tab].col || !window.confirm("Delete this entry? This can't be undone.")) return;
    db.collection(TABS[tab].col).doc(b.getAttribute("data-id")).delete().then(load).catch(function () { $("loadMsg").textContent = "Couldn't delete that entry."; });
  });
  $("panel").addEventListener("submit", function (e) {
    if (e.target.id === "sessForm") { e.preventDefault(); saveSession(e.target); }
    if (e.target.id === "setForm") { e.preventDefault(); saveSettings(e.target); }
  });
  $("panel").addEventListener("input", function (e) {
    var form = e.target.form; if (!form || form.id !== "sessForm") return;
    if (["revenue", "capacity", "cost"].indexOf(e.target.name) >= 0) e.target.setAttribute("data-auto", e.target.value === "" ? "1" : "0");
    autoFill(form, false);
  });
  $("panel").addEventListener("change", function (e) {
    var form = e.target.form; if (!form || form.id !== "sessForm") return;
    autoFill(form, e.target.name === "program");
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
    $("userBox").innerHTML = user ? '<span class="muted" style="font-size:.88rem">' + esc(user.email) + '</span><button class="btn sm ghost" type="button" id="outBtn">Sign out</button><button class="btn sm ghost" type="button" id="lockBtn">Lock</button>' : "";
    if (user) $("lockBtn").addEventListener("click", function () { try { localStorage.removeItem("lpa-admin"); } catch (e) {} location.reload(); });
    if (user) { $("outBtn").addEventListener("click", function () { auth.signOut(); }); load(); }
  });
  }
})();
