(function () {
  function escapeHtml(str) {
    if (str == null) return "";
    return String(str)
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;")
      .replaceAll("'", "&#039;");
  }

  function formatDate(dateStr) {
    if (!dateStr) return "";
    const d = new Date(String(dateStr).replace(" ", "T"));
    if (isNaN(d)) return dateStr;
    return d.toLocaleDateString(undefined, { year: "numeric", month: "short", day: "2-digit" });
  }

  // Article tags/reference travel as comma-separated strings to the API but
  // may come back as either a string or a list depending on the code path —
  // normalize to an array for display either way.
  function tagList(value) {
    if (!value) return [];
    if (Array.isArray(value)) return value;
    return String(value)
      .split(",")
      .map((t) => t.trim())
      .filter(Boolean);
  }

  const FLAG_COLORS = ["var(--color-brass)", "var(--color-moss)", "var(--color-rust)", "#7b8ca8"];
  function flagColor(seed) {
    if (!seed) return FLAG_COLORS[0];
    let hash = 0;
    for (let i = 0; i < seed.length; i++) hash = (hash * 31 + seed.charCodeAt(i)) >>> 0;
    return FLAG_COLORS[hash % FLAG_COLORS.length];
  }

  let toastTimer = null;
  function toast(message, kind = "info") {
    const el = document.getElementById("toast");
    el.textContent = message;
    el.className = "toast show " + kind;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => (el.className = "toast"), 3500);
  }

  function navigate(hash) {
    if (window.location.hash === hash) {
      App.router.resolve();
    } else {
      window.location.hash = hash;
    }
  }

  function renderNav() {
    const nav = document.getElementById("nav");
    const loggedIn = App.state.isLoggedIn();
    const role = App.state.getRole();
    const current = window.location.hash || "#/";

    const tabs = [{ href: "#/", label: "Home" }];

    if (loggedIn) {
      tabs.push({ href: "#/dashboard", label: "Dashboard" });
      if (role === "admin") {
        tabs.push({ href: "#/categories", label: "Categories" });
        tabs.push({ href: "#/users", label: "Users" });
      }
      tabs.push({ href: "#/profile", label: "Profile" });
    } else {
      tabs.push({ href: "#/login", label: "Log in" });
      tabs.push({ href: "#/register", label: "Register" });
    }

    const isActive = (href) => (href === "#/" ? current === "#/" : current.startsWith(href));

    nav.innerHTML =
      tabs.map((t) => `<a class="tab ${isActive(t.href) ? "active" : ""}" href="${t.href}">${t.label}</a>`).join("") +
      (loggedIn ? `<button id="logoutBtn" class="tab tab-logout" type="button">Log out</button>` : "");

    if (loggedIn) {
      document.getElementById("logoutBtn").addEventListener("click", async () => {
        const userId = App.state.getUserId();
        try {
          await App.api.logout(userId);
        } catch (e) {
          // still clear the local session even if the network call failed
        }
        App.state.clear();
        toast("Logged out.");
        navigate("#/");
      });
    }
  }

  window.App = window.App || {};
  App.ui = { escapeHtml, formatDate, tagList, flagColor, toast, navigate, renderNav };
})();
