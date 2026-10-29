// Home page: the quotes drift around and bounce off the edges, the Solve button and each other.
// A handful are shown, with plenty of room to move; hovering one holds it still so it can be read.
// With reduced motion they are only scattered, not moved.

(function () {
  "use strict";

  var field = document.getElementById("quote-field");
  if (!field) return;
  var still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var GAP = 48;               // kept clear around the button
  var COVER = 0.22;           // the quotes may cover this share of the field
  var MAX = 6;                // and never more than this many

  field.classList.add("floating");
  var cards = Array.prototype.slice.call(field.querySelectorAll(".quote"));
  for (var i = cards.length - 1; i > 0; i--) {          // shuffle: a different few each visit
    var j = Math.floor(Math.random() * (i + 1)), t = cards[i];
    cards[i] = cards[j]; cards[j] = t;
  }

  var W, H, button;
  function measure() {
    W = field.clientWidth; H = field.clientHeight;
    var f = field.getBoundingClientRect(), b = field.querySelector(".solve-button").getBoundingClientRect();
    button = { x: b.left - f.left - GAP, y: b.top - f.top - GAP, w: b.width + 2 * GAP, h: b.height + 2 * GAP };
  }
  measure();

  function overlaps(a, b) {
    return a.x < b.x + b.w && b.x < a.x + a.w && a.y < b.y + b.h && b.y < a.y + a.h;
  }

  // Place each card on a free spot; the rest stay hidden.
  var items = [], covered = 0;
  cards.forEach(function (el) {
    var w = el.offsetWidth, h = el.offsetHeight;
    var fits = items.length < 2 || (items.length < MAX && covered + w * h <= W * H * COVER);
    for (var tries = 0; fits && tries < 60; tries++) {
      var it = { el: el, x: Math.random() * Math.max(W - w, 0), y: Math.random() * Math.max(H - h, 0), w: w, h: h };
      var padded = { x: it.x - GAP, y: it.y - GAP, w: w + 2 * GAP, h: h + 2 * GAP };
      if (overlaps(padded, button) || items.some(function (o) { return overlaps(padded, o); })) continue;
      var angle = Math.random() * 2 * Math.PI, speed = 12 + Math.random() * 12;      // px per second
      it.vx = Math.cos(angle) * speed; it.vy = Math.sin(angle) * speed;
      items.push(it); covered += w * h;
      el.addEventListener("mouseenter", function () { it.held = true; });
      el.addEventListener("mouseleave", function () { it.held = false; });
      return;
    }
    el.hidden = true;
  });

  function draw(it) { it.el.style.transform = "translate(" + it.x + "px," + it.y + "px)"; }
  items.forEach(function (it) { draw(it); it.el.classList.add("placed"); });
  if (still) return;

  // Push a out of b along the shallower axis. A fixed b (the button, a held card) just turns a
  // away; two moving cards trade their speeds along that axis, like equal balls.
  function collide(a, b, fixed) {
    var dx = (a.x + a.w / 2) - (b.x + b.w / 2), dy = (a.y + a.h / 2) - (b.y + b.h / 2);
    var ox = (a.w + b.w) / 2 - Math.abs(dx), oy = (a.h + b.h) / 2 - Math.abs(dy);
    if (ox <= 0 || oy <= 0) return;
    var ax = ox < oy ? "x" : "y", v = "v" + ax, push = ax === "x" ? ox : oy;
    var s = (ax === "x" ? dx : dy) < 0 ? -1 : 1, t;
    if (fixed) {
      a[ax] += s * push;
      a[v] = s * Math.abs(a[v]);
    } else {
      a[ax] += s * push / 2; b[ax] -= s * push / 2;
      if ((a[v] - b[v]) * s < 0) { t = a[v]; a[v] = b[v]; b[v] = t; }
    }
  }

  function walls(it) {
    if (it.x < 0) { it.x = 0; it.vx = Math.abs(it.vx); }
    if (it.x + it.w > W) { it.x = Math.max(W - it.w, 0); it.vx = -Math.abs(it.vx); }
    if (it.y < 0) { it.y = 0; it.vy = Math.abs(it.vy); }
    if (it.y + it.h > H) { it.y = Math.max(H - it.h, 0); it.vy = -Math.abs(it.vy); }
  }

  var last = null;
  function step(now) {
    var dt = last === null ? 0 : Math.min((now - last) / 1000, 0.05);     // no leap after a hidden tab
    last = now;
    items.forEach(function (it) {
      if (!it.held) { it.x += it.vx * dt; it.y += it.vy * dt; }
    });
    for (var a = 0; a < items.length; a++) {
      var A = items[a];
      if (A.held) continue;
      collide(A, button, true);
      for (var b = 0; b < items.length; b++) {
        if (b !== a && (b > a || items[b].held)) collide(A, items[b], items[b].held);
      }
      walls(A);
    }
    items.forEach(draw);
    requestAnimationFrame(step);
  }
  requestAnimationFrame(step);

  window.addEventListener("resize", function () {
    measure();
    items.forEach(function (it) {
      it.w = it.el.offsetWidth; it.h = it.el.offsetHeight;
      walls(it);
    });
  });
})();
