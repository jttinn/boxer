/*
File: app/static/js/table_sort.js
Version: 1.2.0
Last updated: 2026-02-13
Description:
  Generic sortable table behavior.
  Supports click and Enter/Space on <th>, numeric/string sorting, and asc/desc toggling.
  Sort state is driven by DOM data-sort attribute rather than closure state.
*/

(function () {
  "use strict";

  function asComparable(value) {
    const trimmed = String(value).trim();
    const num = Number(trimmed);
    const looksNumeric = trimmed !== "" && !Number.isNaN(num);
    return looksNumeric ? num : trimmed.toLowerCase();
  }

  function sortTableByColumn(table, columnIndex, ascending) {
    const tbody = table.tBodies[0];
    if (!tbody) return;

    const rows = Array.from(tbody.querySelectorAll("tr"));

    rows.sort((a, b) => {
      const aVal = asComparable(a.children[columnIndex]?.textContent ?? "");
      const bVal = asComparable(b.children[columnIndex]?.textContent ?? "");

      if (aVal < bVal) return ascending ? -1 : 1;
      if (aVal > bVal) return ascending ? 1 : -1;
      return 0;
    });

    rows.forEach((row) => tbody.appendChild(row));
  }

  function clearSortMarkers(headers) {
    headers.forEach((h) => {
      h.removeAttribute("data-sort");
      h.removeAttribute("aria-sort");
    });
  }

  function enableTableSorting(table) {
    const headers = Array.from(table.querySelectorAll("thead th"));
    if (!headers.length) return;

    headers.forEach((th, index) => {
      function applySort() {
        const wasAsc = th.getAttribute("data-sort") === "asc";
        const nextAsc = !wasAsc;
        clearSortMarkers(headers);
        sortTableByColumn(table, index, nextAsc);
        th.setAttribute("data-sort", nextAsc ? "asc" : "desc");
        th.setAttribute("aria-sort", nextAsc ? "ascending" : "descending");
      }

      th.addEventListener("click", applySort);

      th.addEventListener("keydown", (event) => {
        if (event.key === "Enter" || event.key === " ") {
          event.preventDefault();
          applySort();
        }
      });
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll("table.sortable").forEach(enableTableSorting);
  });
})();
