(function () {
  function renderLogin(container) {
    container.innerHTML = `
      <div class="auth-wrap">
        <form id="loginForm" class="paper-panel auth-card">
          <p class="eyebrow">Member access</p>
          <h1>Log in</h1>
          <label>Member ID (email)
            <input type="email" name="user_id" required autocomplete="username">
          </label>
          <label>Password
            <input type="password" name="password" required autocomplete="current-password">
          </label>
          <button type="submit" class="btn btn-primary">Log in</button>
          <p class="muted small">No card yet? <a href="#/register">Register</a></p>
        </form>
      </div>`;

    container.querySelector("#loginForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      const userId = e.target.user_id.value.trim();
      const password = e.target.password.value;
      try {
        const res = await App.api.login(userId, password);
        await establishSession(userId, res.token);
        App.ui.toast("Welcome back.");
        App.ui.navigate("#/dashboard");
      } catch (err) {
        App.ui.toast(err.message, "error");
      }
    });
  }

  function renderRegister(container) {
    container.innerHTML = `
      <div class="auth-wrap">
        <form id="registerForm" class="paper-panel auth-card">
          <p class="eyebrow">New member</p>
          <h1>Register</h1>
          <label>Email
            <input type="email" name="id" required autocomplete="username">
          </label>
          <label>First name
            <input type="text" name="firstname" required>
          </label>
          <label>Last name
            <input type="text" name="lastname" required>
          </label>
          <label>Password
            <input type="password" name="password" required autocomplete="new-password">
          </label>
          <button type="submit" class="btn btn-primary">Create account</button>
          <p class="muted small">Already registered? <a href="#/login">Log in</a></p>
        </form>
      </div>`;

    container.querySelector("#registerForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      const id = e.target.id.value.trim();
      const firstname = e.target.firstname.value.trim();
      const lastname = e.target.lastname.value.trim();
      const password = e.target.password.value;
      try {
        const res = await App.api.register({ id, firstname, lastname, password });
        await establishSession(id, res.token);
        App.ui.toast("Account created. New accounts start as 'author'.");
        App.ui.navigate("#/dashboard");
      } catch (err) {
        App.ui.toast(err.message, "error");
      }
    });
  }

  // Every new session starts as "author" (that's all the backend ever
  // assigns on registration); we then try to fetch the real profile to
  // pick up firstname/lastname/role. If that call fails — e.g. this role
  // doesn't have user:read permission — the session still works, it just
  // won't know the display name or an elevated role yet.
  async function establishSession(userId, token) {
    App.state.setSession({ token, userId, firstname: "", lastname: "", role: "author" });
    try {
      const user = await App.api.getUser(userId);
      App.state.updateSession({ firstname: user.firstname, lastname: user.lastname, role: user.role });
    } catch (e) {
      // fine — session still usable, just missing profile details for now
    }
  }

  window.App = window.App || {};
  App.views = App.views || {};
  App.views.login = renderLogin;
  App.views.register = renderRegister;
})();
