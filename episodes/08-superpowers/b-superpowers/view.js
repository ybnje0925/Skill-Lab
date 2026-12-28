'use strict';

function draw(canvas, state) {
  const size = SnakeEngine.SIZE;
  const width = Math.round(canvas.clientWidth * window.devicePixelRatio);
  if (canvas.width !== width) canvas.width = canvas.height = width;
  const ctx = canvas.getContext('2d');
  const cell = width / size;
  ctx.setTransform(cell, 0, 0, cell, 0, 0);
  ctx.clearRect(0, 0, size, size);
  ctx.fillStyle = '#58448866';
  for (let i = 1; i < size; i++) {
    const p = Math.round(i * cell) / cell;
    ctx.fillRect(p, 0, 1 / cell, size);
    ctx.fillRect(0, p, size, 1 / cell);
  }

  if (state.apple) drawApple(ctx, ...state.apple, cell, state.kind);
  state.snake.forEach(([x, y], i) => {
    ctx.save();
    ctx.translate(x + .5, y + .5);
    ctx.shadowColor = '#00ffac';
    ctx.shadowBlur = cell * .58;
    ctx.fillStyle = i === 0 ? '#73ffcf' : i % 2 ? '#28f9ae' : '#11dba4';
    ctx.beginPath();
    ctx.roundRect(-.46, -.46, .92, .92, .19);
    ctx.fill();
    ctx.shadowBlur = 0;
    ctx.fillStyle = '#ffffff65';
    ctx.fillRect(-.3, -.37, .59, .07);
    ctx.fillStyle = '#00494544';
    ctx.fillRect(-.31, .29, .62, .1);
    if (!i) {
      ctx.rotate({ right: 0, down: 1, left: 2, up: 3 }[state.direction] * Math.PI / 2);
      ctx.fillStyle = '#072038';
      ctx.fillRect(.08, -.31, .18, .2);
      ctx.fillRect(.08, .11, .18, .2);
    }
    ctx.restore();
  });
}

const apples = {
  normal: ['#ff3269', '#c71863'],
  gold: ['#ffda3a', '#b46306'],
  poison: ['#ce70ff', '#591277'],
  slow: ['#52dfff', '#0c508e']
};

function drawApple(ctx, x, y, cell, kind) {
  const [color, shade] = apples[kind];
  ctx.save();
  ctx.translate(x, y);
  ctx.scale(.1, .1);
  ctx.fillStyle = '#59ffc7';
  ctx.fillRect(5, 1, 2, 2);
  ctx.fillRect(6, 0, 2, 2);
  ctx.shadowColor = color;
  ctx.shadowBlur = cell * .75;
  ctx.fillStyle = color;
  ctx.fill(new Path2D('M2 2H4V3H6V2H8V3H9V7H8V9H6V8.5H4V9H2V7H1V3H2Z'));
  ctx.shadowBlur = 0;
  ctx.fillStyle = '#ffffffaf';
  ctx.fillRect(2, 4, 1.5, 2);
  ctx.fillStyle = shade;
  ctx.fillRect(4, 7, 4, 1);
  if (kind === 'gold') {
    ctx.fillStyle = '#fffbd2';
    ctx.fillRect(4.7, 3.5, 1.3, 4);
    ctx.fillRect(3.4, 4.8, 4, 1.3);
  } else if (kind === 'poison') {
    ctx.fillRect(2.6, 4, 1.8, 2);
    ctx.fillRect(5.8, 4, 1.8, 2);
  } else if (kind === 'slow') {
    ctx.fillRect(4.4, 3.5, 1.3, 3);
    ctx.fillRect(5, 5.2, 2.5, 1.3);
  }
  ctx.restore();
}
