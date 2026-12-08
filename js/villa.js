// Villa Poing – nach der ARDMERE-Referenz:
// Ladebildschirm → Titel steigt hinter dem Haus auf → Scroll fliegt ins Haus → Räume mit großen Titeln
// → „Die Villa“ mit schrägen Flächen (Analyse, Leitidee, Raumfunktion).
/* global gsap, ScrollTrigger, Lenis */

const root = document.documentElement;
const reduced = new URLSearchParams(location.search).has('static');
const MOBILE = matchMedia('(max-width: 820px)').matches;
const SIZE = MOBILE ? 1100 : 2000;
const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];

const rooms = $$('.room');
rooms.forEach((r) => {
  const img = $('img', r);
  img.style.objectPosition = r.dataset.focus || '50% 50%';
  img.decoding = 'async';
});
const loadRooms = () => rooms.forEach((r) => {
  const img = $('img', r);
  if (!img.src) img.src = `img/villa/${img.dataset.src}-${SIZE}.webp`;
});

const noAnim = reduced || typeof gsap === 'undefined' || typeof ScrollTrigger === 'undefined';
if (noAnim) {
  root.classList.add('no-motion');
  $('.vl')?.remove();
  loadRooms();
  rooms.forEach((r) => {
    const [a, b] = r.dataset.label.split('|');
    const cap = document.createElement('p');
    cap.className = 'room__cap';
    cap.textContent = `${a} ${b}`;
    r.append(cap);
  });
} else {
  start();
}

function decode(img) {
  if (img.complete && img.naturalWidth) return img.decode().catch(() => {});
  return new Promise((res) => { img.addEventListener('load', () => img.decode().then(res, res), { once: true }); img.addEventListener('error', res, { once: true }); });
}

async function start() {
  gsap.registerPlugin(ScrollTrigger);
  document.body.classList.add('is-loading');

  // Titel in Buchstaben zerlegen
  const word = $('.fly__word');
  word.innerHTML = [...word.textContent].map((c) => `<span class="ch">${c}</span>`).join('');
  const chars = $$('.ch', word);

  // ---------- Laden ----------
  const bar = $('.vl__bar i');
  const t0 = performance.now();
  const jobs = [decode($('.fly__bg')), decode($('.fly__cut')), document.fonts?.ready ?? Promise.resolve()];
  let done = 0;
  jobs.forEach((j) => j.then(() => { done += 1; gsap.to(bar, { scaleX: done / jobs.length, duration: 0.5, ease: 'power2.out' }); }));
  await Promise.race([Promise.all(jobs), new Promise((r) => setTimeout(r, 6000))]);
  const wait = Math.max(0, 1100 - (performance.now() - t0));
  await new Promise((r) => setTimeout(r, wait));

  // Lenis
  let lenis = null;
  if (typeof Lenis !== 'undefined') {
    lenis = new Lenis({ lerp: 0.085, smoothWheel: true });
    lenis.on('scroll', ScrollTrigger.update);
    gsap.ticker.add((t) => lenis.raf(t * 1000));
    gsap.ticker.lagSmoothing(0);
    lenis.stop();
  }

  // ---------- Intro ----------
  const bg = $('.fly__bg');
  const cut = $('.fly__cut');
  gsap.set(chars, { yPercent: 70, opacity: 0 });
  gsap.set([bg, cut], { scale: 1.32, transformOrigin: '50% 62%' });
  gsap.set(bg, { filter: 'brightness(1.45) saturate(1.15)' });
  gsap.set(['.vh', '.fly__intro', '.fly__hint'], { opacity: 0, y: 14 });

  const intro = gsap.timeline({ defaults: { ease: 'power3.out' } });
  intro
    .to('.vl', { opacity: 0, duration: 0.7, ease: 'power2.inOut', onComplete: () => $('.vl')?.remove() })
    .to([bg, cut], { scale: 1, duration: 2.8, ease: 'power3.inOut' }, 0.1)
    .to(bg, { filter: 'brightness(1) saturate(1)', duration: 2.8, ease: 'power2.inOut' }, 0.1)
    .to(chars, { yPercent: 0, opacity: 1, duration: 1.6, stagger: 0.07, ease: 'power4.out' }, 1.0)
    .to(['.vh', '.fly__intro', '.fly__hint'], { opacity: 1, y: 0, duration: 1, stagger: 0.12 }, 1.9)
    .add(() => {
      document.body.classList.remove('is-loading');
      lenis?.start();
      loadRooms();
    }, 2.0);

  buildFly();
  buildLantern();
  wireAnchors(lenis);
  requestAnimationFrame(() => ScrollTrigger.refresh());
}

