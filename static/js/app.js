(function () {
  "use strict";

  const STORAGE_KEY = "summarizer-theme";

  function getPreferredTheme() {
    const stored = localStorage.getItem(STORAGE_KEY);
    if (stored) return stored;
    return window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  }

  function applyTheme(theme) {
    document.documentElement.setAttribute("data-bs-theme", theme);
    localStorage.setItem(STORAGE_KEY, theme);

    const icon = document.getElementById("theme-icon");
    if (icon) {
      icon.className = theme === "dark" ? "bi bi-sun-fill" : "bi bi-moon-stars-fill";
    }
  }

  function initThemeToggle() {
    const toggle = document.getElementById("theme-toggle");
    if (!toggle) return;

    toggle.addEventListener("click", function () {
      const current = document.documentElement.getAttribute("data-bs-theme") || "light";
      applyTheme(current === "dark" ? "light" : "dark");
    });
  }

  function initCharCounter() {
    const textarea = document.getElementById("summarize-text");
    const counter = document.getElementById("char-count");
    if (!textarea || !counter) return;

    function update() {
      counter.textContent = textarea.value.length.toLocaleString();
    }

    textarea.addEventListener("input", update);
    update();
  }

  function initSummarizeForm() {
    const form = document.getElementById("summarize-form");
    const btn = document.getElementById("summarize-btn");
    if (!form || !btn) return;

    form.addEventListener("submit", function () {
      btn.disabled = true;
      btn.innerHTML =
        '<span class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>Generating...';
    });
  }

  applyTheme(getPreferredTheme());
  document.addEventListener("DOMContentLoaded", function () {
    initThemeToggle();
    initCharCounter();
    initSummarizeForm();
  });
})();
