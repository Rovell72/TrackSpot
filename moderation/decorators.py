from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied


def moderator_required(view):
    """Гостя отправляет на вход, обычному пользователю отвечает 403."""
    @login_required
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not request.user.profile.is_moderator:
            raise PermissionDenied
        return view(request, *args, **kwargs)
    return wrapper
