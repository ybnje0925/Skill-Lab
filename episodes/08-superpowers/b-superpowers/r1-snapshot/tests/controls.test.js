
const test = require('node:test');
const assert = require('node:assert/strict');
const { directionFor, readBest, saveBest } = require('../controls.js');

test('arrows and both cases of WASD steer identically', () => {
  assert.equal(typeof directionFor, 'function');
  for (const [letter, name] of [['w','Up'], ['a','Left'], ['s','Down'], ['d','Right']]) {
    for (const key of [letter, letter.toUpperCase(), 'Arrow' + name]) {
      assert.equal(directionFor(key), name.toLowerCase());
    }
  }
  assert.equal(directionFor('Enter'), undefined);
});

test('the record survives a new read while invalid stored scores are ignored', () => {
  assert.equal(typeof readBest, 'function');
  const values = new Map();
  const storage = {
    getItem: key => values.get(key) ?? null,
    setItem: (key, value) => values.set(key, String(value))
  };
  assert.equal(readBest(storage), 0);
  saveBest(storage, 120);
  assert.equal(readBest(storage), 120);
  for (const bad of ['junk', '-1', '4.5', 'Infinity']) {
    assert.equal(readBest({ getItem: () => bad }), 0);
  }
});

test('denied storage never prevents a game or restart', () => {
  const deny = () => { throw new Error('Storage blocked'); };
  const blocked = { getItem: deny, setItem: deny };
  for (const storage of [blocked, null]) {
    assert.equal(readBest(storage), 0);
    assert.doesNotThrow(() => saveBest(storage, 30));
  }
});
