/* Talks to the Flask backend. Every function returns a Promise that
   resolves with the parsed response body, or throws an Error with a
   human-readable message on failure.

   The backend is inconsistent about response shape (some errors come back
   as {"error": "..."} from the auth decorators, some as a bare JSON string
   from controller_helper, and /user/logout returns plain text on success) —
   this file is where all of that gets normalized so views never have to
   think about it. */
(function () {
  const API_BASE = "http://localhost:8080";

  async function parseBody(res) {
    const text = await res.text();
    if (!text) return null;
    try {
      return JSON.parse(text);
    } catch (e) {
      return text; // plain-text success body (e.g. /user/logout)
    }
  }

  function errorMessage(payload, fallback) {
    if (payload == null) return fallback;
    if (typeof payload === "string") return payload;
    if (typeof payload === "object" && payload.error) return payload.error;
    return fallback;
  }

  async function request(path, { method = "GET", body, auth = false } = {}) {
    const headers = {};
    if (body !== undefined) headers["Content-Type"] = "application/json";
    if (auth) {
      const token = App.state.getToken();
      if (token) headers["Authorization"] = "Bearer " + token;
    }

    let res;
    try {
      res = await fetch(API_BASE + path, {
        method,
        headers,
        body: body !== undefined ? JSON.stringify(body) : undefined,
      });
    } catch (networkErr) {
      throw new Error(`Can't reach the server at ${API_BASE}. Is the Flask backend running?`);
    }

    const payload = await parseBody(res);

    if (res.status === 401 && auth) {
      // token missing/expired — drop the stale session so the UI reflects reality
      App.state.clear();
    }

    if (!res.ok) {
      throw new Error(errorMessage(payload, `Request failed (${res.status})`));
    }
    return payload;
  }

  window.App = window.App || {};
  App.api = {
    // --- users ---
    login: (userId, password) =>
      request(`/user/login?user_id=${encodeURIComponent(userId)}&password=${encodeURIComponent(password)}`),
    logout: (userId) => request(`/user/logout?user_id=${encodeURIComponent(userId)}`),
    register: (user) => request("/user/add", { method: "POST", body: user }),
    getUser: (userId) => request(`/user?user_id=${encodeURIComponent(userId)}`, { auth: true }),
    getUsers: () => request("/users", { auth: true }),
    updateUser: (data) => request("/user/update", { method: "PUT", body: data, auth: true }),
    updatePassword: (data) => request("/user/update/password", { method: "PUT", body: data, auth: true }),
    updateRole: (userId, role) =>
      request(`/user/update/role?user_id=${encodeURIComponent(userId)}&role=${encodeURIComponent(role)}`, {
        method: "PUT",
        auth: true,
      }),
    deleteUser: (userId) =>
      request(`/user/delete?user_id=${encodeURIComponent(userId)}`, { method: "DELETE", auth: true }),

    // --- categories ---
    getCategories: () => request("/categories", { auth: true }),
    getCategory: (id) => request(`/category?id=${encodeURIComponent(id)}`, { auth: true }),
    addCategory: (name, parentId) =>
      request("/category/add", { method: "POST", body: { name, parent_id: parentId || null }, auth: true }),
    deleteCategory: (id) => request(`/category/delete?id=${encodeURIComponent(id)}`, { method: "DELETE", auth: true }),

    // --- articles ---
    getArticles: () => request("/article"),
    getArticle: (id, userId, categoryId) =>
      request(
        `/article/user?id=${encodeURIComponent(id)}&user_id=${encodeURIComponent(userId)}&category_id=${encodeURIComponent(categoryId)}`
      ),
    addArticle: (data) => request("/article/add", { method: "POST", body: data, auth: true }),
    updateArticle: (data) => request("/article/update", { method: "PUT", body: data, auth: true }),
    deleteArticle: (id, userId, categoryId) =>
      request(
        `/article/delete?id=${encodeURIComponent(id)}&user_id=${encodeURIComponent(userId)}&category_id=${encodeURIComponent(categoryId)}`,
        { method: "DELETE", auth: true }
      ),

    // --- comments ---
    getComments: (articleId) => request(`/comment?article_id=${encodeURIComponent(articleId)}`),
    addComment: (data) => request("/comment/add", { method: "POST", body: data, auth: true }),
    updateComment: (data) => request("/comment/update", { method: "PUT", body: data, auth: true }),
    deleteComment: (id, articleId) =>
      request(`/comment/delete?id=${encodeURIComponent(id)}&article_id=${encodeURIComponent(articleId)}`, {
        method: "DELETE",
        auth: true,
      }),
  };
})();
