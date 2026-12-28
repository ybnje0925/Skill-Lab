'use strict';

const SIZE = 20;
const BASE_MS = 150;
const EFFECT_MS = 5000;

function createGame(best = 0) {
  return {
    snake: [[10, 10], [9, 10], [8, 10]],
    direction: 'right', queue: [], apple: [15, 6],
    kind: 'normal', goldMs: 0, slowMs: 0, growth: 0,
    remaining: BASE_MS, portal: false, score: 0, best, status: 'ready'
  };
}

function restart(state) {
  return { ...start(createGame(state.best)), portal: state.portal };
}

function togglePortal(state) {
  return { ...state, portal: !state.portal };
}

function togglePause(state) {
  if (state.status === 'running') return { ...state, status: 'paused' };
  if (state.status === 'paused') return { ...state, status: 'running' };
  return state;
}

function start(state) {
  return state.status === 'ready' ? { ...state, status: 'running' } : state;
}

const vectors = { right: [1, 0], left: [-1, 0], up: [0, -1], down: [0, 1] };

const opposite = { right: 'left', left: 'right', up: 'down', down: 'up' };

function turn(state, direction) {
  if (!['ready', 'running'].includes(state.status)) return state;
  const last = state.queue.at(-1) ?? state.direction;
  if (direction === last) return start(state);
  if (state.queue.length >= 2 || direction === opposite[last]) return state;
  return { ...start(state), queue: [...state.queue, direction] };
}

function placeApple(snake, sample) {
  const occupied = new Set(snake.map(([x, y]) => y * SIZE + x));
  const free = [];
  for (let i = 0; i < SIZE * SIZE; i++) {
    if (!occupied.has(i)) free.push(i);
  }
  if (!free.length) return null;
  const cell = free[Math.floor(sample * free.length)];
  return [cell % SIZE, Math.floor(cell / SIZE)];
}

function sameCell(a, b) {
  return a[0] === b[0] && a[1] === b[1];
}

const effects = {
  normal: { points: 10, length: 1, next: 'gold' },
  gold: { points: 30, length: 2, next: 'poison' },
  poison: { points: -10, length: -2, next: 'slow' },
  slow: { points: 10, length: 1, next: 'normal' }
};

function interval(state) {
  return state.slowMs > 0 ? BASE_MS * 2 : BASE_MS;
}

function step(state, sample = 0) {
  if (state.status !== 'running') return state;
  const [x, y] = state.snake[0];
  const direction = state.queue[0] ?? state.direction;
  const [dx, dy] = vectors[direction];
  const target = [x + dx, y + dy];
  const head = state.portal ? target.map(n => (n + SIZE) % SIZE) : target;
  if (head.some(n => n < 0 || n >= SIZE)) return { ...state, status: 'over' };
  const eats = sameCell(head, state.apple);
  // Pending growth keeps the tail, poison also removes two extra segments.
  const effect = eats ? effects[state.kind] : null;
  const growth = state.growth + (effect?.length ?? 0);
  const body = growth > 0 ? state.snake : state.snake.slice(0, growth - 1);
  if (body.some(part => sameCell(part, head))) return { ...state, status: 'over' };
  const snake = [head, ...body];
  const moved = {
    ...state, snake, direction, queue: state.queue.slice(1),
    growth: Math.max(0, growth - 1)
  };
  if (!effect) return moved;

  const score = Math.max(0, state.score + effect.points);
  const fatal = state.kind === 'poison' && snake.length <= 1;
  const apple = fatal ? null : placeApple(snake, sample);
  const kind = apple ? effect.next : null;
  return {
    ...moved, apple, kind, score, best: Math.max(score, state.best),
    goldMs: kind === 'gold' ? EFFECT_MS : 0,
    slowMs: state.kind === 'slow' ? EFFECT_MS : state.slowMs,
    status: fatal ? 'over' : apple ? 'running' : 'clear'
  };
}

function advance(state, elapsed, sample = 0) {
  // remaining is the distance to the next cell, in normal-speed milliseconds.
  // Stop at each expiry so only the time spent slowed counts at half speed.
  let game = state;
  while (elapsed > 0 && game.status === 'running') {
    const factor = interval(game) / BASE_MS;
    const delta = Math.min(
      elapsed, game.remaining * factor, game.slowMs || Infinity, game.goldMs || Infinity
    );
    game = {
      ...game, remaining: game.remaining - delta / factor,
      goldMs: Math.max(0, game.goldMs - delta),
      slowMs: Math.max(0, game.slowMs - delta)
    };
    elapsed -= delta;
    if (game.kind === 'gold' && game.goldMs === 0) {
      const apple = placeApple([...game.snake, game.apple], sample) ?? game.apple;
      game = { ...game, kind: 'normal', apple };
    }
    if (game.remaining === 0) game = step({ ...game, remaining: BASE_MS }, sample);
  }
  return game;
}

const SnakeEngine = {
  createGame, start, restart, turn, step, placeApple,
  togglePortal, togglePause, interval, advance, SIZE
};
if (typeof module !== 'undefined') module.exports = SnakeEngine;
