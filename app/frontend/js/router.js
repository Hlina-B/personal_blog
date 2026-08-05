/* Routes:
   #/                                            -> home (public)
   #/login                                       -> login
   #/register                                    -> register
   #/dashboard                                   -> dashboard (auth)
   #/categories                                  -> categories (admin)
   #/users                                       -> users (admin)
   #/profile                                     -> profile (auth)
   #/article/new                                 -> new article form (auth)
   #/article/edit/<category_id>/<article_id>     -> edit article form (auth, own only)
   #/article/<user_id>/<category_id>/<article_id> -> article detail (public) */
(function () {
  function parseHash() {
    const hash = window.location.hash || "#/";
    return hash.slice(1).split("/").filter(Boolean);
  }

  async function resolve() {
    const container = document.getElementById("view");
    const segments = parseHash();
    App.ui.renderNav();

    try {
      if (segments.length === 0) return App.views.home(container);

      if (segments[0] === "login") return App.views.login(container);
      if (segments[0] === "register") return App.views.register(container);
      if (segments[0] === "dashboard") return App.views.dashboard(container);
      if (segments[0] === "categories") return App.views.categories(container);
      if (segments[0] === "users") return App.views.users(container);
      if (segments[0] === "profile") return App.views.profile(container);

      if (segments[0] === "article" && segments[1] === "new") {
        return App.views.articleNew(container);
      }
      if (segments[0] === "article" && segments[1] === "edit") {
        return App.views.articleEdit(container, {
          categoryId: decodeURIComponent(segments[2] || ""),
          articleId: decodeURIComponent(segments[3] || ""),
        });
      }
      if (segments[0] === "article") {
        return App.views.article(container, {
          userId: decodeURIComponent(segments[1] || ""),
          categoryId: decodeURIComponent(segments[2] || ""),
          articleId: decodeURIComponent(segments[3] || ""),
        });
      }

      container.innerHTML = `<p class="error">Page not found.</p>`;
    } catch (e) {
      container.innerHTML = `<p class="error">Something went wrong: ${App.ui.escapeHtml(e.message)}</p>`;
    }
  }

  window.App = window.App || {};
  App.router = { resolve };
})();
