from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Count, Exists, OuterRef
from .forms import UserRegisterForm, UserUpdateForm, ProfileUpdateForm
from tracks.models import Track, Playlist, Follow, TrackLike, TrackRepost


def register(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Аккаунт создан! Добро пожаловать.')
            return redirect('home')
    else:
        form = UserRegisterForm()
    return render(request, 'users/register.html', {'form': form})


@login_required
def profile(request):
    tracks = Track.objects.filter(author=request.user).select_related('author', 'author__profile').order_by('-created_at')

    tracks = tracks.annotate(
        likes_count_annotated=Count('likes', distinct=True),
        reposts_count_annotated=Count('reposts', distinct=True),
        comments_count_annotated=Count('comments', distinct=True),
    )

    tracks = tracks.annotate(
        user_liked=Exists(
            TrackLike.objects.filter(user=request.user, track=OuterRef('pk'))
        ),
        user_reposted=Exists(
            TrackRepost.objects.filter(user=request.user, track=OuterRef('pk'))
        ),
    )

    playlists = Playlist.objects.filter(user=request.user).order_by('-created_at')

    liked_tracks = Track.objects.filter(likes__user=request.user).select_related('author', 'author__profile').order_by('-likes__created_at')

    reposted_tracks = Track.objects.filter(reposts__user=request.user).select_related('author', 'author__profile').order_by('-reposts__created_at')

    context = {
        'profile_user': request.user,
        'tracks': tracks,
        'tracks_count': tracks.count(),
        'playlists': playlists,
        'playlists_count': playlists.count(),
        'liked_tracks': liked_tracks,
        'likes_count': liked_tracks.count(),
        'reposted_tracks': reposted_tracks,
        'reposts_count': reposted_tracks.count(),
        'is_own_profile': True,
        'followers_count': request.user.followers.count(),
        'following_count': request.user.following.count(),
    }
    return render(request, 'users/profile.html', context)


def public_profile(request, username):
    profile_user = get_object_or_404(User, username=username)
    is_own_profile = request.user.is_authenticated and request.user == profile_user

    tracks = Track.objects.filter(author=profile_user).select_related('author', 'author__profile').order_by('-created_at')

    tracks = tracks.annotate(
        likes_count_annotated=Count('likes', distinct=True),
        reposts_count_annotated=Count('reposts', distinct=True),
        comments_count_annotated=Count('comments', distinct=True),
    )

    if request.user.is_authenticated:
        tracks = tracks.annotate(
            user_liked=Exists(
                TrackLike.objects.filter(user=request.user, track=OuterRef('pk'))
            ),
            user_reposted=Exists(
                TrackRepost.objects.filter(user=request.user, track=OuterRef('pk'))
            ),
        )

    if is_own_profile:
        playlists = Playlist.objects.filter(user=profile_user).order_by('-created_at')
    else:
        playlists = Playlist.objects.filter(user=profile_user, is_public=True).order_by('-created_at')

    liked_tracks = []
    if is_own_profile:
        liked_tracks = Track.objects.filter(likes__user=profile_user).select_related('author', 'author__profile').order_by('-likes__created_at')

    reposted_tracks = []
    if is_own_profile:
        reposted_tracks = Track.objects.filter(reposts__user=profile_user).select_related('author', 'author__profile').order_by('-reposts__created_at')

    user_following = False
    if request.user.is_authenticated and not is_own_profile:
        user_following = Follow.objects.filter(follower=request.user, followed=profile_user).exists()

    context = {
        'profile_user': profile_user,
        'tracks': tracks,
        'tracks_count': tracks.count(),
        'playlists': playlists,
        'playlists_count': playlists.count(),
        'liked_tracks': liked_tracks,
        'likes_count': liked_tracks.count() if is_own_profile else 0,
        'reposted_tracks': reposted_tracks,
        'reposts_count': reposted_tracks.count() if is_own_profile else 0,
        'is_own_profile': is_own_profile,
        'user_following': user_following,
        'followers_count': profile_user.followers.count(),
        'following_count': profile_user.following.count(),
    }
    return render(request, 'users/profile.html', context)


@login_required
def profile_edit(request):
    if request.method == 'POST':
        u_form = UserUpdateForm(request.POST, instance=request.user)
        p_form = ProfileUpdateForm(request.POST, request.FILES, instance=request.user.profile)

        if u_form.is_valid() and p_form.is_valid():
            u_form.save()
            p_form.save()
            messages.success(request, 'Профиль обновлён.')
            return redirect('profile')
    else:
        u_form = UserUpdateForm(instance=request.user)
        p_form = ProfileUpdateForm(instance=request.user.profile)

    context = {
        'u_form': u_form,
        'p_form': p_form
    }
    return render(request, 'users/profile_edit.html', context)


def password_reset_request(request):
    if request.method == 'POST':
        email = request.POST.get('email', '').strip().lower()
        # пустой email и модераторы через эту форму не восстанавливаются
        user = User.objects.filter(email__iexact=email).first() if email else None
        if user and not user.profile.is_moderator:
            request.session['reset_user_id'] = user.id
            return redirect('password_reset_set')
        messages.error(request, 'Пользователь с таким email не найден.')
    return render(request, 'users/password_reset.html')


def password_reset_set(request):
    user_id = request.session.get('reset_user_id')
    if not user_id:
        return redirect('password_reset')

    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        request.session.pop('reset_user_id', None)
        return redirect('password_reset')

    if user.profile.is_moderator:
        request.session.pop('reset_user_id', None)
        return redirect('password_reset')

    if request.method == 'POST':
        pwd1 = request.POST.get('password1', '')
        pwd2 = request.POST.get('password2', '')
        if pwd1 and pwd1 == pwd2:
            user.set_password(pwd1)
            user.save()
            request.session.pop('reset_user_id', None)
            messages.success(request, 'Пароль изменён. Войдите с новым паролем.')
            return redirect('login')
        messages.error(request, 'Пароли не совпадают или пустые.')

    return render(request, 'users/password_reset_set.html', {'reset_user': user})
