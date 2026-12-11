from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.http import HttpResponseForbidden, JsonResponse
from django.contrib import messages
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST
from django.db.models import Count, Exists, OuterRef
from .models import Track, Playlist, TrackLike, TrackRepost, TrackComment, Follow
from .forms import TrackForm, PlaylistForm, TrackCommentForm


@login_required
def upload_track(request):
    if request.method == 'POST':
        form = TrackForm(request.POST, request.FILES)
        if form.is_valid():
            track = form.save(commit=False)
            track.author = request.user
            track.save()
            messages.success(request, 'Трек загружен!')
            return redirect('home')
    else:
        form = TrackForm()

    return render(request, 'tracks/track_form.html', {'form': form, 'title': 'Загрузить трек'})

@login_required
def edit_track(request, pk):
    track = get_object_or_404(Track, pk=pk)
    if track.author != request.user:
        return HttpResponseForbidden("Вы не можете редактировать чужой трек.")

    if request.method == 'POST':
        form = TrackForm(request.POST, request.FILES, instance=track)
        if form.is_valid():
            form.save()
            messages.success(request, 'Трек обновлён.')
            return redirect('home')
    else:
        form = TrackForm(instance=track)

    return render(request, 'tracks/track_form.html', {'form': form, 'title': 'Редактировать трек'})

@login_required
def delete_track(request, pk):
    track = get_object_or_404(Track, pk=pk)
    if track.author != request.user and not request.user.profile.is_moderator:
        return HttpResponseForbidden("Вы не можете удалить чужой трек.")

    # куда вернуться после удаления (например, в модерпанель)
    next_url = request.POST.get('next') or request.GET.get('next', '')
    if not url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        next_url = reverse('home')

    if request.method == 'POST':
        track.delete()
        messages.success(request, 'Трек удалён.')
        return redirect(next_url)

    return render(request, 'tracks/track_confirm_delete.html', {'track': track, 'next_url': next_url})


@login_required
def playlist_list(request):
    playlists = Playlist.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'tracks/playlist_list.html', {'playlists': playlists})


@login_required
def playlist_create(request):
    if request.method == 'POST':
        form = PlaylistForm(request.POST, request.FILES, user=request.user)
        if form.is_valid():
            playlist = form.save(commit=False)
            playlist.user = request.user
            playlist.save()
            form.save_m2m()
            messages.success(request, 'Плейлист создан!')
            return redirect('playlist_detail', pk=playlist.pk)
    else:
        form = PlaylistForm(user=request.user)

    return render(request, 'tracks/playlist_form.html', {'form': form, 'title': 'Создать плейлист'})


@login_required
def playlist_edit(request, pk):
    playlist = get_object_or_404(Playlist, pk=pk, user=request.user)

    if request.method == 'POST':
        form = PlaylistForm(request.POST, request.FILES, instance=playlist, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Плейлист обновлён.')
            return redirect('playlist_detail', pk=playlist.pk)
    else:
        form = PlaylistForm(instance=playlist, user=request.user)

    return render(request, 'tracks/playlist_form.html', {'form': form, 'title': 'Редактировать плейлист', 'playlist': playlist})


@login_required
def playlist_delete(request, pk):
    playlist = get_object_or_404(Playlist, pk=pk, user=request.user)

    if request.method == 'POST':
        playlist.delete()
        messages.success(request, 'Плейлист удалён.')
        return redirect('playlist_list')

    return render(request, 'tracks/playlist_confirm_delete.html', {'playlist': playlist})


def playlist_detail(request, pk):
    playlist = get_object_or_404(Playlist, pk=pk)
    if not playlist.is_public and playlist.user != request.user:
        return HttpResponseForbidden("Этот плейлист приватный.")

    tracks = playlist.tracks.select_related('author', 'author__profile').order_by('-created_at')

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

    return render(request, 'tracks/playlist_detail.html', {'playlist': playlist, 'tracks': tracks})


@require_POST
@login_required
def track_like(request, pk):
    track = get_object_or_404(Track, pk=pk)
    like, created = TrackLike.objects.get_or_create(user=request.user, track=track)

    if not created:
        like.delete()
        liked = False
    else:
        liked = True

    return JsonResponse({
        'liked': liked,
        'likes_count': track.likes_count,
    })


@require_POST
@login_required
def track_repost(request, pk):
    track = get_object_or_404(Track, pk=pk)
    repost, created = TrackRepost.objects.get_or_create(user=request.user, track=track)

    if not created:
        repost.delete()
        reposted = False
    else:
        reposted = True

    return JsonResponse({
        'reposted': reposted,
        'reposts_count': track.reposts_count,
    })


@require_POST
@login_required
def track_comment(request, pk):
    track = get_object_or_404(Track, pk=pk)
    form = TrackCommentForm(request.POST)

    if form.is_valid():
        comment = form.save(commit=False)
        comment.user = request.user
        comment.track = track
        comment.save()

        return JsonResponse({
            'success': True,
            'comment': {
                'id': comment.id,
                'user': comment.user.username,
                'user_avatar': comment.user.profile.avatar.url if comment.user.profile.avatar else None,
                'text': comment.text,
                'created_at': comment.created_at.strftime('%d.%m.%Y %H:%M'),
            },
            'comments_count': track.comments_count,
        })

    return JsonResponse({'success': False, 'errors': form.errors}, status=400)


@login_required
def track_comment_delete(request, pk):
    comment = get_object_or_404(TrackComment, pk=pk, user=request.user)
    track = comment.track

    if request.method == 'POST':
        comment.delete()
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'success': True, 'comments_count': track.comments_count})
        messages.success(request, 'Комментарий удалён.')
        return redirect('track_detail', pk=track.pk)

    return render(request, 'tracks/comment_confirm_delete.html', {'comment': comment})


@require_POST
@login_required
def follow_user(request, pk):
    user_to_follow = get_object_or_404(User, pk=pk)

    if user_to_follow == request.user:
        return JsonResponse({'success': False, 'error': 'Нельзя подписаться на себя'}, status=400)

    follow, created = Follow.objects.get_or_create(follower=request.user, followed=user_to_follow)

    if not created:
        follow.delete()
        following = False
    else:
        following = True

    return JsonResponse({
        'following': following,
        'followers_count': user_to_follow.followers.count(),
    })


def track_detail(request, pk):
    track = get_object_or_404(Track, pk=pk)
    comments = track.comments.select_related('user__profile').all()
    comment_form = TrackCommentForm()

    user_liked = False
    user_reposted = False
    user_following = False

    if request.user.is_authenticated:
        user_liked = TrackLike.objects.filter(user=request.user, track=track).exists()
        user_reposted = TrackRepost.objects.filter(user=request.user, track=track).exists()
        user_following = Follow.objects.filter(follower=request.user, followed=track.author).exists()

    context = {
        'track': track,
        'comments': comments,
        'comment_form': comment_form,
        'user_liked': user_liked,
        'user_reposted': user_reposted,
        'user_following': user_following,
    }
    return render(request, 'tracks/track_detail.html', context)
