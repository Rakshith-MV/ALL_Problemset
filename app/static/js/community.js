// Community thread on Solve (app/community.py): votes update in place instead of
// reloading the page. Without this script the vote forms still work as plain posts.

(function () {
  "use strict";

  document.querySelectorAll("[data-vote]").forEach(function (box) {
    var score = box.querySelector(".vote-score");
    box.querySelectorAll("form").forEach(function (form) {
      form.addEventListener("submit", function (e) {
        e.preventDefault();
        fetch(form.action, {method: "POST", body: new FormData(form), headers: {Accept: "application/json"}})
          .then(function (r) { return r.json().then(function (body) { return {ok: r.ok, body: body}; }); })
          .then(function (res) {
            if (!res.ok) { window.alert(res.body.error || "Couldn't save your vote."); return; }
            score.textContent = res.body.score;
            box.querySelectorAll("form").forEach(function (f) {
              var on = Number(f.elements.value.value) === res.body.my_vote;
              var btn = f.querySelector("button");
              btn.classList.toggle("on", on);
              btn.setAttribute("aria-pressed", on ? "true" : "false");
            });
          })
          .catch(function () { window.alert("Couldn't reach the server; your vote wasn't saved."); });
      });
    });
  });
})();
