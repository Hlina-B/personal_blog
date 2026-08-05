(function () {
  const ROLES = ["admin", "author"];

  async function render(container) {
    if (App.state.getRole() !== "admin") {
      container.innerHTML = `<p class="error">User management is restricted to administrators.</p>`;
      return;
    }

    container.innerHTML = `<div class="page-head"><h1>Users</h1></div><div id="list"><p class="muted">Loading…</p></div>`;

    let users;
    try {
      users = await App.api.getUsers();
    } catch (e) {
      container.querySelector("#list").innerHTML = `<p class="error">${App.ui.escapeHtml(e.message)}</p>`;
      return;
    }

    const all = Object.values(users || {});
    const me = App.state.getUserId();
    const listEl = container.querySelector("#list");

    listEl.innerHTML = `
      <table class="ledger">
        <thead><tr><th>Email</th><th>Name</th><th>Role</th><th>Status</th><th></th></tr></thead>
        <tbody>
          ${all
            .map(
              (u) => `
            <tr data-user="${App.ui.escapeHtml(u.id)}">
              <td>${App.ui.escapeHtml(u.id)}</td>
              <td>${App.ui.escapeHtml(u.firstname)} ${App.ui.escapeHtml(u.lastname)}</td>
              <td>
                <select class="roleSelect" ${u.id === me ? "disabled" : ""}>
                  ${ROLES.map((r) => `<option value="${r}" ${r === u.role ? "selected" : ""}>${r}</option>`).join("")}
                </select>
              </td>
              <td>${u.is_deleted ? '<span class="tag danger-tag">deleted</span>' : '<span class="tag">active</span>'}</td>
              <td class="row-actions">
                ${
                  u.id === me
                    ? '<span class="muted small">this is you</span>'
                    : `<button class="link-btn" data-save>Save role</button> <button class="link-btn danger" data-del ${
                        u.is_deleted ? "disabled" : ""
                      }>Delete</button>`
                }
              </td>
            </tr>`
            )
            .join("")}
        </tbody>
      </table>`;

    listEl.querySelectorAll("[data-save]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const row = btn.closest("tr");
        const userId = row.dataset.user;
        const role = row.querySelector(".roleSelect").value;
        try {
          await App.api.updateRole(userId, role);
          App.ui.toast(`Role updated for ${userId}. They'll be signed out.`);
        } catch (err) {
          App.ui.toast(err.message, "error");
        }
      });
    });

    listEl.querySelectorAll("[data-del]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const row = btn.closest("tr");
        const userId = row.dataset.user;
        if (!confirm(`Delete user ${userId}?`)) return;
        try {
          await App.api.deleteUser(userId);
          App.ui.toast("User deleted.");
          render(container);
        } catch (err) {
          App.ui.toast(err.message, "error");
        }
      });
    });
  }

  window.App = window.App || {};
  App.views = App.views || {};
  App.views.users = render;
})();
