(function () {
  async function render(container) {
    if (!App.state.isLoggedIn()) return App.ui.navigate("#/login");

    container.innerHTML = `<p class="muted">Loading profile…</p>`;
    let user;
    try {
      user = await App.api.getUser(App.state.getUserId());
    } catch (e) {
      container.innerHTML = `<p class="error">${App.ui.escapeHtml(e.message)}</p>`;
      return;
    }

    container.innerHTML = `
      <div class="page-head"><h1>Profile</h1></div>
      <div class="profile-grid">
        <form id="detailsForm" class="paper-panel">
          <h2>Details</h2>
          <label>Email <input type="text" value="${App.ui.escapeHtml(user.id)}" disabled></label>
          <label>Role <input type="text" value="${App.ui.escapeHtml(user.role)}" disabled></label>
          <label>First name <input type="text" name="firstname" value="${App.ui.escapeHtml(user.firstname)}" required></label>
          <label>Last name <input type="text" name="lastname" value="${App.ui.escapeHtml(user.lastname)}" required></label>
          <button type="submit" class="btn btn-primary">Save details</button>
        </form>
        <form id="passwordForm" class="paper-panel">
          <h2>Change password</h2>
          <label>New password <input type="password" name="password" required autocomplete="new-password"></label>
          <button type="submit" class="btn btn-primary">Update password</button>
        </form>
      </div>`;

    container.querySelector("#detailsForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      const f = e.target;
      const firstname = f.firstname.value.trim();
      const lastname = f.lastname.value.trim();
      try {
        await App.api.updateUser({ id: user.id, firstname, lastname });
        App.ui.toast("Details updated.");
        App.state.updateSession({ firstname, lastname });
      } catch (err) {
        App.ui.toast(err.message, "error");
      }
    });

    container.querySelector("#passwordForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      const f = e.target;
      try {
        await App.api.updatePassword({ id: user.id, password: f.password.value });
        App.ui.toast("Password updated.");
        f.reset();
      } catch (err) {
        App.ui.toast(err.message, "error");
      }
    });
  }

  window.App = window.App || {};
  App.views = App.views || {};
  App.views.profile = render;
})();
