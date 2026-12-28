'use strict';

const size = 20;
const tickMs = 150;
const vectors = { up: [0, -1], down: [0, 1], left: [-1, 0], right: [1, 0] };
const keys = {
  ArrowUp: 'up', ArrowDown: 'down', ArrowLeft: 'left', ArrowRight: 'right',
  KeyW: 'up', KeyS: 'down', KeyA: 'left', KeyD: 'right'
};
const $ = id => document.getElementById(id);
const board = $('board');
const ctx = board.getContext('2d');
const cell = board.width / size;
const bestKey = 'neonSnake.best';
let best = 0;
try {
  const saved = Number(localStorage.getItem(bestKey));
  if (Number.isSafeInteger(saved) && saved > 0) best = saved;
} catch { /* Storage may be disabled. Keep the session record in memory. */ }

const durationMs = 5000;
const fruits = {
  normal: { points: 10, growth: 1, color: '#ff335f' },
  gold: { points: 30, growth: 2, color: '#ffcc24' },
  poison: { points: -10, growth: -2, color: '#c16aff' },
  slow: { points: 10, growth: 1, color: '#47ddff' }
};
let mode, snake, direction, turns, apples, score, growth;
let portal = false;
let lastTime, frameId, moveLeft, slowLeft, goldLeft;
let soundEnabled = true;
let audio;

function beep(from, to, duration) {
  if (!soundEnabled || !window.AudioContext) return;
  try {
    audio ??= new AudioContext();
    const osc = audio.createOscillator();
    const gain = audio.createGain();
    const t = audio.currentTime;
    osc.type = 'square';
    osc.frequency.setValueAtTime(from, t);
    osc.frequency.exponentialRampToValueAtTime(to, t + duration);
    gain.gain.setValueAtTime(.035, t);
    gain.gain.exponentialRampToValueAtTime(.0001, t + duration);
    osc.connect(gain).connect(audio.destination);
    osc.start();
    osc.stop(t + duration);
  } catch { soundEnabled = false; updateSound(); }
}

function updateSound() {
  $('sound').classList.toggle('alternate', !soundEnabled);
  $('sound').setAttribute('aria-pressed', String(soundEnabled));
}

function updateScores() {
  if (score > best) {
    best = score;
    try { localStorage.setItem(bestKey, String(best)); } catch {}
  }
  $('score').textContent = String(score).padStart(4, '0');
  $('best').textContent = String(best).padStart(4, '0');
}

function timerText(id, left, idle) {
  const el = $(id);
  const label = left > 0 ? (Math.ceil(left / 100) / 10).toFixed(1) + '초 남음' : idle;
  if (el.textContent !== label) el.textContent = label;
  el.classList.toggle('active', left > 0);
}

function updateTimes() {
  timerText('goldTime', goldLeft, '길이 +2');
  timerText('slowTime', slowLeft, '5초간 ½속도');
}

// Advance to each move or expiration in order, even across a late frame.
// moveLeft is measured in normal-speed milliseconds of travel.
function advance(ms) {
  while (ms > 0 && mode === 'playing') {
    const rate = slowLeft > 0 ? .5 : 1;
    const delta = Math.min(ms, moveLeft / rate, slowLeft || Infinity, goldLeft || Infinity);
    ms -= delta;
    moveLeft -= delta * rate;
    if (slowLeft) slowLeft -= delta;
    if (goldLeft) {
      goldLeft -= delta;
      if (goldLeft === 0) {
        delete apples.gold;
        draw();
      }
    }
    if (moveLeft === 0) {
      moveLeft = tickMs;
      step();
    }
  }
  updateTimes();
}

function syncClock() {
  if (mode !== 'playing') return;
  const now = performance.now();
  advance(now - lastTime);
  lastTime = now;
}

function frame() {
  syncClock();
  if (mode === 'playing') frameId = requestAnimationFrame(frame);
}

function show(next) {
  cancelAnimationFrame(frameId);
  mode = next;
  const playing = mode === 'playing';
  const paused = mode === 'paused';
  const ready = mode === 'ready';
  $('panel').hidden = playing;
  $('panel').classList.toggle('ready', ready);
  $('pause').disabled = !(playing || paused);
  $('pause').classList.toggle('alternate', paused);
  $('pause').title = paused ? '계속하기' : '일시정지';
  $('pause').setAttribute('aria-label', $('pause').title);
  $('status').textContent = { paused: 'PAUSED', lost: 'GAME OVER', won: 'YOU WIN!' }[mode] || '';
  $('result').textContent = ready || playing ? '' : '점수 ' + score;
  $('actionText').textContent = ready ? '게임 시작' : paused ? '계속하기' : '다시 시작';
  if (playing) {
    lastTime = performance.now();
    frameId = requestAnimationFrame(frame);
  }
}

