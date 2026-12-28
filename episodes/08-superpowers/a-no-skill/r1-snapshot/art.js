// Pixel lettering and the distant skyline use only local canvas primitives.
(() => {
  const logo = document.querySelector('#logo');
  const ink = logo.getContext('2d');
  const glyphs = {
    N: [99, 115, 123, 127, 111, 103, 99],
    E: [127, 96, 96, 126, 96, 96, 127],
    O: [62, 99, 99, 99, 99, 99, 62],
    S: [63, 96, 96, 62, 3, 3, 126],
    A: [62, 99, 99, 127, 99, 99, 99],
    K: [99, 102, 108, 120, 108, 102, 99]
  };
  function word(str, start, color, depth) {
    for (const offset of [10, 0]) {
      ink.fillStyle = offset ? depth : color;
      [...str].forEach((letter, i) => {
        glyphs[letter].forEach((row, y) => {
          for (let x = 0; x < 7; x++) {
            if (row & (64 >> x)) ink.fillRect(start + i * 76 + x * 9, 7 + y * 12 + offset, 9, 12);
          }
        });
      });
    }
  }
  word('NEON', 9, '#fcfaff', '#8455db');
  word('SNAKE', 333, '#acff48', '#469831');

  const sky = document.querySelector('#scenery');
  const ctx = sky.getContext('2d');
  function scenery() {
    const w = sky.width = Math.ceil(innerWidth / 3);
    const h = sky.height = Math.ceil(innerHeight / 3);
    const horizon = Math.round(h * .79);
    let seed = 12345;
    function rand() {
      seed = (seed * 16807) % 2147483647;
      return seed / 2147483647;
    }
    function rect(x, y, width, height, color) {
      ctx.fillStyle = color;
      ctx.fillRect(Math.floor(x), Math.floor(y), width, height);
    }
    const wash = ctx.createLinearGradient(0, 0, 0, horizon);
    wash.addColorStop(0, '#08071a');
    wash.addColorStop(.64, '#171036');
    wash.addColorStop(1, '#522770');
    rect(0, 0, w, h, wash);
    const hud = document.querySelector('main').getBoundingClientRect();
    for (let i = 0; i < w * h / 590; i++) {
      const x = rand() * w, y = rand() * horizon;
      if (x * 3 > hud.left - 8 && x * 3 < hud.right + 8 && y * 3 > hud.top - 8) continue;
      const star = ['#3d305b', '#594077', '#9670ca'][i % 3];
      rect(x, y, 1, 1, star);
      if (i % 17 === 0) {
        rect(x - 1, y, 3, 1, '#7d56bd');
        rect(x, y - 1, 1, 3, '#7d56bd');
        rect(x, y, 1, 1, '#eccfff');
      }
    }
    // Three layers of pixel silhouettes.
    ['#341b54', '#20113e', '#0d0922'].forEach((color, layer) => {
      for (let x = 0; x < w;) {
        const width = Math.floor(5 + rand() * 12);
        const height = Math.floor(h * (.05 + rand() * (.21 - .05 * layer)));
        const y = horizon - height;
        rect(x, y, width, height, color);
        if (rand() < .5) rect(x + 2, y - 4, width - 4, 4, color);
        if (rand() < .2) {
          rect(x + 3, y - 10, 1, 10, color);
          rect(x + 3, y - 10, 1, 1, '#da78ba');
        }
        for (let j = 2; j < height; j += 4) {
          for (let k = 2; k < width - 1; k += 3) {
            if (rand() < .21) rect(x + k, y + j, 1, 1, rand() < .2 ? '#a04e94' : '#523077');
          }
        }
        x += width;
      }
    });
    rect(0, horizon, w, h - horizon, '#0b081d');
    ctx.strokeStyle = '#261342';
    ctx.lineWidth = .6;
    ctx.beginPath();
    for (let i = -24; i <= 24; i++) {
      ctx.moveTo(w / 2 + i * w / 42, horizon);
      ctx.lineTo(w / 2 + i * w / 12, h);
    }
    ctx.stroke();
    for (let y = 0; y <= h - horizon; y = y * 1.5 + 3) rect(0, horizon + y, w, 1, '#281545');
  }
  addEventListener('resize', scenery);
  scenery();
})();
