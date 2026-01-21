//js for contact form

document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('contactForm');
    if (!form) return;
  
    function getCookie(name) {
      const m = document.cookie.match('(^|;)\\s*' + name + '\\s*=\\s*([^;]+)');
      return m ? m.pop() : '';
    }
    const csrftoken = getCookie('csrftoken');
  
    const el = {
      name: document.getElementById('c_name'),
      email: document.getElementById('c_email'),
      company: document.getElementById('c_company'),
      phone: document.getElementById('c_phone'),
      subject: document.getElementById('c_subject'),
      message: document.getElementById('c_message'),
      consent: document.getElementById('c_consent'),
      website: document.getElementById('c_website'),
      submit: document.getElementById('c_submit'),
    };
  
    form.addEventListener('submit', async (e) => {
      e.preventDefault();
  
      // honeypot
      if (el.website.value) return;
  
      // simple client validation
      if (!el.name.value.trim() || !el.email.value.trim() || !el.message.value.trim()) {
        window.showToast?.('Please fill in your name, email and message.', 'warning');
        return;
      }
      if (!el.consent.checked) {
        window.showToast?.('Please tick consent so we can reply.', 'warning');
        return;
      }
  
      const payload = {
        name: el.name.value.trim(),
        email: el.email.value.trim(),
        company: el.company.value.trim() || null,
        phone: el.phone.value.trim() || null,
        subject: el.subject.value,      // now sends keys because of template change
        message: el.message.value.trim(),
        consent: el.consent.checked === true,   // <-- add this
        website: el.website.value || ""         // send honeypot too (optional)
      };
  
      el.submit.disabled = true;
  
      try {
        const res = await fetch('/contact/submit/', {
          method: 'POST',
          credentials: 'same-origin',
          headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': csrftoken
          },
          body: JSON.stringify(payload)
        });
  
        if (!res.ok) {
          let msg = 'Could not send your message';
          try {
            const err = await res.json();
            if (err.detail) msg = err.detail;
            else {
              const firstKey = Object.keys(err || {})[0];
              if (firstKey) msg = `${firstKey}: ${[].concat(err[firstKey]).join(' ')}`;
            }
          } catch {}
          window.showToast?.(msg, 'warning');
          return;
        }
  
        window.showToast?.('Thanks! Your message has been sent.', 'success');
        form.reset();
  
      } catch {
        window.showToast?.('Network error. Please try again.', 'warning');
      } finally {
        el.submit.disabled = false;
      }
    });
  });