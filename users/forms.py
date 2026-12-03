from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Profile

class UserRegisterForm(UserCreationForm):
    email = forms.EmailField(required=True, label="Email")

    class Meta:
        model = User
        fields = ['username', 'email']

class UserUpdateForm(forms.ModelForm):
    email = forms.EmailField(required=True, label="Email")

    class Meta:
        model = User
        fields = ['username', 'email']

class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['avatar', 'cover', 'bio', 'location', 'website', 'role']
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 4}),
            'location': forms.TextInput(attrs={'placeholder': 'Город, Страна'}),
            'website': forms.URLInput(attrs={'placeholder': 'https://example.com'}),
            'role': forms.Select(attrs={'class': 'form-control'}),
        }
        labels = {
            'role': 'Тип аккаунта',
        }
        help_texts = {
            'role': 'Выберите "Исполнитель", чтобы загружать треки',
        }
