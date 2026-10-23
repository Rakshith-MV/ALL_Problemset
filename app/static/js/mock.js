// The timed exam (templates/mock_session.html). Answers, flags and time per
// question autosave to the server, so a refresh or a closed tab resumes where
// the student left off. The clock is the server's deadline; at zero the
// attempt submits itself.

(function () {
  "use strict";

  var S = JSON.parse(document.getElementById("mock-state").textContent);
  var order = S.order;
  var responses = S.responses || {};
  var flags = S.flags || {};
  var times = S.times || {};
  var visited = new Set(Object.keys(responses).concat(Object.keys(times)));
  var clockOffset = S.now * 1000 - Date.now();
  var idx = 0, dirty = false, submitting = false, saveTimer = null;

  var $ = function (id) { return document.getElementById(id); };
  var sections = {};
  document.querySelectorAll(".exam-question").forEach(function (el) { sections[el.dataset.pid] = el; });
  var palette = {};
  document.querySelectorAll(".palette-grid .pal").forEach(function (el) { palette[el.dataset.pid] = el; });

  function answered(r) { return r !== undefined && r !== null && !(Array.isArray(r) && r.length === 0); }

  function readResponse(pid) {
    var el = sections[pid];
    if (S.types[pid] === "NAT") {
      var v = el.querySelector("input[type=number]").value.trim();
      return v === "" || isNaN(Number(v)) ? null : [Number(v)];
    }
    if (S.types[pid] === "SA") {
      var t = el.querySelector("input[type=text]").value.trim();
      return t === "" ? null : [t];
    }
    var picked = Array.prototype.map.call(el.querySelectorAll("input:checked"),
      function (i) { return Number(i.value); }).sort(function (a, b) { return a - b; });
    return picked.length ? picked : null;
  }

  function clearInputs(pid) {
    sections[pid].querySelectorAll("input").forEach(function (i) {
      if (i.type === "number" || i.type === "text") i.value = ""; else i.checked = false;
    });
  }

  function formatDuration(sec) {
    sec = Math.max(0, Math.round(sec));
    var h = Math.floor(sec / 3600), m = Math.floor((sec % 3600) / 60), s = sec % 60;
    var mm = String(m).padStart(2, "0"), ss = String(s).padStart(2, "0");
    return h ? h + ":" + mm + ":" + ss : m + ":" + ss;
  }

  function refreshPalette() {
    var done = 0, marked = 0;
    order.forEach(function (pid) {
      var isDone = answered(responses[pid]);
      done += isDone ? 1 : 0;
      marked += flags[pid] ? 1 : 0;
      var b = palette[pid];
      b.className = "pal " + (isDone ? "done" : visited.has(pid) ? "seen" : "new") +
        (flags[pid] ? " flag" : "") + (pid === order[idx] ? " current" : "");
      b.setAttribute("aria-current", pid === order[idx] ? "true" : "false");
    });
    $("progress").textContent = done + " answered · " + marked + " marked · " + (order.length - done) + " left";
    $("btn-clear").disabled = !answered(responses[order[idx]]);
    $("btn-flag").textContent = (flags[order[idx]] ? "Unmark" : "Mark for review") + " & next";
    return { done: done, marked: marked };
  }

  function show(i) {
    idx = Math.max(0, Math.min(order.length - 1, i));
    var pid = order[idx];
    Object.keys(sections).forEach(function (k) { sections[k].hidden = k !== pid; });
    visited.add(pid);
    $("btn-prev").disabled = idx === 0;
    $("btn-next").disabled = idx === order.length - 1;
    refreshPalette();
    window.scrollTo({ top: 0 });
  }

  function setSaveState(s) {
    var el = $("save-state");
    el.className = "save-state " + s;
    el.textContent = s === "saved" ? "Saved" : s === "saving" ? "Saving…" : "Offline – retrying";
  }

  function payload() { return JSON.stringify({ responses: responses, times: times, flags: flags }); }

  function save() {
    if (submitting) return;
    setSaveState("saving");
    fetch(S.saveUrl, { method: "POST", headers: { "Content-Type": "application/json" }, body: payload() })
      .then(function (res) {
        if (res.status === 409) { window.location = S.resultUrl; return; }
        if (!res.ok) throw new Error(res.status);
        dirty = false;
        setSaveState("saved");
      })
      .catch(function () { setSaveState("offline"); });
  }

  function saveSoon() {
    dirty = true;
    clearTimeout(saveTimer);
    saveTimer = setTimeout(save, 800);
  }

  function submit() {
    if (submitting) return;
    submitting = true;
    fetch(S.submitUrl, { method: "POST", headers: { "Content-Type": "application/json" }, body: payload() })
      .then(function (res) { return res.json(); })
      .then(function (data) { window.location = data.result_url || S.resultUrl; })
      .catch(function () {
        // The server scores whatever it last saved once the deadline passes.
        submitting = false;
        setSaveState("offline");
      });
  }

  // Answers
  order.forEach(function (pid) {
    sections[pid].addEventListener("input", function () {
      responses[pid] = readResponse(pid);
      refreshPalette();
      saveSoon();
    });
  });

  // Buttons
  $("btn-prev").addEventListener("click", function () { show(idx - 1); });
  $("btn-next").addEventListener("click", function () { show(idx + 1); });
  $("btn-clear").addEventListener("click", function () {
    var pid = order[idx];
    clearInputs(pid);
    responses[pid] = null;
    refreshPalette();
    saveSoon();
  });
  $("btn-flag").addEventListener("click", function () {
    var pid = order[idx];
    flags[pid] = !flags[pid];
    saveSoon();
    show(idx + 1);
    refreshPalette();
  });
  Object.keys(palette).forEach(function (pid) {
    palette[pid].addEventListener("click", function () { show(order.indexOf(pid)); });
  });

  // Submit dialog
  $("btn-submit").addEventListener("click", function () {
    var c = refreshPalette();
    $("submit-summary").textContent = "You have answered " + c.done + " of " + order.length + " questions" +
      (c.marked ? ", and " + c.marked + " are marked for review" : "") +
      ". You can't change answers after submitting.";
    $("submit-modal").hidden = false;
    $("btn-keep").focus();
  });
  $("btn-keep").addEventListener("click", function () { $("submit-modal").hidden = true; });
  $("btn-submit-now").addEventListener("click", submit);
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") $("submit-modal").hidden = true;
  });

  // Clock: tick every second, charge the time to the question on screen.
  function tick() {
    var left = S.deadline - (Date.now() + clockOffset) / 1000;
    var timer = $("timer");
    timer.textContent = formatDuration(left);
    timer.classList.toggle("low", left < 300);
    timer.setAttribute("aria-live", left < 300 ? "assertive" : "off");
    if (document.visibilityState === "visible") {
      var pid = order[idx];
      times[pid] = (times[pid] || 0) + 1;
      dirty = true;
    }
    if (left <= 0) submit();
  }
  tick();
  setInterval(tick, 1000);
  setInterval(function () { if (dirty) save(); }, 20000);

  show(0);
})();
