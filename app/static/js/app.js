
// ========================================
// ATLAS - Knowledge Workspace
// ========================================

const $ = id => document.getElementById(id);

let conversationId =
    sessionStorage.getItem('atlas_conversation_id') ||
    crypto.randomUUID();

sessionStorage.setItem(
    'atlas_conversation_id',
    conversationId
);

let chatBusy = false;
let uploadBusy = false;
let toastTimer;


// ========================================
// TOAST NOTIFICATIONS
// ========================================

function toast(message) {
    const el = $('toast');

    clearTimeout(toastTimer);

    el.textContent = message;
    el.style.display = 'block';

    toastTimer = setTimeout(() => {
        el.style.display = 'none';
    }, 4000);
}


// ========================================
// API HELPER
// ========================================

async function api(path, options = {}) {

    const response = await fetch(path, {
        ...options,

        headers: {
            'Content-Type': 'application/json',
            ...(options.headers || {})
        }
    });

    const data = await response.json();

    if (!response.ok) {
        throw new Error(
            typeof data.detail === 'string'
                ? data.detail
                : 'Request failed'
        );
    }

    return data;
}


// ========================================
// NAVIGATION
// ========================================

function view(name) {

    const sections = [
        'chat',
        'docs',
        'approval',
        'admin'
    ];

    sections.forEach(section => {

        $(section + 'View').classList.toggle(
            'hidden',
            section !== name
        );

        $(section + 'Tab').classList.toggle(
            'active',
            section === name
        );

    });

    const headings = {
        chat: 'Knowledge chat',
        docs: 'Documents',
        approval: 'Approvals',
        admin: 'Metrics'
    };

    $('heading').textContent = headings[name];

    if (name === 'docs') {
        loadDocs();
    }

    if (name === 'approval') {
        loadApprovals();
    }

    if (name === 'admin') {
        loadMetrics();
    }
}

$('chatTab').onclick = () => view('chat');

$('docsTab').onclick = () => view('docs');

$('approvalTab').onclick = () => view('approval');

$('adminTab').onclick = () => view('admin');

$('refreshApprovals').onclick = loadApprovals;


// ========================================
// NEW CONVERSATION
// ========================================

$('newChat').onclick = () => {

    if (chatBusy) return;

    conversationId = crypto.randomUUID();

    sessionStorage.setItem(
        'atlas_conversation_id',
        conversationId
    );

    $('messages').replaceChildren();

    $('question').value = '';

    $('question').focus();

    toast('New conversation started');
};


// ========================================
// CHAT SCROLL
// ========================================

function scrollToBottom() {

    const messages = $('messages');

    messages.scrollTo({
        top: messages.scrollHeight,
        behavior: 'smooth'
    });
}


// ========================================
// FEEDBACK BUTTON
// ========================================

function createFeedbackButton() {

    const button = document.createElement('button');

    button.type = 'button';
    button.textContent = 'Helpful';

    button.onclick = async () => {

        if (button.disabled) return;

        button.disabled = true;
        button.textContent = 'Saving...';

        try {

            await api('/api/feedback', {
                method: 'POST',

                body: JSON.stringify({
                    rating: 1
                })
            });

            button.textContent = 'Feedback saved';

            toast('Feedback saved');

        } catch (error) {

            button.disabled = false;
            button.textContent = 'Helpful';

            toast(error.message);
        }
    };

    return button;
}


// ========================================
// SOURCE CITATIONS
// ========================================

function createSources(sources) {

    const wrapper = document.createElement('div');

    wrapper.className = 'sources';

    sources.forEach(source => {

        const details = document.createElement('details');

        const title = document.createElement('summary');

        title.textContent =
            `[${source.index}] ${source.title} · Page ${source.page}`;

        const excerpt = document.createElement('p');

        excerpt.textContent = source.excerpt || '';

        details.append(title, excerpt);

        wrapper.append(details);
    });

    return wrapper;
}


// ========================================
// CHAT MESSAGE RENDERING
// ========================================

function addMessage(content, kind, sources = []) {

    const message = document.createElement('div');

    message.className = 'message ' + kind;

    message.textContent = content;

    if (Array.isArray(sources) && sources.length > 0) {

        message.append(
            createSources(sources)
        );

        message.append(
            createFeedbackButton()
        );
    }

    $('messages').append(message);

    scrollToBottom();

    return message;
}


// ========================================
// CHAT REQUEST
// ========================================

