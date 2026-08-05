(function () {
  window.addEventListener("hashchange", () => App.router.resolve());
  window.addEventListener("DOMContentLoaded", () => App.router.resolve());
})();
