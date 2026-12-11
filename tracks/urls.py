from django.urls import path
from . import views

urlpatterns = [
    # Track URLs
    path('upload/', views.upload_track, name='upload_track'),
    path('<int:pk>/', views.track_detail, name='track_detail'),
    path('<int:pk>/edit/', views.edit_track, name='edit_track'),
    path('<int:pk>/delete/', views.delete_track, name='delete_track'),
    path('<int:pk>/like/', views.track_like, name='track_like'),
    path('<int:pk>/repost/', views.track_repost, name='track_repost'),
    path('<int:pk>/comment/', views.track_comment, name='track_comment'),
    path('comment/<int:pk>/delete/', views.track_comment_delete, name='track_comment_delete'),

    # Playlist URLs
    path('playlists/', views.playlist_list, name='playlist_list'),
    path('playlists/create/', views.playlist_create, name='playlist_create'),
    path('playlists/<int:pk>/', views.playlist_detail, name='playlist_detail'),
    path('playlists/<int:pk>/edit/', views.playlist_edit, name='playlist_edit'),
    path('playlists/<int:pk>/delete/', views.playlist_delete, name='playlist_delete'),

    # Follow URLs
    path('follow/<int:pk>/', views.follow_user, name='follow_user'),
]
