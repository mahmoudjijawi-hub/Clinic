/* تهيئة الأيقونات، الوضع الداكن/الفاتح، واختصار البحث Ctrl+K */
document.addEventListener("DOMContentLoaded", () => {
  if (window.lucide) {
    lucide.createIcons();
  }

  // استعادة وتبديل الثيم (Light / Dark)
  const themeToggle = document.getElementById("themeToggleBtn");
  const root = document.documentElement;
  const savedTheme = localStorage.getItem("dc-theme") || "light";
  root.setAttribute("data-theme", savedTheme);
  updateThemeIcon(savedTheme);

  if (themeToggle) {
    themeToggle.addEventListener("click", () => {
      const next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
      root.setAttribute("data-theme", next);
      localStorage.setItem("dc-theme", next);
      updateThemeIcon(next);
      document.dispatchEvent(new CustomEvent("dc-theme-changed", { detail: { theme: next } }));
    });
  }

  function updateThemeIcon(theme) {
    if (!themeToggle) return;
    themeToggle.innerHTML = theme === "dark"
      ? '<i data-lucide="sun"></i>'
      : '<i data-lucide="moon"></i>';
    if (window.lucide) lucide.createIcons();
  }

  // اختصار لوحة المفاتيح Ctrl+K للتركيز على البحث
  document.addEventListener("keydown", (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
      const searchInput = document.getElementById("globalSearchInput");
      if (searchInput) {
        e.preventDefault();
        searchInput.focus();
      }
    }
  });
});
