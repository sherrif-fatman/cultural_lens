
// Theme: respect system, then persist user choice (no red/green used anywhere)
(function () {
    const persisted = localStorage.getItem('theme');
    const systemDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
    if (persisted === 'dark' || (!persisted && systemDark)) {
      document.documentElement.classList.add('dark');
    } else {
      document.documentElement.classList.remove('dark');
    }
  })();
  
  // Simple toast utility (no red/green). Types: 'info' | 'warning' | 'success' | 'neutral'
  window.showToast = function (message, type = 'info') {
    const colors = {
      info: 'border-blue-300 bg-blue-50 text-blue-900 dark:border-blue-800 dark:bg-blue-900/40 dark:text-blue-100',
      warning: 'border-amber-300 bg-amber-50 text-amber-900 dark:border-amber-800 dark:bg-amber-900/30 dark:text-amber-100',
      success: 'border-indigo-300 bg-indigo-50 text-indigo-900 dark:border-indigo-800 dark:bg-indigo-900/30 dark:text-indigo-100',
      neutral: 'border-slate-300 bg-white text-slate-900 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-100',
    };
  
    const root = document.getElementById('toast-root');
    if (!root) return; // guard
  
    // Optional: cap number of on-screen toasts
    while (root.children.length > 4) root.firstChild.remove();
  
    const el = document.createElement('div');
    el.className = `pointer-events-auto rounded-xl border px-4 py-3 text-sm shadow transition-opacity opacity-0 ${colors[type] || colors.info}`;
    el.setAttribute('role', 'status'); // a11y
    el.textContent = message;
  
    root.appendChild(el);
  
    // fade in
    requestAnimationFrame(() => {
      el.classList.remove('opacity-0');
      el.classList.add('opacity-100');
    });
  
    // auto-dismiss after 3s
    setTimeout(() => {
      el.classList.add('opacity-0');
      setTimeout(() => el.remove(), 300);
    }, 3000);
  };