let currentEmailToOpen = null;
let allEmails = [];  // Store all emails for filtering
let currentFilter = 'all';  // Current category filter

document.addEventListener('DOMContentLoaded', () => {
    fetchInbox();

    // Refresh automatically every 60 seconds
    setInterval(fetchInbox, 60000);

    // Category filter handlers
    document.querySelectorAll('[data-category]').forEach(btn => {
        btn.addEventListener('click', () => {
            // Update active state
            document.querySelectorAll('[data-category]').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');

            // Apply filter
            currentFilter = btn.dataset.category;
            renderInbox(filterEmails(allEmails, currentFilter));
        });
    });

    // Modal Handlers
    const modal = document.getElementById('security-modal');
    const btnCancel = document.getElementById('modal-cancel');
    const btnConfirm = document.getElementById('modal-confirm');

    if (btnCancel) {
        btnCancel.addEventListener('click', () => {
            modal.classList.remove('active');
            currentEmailToOpen = null;
        });
    }

    if (modal) {
        modal.addEventListener('click', (e) => {
            if (e.target === modal) {
                modal.classList.remove('active');
                currentEmailToOpen = null;
            }
        });
    }

    if (btnConfirm) {
        btnConfirm.addEventListener('click', () => {
            if (currentEmailToOpen) {
                openAccount(currentEmailToOpen);
            }
            modal.classList.remove('active');
            currentEmailToOpen = null;
        });
    }
});

function filterEmails(emails, category) {
    if (category === 'all') return emails;
    return emails.filter(e => e.category === category);
}

function updateCategoryBadges(emails) {
    const counts = {
        all: emails.length,
        messages: emails.filter(e => e.category === 'messages').length,
        en_ligne: emails.filter(e => e.category === 'en_ligne').length,
        refusees: emails.filter(e => e.category === 'refusees').length,
        supprimees: emails.filter(e => e.category === 'supprimees').length,
        autres: emails.filter(e => e.category === 'autres').length
    };

    // Update each badge
    Object.keys(counts).forEach(cat => {
        const badge = document.getElementById(`count-${cat}`);
        if (badge) {
            badge.textContent = counts[cat];
            badge.style.display = counts[cat] > 0 ? 'inline-block' : 'none';
        }
    });
}

async function fetchInbox() {
    try {
        console.log("Fetching inbox...");
        const response = await fetch('/api/inbox');
        if (!response.ok) throw new Error('Network response was not ok');

        const data = await response.json();
        allEmails = data.emails;  // Store for filtering

        updateCategoryBadges(allEmails);
        renderInbox(filterEmails(allEmails, currentFilter));

        // Update main badge count
        const countBadge = document.getElementById('inbox-count');
        if (countBadge) countBadge.textContent = allEmails.length;

    } catch (error) {
        console.error('Erreur fetch inbox:', error);
        if (typeof addLog === 'function') {
            addLog('Erreur récupération des emails', 'error');
        }
    }
}

function getCategoryBadge(category) {
    const badges = {
        'messages': '<span style="background: #3b82f6; color: white; padding: 2px 6px; border-radius: 4px; font-size: 10px; margin-left: 8px;">💬 Message</span>',
        'en_ligne': '<span style="background: #22c55e; color: white; padding: 2px 6px; border-radius: 4px; font-size: 10px; margin-left: 8px;">✅ En ligne</span>',
        'refusees': '<span style="background: #ef4444; color: white; padding: 2px 6px; border-radius: 4px; font-size: 10px; margin-left: 8px;">❌ Refusée</span>',
        'supprimees': '<span style="background: #f59e0b; color: white; padding: 2px 6px; border-radius: 4px; font-size: 10px; margin-left: 8px;">🗑️ Supprimée</span>',
        'autres': '<span style="background: #6b7280; color: white; padding: 2px 6px; border-radius: 4px; font-size: 10px; margin-left: 8px;">📧 Autre</span>'
    };
    return badges[category] || '';
}

function renderInbox(emails) {
    const tbody = document.getElementById('inbox-body');
    if (!tbody) return;

    tbody.innerHTML = '';

    if (!emails || emails.length === 0) {
        tbody.innerHTML = '<tr><td colspan="4" style="text-align:center; color:#94a3b8; padding: 30px;">Aucun email dans cette catégorie</td></tr>';
        return;
    }

    emails.forEach(email => {
        const tr = document.createElement('tr');

        // Format Date
        const dateObj = new Date(email.date);
        const dateStr = dateObj.toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' }) +
            ' <small style="color:#94a3b8">' + dateObj.toLocaleDateString('fr-FR') + '</small>';

        tr.innerHTML = `
            <td style="color: #64748b; font-size: 13px;">${dateStr}</td>
            <td>
                <div style="font-weight: 600; color: #1e293b; margin-bottom: 4px;">
                    ${email.subject}
                    ${getCategoryBadge(email.category)}
                </div>
                <div style="font-size: 12px; color: #64748b; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 400px;">
                    ${email.snippet}
                </div>
            </td>
            <td>
                <span style="background: #f1f5f9; color: #475569; padding: 4px 8px; border-radius: 6px; font-size: 12px; font-weight: 500;">
                    ${email.account_email}
                </span>
            </td>
            <td>
                <button class="btn-open" onclick="confirmOpen('${email.account_email}')">
                    Ouvrir ↗
                </button>
            </td>
        `;
        tbody.appendChild(tr);
    });
}

// Global function required for onclick attribute
window.confirmOpen = function (email) {
    currentEmailToOpen = email;
    const modal = document.getElementById('security-modal');
    if (modal) {
        modal.classList.add('active');
    }
}

async function openAccount(email) {
    if (typeof addLog === 'function') {
        addLog(`Ouverture du compte ${email}...`, 'info');
    }

    try {
        const response = await fetch('/api/open-account', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                email: email,
                ip_confirmed: true
            })
        });

        const data = await response.json();

        if (response.ok) {
            if (typeof addLog === 'function') {
                addLog(`✅ Navigateur lancé pour ${email}`, 'success');
            }
        } else {
            if (typeof addLog === 'function') {
                addLog(`❌ Erreur: ${data.detail || data.message}`, 'error');
            }
        }
    } catch (error) {
        if (typeof addLog === 'function') {
            addLog(`❌ Erreur réseau: ${error.message}`, 'error');
        }
    }
}
