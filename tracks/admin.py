from django.contrib import admin

from .models import Track, Playlist, TrackLike, TrackRepost, TrackComment, Follow

admin.site.register(Track)
admin.site.register(Playlist)
admin.site.register(TrackLike)
admin.site.register(TrackRepost)
admin.site.register(TrackComment)
admin.site.register(Follow)