async function book() {
  // Demo helper: send NAIVE UK-local strings, not toISOString()
  const start_local = "2025-09-20T10:00";
  const end_local   = "2025-09-20T10:30";

  const payload = {
    name: "Jane Doe",
    email: "jane@example.com",
    phone: "",
    notes: "Please call if early.",
    start_time: start_local, // <- no Z
    end_time: end_local      // <- no Z
  };

  const res = await fetch("/api/appointments/", {
    method: "POST",
    headers: {"Content-Type":"application/json"},
    body: JSON.stringify(payload)
  });

  // Minimal debug
  let body = {};
  try { body = await res.json(); } catch {}
  console.log("POST /api/appointments/ ->", res.status, body);
}

(function () {
  // --- utils ---
  const pad = n => String(n).padStart(2,'0');
  const fmtLocal = d => `${d.getFullYear()}-${pad(d.getMonth()+1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}`;
  function getCookie(name){const m=document.cookie.match('(^|;)\\s*'+name+'\\s*=\\s*([^;]+)');return m?m.pop():'';}
  const csrftoken = getCookie('csrftoken');

  // --- els ---
  const form = document.getElementById('bookingForm');
  const dateEl = document.getElementById('start_date');   // <input type="date">
  const timeEl = document.getElementById('start_time');   // <select>
  const endEl  = document.getElementById('end');          // readonly datetime-local
  const durationEl = document.getElementById('duration'); // minutes select
  const submitBtn  = document.getElementById('submitBtn');
  const notice = document.getElementById('bookingNotice');

  // --- config ---
  const OPEN_H = 9;     // 09:00 inclusive
  const CLOSE_H = 17;   // 17:00 boundary
  const STEP_MIN = 15;

  function initDateMin() {
    const now = new Date();
    const today = `${now.getFullYear()}-${pad(now.getMonth()+1)}-${pad(now.getDate())}`;
    dateEl.min = today;
    if (!dateEl.value) dateEl.value = today;
  }

  function minutes(hhmm){ const [h,m]=hhmm.split(':').map(Number); return h*60+m; }
  function hhmm(mins){ return `${pad(Math.floor(mins/60))}:${pad(mins%60)}`; }

  function buildLocalFallbackSlots(durationMins) {
    // build from 09:00 up to last start that still fits before 17:00
    const lastStart = CLOSE_H*60 - durationMins; // in minutes since midnight
    const out = [];
    for (let t = OPEN_H*60; t <= lastStart; t += STEP_MIN) out.push(hhmm(t));
    return out;
  }

  async function fetchAvailability(dateStr, durationMins) {
    const url = `/api/appointments/availability?date=${encodeURIComponent(dateStr)}&duration=${durationMins}`;
    try {
      const res = await fetch(url, { credentials: 'same-origin' });
      if (!res.ok) throw new Error('no-availability-endpoint');
      const data = await res.json();
      if (Array.isArray(data.available) && data.available.length) return data.available;
      if (Array.isArray(data.available)) return [];
      throw new Error('bad-payload');
    } catch {
      // Fallback to local generation (still respects 09–17 and duration)
      return buildLocalFallbackSlots(durationMins);
    }
  }

  async function populateTimeOptions() {
    const mins = parseInt(durationEl?.value || '60', 10);
    timeEl.innerHTML = '';
    timeEl.disabled = true;

    // tiny loading placeholder
    const loadingOpt = document.createElement('option');
    loadingOpt.value = '';
    loadingOpt.textContent = 'Loading slots...';
    loadingOpt.disabled = true;
    loadingOpt.selected = true;
    timeEl.appendChild(loadingOpt);

    const slots = await fetchAvailability(dateEl.value, mins);

    timeEl.innerHTML = '';
    if (!slots.length) {
      const opt = document.createElement('option');
      opt.value = '';
      opt.textContent = 'No slots available';
      opt.disabled = true;
      opt.selected = true;
      timeEl.appendChild(opt);
      timeEl.disabled = true;
      return;
    }

    for (const label of slots) {
      const opt = document.createElement('option');
      opt.value = label;
      opt.textContent = label;
      timeEl.appendChild(opt);
    }
    timeEl.disabled = false;
  }

  function refreshEndField() {
    if (!dateEl.value || !timeEl.value) { endEl.value = ''; return; }
    const [hh, mm] = timeEl.value.split(':').map(Number);
    const [Y,M,D] = dateEl.value.split('-').map(Number);
    const start = new Date(Y, M-1, D, hh, mm, 0, 0);

    const mins = parseInt(durationEl?.value || '60', 10);
    let end = new Date(start.getTime() + mins*60000);

    // hard cap at 17:00
    const boundary = new Date(Y, M-1, D, CLOSE_H, 0, 0, 0);
    if (end > boundary) end = boundary;

    endEl.value = fmtLocal(end); // "YYYY-MM-DDTHH:MM"
  }

  // Init
  initDateMin();
  (async () => {
    await populateTimeOptions();
    refreshEndField();
  })();

  // React to changes
  dateEl.addEventListener('change', async () => {
    if (notice) notice.classList.add('hidden');
    await populateTimeOptions();
    refreshEndField();
  });
  durationEl?.addEventListener('change', async () => {
    if (notice) notice.classList.add('hidden');
    await populateTimeOptions();
    refreshEndField();
  });
  timeEl.addEventListener('change', () => { if (notice) notice.classList.add('hidden'); refreshEndField(); });

  // Submit
  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    if (document.getElementById('website')?.value) return; // honeypot

    const name  = document.getElementById('name').value.trim();
    const email = document.getElementById('email').value.trim();
    const phone = document.getElementById('phone').value.trim();
    const notes = document.getElementById('notes').value.trim();

    if (!name || !email || !dateEl.value || !timeEl.value || !endEl.value) {
      window.showToast?.('Please complete required fields.', 'warning');
      return;
    }
    if (!notes) {
      window.showToast?.('Please add a brief note about your appointment.', 'warning');
      document.getElementById('notes').focus();
      return;
    }

    // Build payload using UK-local wall time (NAIVE ISO strings, no Z)
    const [hh, mm] = timeEl.value.split(':').map(Number);
    const [Y,M,D] = dateEl.value.split('-').map(Number);

    const startLocalStr = `${Y}-${pad(M)}-${pad(D)}T${pad(hh)}:${pad(mm)}`;
    const endLocalStr   = endEl.value; // already "YYYY-MM-DDTHH:MM"

    // Final guard using minutes since midnight (avoids TZ issues)
    const mins = parseInt(durationEl?.value || '60', 10);
    const startMin = hh*60 + mm;
    const endMin   = startMin + mins;
    if (startMin < OPEN_H*60 || endMin > CLOSE_H*60 || mins <= 0) {
      window.showToast?.('Appointments must fit within 09:00–17:00.', 'warning');
      return;
    }

    const payload = {
      name, email,
      phone: phone || "",   // send empty string instead of null
      notes,
      start_time: startLocalStr, // NAIVE UK-local
      end_time: endLocalStr      // NAIVE UK-local
    };

    submitBtn.disabled = true;
    try {
      const res = await fetch('/api/appointments/', {
        method: 'POST',
        credentials: 'same-origin',
        headers: { 'Content-Type': 'application/json', 'X-CSRFToken': csrftoken },
        body: JSON.stringify(payload)
      });

      if (res.status === 409) {
        // Race condition: slot was just taken. Refresh availability and inform user.
        await populateTimeOptions();
        refreshEndField();
        let altMsg = 'That time has just been taken. Please pick another slot.';
        try {
          const data = await res.json();
          if (Array.isArray(data.available) && data.available.length) {
            altMsg = `That time has just been taken. Available now: ${data.available.slice(0,6).join(', ')}${data.available.length>6?'…':''}`;
          }
        } catch {}
        window.showToast?.(altMsg, 'warning');
        return;
      }

      if (!res.ok) {
        let msg = 'Could not create appointment';
        try {
          const err = await res.json();
          if (err.detail) msg = Array.isArray(err.detail) ? err.detail.join(' ') : err.detail;
          else if (Array.isArray(err.non_field_errors)) msg = err.non_field_errors.join(' ');
          else { const k = Object.keys(err)[0]; if (k) msg = `${k.replace('_',' ')}: ${[].concat(err[k]).join(' ')}`; }
        } catch {}
        window.showToast?.(msg, 'warning');
        return;
      }

      // Success
      const humanDate = `${Y}-${pad(M)}-${pad(D)}`;
      const humanTime = `${pad(hh)}:${pad(mm)}`;
      window.showToast?.(`Appointment requested for ${humanDate} at ${humanTime}.`, 'success');
      if (notice) {
        notice.textContent = `Appointment requested for ${humanDate} at ${humanTime}. We’ll confirm by email shortly.`;
        notice.classList.remove('hidden');
      }
      form.reset();
      initDateMin();
      await populateTimeOptions();
      refreshEndField();

    } catch {
      window.showToast?.('Network error. Please try again.', 'warning');
    } finally {
      submitBtn.disabled = false;
    }
  });
})();



  