$('chatForm').onsubmit = async event => {

    event.preventDefault();

    if (chatBusy) return;

    const question = $('question').value.trim();

    if (!question) return;

    const sendButton = $('chatForm').querySelector(
        'button[type="submit"]'
    );

    chatBusy = true;

    sendButton.disabled = true;
    sendButton.textContent = 'Searching...';

    $('newChat').disabled = true;

    addMessage(question, 'user');

    $('question').value = '';

    const loading = addMessage(
        'Searching documents...',
        'assistant'
    );

    try {

        const response = await api('/api/chat', {

            method: 'POST',

            body: JSON.stringify({
                question: question,
                conversation_id: conversationId
            })
        });

        loading.remove();

        const message = addMessage(
            response.answer,
            'assistant',
            response.sources || []
        );

        // Preserve the conversation ID returned by the backend.

        if (response.conversation_id) {

            conversationId = response.conversation_id;

            sessionStorage.setItem(
                'atlas_conversation_id',
                conversationId
            );
        }

        // Human-in-the-loop approval request.

        if (response.status === 'pending_approval') {

            const button = document.createElement('button');

            button.type = 'button';

            button.textContent = 'Review request';

            button.onclick = () => view('approval');

            message.append(button);
        }

    } catch (error) {

        if (loading.isConnected) {
            loading.textContent = error.message;
        } else {
            addMessage(error.message, 'assistant');
        }

    } finally {

        chatBusy = false;

        sendButton.disabled = false;
        sendButton.textContent = 'Send';

        $('newChat').disabled = false;

        $('question').focus();

        scrollToBottom();
    }
};


// ========================================
// KEYBOARD SHORTCUT
// Enter: Send message
// Shift + Enter: New line
// ========================================

$('question').addEventListener('keydown', event => {

    if (
        event.key === 'Enter' &&
        !event.shiftKey &&
        !event.isComposing
    ) {

        event.preventDefault();

        if (!chatBusy) {
            $('chatForm').requestSubmit();
        }
    }
});


// ========================================
// SUGGESTED QUESTIONS
// ========================================

document.querySelectorAll('[data-q]').forEach(button => {

    button.onclick = () => {

        $('question').value = button.dataset.q;

        $('question').focus();
    };
});


// ========================================
// DOCUMENT MANAGEMENT
// ========================================

async function loadDocs() {

    const root = $('docs');

    root.textContent = 'Loading documents...';

    try {

        const response = await api('/api/documents');

        const documents = response.documents || [];

        root.replaceChildren();

        if (!documents.length) {

            root.textContent = 'No documents uploaded yet.';

            return;
        }

        documents.forEach(documentItem => {

            const row = document.createElement('div');

            row.style.display = 'flex';
            row.style.alignItems = 'center';
            row.style.justifyContent = 'space-between';
            row.style.gap = '12px';
            row.style.flexWrap = 'wrap';

            const information = document.createElement('div');

            const title = document.createElement('strong');

            title.textContent = documentItem.title;

            title.style.fontWeight = '500';

            const version = document.createElement('div');

            version.textContent =
                `Version ${documentItem.current_version}`;

            version.style.fontSize = '11px';
            version.style.color = 'var(--text-muted)';

            information.append(title, version);

            const status = document.createElement('span');

            const documentStatus = String(
                documentItem.status || 'unknown'
            ).toLowerCase();

            status.className = 'approval-status';

            status.textContent = documentStatus;

            if (documentStatus === 'ready') {

                status.classList.add('approved');

            } else if (
                documentStatus === 'pending' ||
                documentStatus === 'processing'
            ) {

                status.classList.add('pending');

            } else if (documentStatus === 'failed') {

                status.classList.add('rejected');
            }

            row.append(information, status);

            root.append(row);
        });

    } catch (error) {

        root.textContent = error.message;
    }
}


// ========================================
// LOCAL DOCUMENT UPLOAD
// ========================================

$('uploadForm').onsubmit = async event => {

    event.preventDefault();

    if (uploadBusy) return;

    const file = $('file').files[0];

    if (!file) return;

    const maxSize = 10485760;

    const allowedExtensions = [
        '.pdf',
        '.docx',
        '.txt',
        '.md'
    ];

    const filename = file.name.toLowerCase();

    const validExtension = allowedExtensions.some(
        extension => filename.endsWith(extension)
    );

    if (!validExtension) {

        toast('Unsupported file type');

        return;
    }

    if (file.size === 0) {

        toast('The selected file is empty');

        return;
    }

    if (file.size > maxSize) {

        toast('Maximum file size is 10 MB');

        return;
    }

    const uploadButton = $('uploadForm').querySelector(
        'button[type="submit"]'
    );

    uploadBusy = true;

    uploadButton.disabled = true;
    uploadButton.textContent = 'Uploading...';

    $('file').disabled = true;

    try {

        const formData = new FormData();

        formData.append('file', file);

        // Upload the actual file to FastAPI.

        const response = await fetch(
            '/api/documents/uploads',
            {
                method: 'POST',
                body: formData
            }
        );

        const data = await response.json();

        if (!response.ok) {

            throw new Error(
                typeof data.detail === 'string'
                    ? data.detail
                    : 'Upload failed'
            );
        }

        uploadButton.textContent = 'Processing...';

        toast('Document uploaded. Processing...');

        // Trigger parsing, chunking, embedding and indexing.

        await api('/api/documents/complete', {

            method: 'POST',

            body: JSON.stringify({
                document_id: data.document_id
            })
        });

        toast('Document is ready');

        $('uploadForm').reset();

    } catch (error) {

        toast(error.message);

    } finally {

        uploadBusy = false;

        uploadButton.disabled = false;
        uploadButton.textContent = 'Upload';

        $('file').disabled = false;

        await loadDocs();
    }
};