function reset(ready = false) {
  snake = [{ x: 10, y: 10 }, { x: 9, y: 10 }, { x: 8, y: 10 }];
  direction = 'right';
  turns = [];
  apples = { normal: { x: 14, y: 10 } };
  growth = slowLeft = goldLeft = 0;
  moveLeft = tickMs;
  updateTimes();
  score = 0;
  updateScores();
  draw();
  show(ready ? 'ready' : 'playing');
}

function toggle() {
  if (mode === 'playing') pauseGame();
  else if (mode === 'paused' || mode === 'ready') show('playing');
  else reset();
  beep(330, 610, .09);
}

function turn(next) {
  syncClock();
  if (mode === 'ready') show('playing');
  if (mode !== 'playing' || turns.length >= 4) return;
  const prior = turns.at(-1) || direction;
  // A valid turn changes axis. Compare with the last buffered move.
  const vertical = dir => vectors[dir][0] === 0;
  if (vertical(prior) !== vertical(next)) turns.push(next);
}

function same(a, b) {
  return a.x === b.x && a.y === b.y;
}

function newApple() {
  const occupied = new Set(snake.map(p => p.y * size + p.x));
  for (const p of Object.values(apples)) occupied.add(p.y * size + p.x);
  const free = [];
  for (let i = 0; i < size * size; i++) {
    if (!occupied.has(i)) free.push(i);
  }
  if (!free.length) return null;
  const pos = free[Math.floor(Math.random() * free.length)];
  return { x: pos % size, y: Math.floor(pos / size) };
}

function replenish() {
  // Reserve the final free cell for a normal apple on a nearly full board.
  if (snake.length === size * size) return;
  if (snake.length + Object.keys(apples).length === size * size) {
    const discard = ['poison', 'slow', 'gold'].find(type => apples[type]);
    delete apples[discard];
    if (discard === 'gold') goldLeft = 0;
  }
  apples.normal = newApple();
  for (const type of ['gold', 'poison', 'slow']) {
    if (apples[type]) continue;
    const pos = newApple();
    if (!pos) break;
    apples[type] = pos;
    if (type === 'gold') goldLeft = durationMs;
  }
}

function lose() {
  show('lost');
  beep(210, 42, .4);
}

function step() {
  if (mode !== 'playing') return;
  direction = turns.shift() || direction;
  const [dx, dy] = vectors[direction];
  const head = { x: snake[0].x + dx, y: snake[0].y + dy };
  if (portal) {
    head.x = (head.x + size) % size;
    head.y = (head.y + size) % size;
  } else if (head.x < 0 || head.y < 0 || head.x >= size || head.y >= size) {
    return lose();
  }
  const eaten = Object.keys(apples).find(type => same(apples[type], head));
  const change = growth + (fruits[eaten]?.growth || 0);
  // A pending growth keeps the tail occupied for this tick.
  if (snake.some((p, i) => (change > 0 || i < snake.length - 1) && same(head, p))) return lose();

  snake.unshift(head);
  if (change <= 0) snake.length = Math.max(1, snake.length - 1 + change);
  growth = Math.max(0, change - 1);
  if (eaten) {
    delete apples[eaten];
    score = Math.max(0, score + fruits[eaten].points);
    updateScores();
    if (eaten === 'normal') replenish();
    if (eaten === 'gold') goldLeft = 0;
    if (eaten === 'slow') slowLeft = durationMs;
    if (eaten === 'poison' && snake.length <= 1) {
      draw();
      return lose();
    }
    if (eaten === 'poison') beep(310, 90, .2);
    else beep(590, 1220, .13);
  }
  if (snake.length === size * size) show('won');
  draw();
}

