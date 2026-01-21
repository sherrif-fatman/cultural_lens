async function book() {
    const payload = {
      name: "Jane Doe",
      email: "jane@example.com",
      start_time: new Date("2025-09-20T10:00:00Z").toISOString(),
      end_time:   new Date("2025-09-20T10:30:00Z").toISOString(),
      notes: "Please call if early."
    };
    const r = await fetch("/api/appointments/", {
      method: "POST",
      headers: {"Content-Type":"application/json"},
      body: JSON.stringify(payload)
    });
    console.log(await r.json());
  }

  (function () {
    // --- utils ---
    function getCookie(name) {
      const m = document.cookie.match('(^|;)\\s*' + name + '\\s*=\\s*([^;]+)');
      return m ? m.pop() : '';
    }
    function toISO(localValue) {
      if (!localValue) return null;
      return new Date(localValue).toISOString();
    }
    const csrftoken = getCookie('csrftoken');
  
    // --- els ---
    const form = document.getElementById('bookingForm');
    const start = document.getElementById('start');
    const endEl = document.getElementById('end');
    const duration = document.getElementById('duration');
    const submitBtn = document.getElementById('submitBtn');

    (function setMinStart() {
      const pad = n => String(n).padStart(2, '0');
      const d = new Date();
      const val = `${d.getFullYear()}-${pad(d.getMonth()+1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}`;
      document.getElementById('start').setAttribute('min', val);
    })();
  
    // auto-calc end from duration
    function recalcEnd() {
      if (!start.value) { endEl.value = ''; return; }
      const s = new Date(start.value);
      const mins = parseInt(duration.value || '60', 10);
      const e = new Date(s.getTime() + mins * 60000);
      // format back to datetime-local (YYYY-MM-DDTHH:MM)
      const pad = n => String(n).padStart(2, '0');
      const val = `${e.getFullYear()}-${pad(e.getMonth()+1)}-${pad(e.getDate())}T${pad(e.getHours())}:${pad(e.getMinutes())}`;
      endEl.value = val;
    }
    start.addEventListener('change', recalcEnd);
    duration.addEventListener('change', recalcEnd);
  
    // submit
    form.addEventListener('submit', async (e) => {
      e.preventDefault();
    
      // spam trap
      if (document.getElementById('website').value) return;
    
      const name = document.getElementById('name').value.trim();
      const email = document.getElementById('email').value.trim();
      const phone = document.getElementById('phone').value.trim();
      const notes = document.getElementById('notes').value.trim();
    
      if (!name || !email || !start.value || !endEl.value) {
        window.showToast?.('Please complete required fields.', 'warning');
        return;
      }
    
      const payload = {
        name,
        email,
        phone: phone || null,
        notes: notes || null,
        start_time: toISO(start.value),
        end_time: toISO(endEl.value)
      };
    
      submitBtn.disabled = true;
    
      try {
        const res = await fetch('/api/appointments/', {
          method: 'POST',
          credentials: 'same-origin',
          headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': csrftoken
          },
          body: JSON.stringify(payload)
        });
    
        // ⬇️ improved error handling goes here
        if (!res.ok) {
          let msg = 'Could not create appointment';
          try {
            const err = await res.json();
            if (err.detail) msg = err.detail;
            else if (Array.isArray(err.non_field_errors)) msg = err.non_field_errors.join(' ');
            else {
              const firstKey = Object.keys(err)[0];
              if (firstKey) msg = `${firstKey.replace('_',' ')}: ${[].concat(err[firstKey]).join(' ')}`;
            }
          } catch {}
          window.showToast?.(msg, 'warning');
          submitBtn.disabled = false;
          return;
        }
    
        window.showToast?.('Thanks! We’ve received your request.', 'success');
        form.reset();
        // if you have recalcEnd(), call it to clear the end field
        if (typeof recalcEnd === 'function') recalcEnd();
    
      } catch {
        window.showToast?.('Network error. Please try again.', 'warning');
      } finally {
        submitBtn.disabled = false;
      }
    });
  })();

  (function showTz() {
    const tz = Intl.DateTimeFormat().resolvedOptions().timeZone || 'local time';
    const el = document.getElementById('tzHint');
    if (el) el.textContent = `Times are interpreted in your timezone: ${tz}.`;
  })();


  