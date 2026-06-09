// ================================================================
//  SIREGMA v2.0 — register.js
//  Multi-step form, password strength, NIM validator, alamat counter
// ================================================================

let currentStep = 1;
const TOTAL = 3;

function goStep(n) {
  document.getElementById(`step-${currentStep}`)?.classList.remove('active');
  document.getElementById(`step-ind-${currentStep}`)?.classList.remove('active');
  document.getElementById(`step-ind-${currentStep}`)?.classList.add('done');

  currentStep = n;
  const stepEl = document.getElementById(`step-${n}`);
  if (stepEl) stepEl.classList.add('active');

  const indEl = document.getElementById(`step-ind-${n}`);
  if (indEl) { indEl.classList.add('active'); indEl.classList.remove('done'); }

  window.scrollTo({ top: 0, behavior: 'smooth' });
}

// ── NIM: angka only + counter ────────────────────────────────
const nimInput = document.getElementById('nim');
const nimHint  = document.getElementById('nimHint');
if (nimInput) {
  nimInput.addEventListener('input', function() {
    this.value = this.value.replace(/\D/g, '').slice(0, 10);
    const len = this.value.length;
    if (!nimHint) return;
    if (len === 0) { nimHint.textContent = 'Tepat 10 digit angka'; nimHint.style.color = ''; }
    else if (len < 10) { nimHint.textContent = `${len}/10 digit — kurang ${10 - len}`; nimHint.style.color = 'var(--warning)'; }
    else { nimHint.textContent = '✓ NIM valid'; nimHint.style.color = 'var(--success)'; }
  });
}

// ── Alamat: karakter counter ─────────────────────────────────
const alamatInput = document.getElementById('alamat');
const alamatHint  = document.getElementById('alamatHint');
if (alamatInput && alamatHint) {
  alamatInput.addEventListener('input', function() {
    const len = this.value.length;
    if (len < 10) { alamatHint.textContent = `${len} karakter — minimal 10`; alamatHint.style.color = 'var(--warning)'; }
    else { alamatHint.textContent = `✓ ${len} karakter`; alamatHint.style.color = 'var(--success)'; }
  });
}

// ── Password strength ────────────────────────────────────────
const pwInput   = document.getElementById('password');
const pwFill    = document.getElementById('pwStrengthFill');
const pwLabel   = document.getElementById('pwStrengthLabel');
const pwConfirm = document.getElementById('pw_confirm');
const pwMatch   = document.getElementById('pwMatchHint');

function calcStrength(pw) {
  let score = 0;
  if (pw.length >= 8)  score++;
  if (pw.length >= 12) score++;
  if (/[A-Z]/.test(pw)) score++;
  if (/[0-9]/.test(pw)) score++;
  if (/[^A-Za-z0-9]/.test(pw)) score++;
  return score;
}

if (pwInput && pwFill && pwLabel) {
  pwInput.addEventListener('input', function() {
    const s = calcStrength(this.value);
    const pct = (s / 5) * 100;
    pwFill.style.width = pct + '%';
    const colors = ['', '#ff5e7a', '#ff5e7a', '#ffb547', '#3ecf8e', '#3ecf8e'];
    const labels = ['', 'Sangat Lemah', 'Lemah', 'Cukup', 'Kuat', 'Sangat Kuat'];
    pwFill.style.background = colors[s] || '#ff5e7a';
    pwLabel.textContent = labels[s] || 'Masukkan password';
    pwLabel.style.color = colors[s] || '';
  });
}

if (pwConfirm && pwMatch && pwInput) {
  pwConfirm.addEventListener('input', function() {
    if (!this.value) { pwMatch.textContent = ''; return; }
    if (this.value === pwInput.value) {
      pwMatch.textContent = '✓ Password cocok';
      pwMatch.style.color = 'var(--success)';
    } else {
      pwMatch.textContent = '✗ Password tidak cocok';
      pwMatch.style.color = 'var(--error)';
    }
  });
}
