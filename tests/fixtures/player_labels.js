// A DOM contract for control names only; this is not browser painting or assistive-technology QA.
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const ui = JSON.parse(process.argv[3]);
class Element {
  constructor() { this.listeners = {}; this.attrs = {}; }
  setAttribute(name, value) { this.attrs[name] = value; }
  addEventListener(name, fn) { this.listeners[name] = fn; }
}
const elements = {};
for (const name of ['player', 'play', 'overview', 'timeline', 'time', 'status']) {
  elements['asvg-' + name] = new Element();
}
elements['asvg-player'].querySelectorAll = () => [];
elements['asvg-data'] = {textContent: JSON.stringify({durationSeconds: 4, language: 'en', ui, beats: []})};
const preference = new Element();
preference.matches = false;
const document = {getElementById: id => elements[id], addEventListener: () => {}, hidden: false};
const window = {matchMedia: () => preference, addEventListener: () => {}};
vm.runInNewContext(fs.readFileSync(process.argv[2], 'utf8'), {
  document, window, performance: {now: () => 1000},
  requestAnimationFrame: () => 1, cancelAnimationFrame: () => {}
});
const button = elements['asvg-play'];
assert.equal(button.attrs['aria-label'], ui.playFromStart);
window.infographic.renderAt(2);
assert.equal(button.attrs['aria-label'], ui.playAnimation);
window.infographic.renderAt(4);
assert.equal(button.attrs['aria-label'], ui.playFromStart);
window.infographic.play();
assert.equal(button.attrs['aria-label'], ui.pauseAnimation);
elements['asvg-timeline'].value = '1';
elements['asvg-timeline'].listeners.input();
assert.equal(button.attrs['aria-label'], ui.playAnimation);
elements['asvg-overview'].listeners.click();
assert.equal(button.attrs['aria-label'], ui.playFromStart);
