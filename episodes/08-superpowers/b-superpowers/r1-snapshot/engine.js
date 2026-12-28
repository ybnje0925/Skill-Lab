'use strict';

const SIZE = 20;

function createGame(best = 0) {
  return {
    snake: [[10, 10], [9, 10], [8, 10]],
    direction: 'right', queue: [], apple: [15, 6],
    score: 0, best, status: 'ready'
  };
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

function step(state, sample = 0) {
  if (state.status !== 'running') return state;
  const [x, y] = state.snake[0];
  const direction = state.queue[0] ?? state.direction;
  const [dx, dy] = vectors[direction];
  const head = [x + dx, y + dy];
  if (head.some(n => n < 0 || n >= SIZE)) return { ...state, status: 'over' };
  const eats = sameCell(head, state.apple);
  // A non-growing move vacates the tail before collision is checked.
  const body = eats ? state.snake : state.snake.slice(0, -1);
  if (body.some(part => sameCell(part, head))) return { ...state, status: 'over' };
  const snake = [head, ...body];
  const score = state.score + (eats ? 10 : 0);
  const apple = eats ? placeApple(snake, sample) : state.apple;
  return {
    snake, direction, queue: state.queue.slice(1), apple,
    score, best: Math.max(score, state.best),
    status: apple ? 'running' : 'clear'
  };
}

const SnakeEngine = { createGame, start, turn, step, placeApple, SIZE };
if (typeof module !== 'undefined') module.exports = SnakeEngine;
