from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone

class Profile(models.Model):
    ROLE_CHOICES = (
        ('artist', 'Автор'),
        ('moderator', 'Модератор'),
    )

    user = models.OneToOneField(User, on_delete=models.CASCADE, verbose_name="Пользователь", related_name='profile')
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True, verbose_name="Аватар")
    cover = models.ImageField(upload_to='covers/', blank=True, null=True, verbose_name="Обложка профиля")
    bio = models.TextField(max_length=500, blank=True, verbose_name="О себе")
    location = models.CharField(max_length=100, blank=True, verbose_name="Город/Страна")
    website = models.URLField(blank=True, verbose_name="Веб-сайт")
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='artist', verbose_name="Уровень доступа")
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"Профиль {self.user.username} ({self.get_role_display()})"

    @property
    def is_moderator(self):
        return self.role == 'moderator' or self.user.is_superuser

    @property
    def tracks_count(self):
        return self.user.tracks.count()

    @property
    def followers_count(self):
        return self.user.followers.count()

    @property
    def following_count(self):
        return self.user.following.count()

    @property
    def playlists_count(self):
        return self.user.playlists.count()

    @property
    def likes_count(self):
        return self.user.track_likes.count()

    @property
    def reposts_count(self):
        return self.user.track_reposts.count()

    @property
    def comments_count(self):
        return self.user.track_comments.count()

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    instance.profile.save()
