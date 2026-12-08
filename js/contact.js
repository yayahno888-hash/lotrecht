// Kontakt: Anfrageformular, Termin-Dialog, Schnellkontakt und die Knöpfe, die dorthin führen.
// Es gibt noch kein Backend: ist FORM_ENDPOINT leer, wird das Senden nur simuliert.
// Für Formspree reicht es, hier die Adresse einzutragen, z. B. 'https://formspree.io/f/abcdwxyz'.

export const FORM_ENDPOINT = '';

const MAIL = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
const PHONE = /^[0-9+()/\s-]{6,}$/;

async function send(data) {
  if (!FORM_ENDPOINT) {
    await new Promise((r) => setTimeout(r, 1100));
    return;
  }
  const res = await fetch(FORM_ENDPOINT, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
    body: JSON.stringify(data),
  });
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
}

/** Fehlertext am Feld setzen oder entfernen. */
function setError(input, message) {
  const err = document.getElementById(`${input.id}-err`);
  input.setAttribute('aria-invalid', message ? 'true' : 'false');
  if (err) {
    err.textContent = message;
    if (message) input.setAttribute('aria-describedby', err.id);
    else input.removeAttribute('aria-describedby');
  }
}

function checkField(input) {
  const v = input.type === 'checkbox' ? input.checked : input.value.trim();
  let msg = '';
  if (input.required && !v) {
    msg = {
      checkbox: 'Bitte bestätigen Sie die Datenschutzerklärung.',
      'select-one': 'Bitte wählen Sie eine Projektart.',
    }[input.type] || 'Bitte füllen Sie dieses Feld aus.';
  } else if (v && input.type === 'email' && !MAIL.test(v)) {
    msg = 'Bitte geben Sie eine gültige E-Mail-Adresse ein.';
  } else if (v && input.type === 'tel' && !PHONE.test(v)) {
    msg = 'Bitte geben Sie eine gültige Telefonnummer ein.';
  } else if (v && input.minLength > 0 && v.length < input.minLength) {
    msg = `Bitte mindestens ${input.minLength} Zeichen (${v.length} bisher).`;
  } else if (v && input.name === 'kontakt' && !MAIL.test(v) && !PHONE.test(v)) {
    msg = 'Bitte eine Telefonnummer oder E-Mail-Adresse angeben.';
  }
  setError(input, msg);
  return !msg;
}

/** Gemeinsame Logik für beide Formulare: prüfen beim Verlassen, beim Senden alles prüfen, Zustände zeigen. */
function wireForm(form, { collect, onDone, extraCheck }) {
  const fields = [...form.querySelectorAll('input:not([type="radio"]), select, textarea')];
  const done = form.querySelector('.form__done');
  const status = form.querySelector('.form__status');

  fields.forEach((input) => {
    input.addEventListener('blur', () => input.value && checkField(input));
    input.addEventListener('input', () => input.getAttribute('aria-invalid') === 'true' && checkField(input));
    input.addEventListener('change', () => input.type === 'checkbox' && checkField(input));
  });

  form.addEventListener('submit', async (event) => {
    event.preventDefault();
    const results = fields.map(checkField);
    const extraOk = extraCheck ? extraCheck() : true;
    if (results.includes(false) || !extraOk) {
      const first = fields.find((f) => f.getAttribute('aria-invalid') === 'true');
      first?.focus();
      if (status) status.textContent = 'Bitte prüfen Sie die markierten Felder.';
      return;
    }
    if (status) status.textContent = 'Wird gesendet …';
    form.classList.add('is-sending');
    try {
      await send(collect());
      form.classList.remove('is-sending');
      if (status) status.textContent = '';
      form.classList.add('is-done');
      done.hidden = false;
      onDone?.();
      done.focus();
    } catch {
      form.classList.remove('is-sending');
      if (status) status.textContent = 'Das hat leider nicht geklappt. Bitte rufen Sie uns an: 0421 6930 287-0.';
    }
  });

  return () => {
    form.reset();
    fields.forEach((f) => setError(f, ''));
    form.classList.remove('is-done');
    done.hidden = true;
  };
}

function initRequestForm() {
  const form = document.getElementById('anfrage-form');
  if (!form) return;
  const reset = wireForm(form, {
    collect: () => ({ formular: 'Anfrage', ...Object.fromEntries(new FormData(form)) }),
  });
  form.querySelector('[data-form-reset]').addEventListener('click', () => {
    reset();
    form.querySelector('input').focus();
  });
}

/** Nächste Werktage als Auswahl (ohne Wochenende), erster ist vorgewählt. */
function fillDays(row, count = 8) {
  const fmtDay = new Intl.DateTimeFormat('de-DE', { weekday: 'short' });
  const fmtDate = new Intl.DateTimeFormat('de-DE', { day: '2-digit', month: '2-digit' });
  const d = new Date();
  d.setHours(12, 0, 0, 0); // Mittag: toISOString rutscht nicht in den Vortag
  d.setDate(d.getDate() + 1);
  let n = 0;
  while (n < count) {
    const wd = d.getDay();
    if (wd !== 0 && wd !== 6) {
      const iso = d.toISOString().slice(0, 10);
      const label = document.createElement('label');
      label.className = 'chip';
      label.innerHTML = `<input type="radio" name="tag" value="${iso}"${n === 0 ? ' checked' : ''} required><span>${fmtDay.format(d).replace('.', '')}<small>${fmtDate.format(d)}</small></span>`;
      row.append(label);
      n++;
    }
    d.setDate(d.getDate() + 1);
  }
}

