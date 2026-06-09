// ================================================================
//  SIREGMA v2.0 — main.js
// ================================================================

// ── Sidebar toggle (mobile) ──────────────────────────────────
const sidebar    = document.getElementById('sidebar');
const menuToggle = document.getElementById('menuToggle');
if (menuToggle && sidebar) {
  menuToggle.addEventListener('click', () => sidebar.classList.toggle('open'));
  document.addEventListener('click', e => {
    if (sidebar.classList.contains('open') &&
        !sidebar.contains(e.target) &&
        !menuToggle.contains(e.target)) {
      sidebar.classList.remove('open');
    }
  });
}

// ── Flash auto-dismiss after 5s ──────────────────────────────
setTimeout(() => {
  document.querySelectorAll('.flash').forEach(el => {
    el.style.transition = 'opacity .4s';
    el.style.opacity = '0';
    setTimeout(() => el.remove(), 400);
  });
}, 5000);

// ── Password toggle ──────────────────────────────────────────
function togglePw(id) {
  const inp = document.getElementById(id);
  if (!inp) return;
  inp.type = inp.type === 'password' ? 'text' : 'password';
}

// ── Radio card sync ──────────────────────────────────────────
document.querySelectorAll('.radio-card input[type="radio"]').forEach(r => {
  r.addEventListener('change', function() {
    document.querySelectorAll(`[name="${this.name}"]`).forEach(rb => {
      rb.closest('.radio-card')?.classList.remove('checked');
    });
    if (this.checked) this.closest('.radio-card')?.classList.add('checked');
  });
});

// ── Checkbox card sync ───────────────────────────────────────
document.querySelectorAll('.check-card input[type="checkbox"]').forEach(cb => {
  cb.addEventListener('change', function() {
    this.closest('.check-card')?.classList.toggle('checked', this.checked);
  });
});