// ---------- Flug: Hero → Räume ----------
let flyST = null;
const HERO = 2.2; // Länge des Hero-Teils in Bildschirmhöhen
function buildFly() {
  const N = rooms.length;
  const total = HERO + N;
  const hero = $('.fly__hero');
  const title = $('.fly__title');
  const ui = $('.fly__ui');
  const flash = $('.fly__flash');
  const label = $('.fly__label');
  const l1 = $('.l1 i', label);
  const l2 = $('.l2 i', label);
  const now = $('.c-now');
  const bar = $('.fly__progress i');

  // eindeutige Raumtitel für den Zähler
  const groups = [];
  rooms.forEach((r, i) => { if (!r.hasAttribute('data-same') || !groups.length) groups.push(i); });
  $('.c-all').textContent = String(groups.length).padStart(2, '0');

  const tl = gsap.timeline({ defaults: { ease: 'none' } });
  // Hero: Kamera fliegt auf die Glasfront zu
  tl.to(hero, { scale: 2.9, duration: 1.6, ease: 'power2.in' }, 0)
    .to(title, { yPercent: -55, scale: 1.18, opacity: 0, duration: 1.0, ease: 'power1.in' }, 0)
    .to(['.fly__intro', '.fly__hint'], { opacity: 0, y: -20, duration: 0.35 }, 0)
    .to('.vh', { opacity: 0, duration: 0.3 }, 1.25)
    .to(flash, { opacity: 0.6, duration: 0.25, ease: 'power1.in' }, 1.25)
    .to(hero, { opacity: 0, duration: 0.2 }, 1.42)
    .to(flash, { opacity: 0, duration: 0.55, ease: 'power2.out' }, 1.5)
    .to(ui, { opacity: 1, duration: 0.3 }, 1.6);

  // Räume: jeder Raum fährt langsam heran, der Wechsel ist ein schneller Zoom durch das Bild
  rooms.forEach((r, i) => {
    const img = $('img', r);
    const s = HERO + i; // Beginn des Raums
    if (i === 0) {
      tl.fromTo(img, { scale: 1.35 }, { scale: 1, duration: 0.85, ease: 'power2.out' }, 1.35);
      tl.to(img, { scale: 1.12, duration: 0.65 }, HERO);
    } else {
      tl.fromTo(r, { opacity: 0 }, { opacity: 1, duration: 0.35, ease: 'power1.inOut' }, s - 0.35);
      tl.fromTo(img, { scale: 1 }, { scale: 1.12, duration: 1 }, s - 0.35);
    }
    if (i < N - 1) {
      tl.to(img, { scale: 1.5, duration: 0.35, ease: 'power2.in' }, s + 0.65);
      tl.to(r, { opacity: 0, duration: 0.3, ease: 'power1.in' }, s + 0.7);
    }
  });
  tl.to({}, { duration: 0.01 }, total); // Endmarke

  let active = -1;
  const showLabel = (i) => {
    const [a, b] = rooms[i].dataset.label.split('|');
    const g = groups.filter((x) => x <= i).length;
    gsap.killTweensOf([l1, l2]);
    const swap = () => {
      l1.textContent = a; l2.textContent = b;
      now.textContent = String(g).padStart(2, '0');
      gsap.fromTo([l1, l2], { yPercent: 110 }, { yPercent: 0, duration: 0.9, stagger: 0.08, ease: 'power4.out' });
    };
    if (l2.textContent) gsap.to([l1, l2], { yPercent: -110, duration: 0.35, stagger: 0.04, ease: 'power2.in', onComplete: swap });
    else swap();
  };
  const hideLabel = () => { gsap.to([l1, l2], { yPercent: 110, duration: 0.3, ease: 'power2.in', onComplete: () => { l1.textContent = ''; l2.textContent = ''; } }); };

  flyST = ScrollTrigger.create({
    trigger: '.fly',
    start: 'top top',
    end: () => `+=${total * innerHeight}`,
    pin: '.fly__stage',
    pinSpacing: true,
    scrub: 1,
    animation: tl,
    invalidateOnRefresh: true,
    onUpdate(self) {
      const u = self.progress * total; // in Bildschirmhöhen
      let i = -1;
      if (u >= 1.7) i = Math.min(N - 1, Math.max(0, Math.floor(u - HERO + 0.35)));
      if (i !== active) {
        const prevLabel = active >= 0 ? rooms[active].dataset.label : null;
        active = i;
        if (i < 0) hideLabel();
        else if (rooms[i].dataset.label !== prevLabel) showLabel(i);
      }
      gsap.set(bar, { scaleX: Math.max(0, Math.min(1, (u - 1.7) / (total - 1.7))) });
    },
  });
}

