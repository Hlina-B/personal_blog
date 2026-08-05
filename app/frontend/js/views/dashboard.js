(function () {
  async function render(container) {
    if (!App.state.isLoggedIn()) return App.ui.navigate("#/login");

    container.innerHTML = `
      <div class="page-head">
        <h1>Dashboard</h1>
        <a href="#/article/new" class="btn btn-primary">New article</a>
      </div>
      <div id="list"><p class="muted">Loading articles…</p></div>
    `;

    let articles = [];
    try {
      const nested = await App.api.getArticles();
      articles = Object.values(nested || {}).flatMap((inner) => Object.values(inner || {}));
    } catch (e) {
      container.querySelector("#list").innerHTML = `<p class="error">${App.ui.escapeHtml(e.message)}</p>`;
      return;
    }

    articles.sort((a, b) => (b.created_date || "").localeCompare(a.created_date || ""));
    const me = App.state.getUserId();
    const listEl = container.querySelector("#list");

    if (articles.length === 0) {
      listEl.innerHTML = `<p class="muted">No articles yet. Start with "New article".</p>`;
      return;
    }

    listEl.innerHTML = `
      <table class="ledger">
        <thead><tr><th>Title</th><th>Category</th><th>Author Email</th><th>Date</th><th></th></tr></thead>
        <tbody>
          ${articles
            .map((a) => {
              const mine = a.user_id === me;
              const viewHref = `#/article/${encodeURIComponent(a.user_id)}/${encodeURIComponent(a.category_id)}/${encodeURIComponent(a.id)}`;
              const editHref = `#/article/edit/${encodeURIComponent(a.category_id)}/${encodeURIComponent(a.id)}`;
              return `
                <tr>
                  <td><a href="${viewHref}">${App.ui.escapeHtml(a.heading)}</a></td>
                  <td>${App.ui.escapeHtml(a.category_id)}</td>
                  <td>${App.ui.escapeHtml(a.user_id)}</td>
                  <td>${App.ui.formatDate(a.created_date)}</td>
                  <td class="row-actions">
                    ${
                      mine
                        ? `<a href="${editHref}" class="link-btn">Edit</a> <button class="link-btn danger" data-delete="${a.id}" data-cat="${App.ui.escapeHtml(
                            a.category_id
                          )}">Delete</button>`
                        : `<span class="muted small">—</span>`
                    }
                  </td>
                </tr>`;
            })
            .join("")}
        </tbody>
      </table>`;

    listEl.querySelectorAll("[data-delete]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        if (!confirm("Delete this article? This also removes its comments.")) return;
        try {
          await App.api.deleteArticle(btn.dataset.delete, me, btn.dataset.cat);
          App.ui.toast("Article deleted.");
          render(container);
        } catch (err) {
          App.ui.toast(err.message, "error");
        }
      });
    });
  }

  window.App = window.App || {};
  App.views = App.views || {};
  App.views.dashboard = render;
})();
