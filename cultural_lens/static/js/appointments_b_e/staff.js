(function () {
  // --- helpers ---
  function getCookie(name) {
    const m = document.cookie.match('(^|;)\\s*' + name + '\\s*=\\s*([^;]+)');
    return m ? m.pop() : '';
  }
  function escapeHtml(s) {
    if (s == null) return '';
    return String(s).replace(/[&<>"']/g, ch => ({
      '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
    }[ch]));
  }
  // Keep inputs as NAIVE "YYYY-MM-DDTHH:MM" (UK-local wall time);
  // backend interprets naive as Europe/London.
  function toNaive(dtLocalValue) {
    return dtLocalValue || null;
  }
  const fmtUK = (isoLike) =>
    new Date(isoLike).toLocaleString('en-GB', { timeZone: 'Europe/London', hour12: false });

  const csrftoken = getCookie('csrftoken');
  const rows = document.getElementById('rows');
  const dFrom = document.getElementById('from');
  const dTo = document.getElementById('to');
  const btnApply = document.getElementById('apply');
  const btnClear = document.getElementById('clear');

  const modal = document.getElementById('reschedModal');
  const reschedId = document.getElementById('reschedId');
  const newStart = document.getElementById('newStart'); // type=datetime-local
  const newEnd = document.getElementById('newEnd');     // type=datetime-local
  const reschedCancel = document.getElementById('reschedCancel');

  async function fetchAppointments() {
    let url = '/api/appointments/upcoming/';
    const params = new URLSearchParams();
    if (dFrom && dFrom.value) params.set('from', toNaive(dFrom.value));
    if (dTo && dTo.value)   params.set('to',   toNaive(dTo.value));
    const qs = params.toString();
    if (qs) url += `?${qs}`;

    const res = await fetch(url, { credentials: 'same-origin' });
    const data = await res.json().catch(() => []);
    console.log('GET', url, '->', res.status, Array.isArray(data) ? `items: ${data.length}` : data);
    renderRows(data);
  }

  function renderRows(data) {
    if (!rows) return;
    const cards = document.getElementById('cards');
    rows.innerHTML = '';
    if (cards) cards.innerHTML = '';

    if (!Array.isArray(data) || data.length === 0) {
      const tr = document.createElement('tr');
      tr.innerHTML = `<td colspan="7" class="px-4 py-6 text-center text-gray-500">
        No upcoming appointments.
      </td>`;
      rows.appendChild(tr);
      return;
    }

    data.forEach(a => {
      const phone = a.phone ? escapeHtml(a.phone) : '—';
      const notesText = a.notes ? escapeHtml(a.notes) : '—';
      const start = fmtUK(a.start_time);
      const end   = fmtUK(a.end_time);

      const statusPill =
        a.status === 'confirmed' ? 'bg-indigo-100 text-indigo-700' :
        a.status === 'cancelled' ? 'bg-slate-200 text-slate-700' :
        'bg-amber-100 text-amber-700';

      // Table row (md+)
      const tr = document.createElement('tr');
      tr.innerHTML = `
        <td class="px-4 py-3">${escapeHtml(a.name)}</td>
        <td class="px-4 py-3 text-sm text-gray-600">${escapeHtml(a.email)}</td>
        <td class="px-4 py-3 text-sm text-gray-600">${phone}</td>
        <td class="px-4 py-3 text-sm text-gray-700 align-top">
          <div class="whitespace-pre-line break-words">${notesText}</div>
        </td>
        <td class="px-4 py-3 text-sm">${start} → ${end}</td>
        <td class="px-4 py-3">
          <span class="px-2 py-1 rounded text-xs ${statusPill}">${a.status}</span>
        </td>
        <td class="px-4 py-3">
          <div class="flex flex-col items-stretch gap-2 sm:flex-row sm:justify-end">
            <button data-id="${a.id}" class="resched px-3 py-2 rounded-lg bg-indigo-600 text-white w-full sm:w-auto">Reschedule</button>
            <button data-id="${a.id}" class="cancel px-3 py-2 rounded-lg bg-slate-600 text-white w-full sm:w-auto">Cancel</button>
          </div>
        </td>
      `;
      rows.appendChild(tr);

      // Mobile card (<md)
      const cardsRoot = document.getElementById('cards');
      if (cardsRoot) {
        const card = document.createElement('div');
        card.className = "bg-white rounded-xl shadow p-4";
        card.innerHTML = `
          <div class="flex items-start justify-between gap-3">
            <div>
              <div class="font-medium">${escapeHtml(a.name)}</div>
              <div class="text-sm text-gray-600">${escapeHtml(a.email)}</div>
              <div class="text-sm text-gray-600">${phone}</div>
            </div>
            <span class="px-2 py-1 rounded text-xs ${statusPill}">${a.status}</span>
          </div>
          <div class="mt-3 text-sm text-gray-700">
            ${notesText ? `<div class="whitespace-pre-line break-words">${notesText}</div>` : ''}
            <div class="mt-2">${start} → ${end}</div>
          </div>
          <div class="mt-4 flex flex-col gap-2 sm:flex-row sm:justify-end">
            <button data-id="${a.id}" class="resched px-3 py-2 rounded-lg bg-indigo-600 text-white w-full sm:w-auto">Reschedule</button>
            <button data-id="${a.id}" class="cancel px-3 py-2 rounded-lg bg-slate-600 text-white w-full sm:w-auto">Cancel</button>
          </div>
        `;
        cardsRoot.appendChild(card);
      }
    });
  }

  // Single delegated click handler for both table + cards
  document.addEventListener('click', async (e) => {
    const btn = e.target.closest('button.cancel, button.resched');
    if (!btn) return;

    const id = btn.dataset.id;
    if (btn.classList.contains('cancel')) {
      if (!confirm('Cancel this appointment?')) return;
      const r = await fetch(`/api/appointments/${id}/`, {
        method: 'DELETE',
        headers: { 'X-CSRFToken': csrftoken },
        credentials: 'same-origin'
      });
      if (r.ok) fetchAppointments(); else alert('Failed to cancel');
    } else if (btn.classList.contains('resched')) {
      reschedId.value = id;
      newStart.value = '';
      newEnd.value = '';
      if (modal && modal.showModal) modal.showModal();
    }
  });

  // Handle modal form submit
  document.addEventListener('submit', async (e) => {
    if (!modal || e.target.closest('dialog') !== modal) return;
    e.preventDefault();
    const id = reschedId.value;
    const payload = {};
    // Send NAIVE (UK-local) strings; serializer will attach Europe/London
    if (newStart.value) payload.start_time = toNaive(newStart.value);
    if (newEnd.value)   payload.end_time   = toNaive(newEnd.value);

    const r = await fetch(`/api/appointments/${id}/`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json', 'X-CSRFToken': csrftoken },
      credentials: 'same-origin',
      body: JSON.stringify(payload)
    });
    modal.close();
    if (r.ok) fetchAppointments();
    else {
      let msg = 'Failed to reschedule';
      try { const err = await r.json(); msg += ': ' + (err.detail || JSON.stringify(err)); } catch {}
      alert(msg);
    }
  });

  if (reschedCancel) reschedCancel.addEventListener('click', () => modal && modal.close && modal.close());
  if (btnApply) btnApply.addEventListener('click', fetchAppointments);
  if (btnClear) btnClear.addEventListener('click', () => { dFrom.value = ''; dTo.value = ''; fetchAppointments(); });

  // kick off
  fetchAppointments();
})();



