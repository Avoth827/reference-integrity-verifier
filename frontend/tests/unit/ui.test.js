import { describe, it, expect, beforeEach, vi } from 'vitest';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import {
  setDisplayState,
  renderResultCards,
  clearResultCards,
  filterResultCards,
  resetStatusFilter,
} from '../../ui.js';
import {
  ALL_RESULTS,
  RESULT_CORRECT,
  RESULT_URL_ONLY,
  RESULT_MISSING,
  RESULT_NOT_FOUND,
} from '../fixtures.js';

const here = path.dirname(fileURLToPath(import.meta.url));
const indexHtml = fs.readFileSync(path.resolve(here, '../../index.html'), 'utf8');

// Load the real index.html markup (incl. the <template>) into the jsdom document.
beforeEach(() => {
  const parsed = new DOMParser().parseFromString(indexHtml, 'text/html');
  document.body.innerHTML = parsed.body.innerHTML; // <script> tags inserted this way never run
  vi.spyOn(console, 'log').mockImplementation(() => {});
});

const $ = (sel, root = document) => root.querySelector(sel);
const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];
const cards = () => $$('#inner-card-display .result-card');
const card = (key) => cards().find((c) => $('.cite-key', c).textContent === '@' + key);

describe('setDisplayState', () => {
  it('error: shows placeholder with prefixed message, hides spinner, clears cards', () => {
    renderResultCards([RESULT_CORRECT]);
    setDisplayState('error', 'boom');

    expect($('#status-placeholder').hidden).toBe(false);
    expect($('#status-message').textContent).toBe('Error! boom');
    expect($('.spinner').hidden).toBe(true);
    expect($('#status-placeholder').className).toBe('state-error');
    expect(cards()).toHaveLength(0);
  });

  it('loading: shows spinner and message', () => {
    setDisplayState('loading', 'Working…');
    expect($('.spinner').hidden).toBe(false);
    expect($('#status-message').textContent).toBe('Working…');
    expect($('#status-placeholder').hidden).toBe(false);
    expect($('#status-placeholder').className).toBe('state-loading');
  });

  it('empty: shows message without spinner', () => {
    setDisplayState('loading', 'x');
    setDisplayState('empty', 'Nothing here');
    expect($('.spinner').hidden).toBe(true);
    expect($('#status-message').textContent).toBe('Nothing here');
    expect($('#status-placeholder').hidden).toBe(false);
  });

  it('results: hides the placeholder entirely', () => {
    setDisplayState('loading', 'x');
    setDisplayState('results');
    expect($('#status-placeholder').hidden).toBe(true);
    expect($('.spinner').hidden).toBe(true);
  });

  it('can show the placeholder again after results (state round trip)', () => {
    setDisplayState('results');
    setDisplayState('loading', 'again');
    expect($('#status-placeholder').hidden).toBe(false);
    expect($('#status-message').hidden).toBe(false);
    expect($('#status-message').textContent).toBe('again');
  });
});

