/*
File: app/static/js/ui_shell.js
Version: 1.0.0
Last updated: 2026-02-10
Description:
  Shared shell behavior for Boxer UI.
  Handles sidebar collapse toggle and persistence.
*/

(function () {
  "use strict";

  const STORAGE_KEY = "boxer.sidebar.collapsed";

  function setCollapsed(shell, button, collapsed) {
    shell.classList.toggle("collapsed", collapsed);
    if (button) {
      button.setAttribute("aria-expanded", String(!collapsed));
    }
    try {
      localStorage.setItem(STORAGE_KEY, collapsed ? "1" : "0");
    } catch (_) {
      // Ignore storage failures (private mode, policy, etc.)
    }
  }

  function getSavedCollapsed() {
    try {
      return localStorage.getItem(STORAGE_KEY) === "1";
    } catch (_) {
      return false;
    }
  }

  function initShell() {
    const shell = document.getElementById("appShell");
    const button = document.getElementById("sidebarToggle");
    if (!shell || !button) return;

    // Apply persisted state on load
    setCollapsed(shell, button, getSavedCollapsed());

    // Toggle on click
    button.addEventListener("click", function () {
      const next = !shell.classList.contains("collapsed");
      setCollapsed(shell, button, next);
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initShell);
  } else {
    initShell();
  }
})();
