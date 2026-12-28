
const test = require('node:test');
const assert = require('node:assert/strict');
const {
  start, createGame, step, turn, togglePortal, togglePause, advance, interval, restart
} = require('../engine.js');

const running = overrides => ({ ...start(createGame()), ...overrides });

test('portal is off by default and wraps on all four sides when enabled', () => {
  assert.equal(createGame().portal, false);
  for (const [direction, edge, exit] of [
    ['right', [19,9], [0,9]], ['left', [0,7], [19,7]],
    ['down', [11,19], [11,0]], ['up', [5,0], [5,19]]
  ]) {
    const off = running({ direction, snake: [edge] });
    const on = togglePortal(off);
    assert.deepEqual(step(on).snake[0], exit);
    assert.equal(step(on).portal, true);
    assert.equal(step(togglePortal(on)).status, 'over');
  }
  const loop = togglePortal(running({ snake: [[19,0],[19,1],[0,1],[0,0]] }));
  assert.deepEqual(step(loop).snake[0], [0,0]);
  assert.equal(step({ ...loop, snake: [...loop.snake, [1,0]] }).status, 'over');
});

test('a normal apple gives way to a gold apple on an unoccupied cell', () => {
  const on = togglePortal(running({ snake: [[19,0],[18,0],[17,0]], apple: [0,0] }));
  assert.equal(on.kind, 'normal');
  const ate = step(on, 0);
  assert.equal(ate.score, 10);
  assert.deepEqual(ate.apple, [1,0]);
  assert.equal(ate.kind, 'gold');
  assert.equal(ate.goldMs, 5000);
  const won = step({ ...on, snake: Array.from({ length: 400 }, (_, i) =>
    [i % 20, Math.floor(i / 20)]).filter(([x,y]) => x || y !== 19).reverse(), apple: [0,19] });
  assert.equal(won.status, 'clear');
  assert.equal(won.goldMs, 0);
});

test('gold grants 30 immediately, retains two tails, then yields poison', () => {
  const gold = running({ apple: [11,10], kind: 'gold', goldMs: 2400 });
  const ate = step(gold, 0);
  assert.equal(ate.score, 30);
  assert.equal(ate.best, 30);
  assert.equal(ate.snake.length, 4);
  assert.equal(ate.goldMs, 0);
  assert.equal(ate.kind, 'poison');
  const grown = step(ate);
  assert.equal(grown.snake.length, 5);
  assert.equal(step(grown).snake.length, 5);
  assert.equal(step({ ...ate, direction: 'up', queue: ['left'],
    snake: [[2,1], [2,2], [1,2], [1,1]] }).status, 'over');
  assert.equal(step({ ...gold, apple: [2,2] }).goldMs, 2400);
});

test('poison subtracts ten and two segments without reducing the record', () => {
  const poison = running({ kind: 'poison', apple: [11,10], score: 40, best: 50,
    snake: [[10,10],[9,10],[8,10],[7,10]] });
  const ate = step(poison);
  assert.equal(ate.score, 30);
  assert.equal(ate.best, 50);
  assert.deepEqual(ate.snake, [[11,10],[10,10]]);
  assert.equal(ate.status, 'running');
  assert.equal(ate.kind, 'slow');
  assert.equal(step({ ...poison, growth: 1 }).snake.length, 3);
});

test('poison clamps the score at zero and ends play at length one or less', () => {
  for (const length of [3,2]) {
    const state = running({ kind: 'poison', apple: [11,10], score: 0, best: 60,
      snake: createGame().snake.slice(0, length) });
    const dead = step(state);
    assert.equal(dead.status, 'over');
    assert.equal(dead.score, 0);
    assert.equal(dead.best, 60);
    assert.equal(dead.snake.length, 1);
    assert.equal(dead.apple, null);
    assert.deepEqual(step(dead), dead);
  }
});

test('slow apple doubles the interval only once and refreshes the five seconds', () => {
  const slow = running({ apple: [11,10], kind: 'slow' });
  const ate = step(slow);
  assert.equal(ate.slowMs, 5000);
  assert.equal(ate.kind, 'normal');
  assert.equal(ate.score, 10);
  assert.equal(ate.snake.length, 4);
  assert.equal(interval(slow), 150);
  assert.equal(interval(ate), 300);
  const again = step({ ...ate, kind: 'slow', apple: [12,10], slowMs: 720 });
  assert.equal(again.slowMs, 5000);
  assert.equal(interval(again), 300);
  assert.equal(again.score, 20);
  assert.equal(again.snake.length, 5);
});

