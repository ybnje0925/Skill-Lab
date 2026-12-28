'use strict';

const keys = {
  w: 'up', arrowup: 'up', s: 'down', arrowdown: 'down',
  a: 'left', arrowleft: 'left', d: 'right', arrowright: 'right'
};

function directionFor(key) {
  return keys[key.toLowerCase()];
}

const recordKey = 'neon-snake-b.best';

function readBest(storage) {
  try {
    const value = Number(storage.getItem(recordKey));
    return Number.isSafeInteger(value) && value >= 0 ? value : 0;
  } catch {
    return 0;
  }
}

function saveBest(storage, best) {
  try {
    storage.setItem(recordKey, String(best));
  } catch {
    // The engine keeps the in-memory record for the next round.
  }
}

const SnakeControls = { directionFor, readBest, saveBest };
if (typeof module !== 'undefined') module.exports = SnakeControls;
