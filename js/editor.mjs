/**
 * Lightweight Python editor for PyQuest.
 * A transparent <textarea> sits on top of a syntax-highlighted <pre> layer,
 * with a synced line-number gutter. No third-party editor dependency.
 */

export function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, (char) => {
    switch (char) {
      case '&':
        return '&amp;';
      case '<':
        return '&lt;';
      case '>':
        return '&gt;';
      case '"':
        return '&quot;';
      default:
        return '&#39;';
    }
  });
}

const PY_TOKEN_RE =
  /(#[^\n]*)|((?:[rRbBuUfF]{0,2})(?:"""[\s\S]*?"""|'''[\s\S]*?'''|"(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*'))|(\b\d+(?:\.\d+)?(?:[eE][+-]?\d+)?\b)|(\b(?:False|None|True|and|as|assert|async|await|break|class|continue|def|del|elif|else|except|finally|for|from|global|if|import|in|is|lambda|nonlocal|not|or|pass|raise|return|try|while|with|yield|match|case)\b)|(\b(?:print|input|int|float|str|bool|type|len|range|list|dict|set|tuple|sum|min|max|abs|round|sorted|enumerate|zip|ord|chr|isinstance|any|all|map|filter|open|super|property)\b)|([A-Za-z_]\w*)(?=\s*\()|([A-Za-z_]\w*)/g;

const TOKEN_CLASSES = [
  'tok-comment',
  'tok-string',
  'tok-number',
  'tok-keyword',
  'tok-builtin',
  'tok-function',
  'tok-ident',
];

/** Escape and colour Python source. Colours only: no weight changes, so the
 * highlighted layer keeps exact glyph widths for the textarea overlay. */
export function highlightPython(source) {
  const text = String(source ?? '');
  let html = '';
  let lastIndex = 0;
  PY_TOKEN_RE.lastIndex = 0;
  let match;
  while ((match = PY_TOKEN_RE.exec(text)) !== null) {
    if (match.index > lastIndex) html += escapeHtml(text.slice(lastIndex, match.index));
    let groupIndex = 0;
    for (let i = 1; i < match.length; i += 1) {
      if (match[i] !== undefined) {
        groupIndex = i - 1;
        break;
      }
    }
    const tokenClass = TOKEN_CLASSES[groupIndex] || 'tok-ident';
    html += `<span class="${tokenClass}">${escapeHtml(match[0])}</span>`;
    lastIndex = match.index + match[0].length;
  }
  if (lastIndex < text.length) html += escapeHtml(text.slice(lastIndex));
  return html;
}

function replaceSelection(textarea, start, end, replacement, selectionStart, selectionEnd) {
  const value = textarea.value;
  textarea.value = value.slice(0, start) + replacement + value.slice(end);
  textarea.setSelectionRange(selectionStart, selectionEnd);
}

export class CodeEditor {
  constructor(root, { value = '', onChange = () => {}, onRun = () => {}, onSubmit = () => {} } = {}) {
    this.root = root;
    this.onChange = onChange;
    this.onRun = onRun;
    this.onSubmit = onSubmit;

    root.innerHTML = '';
    root.classList.add('code-editor');

    const shell = document.createElement('div');
    shell.className = 'editor-shell';

    const gutter = document.createElement('pre');
    gutter.className = 'editor-gutter';
    gutter.setAttribute('aria-hidden', 'true');

    const codeArea = document.createElement('div');
    codeArea.className = 'editor-code';

    const highlight = document.createElement('pre');
    highlight.className = 'editor-highlight';
    highlight.setAttribute('aria-hidden', 'true');
    const code = document.createElement('code');
    highlight.append(code);

    const textarea = document.createElement('textarea');
    textarea.className = 'editor-input';
    textarea.setAttribute('aria-label', 'Python 代码编辑器');
    textarea.setAttribute('placeholder', '从零开始，写下你的 Python 代码…');
    textarea.setAttribute('spellcheck', 'false');
    textarea.setAttribute('autocapitalize', 'off');
    textarea.setAttribute('autocomplete', 'off');
    textarea.setAttribute('autocorrect', 'off');
    textarea.setAttribute('wrap', 'off');

    codeArea.append(highlight, textarea);
    shell.append(gutter, codeArea);
    root.append(shell);

    this.gutter = gutter;
    this.highlight = highlight;
    this.highlightCode = code;
    this.textarea = textarea;

    this.textarea.addEventListener('input', () => {
      this.refresh();
      this.onChange(this.textarea.value);
    });

    this.textarea.addEventListener('scroll', () => {
      this.highlight.scrollTop = this.textarea.scrollTop;
      this.highlight.scrollLeft = this.textarea.scrollLeft;
      this.gutter.scrollTop = this.textarea.scrollTop;
    });

    this.textarea.addEventListener('keydown', (event) => this._handleKeyDown(event));

    this.setValue(value);
    this.textarea.scrollTop = 0;
    this.textarea.scrollLeft = 0;
    this._syncScroll();
  }

  _emitChange() {
    this.refresh();
    this.onChange(this.textarea.value);
  }

  _replace(start, end, replacement) {
    const value = this.textarea.value;
    const next = value.slice(0, start) + replacement + value.slice(end);
    this.textarea.value = next;
    const caret = start + replacement.length;
    this.textarea.setSelectionRange(caret, caret);
    this._emitChange();
  }

  _handleKeyDown(event) {
    const modifier = event.ctrlKey || event.metaKey;

    if (event.key === 'Enter' && modifier) {
      event.preventDefault();
      if (event.shiftKey) this.onSubmit();
      else this.onRun();
      return;
    }

    if (event.key === 'Tab') {
      event.preventDefault();
      const start = this.textarea.selectionStart;
      const end = this.textarea.selectionEnd;
      const value = this.textarea.value;

      if (event.shiftKey) {
        const lineStart = value.lastIndexOf('\n', start - 1) + 1;
        const lineEndIndex = value.indexOf('\n', start);
        const lineEnd = lineEndIndex === -1 ? value.length : lineEndIndex;
        const lineText = value.slice(lineStart, lineEnd);
        const match = lineText.match(/^ {1,4}/);
        if (match) {
          const removed = match[0].length;
          this.textarea.value = value.slice(0, lineStart) + lineText.slice(removed) + value.slice(lineEnd);
          const newStart = Math.max(lineStart, start - removed);
          const newEnd = Math.max(lineStart, end - removed);
          this.textarea.setSelectionRange(newStart, newEnd);
          this._emitChange();
        }
        return;
      }

      if (start === end) {
        this._replace(start, end, '    ');
        return;
      }

      const selected = value.slice(start, end);
      this._replace(start, end, selected.replace(/^/gm, '    '));
      return;
    }

    if (event.key === 'Enter') {
      if (event.shiftKey) return;
      const start = this.textarea.selectionStart;
      const end = this.textarea.selectionEnd;
      const value = this.textarea.value;
      const lineStart = value.lastIndexOf('\n', start - 1) + 1;
      const beforeCursor = value.slice(lineStart, start);
      const indentMatch = beforeCursor.match(/^[ \t]*/);
      let indent = indentMatch ? indentMatch[0].replace(/\t/g, '    ') : '';
      if (beforeCursor.trimEnd().endsWith(':')) indent += '    ';
      event.preventDefault();
      this._replace(start, end, '\n' + indent);
      // Keep the caret at the end of the inserted indentation.
    }
  }

  refresh() {
    const value = this.textarea.value;
    this.highlightCode.innerHTML = highlightPython(value);
    this.highlightCode.append(document.createTextNode(value.endsWith('\n') ? '\u200b' : ''));
    const lineCount = value.split('\n').length;
    const numbers = [];
    for (let i = 1; i <= lineCount; i += 1) numbers.push(String(i));
    this.gutter.textContent = numbers.join('\n');
  }

  _syncScroll() {
    this.highlight.scrollTop = this.textarea.scrollTop;
    this.highlight.scrollLeft = this.textarea.scrollLeft;
    this.gutter.scrollTop = this.textarea.scrollTop;
  }

  setValue(value) {
    this.textarea.value = String(value ?? '');
    this.refresh();
    this._syncScroll();
  }

  getValue() {
    return this.textarea.value;
  }

  focus() {
    this.textarea.focus();
  }

  resetScroll() {
    this.textarea.scrollTop = 0;
    this.textarea.scrollLeft = 0;
    this._syncScroll();
  }
}
