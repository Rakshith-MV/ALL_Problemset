// The notebook's text editor: one block of text where every line is shown typeset except the one
// being edited, which is a plain textarea (with a typeset preview under it while it holds maths).
// The value is always the plain text with $maths$, so saving, printing and search are unchanged.
//
// A "unit" is one line; a formula that runs over a line break ($$ … $$ across lines) pulls the
// lines it covers into a single unit, the same way texToHtml (common.js) reads it.
//
//   var ed = LiveEditor.create(hostElement, { onChange: function (text) {}, placeholder: "…" });
//   ed.setValue(text)   ed.getValue()   ed.focus()   ed.setPlaceholder(text)

(function () {
  "use strict";

  var MP = window.MathPractice;
  var TYPE_GAP_MS = 700;          // typing pauses longer than this start a new undo step
  var MAX_STEPS = 200;
  var CACHE_MAX = 400;

  function parse(text) {
    var ends = [], i = -1;
    while ((i = text.indexOf("\n", i + 1)) >= 0) ends.push(i);
    ends.push(text.length);                                   // where each line stops (before its newline)
    var across = MP.mathSpans(text).filter(function (s) { return text.slice(s[0], s[1]).indexOf("\n") >= 0; });
    function insideFormula(pos) {
      return across.some(function (s) { return s[0] <= pos && pos < s[1]; });
    }
    var units = [], start = 0, line = 0;
    while (line < ends.length) {
      var end = ends[line];
      while (line < ends.length - 1 && insideFormula(end)) end = ends[++line];
      units.push({ start: start, end: end, text: text.slice(start, end) });
      start = end + 1;
      line++;
    }
    return units;
  }

  function unitAt(units, caret) {
    for (var i = 0; i < units.length; i++) if (caret <= units[i].end) return i;
    return units.length - 1;
  }

  // Where in a unit's source a click on its typeset text should put the caret.
  function caretFromClick(node, u, e) {
    var el = e.target.closest ? e.target.closest("[data-o]") : null;
    if (!el || !node.contains(el)) return u.text.length;
    if (el.dataset.e) return Number(el.dataset.e);            // a formula: just after it
    var o = Number(el.dataset.o), shown = el.textContent;
    if (u.text.substr(o, shown.length) !== shown) return o;   // **bold** or a line break changes the text: start of the piece
    var hit = null;
    if (document.caretPositionFromPoint) {
      var pos = document.caretPositionFromPoint(e.clientX, e.clientY);
      if (pos) hit = { node: pos.offsetNode, offset: pos.offset };
    } else if (document.caretRangeFromPoint) {
      var r = document.caretRangeFromPoint(e.clientX, e.clientY);
      if (r) hit = { node: r.startContainer, offset: r.startOffset };
    }
    if (hit && hit.node.nodeType === 3 && el.contains(hit.node)) return o + hit.offset;
    return o + shown.length;
  }

  function create(host, opts) {
    opts = opts || {};
    var text = "", units = parse(""), nodes = [], activeIdx = -1, ta = null;
    var placeholder = opts.placeholder || "";
    var building = false, previewTimer = null, cache = {}, cacheSize = 0;
    var steps = [{ text: "", caret: 0 }], at = 0, lastTyped = 0;       // undo history

    // ---------------------------------------------------------------- drawing

    function typeset(el, src) {
      if (cache[src] !== undefined) { el.innerHTML = cache[src]; return; }
      el.innerHTML = MP.texToHtml(src, true);
      MP.renderMath(el);
      if (!el.querySelector(".math:not([data-rendered])")) {   // KaTeX may still be loading
        if (cacheSize >= CACHE_MAX) { cache = {}; cacheSize = 0; }
        cache[src] = el.innerHTML;
        cacheSize++;
      }
    }

    function fit() {
      if (!ta || !ta.offsetParent) return;
      ta.style.height = "auto";
      ta.style.height = ta.scrollHeight + "px";
    }

    function showPreview() {
      var box = nodes[activeIdx] && nodes[activeIdx].querySelector(".nb-unit-preview");
      if (!box) return;
      var has = MP.mathSpans(ta.value).length > 0;
      box.hidden = !has;
      if (has) typeset(box, ta.value);
    }

    function renderedUnit(u) {
      var d = document.createElement("div");
      d.className = "nb-unit";
      if (u.text === "" && units.length === 1) {
        d.innerHTML = '<span class="nb-ph"></span>';
        d.firstChild.textContent = placeholder;
      } else if (u.text !== "") typeset(d, u.text);
      return d;
    }

    function activeUnit(u) {
      var d = document.createElement("div");
      d.className = "nb-unit nb-active";
      ta = document.createElement("textarea");
      ta.rows = 1;
      ta.setAttribute("aria-label", "Notes");
      ta.spellcheck = true;
      ta.value = u.text;
      if (units.length === 1 && u.text === "") ta.placeholder = placeholder;
      ta.addEventListener("input", onInput);
      ta.addEventListener("compositionend", function () { onInput({}); });
      ta.addEventListener("keydown", onKeyDown);
      var box = document.createElement("div");
      box.className = "nb-unit-preview statement";
      box.hidden = true;
      d.appendChild(ta);
      d.appendChild(box);
      return d;
    }

    // Redraw every line. With `caret` (an offset in the active unit) the textarea is focused there.
    function build(caret) {
      building = true;
      clearTimeout(previewTimer);
      ta = null;
      host.textContent = "";
      host.tabIndex = activeIdx < 0 ? 0 : -1;
      nodes = units.map(function (u, i) {
        var n = i === activeIdx ? activeUnit(u) : renderedUnit(u);
        host.appendChild(n);
        return n;
      });
      if (ta) {
        showPreview();
        if (caret !== undefined) {
          ta.focus();
          ta.setSelectionRange(caret, caret);
          if (ta.scrollIntoView) ta.scrollIntoView({ block: "nearest" });
        }
        fit();
      }
      building = false;
    }

    function activate(idx, caret) {
      activeIdx = idx;
      build(caret);
    }

    // ---------------------------------------------------------------- history

    function record(caret, newStep) {
      var now = Date.now();
      if (!newStep && at === steps.length - 1 && now - lastTyped < TYPE_GAP_MS) steps[at] = { text: text, caret: caret };
      else {
        steps.length = at + 1;
        steps.push({ text: text, caret: caret });
        if (steps.length > MAX_STEPS) steps.shift();
        at = steps.length - 1;
      }
      lastTyped = newStep ? 0 : now;
    }

    function restore(step) {
      text = step.text;
      units = parse(text);
      lastTyped = 0;
      var idx = unitAt(units, step.caret);
      activate(idx, step.caret - units[idx].start);
      if (opts.onChange) opts.onChange(text);
    }

    function undo() { if (at > 0) { at--; restore(steps[at]); } }
    function redo() { if (at < steps.length - 1) { at++; restore(steps[at]); } }

    // ---------------------------------------------------------------- editing

    function onInput(e) {
      var u = units[activeIdx];
      var caret = u.start + ta.selectionStart;
      var next = text.slice(0, u.start) + ta.value + text.slice(u.end);
      var parsed = parse(next);
      var same = parsed.length === units.length && parsed.every(function (p, i) {
        return p.text === (i === activeIdx ? ta.value : units[i].text);
      });
      text = next;
      units = parsed;
      if (opts.onChange) opts.onChange(text);
      if (same || e.isComposing) {
        if (same) record(caret, false);
        fit();
        clearTimeout(previewTimer);
        previewTimer = setTimeout(showPreview, 150);
        return;
      }
      // A line was split, joined or pasted over: the lines are different now.
      record(caret, true);
      var idx = unitAt(units, caret);
      activate(idx, caret - units[idx].start);
    }

    // Join unit i with the one after it (Backspace at the start of a line, Delete at the end).
    function join(i) {
      var junction = units[i].end;
      text = text.slice(0, junction) + text.slice(junction + 1);
      units = parse(text);
      record(junction, true);
      var idx = unitAt(units, junction);
      activate(idx, junction - units[idx].start);
      if (opts.onChange) opts.onChange(text);
    }

    function onKeyDown(e) {
      var k = e.key;
      if ((e.ctrlKey || e.metaKey) && !e.altKey && (k === "z" || k === "Z" || k === "y")) {
        e.preventDefault();
        if (k === "y" || e.shiftKey) redo(); else undo();
        return;
      }
      if (e.shiftKey || e.ctrlKey || e.metaKey || e.altKey || e.isComposing) return;
      var s = ta.selectionStart;
      if (s !== ta.selectionEnd) return;
      var atStart = s === 0, atEnd = s === ta.value.length, last = units.length - 1;
      if (atStart && activeIdx > 0 && (k === "ArrowUp" || k === "ArrowLeft")) {
        e.preventDefault();
        activate(activeIdx - 1, k === "ArrowLeft" ? units[activeIdx - 1].text.length : 0);
      } else if (atEnd && activeIdx < last && (k === "ArrowDown" || k === "ArrowRight")) {
        e.preventDefault();
        activate(activeIdx + 1, 0);
      } else if (k === "Backspace" && atStart && activeIdx > 0) {
        e.preventDefault();
        join(activeIdx - 1);
      } else if (k === "Delete" && atEnd && activeIdx < last) {
        e.preventDefault();
        join(activeIdx);
      }
    }

    // ---------------------------------------------------------------- focus and clicks

    // A typeset line takes the click itself (it isn't focusable), then becomes the textarea.
    host.addEventListener("mousedown", function (e) {
      if (e.button !== 0 || (e.target.closest && e.target.closest("textarea"))) return;
      var node = e.target.closest(".nb-unit");
      var idx = node ? nodes.indexOf(node) : units.length - 1;
      e.preventDefault();
      if (idx === activeIdx && ta) { ta.focus(); return; }
      activate(idx, node ? caretFromClick(node, units[idx], e) : units[idx].text.length);
    });

    // Tabbing in (host is focusable only while no line is being edited).
    host.addEventListener("focus", function (e) {
      if (e.target === host && activeIdx < 0) activate(units.length - 1, units[units.length - 1].text.length);
    });

    // Leaving the editor typesets the line that was being edited.
    host.addEventListener("focusout", function (e) {
      if (building || (e.relatedTarget && host.contains(e.relatedTarget))) return;
      setTimeout(function () {
        if (building || activeIdx < 0 || host.contains(document.activeElement)) return;
        activeIdx = -1;
        build();
      }, 0);
    });

    if (window.ResizeObserver) new ResizeObserver(fit).observe(host);

    build();

    return {
      setValue: function (value) {
        text = value || "";
        units = parse(text);
        steps = [{ text: text, caret: text.length }]; at = 0; lastTyped = 0;
        activeIdx = -1;
        build();
      },
      getValue: function () { return text; },
      focus: function () { activate(units.length - 1, units[units.length - 1].text.length); },
      setPlaceholder: function (p) {
        placeholder = p;
        if (units.length === 1 && units[0].text === "") build(activeIdx >= 0 ? 0 : undefined);
      },
    };
  }

  window.LiveEditor = { create: create };
})();
