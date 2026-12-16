import { CONFIG } from './config.js';

const { API_BASE_URL, API_ENDPOINT, REQUEST_TIMEOUT_MS } = CONFIG;
/**
 * Sends raw BibTeX text to the validation backend and returns parsed results.
 * @param {string} bibtexText - Raw BibTeX content from the textarea or dropped file.
 * @returns {Promise<{ results: Array<object> }>}
 */
export async function validateBibtex(bibtexText) {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), REQUEST_TIMEOUT_MS);

    try {
        const response = await fetch(`${API_BASE_URL}${API_ENDPOINT}`, {
            method: 'POST',
            headers: {
                'Accept': 'application/json',
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ bibtex: bibtexText }),
            signal: controller.signal,
        });

        if (!response.ok) {
            let errorDetail = `Server error (${response.status})`;
            try {
                const errBody = await response.json();
                if (typeof errBody.detail === 'string') {
                    errorDetail = errBody.detail;
                } else if (Array.isArray(errBody.detail)) {
                    errorDetail = errBody.detail.map(e => e.msg).join(', ');
                }
            } catch {
                // Response wasn't JSON. Keep default status message
            }
            throw new Error(errorDetail);
        }

        return await response.json();
    } catch (err) {
        if (err.name === 'AbortError') {
            throw new Error('Validation timed out. The server took too long to respond.');
        }
        throw err;
    } finally {
        clearTimeout(timeoutId);
    }
}