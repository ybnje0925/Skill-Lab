'use strict';

(() => {
  const { createGame, start, step, turn } = SnakeEngine;
  const { directionFor, readBest, saveBest } = SnakeControls;
  const canvas = document.getElementById('board');
  const action = document.getElementById('action');
  const result = document.getElementById('result');
  const score = document.getElementById('score');
  const best = document.getElementById('best');
  let storage;
  try { storage = window.localStorage; } catch { storage = null; }
  let state = createGame(readBest(storage));
  let timer;

  function render() {
    document.body.dataset.status = state.status;
    score.textContent = String(state.score).padStart(4, '0');
    best.textContent = String(state.best).padStart(4, '0');
    action.textContent = state.status === 'ready' ? 'Start Game' : 'Restart';
    const message = { over: 'Game Over', clear: 'Clear!' }[state.status];
    result.hidden = !message;
    result.textContent = message || '';
    draw(canvas, state);
  }

  function tick() {
    const previous = state.best;
    state = step(state, Math.random());
    if (state.best > previous) saveBest(storage, state.best);
    if (state.status !== 'running') clearInterval(timer);
    render();
  }

  function play(next) {
    clearInterval(timer);
    state = next;
    timer = setInterval(tick, 150);
    render();
  }

  action.addEventListener('click', () => play(start(createGame(state.best))));
  window.addEventListener('keydown', event => {
    if (event.ctrlKey || event.altKey || event.metaKey) return;
    const direction = directionFor(event.key) || directionFor(event.code.replace(/^Key/, ''));
    if (!direction) return;
    event.preventDefault();
    if (event.repeat) return;
    const next = turn(state, direction);
    if (state.status === 'ready' && next.status === 'running') play(next);
    else state = next;
  });
  window.addEventListener('resize', () => draw(canvas, state));
  render();
})();
