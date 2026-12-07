import { validateBibtex } from './api.js';
import { setDisplayState, renderResultCards, clearResultCards } from './ui.js';


document.addEventListener("DOMContentLoaded", () => {

    const verifyBtn = document.getElementById("verify-btn");
    if (verifyBtn == null) {
        console.error("Could not get verify button");
        return;
    }


    verifyBtn.addEventListener('click', async (event) => {
        event.preventDefault()



        const form = document.getElementById("textbox-form")
        const textarea = document.getElementById("bibtext-source")
        if (form && !form.reportValidity()) return;

        const rawBibtex = textarea.value.trim();
        if (!rawBibtex) {
            setDisplayState('empty', 'Please paste or drop a BibTeX entry before verifying.');
            clearResultCards();
            return;
        }

        verifyBtn.disabled = true;
        clearResultCards();
        try {
            setDisplayState('loading', 'Validating references against Crossref and web sources...');
            const data = await validateBibtex(rawBibtex);

            if (!data.results || data.results.length === 0) {
                setDisplayState('empty', 'No BibTeX entries were found in your input.');
                return;
            }

            setDisplayState('results');
            renderResultCards(data.results);
        } catch (err) {
            setDisplayState('error', `Could not validate references: ${err.message}`);
        } finally {
            verifyBtn.disabled = false;
        }
    });
});




