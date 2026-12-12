const $ = id => document.getElementById(id);
const audio = $('audio'), cards = [...document.querySelectorAll('.card')];
let current = 0, shuffle = false, request = 0;
const time = s => Math.floor(s / 60) + ':' + String(Math.floor(s % 60)).padStart(2, '0');
const art = src => { if (!src) return '♫'; const i = new Image(); i.src = src; i.alt = ''; return i; };

const items = cards.map((card, n) => {
    const b = document.createElement('button');
    const a = document.createElement('span'), text = document.createElement('span');
    const t = document.createElement('b'), s = document.createElement('small');
    a.className = 'art'; a.append(art(card.dataset.cover));
    t.textContent = card.dataset.title; s.textContent = card.dataset.artist;
    text.append(t, s); b.append(a, text);
    b.onclick = () => load(n, true);
    card.querySelector('.card__play').onclick = () => load(n, true);
    $('queue').append(b);
    return b;
});

async function load(n, autoplay) {
    current = n;
    const id = ++request, d = cards[n].dataset;
    audio.pause(); audio.removeAttribute('src');
    $('title').textContent = d.title; $('artist').textContent = d.artist;
    $('art').replaceChildren(art(d.cover));
    items.forEach((b, i) => b.classList.toggle('active', i === n));
    $('seek').value = 0; $('seek').style.setProperty('--p', '0%');
    $('now').textContent = $('total').textContent = '0:00';
    const blob = await (await fetch(d.src)).blob();
    if (id !== request) return;
    URL.revokeObjectURL(audio.dataset.url);
    audio.src = audio.dataset.url = URL.createObjectURL(blob);
    if (autoplay) audio.play();
}
const step = dir => {
    let n = (current + dir + cards.length) % cards.length;
    if (shuffle && cards.length > 1) n = (current + 1 + Math.floor(Math.random() * (cards.length - 1))) % cards.length;
    load(n, true);
};
$('play').onclick = () => audio.paused ? audio.play() : audio.pause();
$('prev').onclick = () => step(-1);
$('next').onclick = () => step(1);
$('shuffle').onclick = e => { shuffle = !shuffle; e.target.classList.toggle('on', shuffle); };
$('repeat').onclick = e => { audio.loop = !audio.loop; e.target.classList.toggle('on', audio.loop); };
audio.onplay = () => $('play').textContent = '❚❚';
audio.onpause = () => $('play').textContent = '▶';
audio.onended = () => step(1);
audio.onloadedmetadata = () => $('total').textContent = time(audio.duration);
audio.ontimeupdate = () => {
    const p = audio.currentTime / audio.duration * 100 || 0;
    $('seek').value = p; $('seek').style.setProperty('--p', p + '%');
    $('now').textContent = time(audio.currentTime);
};
$('seek').oninput = e => { if (audio.duration) audio.currentTime = e.target.value / 100 * audio.duration; };
$('search').oninput = e => {
    const q = e.target.value.toLowerCase();
    cards.forEach((c, i) => c.hidden = items[i].hidden = !(c.dataset.title + ' ' + c.dataset.artist).toLowerCase().includes(q));
};



const setVolume = v => {
    audio.volume = v; audio.muted = v == 0;
    $('volume').value = v; $('volume').style.setProperty('--p', v * 100 + '%');
    $('mute').textContent = v == 0 ? '🔇' : '🔊';
    try { localStorage.setItem('volume', v); } catch (e) {}
};
$('volume').oninput = e => setVolume(+e.target.value);
let lastVolume = 1;
$('mute').onclick = () => {
    if (audio.volume > 0) { lastVolume = audio.volume; setVolume(0); } else setVolume(lastVolume || 1);
};
let saved = 1;
try { saved = parseFloat(localStorage.getItem('volume') ?? 1); } catch (e) {}
setVolume(isNaN(saved) ? 1 : saved);


load(0, false);
