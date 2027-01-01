// Keyboard shortcuts on Solve (templates/solve.html) and the mock exam (templates/mock_session.html).
// Each one presses a button already on the page, so it does exactly what a click would. They stay
// out of the way while typing (text boxes, the notebook) and never take Ctrl/Alt/Cmd combinations.
// "?" lists the ones this page has.

(function () {
  "use strict";

  var $ = function (id) { return document.getElementById(id); };
  var mock = !!$("mock-state");
  if (!mock && !$("solve-layout")) return;

  function press(el) { if (el && !el.disabled) { el.click(); return true; } return false; }
  function follow(a) { if (a && a.href) { window.location = a.href; return true; } return false; }

  // The question on screen: the visible exam section, or the answer form on Solve.
  function question() {
    if (mock) return document.querySelector(".exam-question:not([hidden])");
    return document.querySelector("form[data-answer-form]");
  }

  function pickOption(n) {
    var q = question();
    var inputs = q ? q.querySelectorAll(".options input") : [];
    return press(inputs[n]);              // click(): ticks it and fires the same events as a click would
  }

  function clearAnswer() {
    if (mock) return press($("btn-clear"));
    var q = question();
    if (!q) return false;
    q.querySelectorAll(".options input, .nat input").forEach(function (i) {
      if (i.type === "radio" || i.type === "checkbox") i.checked = false; else i.value = "";
    });
    q.dispatchEvent(new Event("input", { bubbles: true }));       // so "Check answer" greys out again
    return true;
  }

  var notebook = function () { return window.MathNotebook; };

  var keys = mock ? [
    { keys: ["←", "→"], label: "Previous / next question" },
    { keys: ["1", "–", "4"], label: "Choose option (a)–(d); on multiple-select, tick or untick it" },
    { keys: ["M"], label: "Mark (or unmark) for review and go to the next question" },
    { keys: ["C"], label: "Clear the answer" },
    { keys: ["?"], label: "Show these shortcuts" },
  ] : [
    { keys: ["←", "→"], label: "Previous / next problem" },
    { keys: ["1", "–", "4"], label: "Choose option (a)–(d); on multiple-select, tick or untick it" },
    { keys: ["C"], label: "Clear the answer" },
    { keys: ["B"], label: "Bookmark the problem (or remove the bookmark)" },
    { keys: ["N"], label: "Open or close the notebook" },
    { keys: ["P"], label: "New notebook page" },
    { keys: ["?"], label: "Show these shortcuts" },
  ];

  function run(k) {
    switch (k) {
      case "ArrowLeft": return mock ? press($("btn-prev")) : follow($("solve-prev"));
      case "ArrowRight": return mock ? press($("btn-next")) : follow($("solve-next"));
      case "1": case "2": case "3": case "4": return pickOption(Number(k) - 1);
      case "c": return clearAnswer();
      case "m": return mock && press($("btn-flag"));
      case "b": return !mock && press($("bm-toggle"));
      case "n": return !mock && !!notebook() && (notebook().toggle(), true);
      case "p": return !mock && !!(notebook() && notebook().newPage) && (notebook().newPage(), true);
      case "?": openHelp(); return true;
    }
    return false;
  }

  // ------------------------------------------------------------ help

  var help = null, returnTo = null;
  function openHelp() {
    if (!help) {
      help = document.createElement("div");
      help.className = "modal-backdrop";
      help.setAttribute("role", "dialog");
      help.setAttribute("aria-modal", "true");
      help.setAttribute("aria-labelledby", "shortcuts-title");
      var rows = keys.map(function (s) {
        var ks = s.keys.map(function (k) { return k === "–" ? "–" : "<kbd>" + k + "</kbd>"; }).join(" ");
        return "<dt>" + ks + "</dt><dd>" + s.label + "</dd>";
      }).join("");
      help.innerHTML = '<div class="modal shortcuts"><h2 id="shortcuts-title">Keyboard shortcuts</h2>' +
        '<dl class="shortcut-list">' + rows + "</dl>" +
        '<p class="muted small">They don\'t work while you\'re typing in a box or the notebook. Press Esc to leave it first.</p>' +
        '<div class="actions"><button type="button" class="secondary">Close</button></div></div>';
      help.querySelector("button").addEventListener("click", closeHelp);
      help.addEventListener("click", function (e) { if (e.target === help) closeHelp(); });
      document.body.appendChild(help);
    }
    returnTo = document.activeElement;
    help.hidden = false;
    help.querySelector("button").focus();
  }
  function closeHelp() {
    help.hidden = true;
    if (returnTo && returnTo.focus) returnTo.focus();
  }

  // ------------------------------------------------------------ listening

  function typing(el) {
    if (!el) return false;
    if (el.isContentEditable || /^(TEXTAREA|SELECT)$/.test(el.tagName)) return true;
    return el.tagName === "INPUT" && !/^(radio|checkbox|button|submit|reset)$/.test(el.type);
  }
  function dialogOpen() {
    var sub = $("submit-modal");
    return (sub && !sub.hidden) || document.body.classList.contains("nb-fullscreen");
  }

  document.addEventListener("keydown", function (e) {
    if (help && !help.hidden) {
      if (e.key === "Escape" || e.key === "?") { e.preventDefault(); closeHelp(); }
      return;
    }
    if (e.defaultPrevented || e.ctrlKey || e.metaKey || e.altKey || e.repeat) return;
    // Esc leaves a text box (the answer, a bookmark note, the notebook), so the keys work again.
    if (e.key === "Escape" && typing(e.target) && e.target.tagName !== "SELECT") { e.target.blur(); return; }
    if (typing(e.target) || dialogOpen()) return;
    var t = e.target;
    if (t && t.closest && t.closest("#notebook")) return;       // the sketch pad has keys of its own
    var k = e.key.length === 1 ? e.key.toLowerCase() : e.key;
    // On an option, ← → would move the choice to the next option; here they move to the next question.
    if (run(k)) e.preventDefault();
  });

  document.querySelectorAll("[data-shortcuts]").forEach(function (b) { b.addEventListener("click", openHelp); });

  // Hover titles say which key does what.
  function hint(el, key) { if (el && el.title.indexOf("(" + key + ")") < 0) el.title = (el.title || el.textContent.trim()) + " (" + key + ")"; }
  if (mock) {
    hint($("btn-prev"), "←"); hint($("btn-next"), "→"); hint($("btn-flag"), "M"); hint($("btn-clear"), "C");
  } else {
    hint($("solve-prev"), "←"); hint($("solve-next"), "→"); hint($("bm-toggle"), "B"); hint($("nb-toggle"), "N");
  }
})();
