/* The checklist on a derived concept's card (docs/publication.md §3 "The checklist"): keeps what the reader sets while
   the page is open, and counts what is still unknown. The settings are a variable of this page: never stored, never
   sent, gone on a reload. A card is drawn anew each time it is selected, so its settings are put back when it opens. */
(function () {
  "use strict";
  var set = {};
  function count(box) {
    var groups = box.querySelectorAll(".check"), open = box.querySelectorAll("input[value=unknown]:checked").length, out = box.querySelector("summary .count");
    out.textContent = "(" + out.dataset.open.replace("{n}", open).replace("{m}", groups.length) + ")";
  }
  document.addEventListener("change", function (e) {
    var box = e.target.closest && e.target.closest("details.checklist");
    if (!box) return;
    set[e.target.name] = e.target.value;
    count(box);
  });
  document.addEventListener("toggle", function (e) {   /* does not bubble: caught on the way down */
    var box = e.target;
    if (!box.matches || !box.matches("details.checklist") || !box.open) return;
    box.querySelectorAll("input").forEach(function (i) { if (i.name in set) i.checked = set[i.name] === i.value; });
    count(box);
  }, true);
})();
