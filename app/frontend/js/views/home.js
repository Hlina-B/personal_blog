(function () {
  async function render(container) {
    container.innerHTML = `
      <section class="hero">
        <p class="eyebrow">The Archive</p>
        <h1>Dispatches from the desk</h1>
        <p class="lede">You can read by catgory</p>
      </section>
      <div id="filterRow" class="filter-row"></div>
      <div id="cards" class="card-grid"><p class="muted">Loading articles…</p></div>
    `;

    let articles = [];
    try {
      const nested = await App.api.getArticles();
      articles = Object.values(nested || {}).flatMap((inner) => Object.values(inner || {}));
    } catch (e) {
      container.querySelector("#cards").innerHTML = `<p class="error">Couldn't load articles: ${App.ui.escapeHtml(e.message)}</p>`;
      return;
    }

    articles.sort((a, b) => (b.created_date || "").localeCompare(a.created_date || ""));

    const categories = [...new Set(articles.map((a) => a.category_id).filter(Boolean))];
    const filterRow = container.querySelector("#filterRow");
    filterRow.innerHTML =
      `<button class="chip active" data-cat="">All</button>` +
      categories.map((c) => `<button class="chip" data-cat="${App.ui.escapeHtml(c)}">${App.ui.escapeHtml(c)}</button>`).join("");

    function draw(filterCat) {
      const list = filterCat ? articles.filter((a) => a.category_id === filterCat) : articles;
      const cardsEl = container.querySelector("#cards");
      if (list.length === 0) {
        cardsEl.innerHTML = `<p class="muted">Nothing filed here yet.</p>`;
        return;
      }
      cardsEl.innerHTML = list
        .map((a) => {
          const href = `#/article/${encodeURIComponent(a.user_id)}/${encodeURIComponent(a.category_id)}/${encodeURIComponent(a.id)}`;
          const tags = App.ui.tagList(a.tags);
          return `
            <a class="index-card" href="${href}" style="--flag: ${App.ui.flagColor(a.category_id)}">
              <span class="flag"></span>
              <span class="call-number">${App.ui.escapeHtml(a.category_id || "uncategorized")} · ${App.ui.formatDate(a.created_date)}</span>
              <h3>${App.ui.escapeHtml(a.heading)}</h3>
              ${a.sub_heading ? `<p class="sub">${App.ui.escapeHtml(a.sub_heading)}</p>` : ""}
              ${tags.length ? `<div class="tag-row">${tags.map((t) => `<span class="tag">${App.ui.escapeHtml(t)}</span>`).join("")}</div>` : ""}
            </a>`;
        })
        .join("");
    }

    draw("");
    filterRow.addEventListener("click", (e) => {
      const btn = e.target.closest(".chip");
      if (!btn) return;
      filterRow.querySelectorAll(".chip").forEach((c) => c.classList.remove("active"));
      btn.classList.add("active");
      draw(btn.dataset.cat);
    });
  }

  window.App = window.App || {};
  App.views = App.views || {};
  App.views.home = render;
})();
