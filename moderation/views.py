from django.contrib import messages
from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render

from tracks.models import Track
from .decorators import moderator_required


def can_delete(moderator, target):
    """Нельзя удалить себя, суперпользователя и другого модератора."""
    if target == moderator or target.is_superuser:
        return False
    profile = getattr(target, 'profile', None)
    return not (profile and profile.is_moderator)


@moderator_required
def panel(request):
    users = User.objects.select_related('profile').order_by('username')
    return render(request, 'moderation/panel.html', {
        'tracks': Track.objects.select_related('author').order_by('-created_at'),
        'accounts': [(account, can_delete(request.user, account)) for account in users],
    })


@moderator_required
def delete_user(request, pk):
    account = get_object_or_404(User, pk=pk)
    if not can_delete(request.user, account):
        raise PermissionDenied

    if request.method == 'POST':
        username = account.username
        account.delete()  # вместе с профилем, треками и файлами
        messages.success(request, f'Аккаунт «{username}» удалён.')
        return redirect('moderation_panel')

    return render(request, 'moderation/user_confirm_delete.html', {
        'account': account,
        'tracks_count': Track.objects.filter(author=account).count(),
    })
