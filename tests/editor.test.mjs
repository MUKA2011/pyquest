import test from 'node:test';
import assert from 'node:assert/strict';
import { escapeHtml, highlightPython } from '../js/editor.mjs';

test('escapeHtml handles markup characters and quotes', () => {
  assert.equal(escapeHtml('<a href="x">&\'</a>'), '&lt;a href=&quot;x&quot;&gt;&amp;&#39;&lt;/a&gt;');
});

test('highlightPython escapes raw HTML', () => {
  const html = highlightPython('print(1 < 2)');
  assert.match(html, /&lt;/);
  assert.doesNotMatch(html, /<span class="tok-[^"]+">1 </);
  assert.ok(!html.includes('<2'));
});

test('keywords, builtins and function names get token classes', () => {
  const html = highlightPython('def add(a):\n    return a + 1\nprint(add(2))');
  assert.match(html, /<span class="tok-keyword">def<\/span>/);
  assert.match(html, /<span class="tok-function">add<\/span>/);
  assert.match(html, /<span class="tok-keyword">return<\/span>/);
  assert.match(html, /<span class="tok-number">1<\/span>/);
  assert.match(html, /<span class="tok-builtin">print<\/span>/);
});

test('comments and strings do not leak keyword highlighting', () => {
  const html = highlightPython('# def in comment\ns = "if return 123"\nx = 1');
  assert.match(html, /<span class="tok-comment"># def in comment<\/span>/);
  assert.match(html, /<span class="tok-string">&quot;if return 123&quot;<\/span>/);
  assert.doesNotMatch(html, /<span class="tok-keyword">if<\/span>/);
  assert.match(html, /<span class="tok-number">1<\/span>/);
});

test('f-strings and triple-quoted strings are treated as strings', () => {
  const html = highlightPython('name = "x"\nprint(f"hi {name}")\ndoc = """a\nb"""');
  assert.match(html, /<span class="tok-string">f&quot;hi \{name\}&quot;<\/span>/);
  assert.match(html, /<span class="tok-string">&quot;&quot;&quot;a\nb&quot;&quot;&quot;<\/span>/);
});

test('operators and punctuation stay plain text', () => {
  const html = highlightPython('a = 3 // 2');
  assert.ok(html.includes('//'));
  assert.ok(html.includes(' = '));
  assert.ok(!html.includes('tok-operator'));
});

test('empty and null sources produce empty output', () => {
  assert.equal(highlightPython(''), '');
  assert.equal(highlightPython(null), '');
});