function initTermin(lenis) {
  const dialog = document.getElementById('termin');
  if (!dialog) return { open: () => {} };
  const form = dialog.querySelector('form');
  fillDays(dialog.querySelector('[data-days]'));
  const pickErr = document.getElementById('t-pick-err');
  let opener = null;

  const reset = wireForm(form, {
    collect: () => ({ formular: 'Termin', ...Object.fromEntries(new FormData(form)) }),
    extraCheck: () => {
      const ok = !!form.querySelector('input[name="zeit"]:checked');
      pickErr.textContent = ok ? '' : 'Bitte wählen Sie eine Uhrzeit.';
      return ok;
    },
    onDone: () => {
      const data = new FormData(form);
      const day = new Date(`${data.get('tag')}T12:00`);
      const when = new Intl.DateTimeFormat('de-DE', { weekday: 'long', day: 'numeric', month: 'long' }).format(day);
      form.querySelector('[data-termin-summary]').textContent =
        `${data.get('art')} am ${when} um ${data.get('zeit')} Uhr. Wir bestätigen innerhalb eines Werktags.`;
    },
  });
  form.querySelectorAll('input[name="zeit"]').forEach((r) => r.addEventListener('change', () => { pickErr.textContent = ''; }));

  const open = (from) => {
    opener = from || document.activeElement;
    if (form.classList.contains('is-done')) {
      reset();
      fillDays(Object.assign(dialog.querySelector('[data-days]'), { innerHTML: '' }));
    }
    dialog.showModal();
    lenis?.stop();
    document.documentElement.classList.add('modal-open');
    form.querySelector('input[name="tag"]:checked')?.focus();
  };
  const close = () => dialog.open && dialog.close();

  dialog.addEventListener('close', () => {
    lenis?.start();
    document.documentElement.classList.remove('modal-open');
    opener?.focus({ preventScroll: true });
  });
  dialog.querySelectorAll('[data-close]').forEach((b) => b.addEventListener('click', close));
  // Klick auf den abgedunkelten Hintergrund (außerhalb des Kastens) schließt
  dialog.addEventListener('click', (e) => { if (e.target === dialog) close(); });
  trapFocus(dialog);
  return { open };
}

/** Tab-Taste bleibt im Dialog (zusätzlich zum nativen Verhalten von showModal). */
export function trapFocus(dialog) {
  dialog.addEventListener('keydown', (e) => {
    if (e.key !== 'Tab') return;
    const items = [...dialog.querySelectorAll('a[href], button:not([disabled]), input:not([disabled]), select, textarea, [tabindex]:not([tabindex="-1"])')]
      .filter((el) => el.offsetParent !== null && !(el.type === 'radio' && !el.checked && dialog.querySelector(`input[name="${el.name}"]:checked`)));
    if (!items.length) return;
    const first = items[0];
    const last = items[items.length - 1];
    if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
    else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
  });
}

function initQuick() {
  const root = document.querySelector('[data-quick]');
  if (!root) return;
  const toggle = root.querySelector('.quick__toggle');
  const menu = root.querySelector('.quick__menu');
  const set = (open) => {
    menu.hidden = !open;
    toggle.setAttribute('aria-expanded', String(open));
    toggle.setAttribute('aria-label', open ? 'Schnellkontakt schließen' : 'Schnellkontakt öffnen');
  };
  toggle.addEventListener('click', () => set(menu.hidden));
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !menu.hidden) { set(false); toggle.focus(); } });
  document.addEventListener('click', (e) => { if (!root.contains(e.target)) set(false); });

  // Ausblenden, solange Formular oder Fuß im Bild sind (dort gibt es die Kontakte schon) und über der Bauablauf-Szene
  // und auf dem ersten Bildschirm (dort stehen die Knöpfe im Hero)
  const hideOn = [...document.querySelectorAll('#anfrage, .foot, .seq--inside')];
  const visible = new Set();
  let atTop = scrollY < innerHeight * 0.8;
  const update = () => {
    const hide = atTop || visible.size > 0;
    root.classList.toggle('is-hidden', hide);
    if (hide) set(false);
  };
  const io = new IntersectionObserver((entries) => {
    entries.forEach((e) => (e.isIntersecting ? visible.add(e.target) : visible.delete(e.target)));
    update();
  }, { threshold: 0.15 });
  hideOn.forEach((el) => io.observe(el));
  addEventListener('scroll', () => {
    const now = scrollY < innerHeight * 0.8;
    if (now !== atTop) { atTop = now; update(); }
  }, { passive: true });
  update();
}

/** Knöpfe mit data-action: „anfrage“ scrollt zum Formular und setzt den Fokus, „termin“ öffnet den Dialog. */
function initActions(lenis, termin) {
  const form = document.getElementById('anfrage-form');
  const focusForm = () => form?.querySelector('input')?.focus({ preventScroll: true });
  document.querySelectorAll('[data-action]').forEach((el) => {
    el.addEventListener('click', (event) => {
      const action = el.dataset.action;
      if (action === 'termin') {
        event.preventDefault();
        termin.open(el);
      } else if (action === 'anfrage' && form) {
        event.preventDefault();
        const target = document.getElementById('anfrage');
        if (lenis) lenis.scrollTo(target, { offset: -40, duration: 1.4, onComplete: focusForm });
        else { target.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }); setTimeout(focusForm, 700); }
      }
    });
  });
}

export function initContact(lenis) {
  initRequestForm();
  const termin = initTermin(lenis);
  initQuick();
  initActions(lenis, termin);
}
