from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('register/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='users/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='home'), name='logout'),
    path('profile/', views.profile, name='profile'),
    path('profile/edit/', views.profile_edit, name='profile_edit'),
    path('@<str:username>/', views.public_profile, name='public_profile'),

    path('password-reset/', views.password_reset_request, name='password_reset'),
    path('password-reset/set/', views.password_reset_set, name='password_reset_set'),
]
