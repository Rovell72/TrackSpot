from django.shortcuts import render

from django.db.models import Count, Exists, OuterRef

from tracks.models import Track, TrackLike, TrackRepost


def index(request):
    tracks = Track.objects.all().order_by('-created_at').annotate(
        likes_count_annotated=Count('likes', distinct=True),
        reposts_count_annotated=Count('reposts', distinct=True),
        comments_count_annotated=Count('comments', distinct=True),
    )
    if request.user.is_authenticated:
        tracks = tracks.annotate(
            user_liked=Exists(TrackLike.objects.filter(user=request.user, track=OuterRef('pk'))),
            user_reposted=Exists(TrackRepost.objects.filter(user=request.user, track=OuterRef('pk'))),
        )
    return render(request, 'index.html', {'tracks': tracks})
