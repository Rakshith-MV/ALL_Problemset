// Shared by every page: KaTeX rendering and small form behaviours.
// The server's `tex` filter (app/__init__.py) leaves maths in
// <span class="math" data-display="0|1"> for this script to typeset.

(function () {
  "use strict";

  function renderMath(root) {
    (root || document).querySelectorAll(".math:not([data-rendered])").forEach(function (el) {
      try {
        katex.render(el.textContent, el, {
          displayMode: el.dataset.display === "1", throwOnError: false, output: "html",
        });
      } catch (e) {
        el.classList.add("katex-error");
      }
      el.dataset.rendered = "1";
    });
  }

  // Client-side twin of the server's `tex` filter, for the live preview on Review.
  var MATH_RE = /\$\$([\s\S]+?)\$\$|\$([^$]+?)\$/g;
  function escapeHtml(s) {
    return s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }
  function textHtml(s) {
    return escapeHtml(s).replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>").replace(/\n/g, "<br>");
  }
  function texToHtml(src) {
    var out = [], last = 0, m;
    MATH_RE.lastIndex = 0;
    while ((m = MATH_RE.exec(src || ""))) {
      out.push(textHtml(src.slice(last, m.index)));
      var display = m[1] !== undefined;
      out.push('<span class="math" data-display="' + (display ? 1 : 0) + '">' +
               escapeHtml(display ? m[1] : m[2]) + "</span>");
      last = m.index + m[0].length;
    }
    out.push(textHtml((src || "").slice(last)));
    return out.join("");
  }

  window.MathPractice = { renderMath: renderMath, texToHtml: texToHtml };

  document.addEventListener("DOMContentLoaded", function () {
    renderMath(document);

    // Account and subject menus (base.html): close on a click elsewhere, or on Escape.
    document.querySelectorAll("details.user-menu, details.subject-menu").forEach(function (menu) {
      document.addEventListener("click", function (e) { if (!menu.contains(e.target)) menu.open = false; });
      menu.addEventListener("keydown", function (e) {
        if (e.key === "Escape") { menu.open = false; menu.querySelector("summary").focus(); }
      });
    });

    // Filters and selects that apply as soon as they change.
    document.querySelectorAll("[data-autosubmit]").forEach(function (el) {
      el.addEventListener("change", function () { el.form.submit(); });
    });

    // Checklist dropdowns: tick several, and the page reloads once the dropdown is closed
    // (click elsewhere, Escape, or click its button again).
    var multis = document.querySelectorAll("details[data-multi-filter]");
    multis.forEach(function (box) {
      var summary = box.querySelector("summary"), dirty = false;
      box.addEventListener("change", function () {
        dirty = true;
        var n = box.querySelectorAll("input:checked").length;
        summary.textContent = n ? n + " selected" : box.dataset.any;
      });
      box.addEventListener("toggle", function () {
        if (box.open) {
          multis.forEach(function (o) { if (o !== box) o.open = false; });
          // On a narrow screen a dropdown in the right-hand column would run off the edge: open it leftwards.
          var panel = box.querySelector(".multi-panel");
          panel.classList.remove("align-right");
          if (panel.getBoundingClientRect().right > document.documentElement.clientWidth - 8) panel.classList.add("align-right");
        } else if (dirty) box.closest("form").submit();
      });
      box.addEventListener("keydown", function (e) {
        if (e.key === "Escape") { box.open = false; summary.focus(); }
      });
    });
    document.addEventListener("click", function (e) {
      multis.forEach(function (box) { if (box.open && !box.contains(e.target)) box.open = false; });
    });

    // Buttons that need a confirmation first (e.g. starting a timed mock).
    document.querySelectorAll("form[data-confirm]").forEach(function (form) {
      form.addEventListener("submit", function (e) {
        if (!window.confirm(form.dataset.confirm)) e.preventDefault();
      });
    });

    // "Show hint" on Solve.
    document.querySelectorAll("[data-reveal]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var target = document.getElementById(btn.dataset.reveal);
        if (target) { target.hidden = false; renderMath(target); }
        btn.hidden = true;
      });
    });

    // Enable "Check answer" only once something is chosen.
    document.querySelectorAll("form[data-answer-form]").forEach(function (form) {
      var button = form.querySelector("button[type=submit]");
      function update() {
        var picked = form.querySelector("input[name=choice]:checked");
        var nat = form.querySelector("input[name=value]");
        button.disabled = !(picked || (nat && nat.value.trim() !== ""));
      }
      form.addEventListener("input", update);
      form.addEventListener("change", update);
      update();
    });
  });
})();
