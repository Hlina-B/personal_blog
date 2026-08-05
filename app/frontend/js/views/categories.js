(function () {
  async function render(container) {
    if (App.state.getRole() !== "admin") {
      container.innerHTML = `<p class="error">Categories are managed by an administrator.</p>`;
      return;
    }

    container.innerHTML = `
      <div class="page-head"><h1>Categories</h1></div>
      <form id="addCatForm" class="inline-form">
        <input type="text" name="name" placeholder="Category name" required>
        <select name="parent_id"><option value="">No parent (top level)</option></select>
        <button type="submit" class="btn btn-primary">Add</button>
      </form>
      <div id="catList"><p class="muted">Loading…</p></div>
    `;

    let categories;
    try {
      categories = await App.api.getCategories();
    } catch (e) {
      container.querySelector("#catList").innerHTML = `<p class="error">${App.ui.escapeHtml(e.message)}</p>`;
      return;
    }

    const all = Object.values(categories || {});
    const parentSelect = container.querySelector('[name="parent_id"]');
    all
      .filter((c) => !c.parent_id)
      .forEach((c) => {
        const opt = document.createElement("option");
        opt.value = c.id;
        opt.textContent = c.id;
        parentSelect.appendChild(opt);
      });

    function draw() {
      const listEl = container.querySelector("#catList");
      const tops = all.filter((c) => !c.parent_id);
      if (tops.length === 0) {
        listEl.innerHTML = `<p class="muted">No categories yet — add one above. Articles can't be published until at least one exists.</p>`;
        return;
      }
      listEl.innerHTML = `<div class="cat-tree">${tops
        .map((top) => {
          const children = all.filter((c) => c.parent_id === top.id);
          return `
            <div class="cat-node">
              <div class="cat-row">
                <span class="tag">${App.ui.escapeHtml(top.id)}</span>
                <button class="link-btn danger" data-del="${App.ui.escapeHtml(top.id)}">Delete</button>
              </div>
              ${children
                .map(
                  (c) => `
                <div class="cat-row cat-child">
                  <span class="tag">${App.ui.escapeHtml(c.id)}</span>
                  <button class="link-btn danger" data-del="${App.ui.escapeHtml(c.id)}">Delete</button>
                </div>`
                )
                .join("")}
            </div>`;
        })
        .join("")}</div>`;

      listEl.querySelectorAll("[data-del]").forEach((btn) => {
        btn.addEventListener("click", async () => {
          if (!confirm(`Delete category "${btn.dataset.del}"? Deleting a top-level category also deletes its children.`)) return;
          try {
            await App.api.deleteCategory(btn.dataset.del);
            App.ui.toast("Category deleted.");
            render(container);
          } catch (err) {
            App.ui.toast(err.message, "error");
          }
        });
      });
    }

    draw();

    container.querySelector("#addCatForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      const f = e.target;
      try {
        await App.api.addCategory(f.name.value.trim(), f.parent_id.value || null);
        App.ui.toast("Category added.");
        render(container);
      } catch (err) {
        App.ui.toast(err.message, "error");
      }
    });
  }

  window.App = window.App || {};
  App.views = App.views || {};
  App.views.categories = render;
})();
