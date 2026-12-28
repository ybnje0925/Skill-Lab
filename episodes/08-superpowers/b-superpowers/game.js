'use strict';

(() => {
  const { createGame, restart, advance, turn, togglePortal, togglePause } = SnakeEngine;
  const { directionFor, readBest, saveBest } = SnakeControls;
  const get = id => document.getElementById(id);
  const canvas = get('board');
  const action = get('action');
  const pause = get('pause');
  const portal = get('portal');
  const result = get('result');
  const score = get('score');
  const best = get('best');
  const fruit = get('fruit');
  const slow = get('slow');
  let storage;
  try { storage = window.localStorage; } catch { storage = null; }
  let state = createGame(readBest(storage));
  let timer;
  let lastTime;

  const seconds = ms => (Math.ceil(ms / 100) / 10).toFixed(1) + 's';

  function renderEffects() {
    const labels = {
      normal: 'Apple +10 · +1',
      gold: 'Gold +30 · +2 · ' + seconds(state.goldMs),
      poison: 'Poison −10 · −2',
      slow: 'Slow +10 · ½× 5s'
    };
    fruit.dataset.kind = state.kind || '';
    fruit.textContent = labels[state.kind] || '';
    slow.textContent = state.slowMs ? '½× · ' + seconds(state.slowMs) : '';
  }

  function render() {
    document.body.dataset.status = state.status;
    score.textContent = String(state.score).padStart(4, '0');
    best.textContent = String(state.best).padStart(4, '0');
    action.textContent = state.status === 'ready' ? 'Start Game' : 'Restart';
    portal.setAttribute('aria-pressed', String(state.portal));
    portal.textContent = state.portal ? 'Portal On' : 'Portal Off';
    pause.textContent = state.status === 'paused' ? 'Resume' : 'Pause';
    pause.disabled = !['running', 'paused'].includes(state.status);
    const message = { over: 'Game Over', clear: 'Clear!', paused: 'Paused' }[state.status];
    result.hidden = !message;
    result.textContent = message || '';
    renderEffects();
    draw(canvas, state);
  }

  function update(transform) {
    clearTimeout(timer);
    const now = performance.now();
    const previous = state;
    if (state.status === 'running') {
      state = advance(state, now - lastTime, Math.random());
    }
    lastTime = now;
    if (transform) state = transform(state);
    if (state.best > previous.best) saveBest(storage, state.best);
    if (transform || previous.snake !== state.snake || previous.status !== state.status ||
        previous.apple !== state.apple) {
      render();
    } else if (state.goldMs || previous.slowMs) {
      renderEffects();
    }
    if (state.status === 'running') {
      timer = setTimeout(update, 25);
    }
  }

  action.addEventListener('click', () => update(restart));
  portal.addEventListener('click', () => update(togglePortal));
  pause.addEventListener('click', () => update(togglePause));
  window.addEventListener('keydown', event => {
    if (event.ctrlKey || event.altKey || event.metaKey) return;
    const pauseKey = event.key === ' ' || event.key.toLowerCase() === 'p' ||
      event.code === 'Space' || event.code === 'KeyP';
    const direction = directionFor(event.key) || directionFor(event.code.replace(/^Key/, ''));
    if (!pauseKey && !direction) return;
    event.preventDefault();
    if (event.repeat) return;
    if (pauseKey) update(togglePause);
    else if (state.status !== 'paused') update(game => turn(game, direction));
  });
  window.addEventListener('resize', () => draw(canvas, state));
  render();
})();
