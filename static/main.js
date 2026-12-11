(function() {
    'use strict';

    const csrfToken = document.querySelector('meta[name="csrf-token"]')?.content ||
                      document.querySelector('[name=csrfmiddlewaretoken]')?.value;

    function getHeaders(includeContentType = false) {
        const headers = {
            'X-CSRFToken': csrfToken,
            'X-Requested-With': 'XMLHttpRequest',
        };
        if (includeContentType) {
            headers['Content-Type'] = 'application/x-www-form-urlencoded';
        }
        return headers;
    }

    /* ===== Init ===== */
    function init() {
        document.querySelectorAll('.btn-like[data-track-id]').forEach(btn => {
            btn.addEventListener('click', () => handleLikeClick(btn));
        });

        document.querySelectorAll('.btn-repost[data-track-id]').forEach(btn => {
            btn.addEventListener('click', () => handleRepostClick(btn));
        });

        document.querySelectorAll('.btn-follow[data-user-id]').forEach(btn => {
            btn.addEventListener('click', () => handleFollowClick(btn));
        });

        document.querySelectorAll('.comment-form[data-track-id]').forEach(form => {
            handleCommentForm(form);
        });

        document.querySelectorAll('.comment__delete-form').forEach(form => {
            handleCommentDelete(form);
        });
    }

    function handleLikeClick(button) {
        const trackId = button.dataset.trackId;
        const countEl = button.querySelector('.like-count, .like-count-main');
        const svg = button.querySelector('svg');

        fetch(`/tracks/${trackId}/like/`, {
            method: 'POST',
            headers: getHeaders(true)
        })
        .then(r => {
            if (!r.ok) throw new Error(`HTTP ${r.status}`);
            return r.json();
        })
        .then(data => {
            button.classList.toggle('active', data.liked);
            if (countEl) countEl.textContent = data.likes_count;
            if (svg) {
                svg.setAttribute('fill', data.liked ? 'currentColor' : 'none');
            }
        })
        .catch(err => console.error('Like error:', err));
    }

    function handleRepostClick(button) {
        const trackId = button.dataset.trackId;
        const countEl = button.querySelector('.repost-count, .repost-count-main');

        fetch(`/tracks/${trackId}/repost/`, {
            method: 'POST',
            headers: getHeaders(true)
        })
        .then(r => {
            if (!r.ok) throw new Error(`HTTP ${r.status}`);
            return r.json();
        })
        .then(data => {
            button.classList.toggle('active', data.reposted);
            if (countEl) countEl.textContent = data.reposts_count;
        })
        .catch(err => console.error('Repost error:', err));
    }

    function handleFollowClick(button) {
        const userId = button.dataset.userId;
        const countEl = document.querySelector('.followers-count');

        fetch(`/tracks/follow/${userId}/`, {
            method: 'POST',
            headers: getHeaders(false)
        })
        .then(r => {
            if (!r.ok) throw new Error(`HTTP ${r.status}`);
            return r.json();
        })
        .then(data => {
            button.classList.toggle('following', data.following);
            button.textContent = data.following ? 'Отписаться' : 'Подписаться';
            if (countEl) countEl.textContent = data.followers_count;
        })
        .catch(err => console.error('Follow error:', err));
    }

    function handleCommentForm(form) {
        form.addEventListener('submit', function(e) {
            e.preventDefault();

            const trackId = form.dataset.trackId;
            const formData = new FormData(form);
            const submitBtn = form.querySelector('.comment-form__submit, button[type="submit"]');
            const originalText = submitBtn?.textContent || 'Отправить';

            if (submitBtn) {
                submitBtn.disabled = true;
                submitBtn.textContent = 'Отправка...';
            }

            fetch(`/tracks/${trackId}/comment/`, {
                method: 'POST',
                headers: {
                    'X-CSRFToken': csrfToken,
                    'X-Requested-With': 'XMLHttpRequest'
                },
                body: formData
            })
            .then(r => r.json())
            .then(data => {
                if (data.success) {
                    const textarea = form.querySelector('textarea');
                    if (textarea) textarea.value = '';

                    const commentsList = document.getElementById('comments-list');
                    const emptyState = commentsList?.querySelector('.comments-empty');

                    if (emptyState) {
                        emptyState.remove();
                    }

                    if (commentsList && data.comment) {
                        const commentHtml = `
                            <article class="comment" id="comment-${data.comment.id}">
                                <div class="comment__avatar">
                                    ${data.comment.user_avatar ?
                                        `<img src="${data.comment.user_avatar}" alt="${data.comment.user}">` :
                                        `<div class="avatar-placeholder">${data.comment.user.slice(0,1).toUpperCase()}</div>`
                                    }
                                </div>
                                <div class="comment__body">
                                    <div class="comment__header">
                                        <a href="/users/@${data.comment.user}/" class="comment__author">${data.comment.user}</a>
                                        <time class="comment__time">${data.comment.created_at}</time>
                                    </div>
                                    <p class="comment__text">${data.comment.text}</p>
                                    ${data.comment.can_delete ? `
                                    <form method="POST" action="/tracks/comment/${data.comment.id}/delete/" class="comment__delete-form">
                                        <input type="hidden" name="csrfmiddlewaretoken" value="${csrfToken}">
                                        <button type="submit" class="comment__delete-btn" onclick="return confirm('Удалить комментарий?')">Удалить</button>
                                    </form>
                                    ` : ''}
                                </div>
                            </article>
                        `;
                        commentsList.insertAdjacentHTML('afterbegin', commentHtml);
                    }

                    const countEl = document.querySelector('.comments-count');
                    if (countEl) countEl.textContent = data.comments_count;

                    const commentBtnCount = document.querySelector('.btn-comment .comment-count, .btn-comment .comment-count-main');
                    if (commentBtnCount) commentBtnCount.textContent = data.comments_count;
                } else {
                    alert('Ошибка: ' + JSON.stringify(data.errors));
                }
            })
            .catch(err => {
                console.error('Comment error:', err);
                alert('Произошла ошибка при отправке комментария');
            })
            .finally(() => {
                if (submitBtn) {
                    submitBtn.disabled = false;
                    submitBtn.textContent = originalText;
                }
            });
        });
    }

    function handleCommentDelete(form) {
        form.addEventListener('submit', function(e) {
            if (!confirm('Удалить комментарий?')) {
                e.preventDefault();
            }
        });
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }

    window.TrackSpot = {
        init: init,
        handleLikeClick: handleLikeClick,
        handleRepostClick: handleRepostClick,
        handleFollowClick: handleFollowClick
    };
})();