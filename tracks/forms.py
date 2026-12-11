from django import forms
from .models import Track, Playlist, TrackComment

class TrackForm(forms.ModelForm):
    class Meta:
        model = Track
        fields = ['title', 'description', 'cover', 'audio_file']

    def clean_audio_file(self):
        file = self.cleaned_data.get('audio_file')
        if file:
            if not file.name.lower().endswith(('.mp3', '.wav', '.ogg')):
                raise forms.ValidationError("Разрешены только аудиофайлы форматов .mp3, .wav или .ogg!")
        return file


class PlaylistForm(forms.ModelForm):
    tracks = forms.ModelMultipleChoiceField(
        queryset=Track.objects.none(),
        required=False,
        widget=forms.CheckboxSelectMultiple,
        label="Треки"
    )

    class Meta:
        model = Playlist
        fields = ['title', 'description', 'cover', 'tracks', 'is_public']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        if user:
            self.fields['tracks'].queryset = Track.objects.filter(author=user).order_by('-created_at')


class TrackCommentForm(forms.ModelForm):
    class Meta:
        model = TrackComment
        fields = ['text']
        widgets = {
            'text': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Напишите комментарий...'}),
        }
        labels = {
            'text': '',
        }