function draw() {
  ctx.clearRect(0, 0, board.width, board.height);
  ctx.fillStyle = '#252040';
  for (let n = 1; n < size; n++) {
    ctx.fillRect(n * cell, 0, 1, board.height);
    ctx.fillRect(0, n * cell, board.width, 1);
  }
  snake.forEach(({ x, y }, i) => {
    ctx.save();
    ctx.translate(x * cell + 15, y * cell + 15);
    ctx.shadowColor = '#86ff38';
    ctx.shadowBlur = i ? 10 : 16;
    ctx.fillStyle = i ? 'hsl(100 90% ' + Math.max(42, 62 - i * 6) + '%)' : '#beff56';
    ctx.beginPath();
    ctx.roundRect(-14, -14, 28, 28, 5);
    ctx.fill();
    ctx.shadowBlur = 0;
    ctx.fillStyle = '#ffffff4f';
    ctx.fillRect(-9, -12, 17, 3);
    if (!i) {
      const [dx, dy] = vectors[direction];
      ctx.rotate(Math.atan2(dy, dx));
      ctx.fillStyle = '#0b1b16';
      ctx.fillRect(4, -10, 5, 6);
      ctx.fillRect(4, 4, 5, 6);
    }
    ctx.restore();
  });
  for (const [type, apple] of Object.entries(apples)) {
    drawFruit(ctx, type, apple.x * cell, apple.y * cell);
  }
}

function drawFruit(ctx, type, x, y) {
  ctx.save();
  ctx.translate(x, y);
  ctx.fillStyle = fruits[type].color;
  ctx.shadowColor = fruits[type].color;
  ctx.shadowBlur = 17;
  ctx.fillRect(5, 9, 20, 16);
  ctx.shadowBlur = 0;
  ctx.fillRect(2, 11, 26, 10);
  ctx.fillRect(5, 7, 8, 4);
  ctx.fillRect(17, 7, 8, 4);
  ctx.fillRect(8, 24, 14, 4);
  if (type === 'poison') {
    ctx.fillStyle = '#290e42';
    ctx.fillRect(7, 12, 6, 6);
    ctx.fillRect(17, 12, 6, 6);
    ctx.fillRect(12, 20, 6, 3);
  } else if (type === 'slow') {
    ctx.fillStyle = '#0c335b';
    ctx.fillRect(10, 12, 4, 10);
    ctx.fillRect(17, 12, 4, 10);
  } else if (type === 'gold') {
    ctx.fillStyle = '#fffde2';
    ctx.fillRect(8, 15, 14, 4);
    ctx.fillRect(13, 10, 4, 14);
  } else {
    ctx.fillStyle = '#ffe4f1';
    ctx.fillRect(7, 11, 5, 4);
  }
  ctx.fillStyle = '#acff48';
  ctx.fillRect(14, 3, 5, 5);
  ctx.fillRect(18, 0, 6, 5);
  ctx.restore();
}

for (const type of ['gold', 'poison', 'slow']) {
  drawFruit($(type + 'Icon').getContext('2d'), type, 0, 0);
}
$('portal').addEventListener('click', () => {
  syncClock();
  portal = !portal;
  $('portal').setAttribute('aria-checked', String(portal));
  $('portalState').textContent = portal ? 'ON' : 'OFF';
  $('frame').classList.toggle('portal', portal);
});

document.addEventListener('keydown', event => {
  if (event.ctrlKey || event.altKey || event.metaKey) return;
  const key = event.code;
  if (key === 'Enter' && event.target.tagName === 'BUTTON') return;
  if (!(key in keys) && !['Space', 'Enter', 'KeyR', 'KeyP'].includes(key)) return;
  event.preventDefault();
  if (event.repeat) return;
  if (keys[key]) turn(keys[key]);
  else if (key === 'KeyR') reset();
  else if (key === 'KeyP') {
    if (mode === 'playing' || mode === 'paused') toggle();
  } else toggle();
});
$('action').addEventListener('click', toggle);
$('pause').addEventListener('click', toggle);
$('sound').addEventListener('click', () => {
  soundEnabled = !soundEnabled;
  updateSound();
  beep(420, 660, .08);
});
for (const button of document.querySelectorAll('[data-dir]')) {
  button.addEventListener('click', () => turn(button.dataset.dir));
}

let start;
$('frame').addEventListener('pointerdown', event => {
  if (event.target.closest('button')) return;
  start = [event.clientX, event.clientY];
  $('frame').setPointerCapture(event.pointerId);
});
$('frame').addEventListener('pointerup', event => {
  if (!start) return;
  const dx = event.clientX - start[0], dy = event.clientY - start[1];
  start = null;
  if (Math.max(Math.abs(dx), Math.abs(dy)) < 14) return;
  if (Math.abs(dx) > Math.abs(dy)) turn(dx > 0 ? 'right' : 'left');
  else turn(dy > 0 ? 'down' : 'up');
});
$('frame').addEventListener('pointercancel', () => { start = null; });
function pauseGame() {
  syncClock();
  if (mode === 'playing') show('paused');
}
window.addEventListener('blur', pauseGame);
document.addEventListener('visibilitychange', () => {
  if (document.hidden) pauseGame();
});
reset(true);