test('the clock advances one cell per interval and handles delayed frames', () => {
  assert.equal(typeof advance, 'function');
  const game = running({});
  const before = advance(game, 149);
  assert.deepEqual(before.snake, game.snake);
  assert.deepEqual(advance(before, 1).snake[0], [11,10]);
  assert.deepEqual(advance(game, 450).snake[0], [13,10]);
  const slow = running({ slowMs: 5000 });
  assert.deepEqual(advance(slow, 299).snake, game.snake);
  assert.deepEqual(advance(slow, 300).snake[0], [11,10]);
  assert.equal(advance(slow, 300).slowMs, 4700);
  assert.deepEqual(advance(createGame(), 20000), createGame());
  assert.equal(advance(game, 30000).status, 'over');
});

test('mid-tick slow expiry preserves the distance already traveled', () => {
  const slow = running({ slowMs: 100 });
  assert.deepEqual(advance(slow, 199).snake, slow.snake);
  const next = advance(slow, 200);
  assert.deepEqual(next.snake[0], [11,10]);
  assert.equal(interval(next), 150);
  assert.deepEqual(advance(next, 150).snake[0], [12,10]);
  const active = running({ slowMs: 5000, portal: true });
  assert.equal(interval(advance(active, 4999)), 300);
  assert.equal(interval(advance(active, 5000)), 150);
});

test('gold expires after 5000 active milliseconds, before a simultaneous move', () => {
  const gold = running({ portal: true, apple: [0,0], kind: 'gold', goldMs: 5000 });
  const last = advance(gold, 4999);
  assert.equal(last.goldMs, 1);
  assert.equal(last.kind, 'gold');
  const expired = advance(last, 1);
  assert.equal(expired.goldMs, 0);
  assert.equal(expired.kind, 'normal');
  assert.deepEqual(expired.apple, [1,0]);
  assert.equal(expired.score, 0);
  const simultaneous = advance({ ...gold, apple: [11,10], goldMs: 150 }, 150);
  assert.equal(simultaneous.score, 0);
  assert.equal(simultaneous.kind, 'normal');
  assert.deepEqual(simultaneous.snake[0], [11,10]);
  const ate = advance(running({ apple: [11,10] }), 225);
  assert.equal(ate.goldMs, 4925);
});

test('pause freezes both effects, partial motion and two queued turns', () => {
  assert.equal(typeof togglePause, 'function');
  const game = running({ kind: 'gold', goldMs: 1700, slowMs: 2700 });
  const queued = ['up', 'down', 'left', 'up'].reduce(turn, game);
  const before = advance(queued, 105);
  const frozen = togglePause(before);
  assert.equal(frozen.status, 'paused');
  assert.deepEqual(advance(frozen, 20000), frozen);
  assert.deepEqual(step(frozen), frozen);
  assert.deepEqual(turn(frozen, 'right'), frozen);
  const resumed = togglePause(frozen);
  assert.deepEqual(resumed, before);
  assert.deepEqual(advance(resumed, 194).snake, before.snake);
  const first = advance(resumed, 195);
  assert.deepEqual(first.snake[0], [10,9]);
  assert.equal(first.goldMs, 1400);
  assert.equal(first.slowMs, 2400);
  assert.deepEqual(advance(first, 300).snake[0], [9,9]);
  assert.deepEqual(togglePause(createGame()), createGame());
  const dead = advance(running({}), 1500);
  assert.deepEqual(togglePause(dead), dead);
});

test('restart clears motion, effects, fruit, score and queue but retains portal and best', () => {
  assert.equal(typeof restart, 'function');
  for (const status of ['running', 'paused', 'over', 'clear']) {
    const old = running({ status, score: 50, best: 80, portal: true, kind: 'gold',
      goldMs: 4400, slowMs: 1340, remaining: 50, growth: 1, queue: ['up','left'] });
    const fresh = restart(old);
    assert.deepEqual(fresh, { ...start(createGame(80)), portal: true });
    assert.equal(fresh.kind, 'normal');
    assert.deepEqual([fresh.score, fresh.goldMs, fresh.slowMs, fresh.growth], [0,0,0,0]);
    assert.equal(fresh.remaining, 150);
    assert.deepEqual(advance(fresh, 150).snake[0], [11,10]);
  }
});