// ---------- Die Villa: schräge Flächen ----------
let lanST = null;
function buildLantern() {
  const P = MOBILE
    ? {
      a0: 'polygon(0% 100%, 100% 100%, 100% 100%, 0% 100%)',
      a1: 'polygon(0% 58%, 100% 46%, 100% 100%, 0% 100%)', a2: 'polygon(0% 0%, 100% 0%, 100% 100%, 0% 100%)',
      b0: 'polygon(100% 0%, 100% 0%, 100% 100%, 100% 100%)', b1: 'polygon(0% 10%, 100% 0%, 100% 100%, 0% 100%)',
      c0: 'polygon(100% 0%, 100% 0%, 100% 100%, 100% 100%)', c1: 'polygon(0% 6%, 100% 0%, 100% 100%, 0% 100%)',
    }
    : {
      a0: 'polygon(0% 100%, 100% 100%, 100% 100%, 0% 100%)',
      a1: 'polygon(0% 64%, 100% 34%, 100% 100%, 0% 100%)', a2: 'polygon(0% 0%, 100% 0%, 100% 100%, 0% 100%)',
      b0: 'polygon(112% 0%, 154% 0%, 144% 100%, 102% 100%)', b1: 'polygon(30% 0%, 70% 0%, 60% 100%, 20% 100%)',
      c0: 'polygon(100% 0%, 100% 0%, 100% 100%, 100% 100%)', c1: 'polygon(70% 0%, 100% 0%, 100% 100%, 60% 100%)',
    };
  gsap.set('.lan__panel--a', { clipPath: P.a0 });
  gsap.set('.lan__panel--b', { clipPath: P.b0 });
  gsap.set('.lan__panel--c', { clipPath: P.c0 });
  const show = (sel, from) => tl.fromTo(sel, { opacity: 0, ...from }, { opacity: 1, x: 0, y: 0, stagger: 0.08, duration: 0.5, ease: 'power3.out', immediateRender: true });
  const tl = gsap.timeline({ defaults: { ease: 'power2.inOut' } });
  tl.fromTo('.lan__bg', { scale: 1.14 }, { scale: 1, duration: 1.2, ease: 'none' }, 0)
    .to('.lan__panel--a', { clipPath: P.a1, duration: 1 }, 1.0);
  show('.pa > *', { y: 50 });
  tl.to('.lan__panel--a', { clipPath: P.a2, duration: 1 }, 2.4)
    .to('.lan__panel--b', { clipPath: P.b1, duration: 1 }, 3.2);
  show('.pb__idea > *', { x: 60 });
  tl.to('.lan__panel--c', { clipPath: P.c1, duration: 1 }, 4.4);
  show('.pc > *', { x: 50 });
  tl.to({}, { duration: 0.6 });

  lanST = ScrollTrigger.create({
    trigger: '.lan',
    start: 'top top',
    end: () => `+=${4.5 * innerHeight}`,
    pin: '.lan__stage',
    pinSpacing: true,
    scrub: 1,
    animation: tl,
    invalidateOnRefresh: true,
  });
}

// ---------- Anker innerhalb der gepinnten Bühnen ----------
function wireAnchors(lenis) {
  const go = (y) => (lenis ? lenis.scrollTo(y, { duration: 1.6 }) : scrollTo({ top: y, behavior: 'smooth' }));
  const target = {
    '#top': () => 0,
    '#rundgang': () => flyST.start + (HERO / (HERO + rooms.length)) * (flyST.end - flyST.start),
    '#villa': () => lanST.start + 2,
    '#analyse': () => lanST.start + 0.42 * (lanST.end - lanST.start),
  };
  document.addEventListener('click', (e) => {
    const a = e.target.closest('a[href^="#"]');
    if (!a) return;
    const f = target[a.getAttribute('href')];
    if (!f) return;
    e.preventDefault();
    go(f());
  });
}
