/* طي وتوسيع الشريط الجانبي على الكمبيوتر والهاتف */
document.addEventListener("DOMContentLoaded", () => {
  const shell = document.getElementById("appShell");
  const toggleBtn = document.getElementById("sidebarToggleBtn");
  const backdrop = document.getElementById("sidebarBackdrop");
  if (!shell || !toggleBtn) return;

  const isCollapsed = localStorage.getItem("dc-sidebar-collapsed") === "true";
  if (isCollapsed && window.innerWidth > 992) {
    shell.classList.add("sidebar-collapsed");
  }

  toggleBtn.addEventListener("click", () => {
    if (window.innerWidth <= 992) {
      shell.classList.toggle("sidebar-mobile-open");
    } else {
      shell.classList.toggle("sidebar-collapsed");
      localStorage.setItem("dc-sidebar-collapsed", shell.classList.contains("sidebar-collapsed"));
    }
  });

  if (backdrop) {
    backdrop.addEventListener("click", () => {
      shell.classList.remove("sidebar-mobile-open");
    });
  }
});
