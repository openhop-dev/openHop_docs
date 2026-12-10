import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import test from 'node:test';
import { pathToFileURL } from 'node:url';

const rootRequire = createRequire(new URL('../../package.json', import.meta.url));
const astroRequire = createRequire(rootRequire.resolve('astro/package.json'));
const svgoEntry = astroRequire.resolve('svgo');
const svgoRequire = createRequire(svgoEntry);
const selectorRequire = createRequire(svgoRequire.resolve('css-select'));
const parser = svgoRequire('css-what');
const selectorParser = selectorRequire('css-what');
const cssSelect = svgoRequire('css-select');
const { optimize } = await import(pathToFileURL(svgoEntry).href);

test('SVGO and its CommonJS selector consumer resolve the fixed parser', () => {
  for (const consumerRequire of [svgoRequire, selectorRequire]) {
    const { version } = consumerRequire('css-what/package.json');
    const [major, minor] = version.split('.').map(Number);
    assert.ok(!version.includes('-') && (major > 8 || (major === 8 && minor >= 1)),
      `The reviewed parser fix starts at 8.1.0; installed ${version}`);
  }
  assert.equal(typeof parser.parse, 'function');
  assert.equal(typeof selectorParser.isTraversal, 'function');
});

test('ordinary SVG selectors round-trip and compile through css-select', () => {
  for (const selector of [
    '.icon',
    'svg > g.layer path[fill="#ff0000"]',
    '.accent, #badge',
    'rect:nth-child(2n+1)',
    'g:not(.disabled) > path',
  ]) {
    const ast = parser.parse(selector);
    assert.deepEqual(parser.parse(parser.stringify(ast)), ast, selector);
    assert.deepEqual(selectorParser.parse(selector), ast, selector);
    assert.equal(typeof cssSelect.compile(selector, { xmlMode: true }), 'function', selector);
  }
});

test('SVGO applies a normal class-based stylesheet and preserves gradients', () => {
  const styled = '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16">'
    + '<style>.accent { fill: #ff0000; stroke: #000000 }</style>'
    + '<rect class="accent" width="12" height="8"/></svg>';
  const inlined = optimize(styled, { plugins: ['inlineStyles'] }).data;
  assert.doesNotMatch(inlined, /<style\b/);
  assert.match(inlined, /fill(?::|=)[^>]*#(?:ff0000|f00)/);
  assert.match(inlined, /<rect\b/);

  const gradient = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">'
    + '<defs><linearGradient id="paint"><stop stop-color="#f00"/>'
    + '<stop offset="1" stop-color="#00f"/></linearGradient></defs>'
    + '<rect width="32" height="32" fill="url(#paint)"/></svg>';
  const optimized = optimize(gradient, { multipass: true }).data;
  assert.match(optimized, /<linearGradient\b/);
  assert.match(optimized, /url\(#/);
  assert.equal(optimize(optimized, { multipass: true }).data, optimized);
});

test('shared and compound SVG selectors retain their matching behavior', () => {
  const source = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">'
    + '<style>.accent { fill: #f00 } g > rect.accent { stroke: #00f }</style>'
    + '<g><rect class="accent" width="12" height="8"/>'
    + '<circle class="accent" cx="20" cy="20" r="4"/></g></svg>';
  const output = optimize(source, {
    plugins: [{ name: 'inlineStyles', params: { onlyMatchedOnce: false } }],
  }).data;
  const rect = output.match(/<rect\b[^>]*>/)?.[0];
  const circle = output.match(/<circle\b[^>]*>/)?.[0];
  assert.ok(rect && circle);
  assert.doesNotMatch(output, /<style\b/);
  assert.match(rect, /fill:#f00/);
  assert.match(rect, /stroke:#00f/);
  assert.match(circle, /fill:#f00/);
  assert.doesNotMatch(circle, /stroke:/);
});
