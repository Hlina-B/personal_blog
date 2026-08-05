(function () {
  async function render(container, params) {
    const { userId, categoryId, articleId } = params;
    container.innerHTML = `<p class="muted">Loading article…</p>`;

    let data;
    try {
      data = await App.api.getArticle(articleId, userId, categoryId);
    } catch (e) {
      container.innerHTML = `<p class="error">Couldn't load article: ${App.ui.escapeHtml(e.message)}</p>`;
      return;
    }
    const article = data && Object.values(data)[0];
    if (!article) {
      container.innerHTML = `<p class="error">This article doesn't exist, or was removed.</p>`;
      return;
    }

    const tags = App.ui.tagList(article.tags);
    const refs = App.ui.tagList(article.reference);

    container.innerHTML = `
      <article class="paper-panel article-panel">
        <p class="call-number">${App.ui.escapeHtml(article.category_id)} · ${App.ui.formatDate(article.created_date)}${
      article.update_date ? " · updated " + App.ui.formatDate(article.update_date) : ""
    }</p>
        <h1>${App.ui.escapeHtml(article.heading)}</h1>
        ${article.sub_heading ? `<p class="sub">${App.ui.escapeHtml(article.sub_heading)}</p>` : ""}
        <div class="body-text">${App.ui.escapeHtml(article.body).replace(/\n/g, "<br>")}</div>
        ${tags.length ? `<div class="tag-row">${tags.map((t) => `<span class="tag">${App.ui.escapeHtml(t)}</span>`).join("")}</div>` : ""}
        ${refs.length ? `<p class="refs"><strong>References:</strong> ${refs.map((r) => App.ui.escapeHtml(r)).join(", ")}</p>` : ""}
      </article>
      <section class="comments">
        <h2>Comments</h2>
        <div id="commentForm"></div>
        <div id="commentList"><p class="muted">Loading comments…</p></div>
      </section>
    `;

    const formHost = container.querySelector("#commentForm");
    if (App.state.isLoggedIn()) {
      formHost.innerHTML = `
        <form id="addCommentForm" class="inline-form">
          <textarea name="comment" placeholder="Add a comment…" required></textarea>
          <button type="submit" class="btn">Post comment</button>
        </form>`;
      formHost.querySelector("#addCommentForm").addEventListener("submit", async (e) => {
        e.preventDefault();
        const text = e.target.comment.value.trim();
        if (!text) return;
        try {
          await App.api.addComment({
            user_id: App.state.getUserId(),
            article_id: articleId,
            comment: text,
          });
          e.target.reset();
          App.ui.toast("Comment posted.");
          loadComments();
        } catch (err) {
          App.ui.toast(err.message, "error");
        }
      });
    } else {
      formHost.innerHTML = `<p class="muted"><a href="#/login">Log in</a> to leave a comment.</p>`;
    }

    async function loadComments() {
      const listEl = container.querySelector("#commentList");
      let comments;
      try {
        comments = await App.api.getComments(articleId);
      } catch (e) {
        listEl.innerHTML = `<p class="error">Couldn't load comments: ${App.ui.escapeHtml(e.message)}</p>`;
        return;
      }
      const all = Object.values(comments || {});
      if (all.length === 0) {
        listEl.innerHTML = `<p class="muted">No comments yet.</p>`;
        return;
      }
      all.sort((a, b) => (a.created_date || "").localeCompare(b.created_date || ""));
      const me = App.state.getUserId();
      listEl.innerHTML = all
        .map((c) => {
          const mine = me && c.user_id === me;
          return `
            <div class="comment ${c.parent_id ? "reply" : ""}" data-id="${c.id}">
              <p class="meta">${App.ui.escapeHtml(c.user_id)} · ${App.ui.formatDate(c.created_date)}</p>
              <p class="text">${App.ui.escapeHtml(c.comment)}</p>
              ${mine ? `<button class="link-btn danger" data-delete="${c.id}">Delete</button>` : ""}
            </div>`;
        })
        .join("");

      listEl.querySelectorAll("[data-delete]").forEach((btn) => {
        btn.addEventListener("click", async () => {
          if (!confirm("Delete this comment?")) return;
          try {
            await App.api.deleteComment(btn.dataset.delete, articleId);
            App.ui.toast("Comment deleted.");
            loadComments();
          } catch (err) {
            App.ui.toast(err.message, "error");
          }
        });
      });
    }

    loadComments();
  }

  window.App = window.App || {};
  App.views = App.views || {};
  App.views.article = render;
})();
