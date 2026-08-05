# Frontend — Setup Notes

Plain HTML/CSS/JS, no build step, no framework. Files are split by concern:

```
index.html
css/styles.css
js/api.js         -> all backend calls, one place
js/state.js       -> session (token/user/role), persisted to localStorage
js/ui.js          -> escaping, formatting, nav rendering, toasts
js/router.js       -> hash-based routing
js/main.js         -> bootstrap
js/views/*.js      -> one file per page
```

## 1. Run the backend first

`js/api.js` points at `http://localhost:8080` (matches `app.py`'s port). Change `API_BASE` at the top of that file if yours differs.

## 2. Install the permission file

The backend reads `database/storage/users/permission.json` on startup and won't grant anything without it. Copy the included `permission.json` into that path in your backend project (create the `database/storage/users/` folder if it doesn't exist yet), then start/restart `app.py`.

This permission set gives **author**: create/edit/delete their own articles and comments, read/update their own profile. It gives **admin**: everything author has, plus category management and user management (role changes, deletion, viewing all users).

## 3. Bootstrap your first admin

New accounts always register as `author` — the backend hardcodes this, and there's no API route to create the *first* admin (role changes require `user:update_role`, which only an admin already holds — a chicken-and-egg gap). To get one admin account:

1. Open the app, register a normal account.
2. Stop the backend, open `database/storage/users/users.json`, find that user's record, change `"role": "author"` to `"role": "admin"`.
3. Restart the backend and log back in (this issues a fresh token with the new role).

After that, the admin account can promote/demote anyone else from the **Users** page.

## 4. Create at least one category before publishing

Articles require a `category_id` and category management is admin-only, so: log in as admin → **Categories** → add one → then articles can be published (as admin or author).

## 5. Run the frontend

Just open `index.html` in a browser — everything's plain `<script>` tags (no ES modules), so `file://` works fine, no local server required. If your browser is picky about `fetch` from a `file://` page, serving the folder with `python -m http.server 5500` and visiting `http://localhost:5500` also works.

## Backend quirks this UI works around (documented, not silently patched)

- **`/user/update` has no ownership check** in the backend — any authenticated user with `user:update` permission can edit *any* user's `id`, not just their own. This UI's Profile page always sends the logged-in user's own id, so in normal use nobody edits someone else's profile through it — but it's worth knowing the API itself doesn't enforce that.
- **Editing an article's category doesn't move it.** The backend only uses `category_id` to locate the existing file on update; it never reassigns the stored value. The edit form shows category as read-only for this reason — changing it in a request body would silently be ignored server-side.
- **`/user/logout` returns plain text on success but JSON on error.** `api.js` handles both transparently; nothing to configure.
- **A promoted/demoted user is force-logged-out** (their session gets revoked server-side) — the Users page tells the admin this when saving a role change.
