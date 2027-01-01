// The per-question timer on Solve (opt-in under Settings, logged-in students only).
// It starts when the question opens, pauses while the tab is hidden, stops when the
// answer is submitted and sends the seconds along in the form's hidden "elapsed" field.
// Once a time limit is passed the clock blinks (a steady red if reduced motion is asked for).

(function () {
  "use strict";

  var box = document.getElementById("q-timer");
  var text = document.getElementById("q-timer-text");
  var field = document.getElementById("q-elapsed");
  if (!field) return;

  var limit = box ? Number(box.dataset.limit) || 0 : 0;
  var active = 0;                   // milliseconds on the question so far, excluding hidden time
  var since = document.hidden ? null : Date.now();
  var stopped = false;

  function elapsedMs() { return active + (since === null ? 0 : Date.now() - since); }

  function format(sec) {
    var h = Math.floor(sec / 3600), m = Math.floor((sec % 3600) / 60), s = sec % 60;
    return (h ? h + ":" + String(m).padStart(2, "0") : m) + ":" + String(s).padStart(2, "0");
  }

  function tick() {
    if (stopped || !box || !text) return;
    var sec = Math.floor(elapsedMs() / 1000);
    text.textContent = format(sec);
    box.classList.toggle("over", limit > 0 && sec >= limit);
  }

  document.addEventListener("visibilitychange", function () {
    if (stopped) return;
    if (document.hidden) { active = elapsedMs(); since = null; }
    else since = Date.now();
    tick();
  });

  var form = document.querySelector("form[data-answer-form]");
  if (form) {
    form.addEventListener("submit", function () {
      if (field) field.value = (elapsedMs() / 1000).toFixed(1);
      stopped = true;
      active = elapsedMs(); since = null;
    });
  }

  tick();
  setInterval(tick, 500);
})();
