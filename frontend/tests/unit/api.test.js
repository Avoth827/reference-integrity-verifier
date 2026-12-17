// @vitest-environment node
import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import { validateBibtex } from '../../api.js';
import { CONFIG } from '../../config.js';
import { ok, RESULT_CORRECT } from '../fixtures.js';

const jsonResponse = (body, status = 200) =>
  new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json' } });

describe('validateBibtex', () => {
  beforeEach(() => {
    vi.stubGlobal('fetch', vi.fn());
  });
  afterEach(() => {
    vi.useRealTimers();
    vi.unstubAllGlobals();
  });

  it('POSTs the bibtex as JSON to the configured endpoint', async () => {
    fetch.mockResolvedValue(jsonResponse(ok([RESULT_CORRECT])));
    await validateBibtex('@article{a, title={T}}');

    expect(fetch).toHaveBeenCalledTimes(1);
    const [url, init] = fetch.mock.calls[0];
    expect(url).toBe(`${CONFIG.API_BASE_URL}${CONFIG.API_ENDPOINT}`);
    expect(init.method).toBe('POST');
    expect(init.headers['Content-Type']).toBe('application/json');
    expect(init.headers.Accept).toBe('application/json');
    expect(JSON.parse(init.body)).toEqual({ bibtex: '@article{a, title={T}}' });
    expect(init.signal).toBeInstanceOf(AbortSignal);
  });

  it('returns the parsed JSON body on success', async () => {
    fetch.mockResolvedValue(jsonResponse(ok([RESULT_CORRECT])));
    await expect(validateBibtex('x')).resolves.toEqual(ok([RESULT_CORRECT]));
  });

  it('uses a string `detail` as the error message', async () => {
    fetch.mockResolvedValue(jsonResponse({ detail: 'Bibtex too large' }, 413));
    await expect(validateBibtex('x')).rejects.toThrow('Bibtex too large');
  });

  it('joins detail arrays of {msg}', async () => {
    fetch.mockResolvedValue(
      jsonResponse({ detail: [{ msg: 'field required' }, { msg: 'bad value' }] }, 422),
    );
    await expect(validateBibtex('x')).rejects.toThrow('field required, bad value');
  });

  it('falls back to "Server error (status)" when the error body is not JSON', async () => {
    fetch.mockResolvedValue(new Response('<h1>Bad gateway</h1>', { status: 502 }));
    await expect(validateBibtex('x')).rejects.toThrow('Server error (502)');
  });

  it('falls back to "Server error (status)" when JSON has no usable detail', async () => {
    fetch.mockResolvedValue(jsonResponse({ something: 'else' }, 500));
    await expect(validateBibtex('x')).rejects.toThrow('Server error (500)');
  });

  it('propagates network failures (backend down / CORS)', async () => {
    fetch.mockRejectedValue(new TypeError('Failed to fetch'));
    await expect(validateBibtex('x')).rejects.toThrow('Failed to fetch');
  });

  it('aborts and reports a friendly timeout message after REQUEST_TIMEOUT_MS', async () => {
    vi.useFakeTimers();
    fetch.mockImplementation(
      (_url, { signal }) =>
        new Promise((_resolve, reject) => {
          signal.addEventListener('abort', () =>
            reject(Object.assign(new Error('aborted'), { name: 'AbortError' })),
          );
        }),
    );

    const promise = validateBibtex('x');
    const assertion = expect(promise).rejects.toThrow(/timed out/i);
    await vi.advanceTimersByTimeAsync(CONFIG.REQUEST_TIMEOUT_MS);
    await assertion;
  });

  it('does not abort before the timeout elapses', async () => {
    vi.useFakeTimers();
    let signal;
    fetch.mockImplementation((_u, init) => {
      signal = init.signal;
      return new Promise(() => {});
    });
    validateBibtex('x');
    await vi.advanceTimersByTimeAsync(CONFIG.REQUEST_TIMEOUT_MS - 1);
    expect(signal.aborted).toBe(false);
  });

  it('clears the timeout once the request settles (no stray timers)', async () => {
    vi.useFakeTimers();
    fetch.mockResolvedValue(jsonResponse(ok([])));
    await validateBibtex('x');
    expect(vi.getTimerCount()).toBe(0);
  });

  it('clears the timeout when the request fails too', async () => {
    vi.useFakeTimers();
    fetch.mockResolvedValue(jsonResponse({ detail: 'nope' }, 400));
    await expect(validateBibtex('x')).rejects.toThrow('nope');
    expect(vi.getTimerCount()).toBe(0);
  });
});
