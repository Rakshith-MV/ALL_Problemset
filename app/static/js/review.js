// Review editor (templates/review.html): type switching, option rows, topic
// chips, change tracking and the live student-view preview.

(function () {
  "use strict";

  var form = document.getElementById("editor-form");
  if (!form) return;
  var LETTERS = "abcdefgh";
  var MP = window.MathPractice;
  var $ = function (id) { return document.getElementById(id); };
  var typeSelect = form.elements["type"];
  var optionList = $("option-list");

  function currentType() { return typeSelect.value; }

  // ------------------------------------------------------------ type switching
  function applyType() {
    var t = currentType();
    $("choice-fields").hidden = !(t === "MCQ" || t === "MSQ");
    $("tf-fields").hidden = t !== "TF";
    $("nat-fields").hidden = t !== "NAT";
    $("sa-fields").hidden = t !== "SA";
    $("options-legend").textContent = "Options — tick the correct " + (t === "MSQ" ? "ones" : "one");
    var firstChecked = false;
    optionList.querySelectorAll("input[name=correct]").forEach(function (box) {
      box.type = t === "MSQ" ? "checkbox" : "radio";
      if (t === "MCQ" && box.checked) {
        if (firstChecked) box.checked = false;
        firstChecked = true;
      }
    });
  }

  // ------------------------------------------------------------ option rows
  function renumber() {
    var rows = optionList.querySelectorAll(".option-edit");
    rows.forEach(function (row, i) {
      row.querySelector(".option-letter").textContent = LETTERS[i];
      row.querySelector("input[name=correct]").value = String(i);
      row.querySelector("input[name=correct]").setAttribute("aria-label", "Option " + LETTERS[i] + " is correct");
      row.querySelector("input[name=option]").setAttribute("aria-label", "Option " + LETTERS[i]);
      row.querySelector("[data-remove]").disabled = rows.length <= 2;
    });
    $("add-option").hidden = rows.length >= 8;
  }

  optionList.addEventListener("click", function (e) {
    var btn = e.target.closest("[data-remove]");
    if (!btn || btn.disabled) return;
    btn.closest(".option-edit").remove();
    renumber();
    changed();
  });

  $("add-option").addEventListener("click", function () {
    var row = $("option-template").content.firstElementChild.cloneNode(true);
    row.querySelector("input[name=correct]").type = currentType() === "MSQ" ? "checkbox" : "radio";
    optionList.appendChild(row);
    renumber();
    row.querySelector("input[name=option]").focus();
    changed();
  });

  // ------------------------------------------------------------ topic chips
  var chips = $("topic-chips");
  $("add-topic").addEventListener("change", function (e) {
    var sel = e.target, id = sel.value;
    if (!id || chips.querySelector('input[value="' + CSS.escape(id) + '"]')) { sel.value = ""; return; }
    var label = sel.options[sel.selectedIndex].textContent;
    var chip = document.createElement("span");
    chip.className = "topic";
    chip.innerHTML = '<input type="hidden" name="topic"><span></span>' +
      '<button type="button" aria-label="Remove topic">×</button>';
    chip.querySelector("input").value = id;
    chip.querySelector("span").textContent = label;
    chips.appendChild(chip);
    sel.value = "";
    changed();
  });
  chips.addEventListener("click", function (e) {
    var btn = e.target.closest("button");
    if (btn) { btn.closest(".topic").remove(); changed(); }
  });

  // ------------------------------------------------------------ change tracking
  var initial = snapshot();
  function snapshot() {
    return Array.from(new FormData(form).entries())
      .filter(function (kv) { return kv[0] !== "action"; })
      .map(function (kv) { return kv[0] + "=" + kv[1]; }).join("&") + "|" + currentType();
  }
  function changed() {
    var dirty = snapshot() !== initial;
    document.querySelectorAll("[data-needs-change]").forEach(function (b) { b.disabled = !dirty; });
    var publish = $("btn-publish");
    if (publish) publish.textContent = dirty ? "Save and publish" : "Publish";
    schedulePreview();
  }

  // ------------------------------------------------------------ live preview
  var previewTimer = null;
  function schedulePreview() {
    clearTimeout(previewTimer);
    previewTimer = setTimeout(renderPreview, 150);
  }

  function renderPreview() {
    var t = currentType();
    $("pv-statement").innerHTML = MP.texToHtml(form.elements["statement_latex"].value);
    var hint = form.elements["hint_latex"].value.trim();
    $("pv-hint").hidden = !hint;
    $("pv-hint-body").innerHTML = MP.texToHtml(hint);
    var sol = form.elements["solution_latex"].value.trim();
    $("pv-solution").hidden = !sol;
    $("pv-solution-body").innerHTML = MP.texToHtml(sol);

    var html = "";
    if (t === "SA") {
      var sa = form.elements["sa_answer"].value;
      html = '<div class="nat"><span class="nat-answer">Correct: ' + MP.texToHtml(sa || "—") + "</span></div>";
    } else if (t === "NAT") {
      var v = form.elements["nat_answer"].value, tol = form.elements["tolerance"].value;
      html = '<div class="nat"><span class="nat-answer">Correct: ' + MP.texToHtml(v || "—") +
             (tol ? " (± " + MP.texToHtml(tol) + ")" : "") + "</span></div>";
    } else {
      var options, correct = [];
      if (t === "TF") {
        options = ["True", "False"];
        var tf = form.querySelector("input[name=tf]:checked");
        correct = tf ? [Number(tf.value)] : [];
      } else {
        options = [];
        optionList.querySelectorAll(".option-edit").forEach(function (row, i) {
          options.push(row.querySelector("input[name=option]").value);
          if (row.querySelector("input[name=correct]").checked) correct.push(i);
        });
      }
      html = '<div class="options' + (t === "MSQ" ? " multi" : "") + '">';
      options.forEach(function (o, i) {
        var right = correct.indexOf(i) >= 0;
        var letter = t === "TF" ? (i === 0 ? "T" : "F") : LETTERS[i];
        html += '<div class="option locked' + (right ? " right" : "") + '">' +
                '<span class="option-letter">' + letter + "</span>" +
                '<span class="option-text">' + MP.texToHtml(o) + "</span>" +
                (right ? '<span class="option-tag">Correct</span>' : "") + "</div>";
      });
      html += "</div>";
    }
    $("pv-answer").innerHTML = html;
    MP.renderMath($("preview"));
  }

  $("btn-discard").addEventListener("click", function () { window.location.reload(); });
  typeSelect.addEventListener("change", function () { applyType(); changed(); });
  form.addEventListener("input", changed);
  form.addEventListener("change", changed);

  applyType();
  renumber();
  initial = snapshot();
  changed();
})();
