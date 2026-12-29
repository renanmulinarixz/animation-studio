'use strict';

(() => {
  const link = document.querySelector('#demo');
  const dialog = document.querySelector('#filmDialog');
  const film = document.querySelector('#film');
  const status = document.querySelector('#filmStatus');
  if (typeof dialog?.showModal !== 'function' || !film?.canPlayType('video/mp4')) return;

  const chapters = [...dialog.querySelectorAll('[data-time]')];
  const unavailable = 'O player encontrou um erro. Abra o MP4 pelo link abaixo.';

  function playAt(seconds) {
    status.textContent = film.readyState < 3 ? 'Carregando o vídeo…' : '';
    if (film.currentTime !== seconds) film.currentTime = seconds;
    film.play().catch(error => {
      if (!dialog.open || error.name === 'AbortError') return;
      status.textContent = error.name === 'NotAllowedError'
        ? 'Toque em reproduzir no vídeo para começar.'
        : unavailable;
    });
  }

  link.addEventListener('click', event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    dialog.showModal();
    event.preventDefault();
    dialog.scrollTop = 0;
    playAt(0);
  });

  for (const button of chapters) {
    button.addEventListener('click', () => {
      dialog.scrollTop = 0;
      playAt(Number(button.dataset.time));
    });
  }
  film.addEventListener('waiting', () => {
    if (dialog.open && !film.paused) status.textContent = 'Carregando o vídeo…';
  });
  film.addEventListener('playing', () => { status.textContent = ''; });
  film.addEventListener('error', () => { status.textContent = unavailable; });
  film.addEventListener('timeupdate', () => {
    const current = chapters.filter(button => Number(button.dataset.time) <= film.currentTime).pop();
    for (const button of chapters) {
      if (button === current) button.setAttribute('aria-current', 'true');
      else button.removeAttribute('aria-current');
    }
  });

  dialog.querySelector('#close').addEventListener('click', () => dialog.close());
  dialog.addEventListener('close', () => {
    film.pause();
    dialog.querySelector('details').open = false;
  });
})();