// ========================================
// METRICS TABLE COMPONENT
// ========================================

function createMetricsTable(rows) {

    const table = document.createElement('table');

    table.style.width = '100%';
    table.style.borderCollapse = 'collapse';
    table.style.fontSize = '13px';

    const header = document.createElement('thead');

    const headerRow = document.createElement('tr');

    ['Metric', 'Count'].forEach((label, index) => {

        const cell = document.createElement('th');

        cell.textContent = label;

        cell.style.textAlign =
            index === 0 ? 'left' : 'right';

        cell.style.padding = '10px 8px';

        cell.style.fontWeight = '500';

        cell.style.color = 'var(--text-secondary)';

        cell.style.borderBottom =
            '1px solid var(--border)';

        headerRow.append(cell);
    });

    header.append(headerRow);

    table.append(header);

    const body = document.createElement('tbody');

    rows.forEach(([label, value]) => {

        const row = document.createElement('tr');

        const nameCell = document.createElement('td');

        nameCell.textContent = label;

        nameCell.style.padding = '12px 8px';

        nameCell.style.borderBottom =
            '1px solid var(--border)';

        const valueCell = document.createElement('td');

        valueCell.textContent = String(value);

        valueCell.style.textAlign = 'right';

        valueCell.style.fontWeight = '600';

        valueCell.style.fontVariantNumeric =
            'tabular-nums';

        valueCell.style.padding = '12px 8px';

        valueCell.style.borderBottom =
            '1px solid var(--border)';

        row.append(nameCell, valueCell);

        body.append(row);
    });

    table.append(body);

    return table;
}


// ========================================
// METRICS CONTAINER
// Converts the existing <pre> into a div.
// No HTML changes are required.
// ========================================

function getMetricsContainer(id) {

    let container = $(id);

    if (container.tagName === 'PRE') {

        const replacement = document.createElement('div');

        replacement.id = id;

        container.replaceWith(replacement);

        container = replacement;
    }

    return container;
}


// ========================================
// ADMIN METRICS DASHBOARD
// ========================================

async function loadMetrics() {

    const metricsRoot = getMetricsContainer('metrics');

    const guardrailsRoot =
        getMetricsContainer('guardrailMetrics');

    metricsRoot.textContent = 'Loading metrics...';

    guardrailsRoot.textContent = 'Loading security events...';

    // Workspace metrics

    try {

        const response = await api('/api/admin/metrics');

        const documents = response.documents || [];

        const feedback = response.feedback || [];

        const documentCounts = {};

        const feedbackCounts = {};

        documents.forEach(item => {

            documentCounts[item.status] =
                Number(item.total) || 0;
        });

        feedback.forEach(item => {

            feedbackCounts[item.rating] =
                Number(item.total) || 0;
        });

        const totalDocuments = documents.reduce(
            (total, item) =>
                total + (Number(item.total) || 0),
            0
        );

        const totalFeedback = feedback.reduce(
            (total, item) =>
                total + (Number(item.total) || 0),
            0
        );

        const rows = [

            ['Total documents', totalDocuments],

            ['Ready', documentCounts.ready || 0],

            ['Pending', documentCounts.pending || 0],

            ['Processing', documentCounts.processing || 0],

            ['Failed', documentCounts.failed || 0],

            ['Total feedback', totalFeedback],

            ['Positive feedback', feedbackCounts[1] || 0],

            ['Neutral feedback', feedbackCounts[0] || 0],

            ['Negative feedback', feedbackCounts[-1] || 0]
        ];

        metricsRoot.replaceChildren(
            createMetricsTable(rows)
        );

    } catch (error) {

        metricsRoot.textContent =
            `Unable to load metrics: ${error.message}`;
    }

    // Security metrics

    try {

        const response = await api('/api/admin/guardrails');

        const events = response.events || [];

        const eventCounts = {};

        events.forEach(event => {

            eventCounts[event.action] =
                Number(event.total) || 0;
        });

        const rows = [

            [
                'Blocked input requests',
                eventCounts.guardrail_input_blocked || 0
            ],

            [
                'Blocked output responses',
                eventCounts.guardrail_output_blocked || 0
            ]
        ];

        guardrailsRoot.replaceChildren(
            createMetricsTable(rows)
        );

        const note = document.createElement('p');

        note.textContent =
            'Security mode: Rule-based demo guardrails';

        note.style.fontSize = '12px';

        note.style.color = 'var(--text-muted)';

        note.style.marginTop = '16px';

        guardrailsRoot.append(note);

    } catch (error) {

        guardrailsRoot.textContent =
            `Unable to load security events: ${error.message}`;
    }
}


