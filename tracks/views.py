from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.contrib import messages
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from .models import Track
from .forms import TrackForm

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
