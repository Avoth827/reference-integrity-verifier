import { validateBibtex } from './api.js';
import { setDisplayState, renderResultCards, clearResultCards, filterResultCards, resetStatusFilter, } from './ui.js';

import { CONFIG } from './config.js';

const MAX_FILE_BYTES = CONFIG.MAX_FILE_BYTES;

document.addEventListener("DOMContentLoaded", () => {

    const verifyBtn = document.getElementById("verify-btn");
    const dropZone = document.querySelector(".drop-zone");
    const fileInput = document.querySelector("#file-input");
    if (verifyBtn == null) {
        console.error("Could not get verify button");
        return;
    }


    verifyBtn.addEventListener('click', async (event) => {
        event.preventDefault()



        const form = document.getElementById("textbox-form")
        const textarea = document.getElementById("bibtext-source")
        if (!textarea) return;
        if (form && !form.reportValidity()) return;

        const rawBibtex = textarea.value.trim();
        if (!rawBibtex) {
            setDisplayState('empty', 'Please paste or drop a BibTeX entry before verifying.');
            clearResultCards();
            return;
        }

        verifyBtn.disabled = true;
        clearResultCards();
        resetStatusFilter();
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

    if (dropZone) {
        dropZone.addEventListener("dragover", (event) => {
            console.log("dragover event");
            event.preventDefault();
        });
        dropZone.addEventListener("drop", (event) => {
            console.log("drop event");
            event.preventDefault();
            readBibTeXFile(event.dataTransfer.files?.[0]);
        });

    } else {
        console.error("drop-zone could not be found")
    }
    if (fileInput) {
        fileInput.addEventListener("change", (event) => {
            readBibTeXFile(event.target.files?.[0]);
        });
        fileInput.addEventListener("click", (event) => {
            event.target.value = '';
        });
    }

    const statusFilter = document.getElementById('status-filter');

    if (statusFilter) {
        statusFilter.addEventListener('change', (event) => {
            filterResultCards(event.target.value);
        });
    }
});


async function readBibTeXFile(file) {
    if (file) {
        const textArea = document.querySelector("#bibtext-source");
        if (!textArea) return;
        if (!file) return;

        if (!file.name.toLowerCase().endsWith('.bib')) {
            setDisplayState("error", "Please select a .bib file.");
            return;
        }

        if (file.size === 0) {
            setDisplayState('error', 'The selected .bib file is empty.');
            return;
        }
        if (file.size > MAX_FILE_BYTES) {
            setDisplayState('error', 'File is too large (max 2 MB).');
            return;
        }



        try {
            const text = await file.text();
            if (text.includes("\0")) {
                setDisplayState("error", "This file does not appear to be plain text.");
                return;
            }
            textArea.value = text;
        } catch (err) {
            setDisplayState('error', `Could not read file: ${err.message}`);
        }
    };
}




