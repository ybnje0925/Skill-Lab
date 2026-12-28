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

let mode, snake, direction, turns, apple, score, timer;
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

function show(next) {
  clearInterval(timer);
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
  if (playing) timer = setInterval(step, tickMs);
}

function reset(ready = false) {
  snake = [{ x: 10, y: 10 }, { x: 9, y: 10 }, { x: 8, y: 10 }];
  direction = 'right';
  turns = [];
  apple = { x: 14, y: 10 };
  score = 0;
  updateScores();
  draw();
  show(ready ? 'ready' : 'playing');
}

function toggle() {
  if (mode === 'playing') show('paused');
  else if (mode === 'paused' || mode === 'ready') show('playing');
  else reset();
  beep(330, 610, .09);
}

function turn(next) {
  if (mode === 'ready') show('playing');
  if (mode !== 'playing' || turns.length >= 2) return;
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
  const free = [];
  for (let i = 0; i < size * size; i++) {
    if (!occupied.has(i)) free.push(i);
  }
  if (!free.length) return null;
  const pos = free[Math.floor(Math.random() * free.length)];
  return { x: pos % size, y: Math.floor(pos / size) };
}

function step() {
  if (mode !== 'playing') return;
  direction = turns.shift() || direction;
  const [dx, dy] = vectors[direction];
  const head = { x: snake[0].x + dx, y: snake[0].y + dy };
  const eating = same(head, apple);
  const outside = head.x < 0 || head.y < 0 || head.x >= size || head.y >= size;
  // The tail cell is free on this move unless the snake grows.
  const hit = snake.some((p, i) => (eating || i < snake.length - 1) && same(head, p));
  if (outside || hit) {
    show('lost');
    beep(210, 42, .4);
    return;
  }
  snake.unshift(head);
  if (!eating) snake.pop();
  else {
    score += 10;
    updateScores();
    apple = newApple();
    beep(590, 1220, .13);
    if (!apple) show('won');
  }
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
  if (!apple) return;
  ctx.save();
  ctx.translate(apple.x * cell, apple.y * cell);
  ctx.fillStyle = '#ff335f';
  ctx.shadowColor = '#ff174e';
  ctx.shadowBlur = 17;
  ctx.fillRect(5, 9, 20, 16);
  ctx.shadowBlur = 0;
  ctx.fillRect(2, 11, 26, 10);
  ctx.fillRect(5, 7, 8, 4);
  ctx.fillRect(17, 7, 8, 4);
  ctx.fillRect(8, 24, 14, 4);
  ctx.fillStyle = '#ffe4f1';
  ctx.fillRect(7, 11, 5, 4);
  ctx.fillStyle = '#acff48';
  ctx.fillRect(14, 3, 5, 5);
  ctx.fillRect(18, 0, 6, 5);
  ctx.restore();
}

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
function pauseOnLeave() {
  if (mode === 'playing') show('paused');
}
window.addEventListener('blur', pauseOnLeave);
document.addEventListener('visibilitychange', () => {
  if (document.hidden) pauseOnLeave();
});
reset(true);
