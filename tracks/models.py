from django.db import models
from django.contrib.auth.models import User


class Track(models.Model):
    author = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Исполнитель", related_name='tracks')
    title = models.CharField(max_length=150, verbose_name="Название трека")
    description = models.TextField(blank=True, verbose_name="Описание")
    cover = models.ImageField(upload_to='covers/', blank=True, null=True, verbose_name="Обложка")
    audio_file = models.FileField(upload_to='tracks/', verbose_name="Аудиофайл (MP3/WAV)")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата загрузки")

    def __str__(self):
        return f"{self.author.username} - {self.title}"

    @property
    def likes_count(self):
        return self.likes.count()

    @property
    def reposts_count(self):
        return self.reposts.count()

    @property
    def comments_count(self):
        return self.comments.count()


class Playlist(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Владелец", related_name='playlists')
    title = models.CharField(max_length=150, verbose_name="Название плейлиста")
    description = models.TextField(blank=True, verbose_name="Описание")
    cover = models.ImageField(upload_to='playlist_covers/', blank=True, null=True, verbose_name="Обложка")
    tracks = models.ManyToManyField(Track, blank=True, related_name='playlists', verbose_name="Треки")
    is_public = models.BooleanField(default=True, verbose_name="Публичный")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Плейлист"
        verbose_name_plural = "Плейлисты"

    def __str__(self):
        return f"{self.user.username} — {self.title}"

    @property
    def tracks_count(self):
        return self.tracks.count()

    @property
    def duration(self):
        # Could be calculated from track durations if we add duration field
        return 0


class TrackLike(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Пользователь", related_name='track_likes')
    track = models.ForeignKey(Track, on_delete=models.CASCADE, verbose_name="Трек", related_name='likes')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата")

    class Meta:
        unique_together = ['user', 'track']
        ordering = ['-created_at']
        verbose_name = "Лайк трека"
        verbose_name_plural = "Лайки треков"

    def __str__(self):
        return f"{self.user.username} ❤ {self.track.title}"


class TrackRepost(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Пользователь", related_name='track_reposts')
    track = models.ForeignKey(Track, on_delete=models.CASCADE, verbose_name="Трек", related_name='reposts')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата")

    class Meta:
        unique_together = ['user', 'track']
        ordering = ['-created_at']
        verbose_name = "Репост трека"
        verbose_name_plural = "Репосты треков"

    def __str__(self):
        return f"{self.user.username} 🔁 {self.track.title}"


class TrackComment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Пользователь", related_name='track_comments')
    track = models.ForeignKey(Track, on_delete=models.CASCADE, verbose_name="Трек", related_name='comments')
    text = models.TextField(max_length=1000, verbose_name="Комментарий")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")

    class Meta:
        ordering = ['created_at']
        verbose_name = "Комментарий к треку"
        verbose_name_plural = "Комментарии к трекам"

    def __str__(self):
        return f"{self.user.username}: {self.text[:50]}"


class Follow(models.Model):
    follower = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Подписчик", related_name='following')
    followed = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="На кого подписан", related_name='followers')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата")

    class Meta:
        unique_together = ['follower', 'followed']
        ordering = ['-created_at']
        verbose_name = "Подписка"
        verbose_name_plural = "Подписки"

    def __str__(self):
        return f"{self.follower.username} → {self.followed.username}"
