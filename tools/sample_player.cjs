// Execute the production player against a small SVG DOM contract for documentation frames.
// Geometry stays in the renderer; this adapter supplies only browser path primitives.
const fs = require('node:fs');
const vm = require('node:vm');
const input = JSON.parse(fs.readFileSync(0, 'utf8'));
const noop = () => {};
const elements = input.elements.map(item => ({
  id: item.id, dataset: item.dataset, style: {}, attributes: {},
  setAttribute(name, value) { this.attributes[name] = value; }
}));
const pathGeometry = key => input.paths[key];
const totalLength = points => points.slice(1).reduce((sum, point, index) =>
  sum + Math.hypot(point[0] - points[index][0], point[1] - points[index][1]), 0);
function pointAt(points, length) {
  for (let index = 1; index < points.length; index++) {
    const a = points[index - 1], b = points[index];
    const segment = Math.hypot(b[0] - a[0], b[1] - a[1]);
    if (length <= segment) {
      const p = segment ? length / segment : 0;
      return {x: a[0] + (b[0] - a[0]) * p, y: a[1] + (b[1] - a[1]) * p};
    }
    length -= segment;
  }
  const last = points[points.length - 1];
  return {x: last[0], y: last[1]};
}
const selectors = {'[data-motion-target]': 'motionTarget', '[data-arrow-for]': 'arrowFor',
  '[data-edge-label-for]': 'edgeLabelFor', '[data-path-target]': 'pathTarget'};
const root = {
  querySelectorAll(selector) { return elements.filter(item => selectors[selector] in item.dataset); },
  querySelector(selector) {
    const key = selector.match(/data-motion-target="([^"]+)"/)[1];
    return elements.find(item => item.dataset.motionTarget === key);
  }
};
for (const element of elements) {
  element.closest = () => root;
  if (element.dataset.motionTarget in input.paths) {
    element.getTotalLength = () => totalLength(pathGeometry(element.dataset.motionTarget));
    element.getPointAtLength = length => pointAt(pathGeometry(element.dataset.motionTarget), length);
  }
}
const controls = new Map();
function control(id) {
  if (!controls.has(id)) controls.set(id, {textContent: '', value: '', style: {},
    addEventListener: noop, setAttribute: noop});
  return controls.get(id);
}
const document = {
  hidden: false, addEventListener: noop,
  getElementById(id) {
    if (id === 'asvg-player') return root;
    if (id === 'asvg-data') return {textContent: JSON.stringify(input.specification)};
    return control(id);
  }
};
const window = {addEventListener: noop,
  matchMedia: () => ({matches: false, addEventListener: noop})};
vm.runInNewContext(fs.readFileSync(input.player, 'utf8'), {window, document,
  performance: {now: () => 0}, requestAnimationFrame: () => 1, cancelAnimationFrame: noop});
const frames = input.times.map(seconds => {
  window.infographic.renderAt(seconds);
  return Object.fromEntries(elements.map(element => [element.id,
    {style: {...element.style}, attributes: {...element.attributes}}]));
});
process.stdout.write(JSON.stringify(frames));
