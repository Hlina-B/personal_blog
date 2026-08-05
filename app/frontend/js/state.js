/* Holds the logged-in session (token, user id, name, role) in memory and
   mirrors it to localStorage so a page refresh doesn't log the user out.
   This is a real standalone app running from your own machine, not a
   sandboxed artifact, so localStorage is the right tool here. */
(function () {
  const KEY = "blog_session";

  function load() {
    try {
      return JSON.parse(localStorage.getItem(KEY)) || null;
    } catch (e) {
      return null;
    }
  }

  let session = load(); // { token, userId, firstname, lastname, role }

  function persist() {
    if (session) localStorage.setItem(KEY, JSON.stringify(session));
    else localStorage.removeItem(KEY);
  }

  window.App = window.App || {};
  App.state = {
    isLoggedIn: () => !!session,
    getToken: () => (session ? session.token : null),
    getUserId: () => (session ? session.userId : null),
    getRole: () => (session ? session.role : null),
    getName: () => (session ? `${session.firstname || ""} ${session.lastname || ""}`.trim() : ""),
    setSession(data) {
      session = data;
      persist();
    },
    updateSession(patch) {
      if (!session) return;
      session = { ...session, ...patch };
      persist();
    },
    clear() {
      session = null;
      persist();
    },
  };
})();
