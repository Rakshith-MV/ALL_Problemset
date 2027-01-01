// Bookmarks on Solve (star button + note) and on the Bookmarks screen (edit note, remove).
// Talks to app/bookmarks.py: PUT /bookmarks/api/<pid> {note?} and DELETE /bookmarks/api/<pid>.
// Notes autosave a moment after typing stops; requests for one problem run in order.

(function () {
  "use strict";

  var SAVE_DELAY_MS = 700;

  function request(url, method, body) {
    return fetch(url, {
      method: method,
      headers: body === undefined ? {} : { "Content-Type": "application/json" },
      body: body === undefined ? undefined : JSON.stringify(body),
      credentials: "same-origin",
    }).then(function (resp) {
      return resp.json().catch(function () { return {}; }).then(function (data) {
        if (!resp.ok) throw new Error(data.error || "Couldn't save the bookmark.");
        return data;
      });
    });
  }

  // One per bookmarked problem on the page: a note box that saves itself.
  function NoteBox(form) {
    var self = this;
    this.url = form.dataset.url;
    this.field = form.querySelector("textarea");
    this.status = form.querySelector(".save-state");
    this.timer = null;
    this.queue = Promise.resolve();
    this.last = this.field.value;

    this.field.addEventListener("input", function () {
      self.show("");
      clearTimeout(self.timer);
      self.timer = setTimeout(function () { self.flush(); }, SAVE_DELAY_MS);
    });
    this.field.addEventListener("blur", function () { self.flush(); });
    form.addEventListener("submit", function (e) { e.preventDefault(); self.flush(); });
  }

  NoteBox.prototype.show = function (text, isError) {
    this.status.textContent = text;
    this.status.classList.toggle("offline", !!isError);
  };

  NoteBox.prototype.flush = function () {
    var self = this;
    clearTimeout(this.timer);
    var note = this.field.value;
    if (note === this.last) return this.queue;
    this.show("Saving…");
    this.queue = this.queue.then(function () {
      return request(self.url, "PUT", { note: note }).then(function (data) {
        self.last = data.note;
        if (self.field.value === note) self.show("Saved");
      });
    }).catch(function (err) { self.show(err.message, true); });
    return this.queue;
  };

  // Drop anything unsaved (the bookmark is being removed).
  NoteBox.prototype.cancel = function () {
    clearTimeout(this.timer);
    this.last = this.field.value;
  };

  var boxes = new Map();
  document.querySelectorAll("form[data-bm-note]").forEach(function (form) {
    boxes.set(form, new NoteBox(form));
  });

  // Solve page: the star button turns the bookmark (and its note box) on and off.
  var toggle = document.getElementById("bm-toggle");
  var panel = document.getElementById("bm-panel");
  if (toggle && panel) {
    var box = boxes.get(panel.querySelector("form[data-bm-note]"));
    var label = toggle.querySelector(".bm-label");

    var render = function (on) {
      toggle.setAttribute("aria-pressed", on ? "true" : "false");
      toggle.classList.toggle("on", on);
      label.textContent = on ? "Bookmarked" : "Bookmark";
      panel.hidden = !on;
    };

    toggle.addEventListener("click", function () {
      var on = toggle.getAttribute("aria-pressed") !== "true";
      if (!on && box.field.value.trim() &&
          !window.confirm("Remove this bookmark and its note?")) return;
      toggle.disabled = true;
      box.cancel();
      box.queue.then(function () {
        return request(toggle.dataset.url, on ? "PUT" : "DELETE");
      }).then(function (data) {
        render(data.bookmarked);
        if (!data.bookmarked) { box.field.value = ""; box.last = ""; box.show(""); }
        else box.field.focus();
      }).catch(function (err) {
        window.alert(err.message);
      }).then(function () { toggle.disabled = false; });
    });
  }

  // Bookmarks screen: filter rows by exam, topic, type and words in the note.
  var filterBar = document.getElementById("bm-filters");
  function applyFilters() {
    if (!filterBar) return;
    var want = {};
    filterBar.querySelectorAll("[data-bm-filter]").forEach(function (el) {
      want[el.dataset.bmFilter] = el.value.trim().toLowerCase();
    });
    var shown = 0, rows = document.querySelectorAll(".bm-item");
    rows.forEach(function (row) {
      var ok = ["exam", "type"].every(function (k) {
        return !want[k] || row.dataset[k].toLowerCase() === want[k];
      });
      if (ok && want.topic) ok = row.dataset.topic.toLowerCase().indexOf("|" + want.topic + "|") !== -1;
      if (ok && want.q) {
        var ta = row.querySelector("textarea");
        ok = (ta ? ta.value : "").toLowerCase().indexOf(want.q) !== -1;
      }
      row.hidden = !ok;
      if (ok) shown++;
    });
    var active = Object.keys(want).some(function (k) { return want[k]; });
    document.getElementById("bm-clear").hidden = !active;
    document.getElementById("bm-nomatch").hidden = shown > 0 || !rows.length;
    var count = document.getElementById("bm-count");
    if (count) count.textContent = active ? shown + " of " + rows.length : rows.length;
  }
  if (filterBar) {
    filterBar.addEventListener("input", applyFilters);
    document.getElementById("bm-clear").addEventListener("click", function () {
      filterBar.querySelectorAll("[data-bm-filter]").forEach(function (el) { el.value = ""; });
      applyFilters();
    });
  }

  // Bookmarks screen: remove a bookmark and its row.
  document.querySelectorAll("[data-bm-remove]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var row = btn.closest(".bm-item");
      var form = row.querySelector("form[data-bm-note]");
      var box = boxes.get(form);
      if (box.field.value.trim() && !window.confirm("Remove this bookmark and its note?")) return;
      btn.disabled = true;
      box.cancel();
      box.queue.then(function () { return request(btn.dataset.url, "DELETE"); }).then(function () {
        var list = row.parentNode;
        row.remove();
        if (!list.children.length) {
          var empty = document.getElementById("bm-empty");
          if (empty) empty.hidden = false;
          list.remove();
        }
        var count = document.getElementById("bm-count");
        applyFilters();
        if (count && !filterBar) count.textContent = document.querySelectorAll(".bm-item").length;
      }).catch(function (err) {
        btn.disabled = false;
        window.alert(err.message);
      });
    });
  });
})();
