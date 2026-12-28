const test = require('node:test');
const assert = require('node:assert/strict');
const engine = require('../engine.js');
const { createGame, start, turn, step, placeApple } = engine;

test('waits at center then moves one cell right per tick without mutation', () => {
  assert.equal(typeof createGame, 'function');
  const ready = createGame();
  assert.equal(ready.status, 'ready');
  assert.deepEqual(ready.snake, [[10,10], [9,10], [8,10]]);
  assert.equal(ready.direction, 'right');
  assert.equal(ready.score, 0);
  assert.equal(ready.best, 0);
  assert.deepEqual(ready.queue, []);
  assert.deepEqual(ready.apple, [15,6]);
  assert.deepEqual(step(ready), ready);
  const playing = start(ready);
  const before = structuredClone(playing);
  const next = step(playing);
  assert.equal(next.status, 'running');
  assert.deepEqual(next.snake, [[11,10], [10,10], [9,10]]);
  assert.deepEqual(playing, before);
  assert.equal(ready.status, 'ready');
});

test('buffers two legal turns and consumes only one at a time', () => {
  assert.equal(typeof turn, 'function');
  const ready = createGame();
  assert.deepEqual(turn(ready, 'left'), ready);
  assert.equal(turn(ready, 'right').status, 'running');
  const queued = ['up', 'up', 'down', 'left', 'down'].reduce(turn, ready);
  assert.deepEqual(queued.queue, ['up', 'left']);
  const first = step(queued);
  assert.deepEqual(first.snake[0], [10,9]);
  assert.deepEqual(first.queue, ['left']);
  const second = step(first);
  assert.deepEqual(second.snake[0], [9,9]);
  assert.deepEqual(second.queue, []);
  assert.deepEqual(turn(second, 'right'), second);
  assert.deepEqual(step(turn(second, 'down')).snake[0], [9,10]);
  assert.deepEqual(ready.queue, []);
});

test('eating grows the snake, credits ten points and replaces the apple', () => {
  const game = { ...start(createGame()), apple: [11,10] };
  const next = step(game, 0);
  assert.deepEqual(next.snake, [[11,10], [10,10], [9,10], [8,10]]);
  assert.equal(next.score, 10);
  assert.equal(next.best, 10);
  assert.deepEqual(next.apple, [0,0]);
  assert.equal(step({ ...game, best: 40 }).best, 40);
  assert.equal(step(next).score, 10);
});

test('every empty cell is selectable and occupied cells are skipped', () => {
  const occupied = [[0,0], [1,0], [19,19]];
  const choices = new Set();
  for (let i = 0; i < 397; i++) {
    const point = placeApple(occupied, (i + 0.5) / 397);
    assert.ok(point.every(n => Number.isInteger(n) && n >= 0 && n < 20));
    choices.add(point.join(','));
  }
  assert.equal(choices.size, 397);
  for (const p of occupied) assert.ok(!choices.has(p.join(',')));
  assert.deepEqual(placeApple(occupied, 0), [2,0]);
  assert.deepEqual(placeApple(occupied, 0.999999), [18,19]);
});

test('all four walls end the game and freeze the last valid board', () => {
  for (const [direction, head] of [
    ['right', [19,10]], ['left', [0,10]], ['up', [10,0]], ['down', [10,19]]
  ]) {
    const game = { ...start(createGame()), snake: [head], direction };
    const over = step(game);
    assert.equal(over.status, 'over', direction);
    assert.deepEqual(over.snake, [head]);
    assert.deepEqual(step(over), over);
    assert.deepEqual(turn(over, 'up'), over);
    assert.deepEqual(start(over), over);
  }
});

test('only the departing tail may be crossed, not a remaining segment', () => {
  const loop = {
    ...start(createGame()), direction: 'up', queue: ['left'],
    snake: [[2,1], [2,2], [1,2], [1,1]]
  };
  const blocked = { ...loop, snake: [...loop.snake, [1,0]] };
  assert.equal(step(blocked).status, 'over');
  const next = step(loop);
  assert.equal(next.status, 'running');
  assert.deepEqual(next.snake, [[1,1], [2,1], [2,2], [1,2]]);
});

test('the final apple awards its points, clears the board and allows a fresh round', () => {
  const path = Array.from({ length: 400 }, (_, index) => {
    const y = Math.floor(index / 20);
    const x = index % 20;
    return [y % 2 ? 19 - x : x, y];
  });
  const almost = {
    ...start(createGame(3960)), direction: 'left', queue: ['left', 'down'],
    snake: path.slice(1), apple: [0,0], score: 3960
  };
  const won = step(almost, 0.5);
  assert.equal(won.status, 'clear');
  assert.equal(won.apple, null);
  assert.equal(won.snake.length, 400);
  assert.equal(won.score, 3970);
  assert.deepEqual(step(won), won);
  assert.deepEqual(turn(won, 'up'), won);
  const reset = createGame(won.best);
  assert.equal(reset.best, 3970);
  assert.equal(reset.score, 0);
  assert.deepEqual(reset.queue, []);
  assert.equal(reset.snake.length, 3);
});