describe('renderResultCards', () => {
  it('renders one card per reference, in order', () => {
    renderResultCards(ALL_RESULTS);
    expect(cards().map((c) => $('.cite-key', c).textContent)).toEqual(
      ALL_RESULTS.map((r) => '@' + r.key),
    );
  });

  it('fills title, author, year, key and status', () => {
    renderResultCards([RESULT_CORRECT]);
    const c = card(RESULT_CORRECT.key);
    expect($('.cite-title', c).textContent).toBe('Attention Is All You Need');
    expect($('.cite-author', c).textContent).toBe('Vaswani, Ashish et al.');
    expect($('.cite-year', c).textContent).toBe('2017');
    expect($('.status-badge', c).textContent).toBe('correct');
    expect(c.dataset.status).toBe('correct');
  });

  it('humanises underscores in the status badge but keeps raw status in data-status', () => {
    renderResultCards([RESULT_MISSING]);
    const c = card(RESULT_MISSING.key);
    expect($('.status-badge', c).textContent).toBe('missing info');
    expect(c.dataset.status).toBe('missing_info');
  });

  it('keeps template placeholders when the backend leaves fields blank', () => {
    renderResultCards([RESULT_NOT_FOUND]);
    const c = card(RESULT_NOT_FOUND.key);
    expect($('.cite-title', c).textContent).toBe('Unknown');
    expect($('.cite-author', c).textContent).toBe('Unknown');
    expect($('.cite-year', c).textContent).toBe('Date Unknown');
    expect($('.status-badge', c).textContent).toBe('not found');
  });

  describe('link', () => {
    it('uses the url when present', () => {
      renderResultCards([RESULT_URL_ONLY]);
      const a = $('.cite-link', card(RESULT_URL_ONLY.key));
      expect(a.getAttribute('href')).toBe('http://www.deeplearningbook.org');
      expect(a.textContent).toBe('http://www.deeplearningbook.org');
      expect(a.hidden).toBe(false);
    });

    it('falls back to https://doi.org/<doi> when only a doi exists', () => {
      renderResultCards([RESULT_CORRECT]);
      const a = $('.cite-link', card(RESULT_CORRECT.key));
      expect(a.getAttribute('href')).toBe('https://doi.org/10.48550/arXiv.1706.03762');
      expect(a.textContent).toBe('10.48550/arXiv.1706.03762');
    });

    it('prefers url over doi when both exist', () => {
      renderResultCards([{ ...RESULT_CORRECT, url: 'https://example.org/p' }]);
      expect($('.cite-link', card(RESULT_CORRECT.key)).getAttribute('href')).toBe('https://example.org/p');
    });

    it('hides the link when there is neither url nor doi', () => {
      renderResultCards([RESULT_NOT_FOUND]);
      expect($('.cite-link', card(RESULT_NOT_FOUND.key)).hidden).toBe(true);
    });

    it('opens in a new tab safely', () => {
      renderResultCards([RESULT_URL_ONLY]);
      const a = $('.cite-link', card(RESULT_URL_ONLY.key));
      expect(a.target).toBe('_blank');
      expect(a.rel).toContain('noopener');
    });
  });

  describe('missing fields', () => {
    it('is hidden when there are none', () => {
      renderResultCards([RESULT_CORRECT]);
      expect($('.card-missing', card(RESULT_CORRECT.key)).hidden).toBe(true);
    });

    it('is hidden when missing_fields is absent or not an array', () => {
      renderResultCards([
        { ...RESULT_CORRECT, key: 'a', missing_fields: undefined },
        { ...RESULT_CORRECT, key: 'b', missing_fields: 'journal' },
      ]);
      expect($('.card-missing', card('a')).hidden).toBe(true);
      expect($('.card-missing', card('b')).hidden).toBe(true);
    });

    it('lists every missing field when present', () => {
      renderResultCards([RESULT_MISSING]);
      const box = $('.card-missing', card(RESULT_MISSING.key));
      expect(box.hidden).toBe(false);
      expect($$('.missing-list li', box).map((li) => li.textContent)).toEqual([
        'journal',
        'volume',
        'pages',
      ]);
    });
  });

  describe('raw / suggested BibTeX', () => {
    it('shows suggested_bibtex with a matching summary when available', () => {
      renderResultCards([RESULT_CORRECT]);
      const c = card(RESULT_CORRECT.key);
      expect($('.card-details summary', c).textContent).toBe('View Suggested BibTeX');
      expect($('.bibtex-code', c).textContent).toBe(RESULT_CORRECT.suggested_bibtex);
    });

    it('falls back to raw_bibtex with the default summary', () => {
      renderResultCards([RESULT_URL_ONLY]);
      const c = card(RESULT_URL_ONLY.key);
      expect($('.card-details summary', c).textContent).toBe('View Raw BibTeX');
      expect($('.bibtex-code', c).textContent).toBe(RESULT_URL_ONLY.raw_bibtex);
    });

    it('hides the details block when neither exists', () => {
      renderResultCards([RESULT_NOT_FOUND]);
      expect($('.card-details', card(RESULT_NOT_FOUND.key)).hidden).toBe(true);
    });
  });

  describe('XSS safety', () => {
    it('renders backend strings as text, never as HTML', () => {
      const evil = '<img src=x onerror="window.__xss=1">';
      renderResultCards([
        {
          ...RESULT_CORRECT,
          title: evil,
          author: evil,
          key: evil,
          missing_fields: [evil],
          suggested_bibtex: evil,
        },
      ]);
      expect($$('#inner-card-display img')).toHaveLength(0);
      expect($('.cite-title').textContent).toBe(evil);
      expect(window.__xss).toBeUndefined();
    });
  });

  it('handles an empty list without throwing', () => {
    expect(() => renderResultCards([])).not.toThrow();
    expect(cards()).toHaveLength(0);
  });

  it('does not throw on a malformed entry; reports a friendly message instead', () => {
    vi.spyOn(console, 'error').mockImplementation(() => {});
    expect(() => renderResultCards([null])).not.toThrow();
    expect($('#status-message').textContent).toMatch(/could not display references/i);
  });
});

describe('clearResultCards', () => {
  it('removes all cards but keeps the status placeholder', () => {
    renderResultCards(ALL_RESULTS);
    clearResultCards();
    expect(cards()).toHaveLength(0);
    expect($('#status-placeholder')).not.toBeNull();
  });
});

describe('filterResultCards', () => {
  beforeEach(() => renderResultCards(ALL_RESULTS));
  const visible = () => cards().filter((c) => !c.hidden).map((c) => c.dataset.status);

  it('"all" shows every card', () => {
    filterResultCards('all');
    expect(visible()).toHaveLength(ALL_RESULTS.length);
  });

  it('shows only the selected status', () => {
    filterResultCards('correct');
    expect(visible()).toEqual(['correct', 'correct']);
    filterResultCards('not_found');
    expect(visible()).toEqual(['not_found']);
  });

  it('shows the "no matches" message only when cards exist but none match', () => {
    const msg = $('#filter-empty-msg');
    filterResultCards('correct');
    expect(msg.hidden).toBe(true);

    clearResultCards();
    renderResultCards([RESULT_CORRECT]);
    filterResultCards('not_found');
    expect(visible()).toEqual([]);
    expect(msg.hidden).toBe(false);

    filterResultCards('all');
    expect(msg.hidden).toBe(true);
  });

  it('does not show the "no matches" message when there are no cards at all', () => {
    clearResultCards();
    filterResultCards('correct');
    expect($('#filter-empty-msg').hidden).toBe(true);
  });
});

describe('resetStatusFilter', () => {
  it('resets the dropdown and hides the empty message', () => {
    $('#status-filter').value = 'not_found';
    $('#filter-empty-msg').hidden = false;
    resetStatusFilter();
    expect($('#status-filter').value).toBe('all');
    expect($('#filter-empty-msg').hidden).toBe(true);
  });
});
