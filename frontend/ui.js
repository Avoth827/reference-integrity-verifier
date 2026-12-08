




export function setDisplayState(state, message = "") {
    const placeholder = document.getElementById("status-placeholder");
    const statusMessage = document.getElementById("status-message");
    if (state === "error") {
        setDisplayAreaMessage("Error! " + message);
        placeholder.hidden = false;
        setSpinnerHidden(true);
        clearResultCards();
    } else if (state === "loading") {
        setSpinnerHidden(false);
        setDisplayAreaMessage(message)
        placeholder.hidden = false;
    } else if (state === "results") {
        setSpinnerHidden(true);
        statusMessage.hidden = true;
        placeholder.hidden = true;
    } else if (state === "empty") {
        setSpinnerHidden(true);
        setDisplayAreaMessage(message);
        placeholder.hidden = false;
    }
    placeholder.className = "state-" + state
    console.log("set display state: " + state + " - " + message);
}

function setDisplayAreaMessage(message) {
    const statusMessage = document.getElementById("status-message");
    statusMessage.textContent = message;
    statusMessage.hidden = false;
    document.getElementById("status-placeholder").hidden = false;
}

function setSpinnerHidden(is_hidden) {
    const spinner = document.querySelector("#status-placeholder .spinner");
    spinner.hidden = is_hidden;
}

export function clearResultCards() {
    for (const card_node of document.querySelectorAll("#inner-card-display .result-card")) {
        card_node.remove();
    }
}

export function renderResultCards(references) {
    try {
        for (const ref of references) {
            createResultCard(ref);
        }
    } catch (error) {
        setDisplayAreaMessage("Error! " + "Could not display references");

        console.error(error);
    }

}


function createResultCard(ref) {
    const resultCardTemplate = document.getElementById("result-card-template");
    if (!resultCardTemplate) return;
    const clone = resultCardTemplate.content.cloneNode(true);
    if (!clone) return;
    if (ref.key) clone.querySelector(".cite-key").textContent = "@" + ref.key;
    if (ref.title) clone.querySelector(".cite-title").textContent = ref.title;
    if (ref.author) clone.querySelector(".cite-author").textContent = ref.author;
    if (ref.year) clone.querySelector(".cite-year").textContent = ref.year;
    if (ref.status) {
        clone.querySelector(".status-badge").textContent = ref.status.replaceAll("_", " ");
        clone.querySelector(".result-card").setAttribute("data-status", ref.status);
    }
    const linkNode = clone.querySelector(".cite-link")
    if (ref.url) {
        linkNode.textContent = ref.url;
        linkNode.href = ref.url;
    } else if (ref.doi) {
        linkNode.textContent = ref.doi;
        linkNode.href = "https://doi.org/" + ref.doi;
    } else {
        linkNode.hidden = true;
    }
    const missingBox = clone.querySelector(".card-missing");
    const hasMissing = Array.isArray(ref.missing_fields) && ref.missing_fields.length > 0;
    missingBox.hidden = !hasMissing;
    if (hasMissing) {
        const listElement = clone.querySelector(".missing-list");
        for (const field of ref.missing_fields) {
            const newFieldNode = document.createElement("li");
            newFieldNode.textContent = field;
            listElement.appendChild(newFieldNode);
        }
    }
    if (ref.suggested_bibtex) {
        clone.querySelector(".card-details summary").textContent = "View Suggested BibTeX";
        clone.querySelector(".bibtex-code").textContent = ref.suggested_bibtex;
    }
    else if (ref.raw_bibtex) {
        clone.querySelector(".bibtex-code").textContent = ref.raw_bibtex;
    } else {
        clone.querySelector(".card-details").hidden = true;
    }

    document.getElementById("inner-card-display").appendChild(clone);
}


export function filterResultCards(status) {
    const cards = document.querySelectorAll('.result-card');
    const emptyMsg = document.getElementById('filter-empty-msg');
    let visibleCount = 0;

    cards.forEach((card) => {
        const matches = status === 'all' || card.dataset.status === status;
        card.hidden = !matches;
        if (matches) visibleCount++;
    });

    if (emptyMsg) {
        emptyMsg.hidden = cards.length === 0 || visibleCount > 0;
    }
}

export function resetStatusFilter() {
    const statusFilter = document.getElementById('status-filter');
    const emptyMsg = document.getElementById('filter-empty-msg');
    if (statusFilter) statusFilter.value = 'all';
    if (emptyMsg) emptyMsg.hidden = true;
}