# Personal Blog API

A small Flask-based REST API for a personal/multi-author blog: users, categories, articles, and comments, with role-based permissions and token-based session auth. Data is persisted as JSON files on disk (no external database).

This is a learning project — see [Known Limitations](#known-limitations) at the bottom for an honest list of what's not production-grade yet.

## Tech Stack

- **Python 3** + **Flask** — HTTP layer and routing
- **flask-cors** — CORS support
- **bcrypt** — password hashing
- **APScheduler** — background cron job for cleanup
- JSON files on disk — persistence (no SQL/NoSQL database)

## Project Structure

```
app.py                          # entrypoint
controllers/
  main_controller.py            # Flask app factory, blueprint registration
  article_controller.py         # /article routes
  category_controller.py        # /category, /categories routes
  comment_controller.py         # /comment routes
  user_controller.py            # /user routes
  controller_helper.py          # shared error -> JSON response mapping
services/
  article_service.py
  category_service.py
  comment_service.py
  user_service.py
  service_helper.py             # cross-service helpers (path building, validation, user-active checks)
security/
  auth.py                       # auth/authorization decorators
  session.py                    # in-memory token session store
models/
  schemas.py                    # dataclasses (User, Category, Article, Comment) + constants
database/data_layer/
  rw.py                         # load/save/delete against JSON files
  db_helper.py                  # path resolution, directory scanning
scheduled_cleanup.py            # nightly job: purge deleted users' articles/comments
```

## Setup

**Requirements:** Python 3.10+

```bash
pip install flask flask-cors bcrypt apscheduler
```

**Permissions file:** the app reads `database/storage/users/permission.json` on startup (via `LOADED_PERMISSIONS`) to know what each role can do. It must map role name -> controller -> allowed actions, e.g.:

```json
{
  "admin": {
    "article": ["create", "update", "delete"],
    "category": ["create", "delete", "read", "read_categories"],
    "comment": ["create", "update", "delete"],
    "user": ["create", "update", "update_role", "update_password", "delete", "read", "read_users"]
  },
  "author": {
    "article": ["create", "update"],
    "comment": ["create", "update"]
  }
}
```

This file is not created automatically — you need to add it before permission-gated routes will work.

## Running

```bash
python app.py
```

Starts the API on `http://localhost:8080` with Flask's debug mode on (dev only — see limitations).

## Data Model

| Entity | Key fields |
|---|---|
| **User** | `id` (email), `firstname`, `lastname`, `password` (hashed), `role` (`admin`/`author`), `is_deleted` |
| **Category** | `id` (name), `parent_id` (max 2 levels: parent → child) |
| **Article** | `id`, `user_id`, `category_id`, `heading`, `sub_heading`, `body`, `tags`, `reference` |
| **Comment** | `id`, `comment`, `parent_id` (for threading), `article_id`, `user_id` |

Articles are stored one-file-per-article, under a path derived from category (and parent category, if any) and author: `articles/<category>[/<parent_category>]/<user_id>/<article_id>.json`.

## Auth Model

- **Login** (`GET /user/login`) verifies credentials and issues a bearer token via `Authorization: Bearer <token>`, valid 24h, held in memory (server restart clears all sessions).
- **`require_authorization(permission_needed)`** — used on most routes; checks the token is valid and the session's role has the given `controller:action` permission. For article/comment write routes, it also confirms the acting session's user matches the `user_id` being written (own-content only).
- **`required_authentication`** — used on login/add-user routes, which don't have a token yet to check against a permission set.

## API Reference

### User
| Method | Route | Auth | Notes |
|---|---|---|---|
| GET | `/user/login?user_id=&password=` | none (issues token) | |
| GET | `/user/logout?user_id=` | none | revokes all sessions for that user |
| POST | `/user/add` | none (issues token) | body: user fields |
| PUT | `/user/update` | `user:update` | body: `id`, `firstname`, `lastname` |
| PUT | `/user/update/password` | `user:update_password` | body: `id`, `password` |
| PUT | `/user/update/role?user_id=&role=` | `user:update_role` | |
| DELETE | `/user/delete?user_id=` | `user:delete` | soft delete |
| GET | `/user?user_id=` | `user:read` | |
| GET | `/users` | `user:read_users` | |

### Category
| Method | Route | Auth |
|---|---|---|
| POST | `/category/add` | `category:create` |
| DELETE | `/category/delete?id=` | `category:delete` |
| GET | `/category?id=` | `category:read` |
| GET | `/categories` | `category:read_categories` |

### Article
| Method | Route | Auth |
|---|---|---|
| POST | `/article/add` | `article:create` |
| PUT | `/article/update` | `article:update` |
| DELETE | `/article/delete?id=&user_id=&category_id=` | `article:delete` |
| GET | `/article?user_id=&category_id=` | public |
| GET | `/article/user?id=&user_id=&category_id=` | public |

### Comment
| Method | Route | Auth |
|---|---|---|
| POST | `/comment/add` | `comment:create` |
| PUT | `/comment/update` | `comment:update` |
| DELETE | `/comment/delete?id=&article_id=` | `comment:delete` |
| GET | `/comment?article_id=` | public |

## Background Jobs

`scheduled_cleanup.py` runs daily at 03:00: finds soft-deleted users, removes their articles (which cascades to deleting each article's comments), then purges the user records.

## Known Limitations

- **Dev mode only.** `app.run(debug=True)` should not be exposed publicly — Flask's debugger is an RCE risk if reachable.
- **In-memory sessions.** All active sessions are lost on restart; there's no persistence or horizontal scaling story for auth state.
- **No file locking.** Concurrent writes to the same JSON file (e.g. two simultaneous edits to one article) can race.
- **Role changes don't revoke existing sessions.** A user's permission set is baked into their token at login time; changing their role doesn't affect already-issued tokens until they expire or re-login.
- Not intended for concurrent/production traffic — this is a single-writer, file-backed learning project.
https://roadmap.sh/projects/personal-blog