// ========================================
// APPROVAL ACTIONS
// ========================================

function createApprovalActions(approval) {

    const actions = document.createElement('div');

    actions.className = 'approval-actions';

    const options = [
        ['Approve', true],
        ['Reject', false]
    ];

    options.forEach(([label, approve]) => {

        const button = document.createElement('button');

        button.type = 'button';

        button.textContent = label;

        button.className = approve
            ? 'approve-button'
            : 'reject-button';

        button.onclick = async () => {

            const decision = approve
                ? 'approve'
                : 'reject';

            const confirmed = confirm(
                `Are you sure you want to ${decision} this request? ` +
                'This records a decision only. No action is executed.'
            );

            if (!confirmed) return;

            const buttons = actions.querySelectorAll('button');

            buttons.forEach(item => {
                item.disabled = true;
            });

            try {

                const response = await api(

                    `/api/approvals/${encodeURIComponent(approval.id)}/decision`,

                    {
                        method: 'POST',

                        body: JSON.stringify({
                            approve: approve
                        })
                    }
                );

                toast(
                    `Request ${response.status}. No action executed.`
                );

                await loadApprovals();

            } catch (error) {

                toast(error.message);

                buttons.forEach(item => {
                    item.disabled = false;
                });
            }
        };

        actions.append(button);
    });

    return actions;
}


// ========================================
// APPROVAL CARD
// ========================================

function createApprovalCard(approval) {

    const card = document.createElement('article');

    card.className = 'approval-card';

    const header = document.createElement('div');

    header.className = 'approval-header';

    const title = document.createElement('strong');

    title.textContent = approval.question;

    const status = document.createElement('span');

    const approvalStatus = String(
        approval.status || 'unknown'
    ).trim().toLowerCase();

    status.className = 'approval-status';

    if (
        ['pending', 'approved', 'rejected']
            .includes(approvalStatus)
    ) {

        status.classList.add(approvalStatus);
    }

    status.textContent = approvalStatus;

    header.append(title, status);

    card.append(header);

    const requested = document.createElement('p');

    requested.textContent =
        `Requested by ${approval.requester} · ` +
        new Date(approval.created_at).toLocaleString();

    card.append(requested);

    if (approvalStatus === 'pending') {

        card.append(
            createApprovalActions(approval)
        );

    } else {

        const reviewed = document.createElement('p');

        const reviewedAt = approval.reviewed_at
            ? new Date(approval.reviewed_at).toLocaleString()
            : 'Not available';

        reviewed.textContent =
            `Reviewed by ${approval.reviewer || 'Unknown'} · ` +
            `${reviewedAt} · No action executed`;

        card.append(reviewed);
    }

    return card;
}


// ========================================
// LOAD APPROVAL REQUESTS
// ========================================

async function loadApprovals() {

    const root = $('approvalList');

    root.textContent = 'Loading approvals...';

    $('approvalSummary').textContent = '';

    try {

        const response = await api('/api/approvals');

        if (!Array.isArray(response.approvals)) {

            throw new Error('Invalid approval response');
        }

        const approvals = response.approvals;

        const pending = approvals.filter(
            approval =>
                String(approval.status)
                    .trim()
                    .toLowerCase() === 'pending'
        ).length;

        $('approvalSummary').textContent =
            `${pending} pending · ${approvals.length} total`;

        root.replaceChildren();

        if (!approvals.length) {

            root.textContent = 'No approval requests yet.';

            return;
        }

        approvals.forEach(approval => {

            root.append(
                createApprovalCard(approval)
            );
        });

    } catch (error) {

        root.textContent =
            `Unable to load approvals: ${error.message}`;

        console.error(error);
    }
}


// ========================================
// APPLICATION INITIALIZATION
// ========================================

view('chat');
