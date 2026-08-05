(function () {
  async function loadCategoryOptions() {
    try {
      const cats = await App.api.getCategories();
      return Object.values(cats || {});
    } catch (e) {
      return null; // no permission, or none exist yet — fall back to free text
    }
  }

  function categoryField(cats) {
    if (cats && cats.length) {
      return `<label>Category
        <select name="category_id" required>
          <option value="">Choose a category…</option>
          ${cats.map((c) => `<option value="${App.ui.escapeHtml(c.id)}">${App.ui.escapeHtml(c.id)}</option>`).join("")}
        </select>
      </label>`;
    }
    return `<label>Category <span class="hint">(exact name — ask an admin if you're not sure)</span>
      <input type="text" name="category_id" required placeholder="e.g. Tech">
    </label>`;
  }

  async function renderNew(container) {
    if (!App.state.isLoggedIn()) return App.ui.navigate("#/login");
    const cats = await loadCategoryOptions();

    container.innerHTML = `
      <form id="articleForm" class="paper-panel">
        <h1>New article</h1>
        ${categoryField(cats)}
        <label>Heading
          <input type="text" name="heading" required>
        </label>
        <label>Sub-heading
          <input type="text" name="sub_heading">
        </label>
        <label>Body
          <textarea name="body" rows="10" required></textarea>
        </label>
        <label>Tags <span class="hint">(comma separated)</span>
          <input type="text" name="tags" placeholder="python, flask">
        </label>
        <label>References <span class="hint">(comma separated)</span>
          <input type="text" name="reference" placeholder="https://…">
        </label>
        <div class="form-actions">
          <button type="submit" class="btn btn-primary">Publish</button>
          <a href="#/dashboard" class="btn">Cancel</a>
        </div>
      </form>`;

    container.querySelector("#articleForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      const f = e.target;
      const categoryId = f.category_id.value.trim();
      if (!categoryId) return App.ui.toast("Category is required.", "error");
      try {
        await App.api.addArticle({
          user_id: App.state.getUserId(),
          category_id: categoryId,
          heading: f.heading.value.trim(),
          sub_heading: f.sub_heading.value.trim(),
          body: f.body.value,
          tags: f.tags.value.trim(),
          reference: f.reference.value.trim(),
        });
        App.ui.toast("Article published.");
        App.ui.navigate("#/dashboard");
      } catch (err) {
        App.ui.toast(err.message, "error");
      }
    });
  }

  async function renderEdit(container, params) {
    if (!App.state.isLoggedIn()) return App.ui.navigate("#/login");
    const { categoryId, articleId } = params;
    const me = App.state.getUserId();

    container.innerHTML = `<p class="muted">Loading article…</p>`;
    let data;
    try {
      data = await App.api.getArticle(articleId, me, categoryId);
    } catch (e) {
      container.innerHTML = `<p class="error">${App.ui.escapeHtml(e.message)}</p>`;
      return;
    }
    const article = data && Object.values(data)[0];
    if (!article) {
      container.innerHTML = `<p class="error">Article not found, or it isn't yours to edit.</p>`;
      return;
    }

    container.innerHTML = `
      <form id="articleForm" class="paper-panel">
        <h1>Edit article</h1>
        <p class="muted small">Category: <strong>${App.ui.escapeHtml(article.category_id)}</strong> — set at publish time and can't be changed here.</p>
        <label>Heading
          <input type="text" name="heading" value="${App.ui.escapeHtml(article.heading)}" required>
        </label>
        <label>Sub-heading
          <input type="text" name="sub_heading" value="${App.ui.escapeHtml(article.sub_heading || "")}">
        </label>
        <label>Body
          <textarea name="body" rows="10" required>${App.ui.escapeHtml(article.body)}</textarea>
        </label>
        <label>Add tags <span class="hint">(comma separated — added to the existing tags)</span>
          <input type="text" name="tags" placeholder="python, flask">
        </label>
        <label>Add references <span class="hint">(comma separated — added to the existing references)</span>
          <input type="text" name="reference" placeholder="https://…">
        </label>
        <div class="form-actions">
          <button type="submit" class="btn btn-primary">Save changes</button>
          <a href="#/dashboard" class="btn">Cancel</a>
        </div>
      </form>`;

    container.querySelector("#articleForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      const f = e.target;
      try {
        await App.api.updateArticle({
          id: articleId,
          user_id: me,
          category_id: categoryId,
          heading: f.heading.value.trim(),
          sub_heading: f.sub_heading.value.trim(),
          body: f.body.value,
          tags: f.tags.value.trim(),
          reference: f.reference.value.trim(),
        });
        App.ui.toast("Article updated.");
        App.ui.navigate("#/dashboard");
      } catch (err) {
        App.ui.toast(err.message, "error");
      }
    });
  }

  window.App = window.App || {};
  App.views = App.views || {};
  App.views.articleNew = renderNew;
  App.views.articleEdit = renderEdit;
})();
