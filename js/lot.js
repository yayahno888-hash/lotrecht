// LOTRECHT Startseite: Laden (Lotfaden + Zähler) → Schriftzug hinter dem Haus → Leitbild Wort für Wort
// → Laufband → Projekt Poing öffnet sich auf Vollbild → Räume horizontal → Leistungen, Ablauf, Fragen, Kontakt.
/* global gsap, ScrollTrigger, Lenis */
import { initContact } from './contact.js?v=2';

const root = document.documentElement;
const reduced = new URLSearchParams(location.search).has('static');
const MOBILE = matchMedia('(max-width: 820px)').matches;
const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];

// Leitbild in Wörter zerlegen (auch ohne Animation harmlos)
const say = $('.hx__say');
$$('span, em', say).forEach((part) => {
  part.innerHTML = part.textContent.split(/\s+/).filter(Boolean).map((w) => `<span class="w">${w}</span>`).join(' ');
});
say.setAttribute('role', 'text');

if (reduced || typeof gsap === 'undefined' || typeof ScrollTrigger === 'undefined') {
  root.classList.add('no-motion');
  $('.vl')?.remove();
  initContact(null);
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
  const word = $('.hx__title .fly__word');
  word.innerHTML = [...word.textContent].map((c) => `<span class="ch">${c}</span>`).join('');
  const chars = $$('.ch', word);

  // ---------- Laden ----------
  const count = $('.vl__count');
  const state = { p: 0 };
  const loadTl = gsap.timeline();
  loadTl.to('.vl__plumb i', { height: '38vh', duration: 1.0, ease: 'power3.inOut' }, 0)
    .to('.vl__word', { clipPath: 'inset(0 0% 0 0)', duration: 1.1, ease: 'power3.inOut' }, 0.5);
  const counter = gsap.to(state, { p: 92, duration: 2.2, ease: 'power1.out', onUpdate: () => { count.textContent = String(Math.round(state.p)).padStart(3, '0'); } });
  const t0 = performance.now();
  await Promise.race([
    Promise.all([decode($('.hx .fly__bg')), decode($('.hx .fly__cut')), document.fonts?.ready ?? Promise.resolve()]),
    new Promise((r) => setTimeout(r, 6000)),
  ]);
  await new Promise((r) => setTimeout(r, Math.max(0, 1500 - (performance.now() - t0))));
  counter.kill();
  await new Promise((r) => gsap.to(state, { p: 100, duration: 0.35, ease: 'none', onUpdate: () => { count.textContent = String(Math.round(state.p)).padStart(3, '0'); }, onComplete: r }));

  let lenis = null;
  if (typeof Lenis !== 'undefined') {
    lenis = new Lenis({ lerp: 0.085, smoothWheel: true });
    lenis.on('scroll', ScrollTrigger.update);
    gsap.ticker.add((t) => lenis.raf(t * 1000));
    gsap.ticker.lagSmoothing(0);
    lenis.stop();
  }
  initContact(lenis);

  // ---------- Intro ----------
  const bg = $('.hx .fly__bg');
  const cut = $('.hx .fly__cut');
  gsap.set(chars, { yPercent: 80, opacity: 0 });
  gsap.set([bg, cut], { scale: 1.3, transformOrigin: '50% 62%' });
  gsap.set(bg, { filter: 'brightness(1.45) saturate(1.15)' });
  gsap.set(['.vh', '.hx__intro', '.hx__hint'], { opacity: 0, y: 14 });
  gsap.timeline({ defaults: { ease: 'power3.out' } })
    .to('.vl', { clipPath: 'inset(0 0 100% 0)', duration: 0.9, ease: 'power4.inOut', onComplete: () => $('.vl')?.remove() })
    .to([bg, cut], { scale: 1, duration: 2.6, ease: 'power3.inOut' }, 0.15)
    .to(bg, { filter: 'brightness(1) saturate(1)', duration: 2.6, ease: 'power2.inOut' }, 0.15)
    .to(chars, { yPercent: 0, opacity: 1, duration: 1.5, stagger: 0.06, ease: 'power4.out' }, 0.9)
    .to(['.vh', '.hx__intro', '.hx__hint'], { opacity: 1, y: 0, duration: 1, stagger: 0.12 }, 1.7)
    .add(() => { document.body.classList.remove('is-loading'); lenis?.start(); }, 1.8);

  buildHero();
  buildBand();
  buildProject();
  buildRooms();
  buildReveals();
  buildSteps();
  wireAnchors(lenis);
  requestAnimationFrame(() => ScrollTrigger.refresh());
}

// ---------- Hero: Kamera fährt etwas heran, Schriftzug steigt, Leitbild erscheint Wort für Wort ----------
function buildHero() {
  const words = $$('.hx__say .w');
  gsap.set(words, { opacity: 0.12 });
  gsap.set('.hx__say', { autoAlpha: 0 });
  const tl = gsap.timeline({ defaults: { ease: 'none' } });
  tl.to('.hx__hero', { scale: 1.18, duration: 1 }, 0)
    .to('.hx__title', { yPercent: -60, opacity: 0, duration: 0.6 }, 0)
    .to(['.hx__intro', '.hx__hint'], { opacity: 0, y: -20, duration: 0.25 }, 0)
    .to('.hx__dim', { opacity: 1, duration: 0.4 }, 0.35)
    .to('.hx__say', { autoAlpha: 1, duration: 0.15 }, 0.45)
    .to(words, { opacity: 1, stagger: 0.06, duration: 0.12 }, 0.5)
    .to({}, { duration: 0.3 });
  ScrollTrigger.create({
    trigger: '.hx', start: 'top top', end: () => `+=${2.4 * innerHeight}`,
    pin: '.hx__stage', scrub: 1, animation: tl, invalidateOnRefresh: true,
  });
}

// ---------- Laufband: bewegt sich mit dem Scroll ----------
function buildBand() {
  const row = $('.band__row');
  gsap.fromTo(row, { xPercent: 0 }, {
    xPercent: -50, ease: 'none',
    scrollTrigger: { trigger: '.band', start: 'top bottom', end: 'bottom top', scrub: 0.6 },
  });
}

// ---------- Projekt: Rahmen öffnet sich ----------
function buildProject() {
  const tl = gsap.timeline({ defaults: { ease: 'power2.inOut' } });
  tl.fromTo('.pj__frame img', { scale: 1.35 }, { scale: 1, duration: 1.4, ease: 'none' }, 0)
    .to('.pj__frame', { clipPath: 'inset(0% 0% 0% 0%)', duration: 1.1 }, 0)
    .to('.pj__shade', { opacity: 1, duration: 0.5 }, 0.8)
    .fromTo('.pj__copy > *', { y: 50, opacity: 0 }, { y: 0, opacity: 1, stagger: 0.1, duration: 0.5, ease: 'power3.out', immediateRender: true }, 1.0)
    .to({}, { duration: 0.6 });
  ScrollTrigger.create({
    trigger: '.pj', start: 'top top', end: () => `+=${2 * innerHeight}`,
    pin: '.pj__stage', scrub: 1, animation: tl, invalidateOnRefresh: true,
  });
}

// ---------- Räume: horizontal ----------
function buildRooms() {
  const track = $('.rooms__track');
  const dist = () => Math.max(0, track.scrollWidth - innerWidth);
  gsap.to(track, {
    x: () => -dist(), ease: 'none',
    scrollTrigger: {
      trigger: '.rooms', start: 'top top', end: () => `+=${dist()}`,
      pin: '.rooms__stage', scrub: 1, invalidateOnRefresh: true,
    },
  });
}

// ---------- Überschriften und Zeilen ----------
function buildReveals() {
  $$('.sx__title, .ct__title').forEach((h) => {
    const lines = h.innerHTML.split(/<br\s*\/?>/i);
    h.innerHTML = lines.map((l) => `<span class="ln-mask"><span>${l}</span></span>`).join('');
    gsap.from($$('.ln-mask > span', h), {
      yPercent: 105, duration: 1.1, stagger: 0.08, ease: 'power4.out',
      scrollTrigger: { trigger: h, start: 'top 85%', toggleActions: 'play none none none' },
    });
  });
  $$('.sv li, .fq details').forEach((el) => {
    gsap.from(el, { y: 40, opacity: 0, duration: 0.9, ease: 'power3.out', scrollTrigger: { trigger: el, start: 'top 92%', toggleActions: 'play none none none' } });
  });
}

// ---------- Ablauf: Linie füllt sich, Schritte leuchten auf ----------
function buildSteps() {
  const steps = $$('.ab__steps li');
  ScrollTrigger.create({
    trigger: '.ab', start: 'top top', end: () => `+=${1.6 * innerHeight}`,
    pin: '.ab__stage', scrub: 0.6, invalidateOnRefresh: true,
    animation: gsap.fromTo('.ab__line i', { scaleX: 0 }, { scaleX: 1, ease: 'none' }),
    onUpdate(self) {
      const k = Math.min(steps.length - 1, Math.floor(self.progress * steps.length * 0.999 + 0.25));
      steps.forEach((s, i) => s.classList.toggle('is-on', i <= k));
    },
  });
  steps[0].classList.add('is-on');
}

// ---------- Anker ----------
function wireAnchors(lenis) {
  document.addEventListener('click', (e) => {
    const a = e.target.closest('a[href^="#"]:not([data-action])');
    if (!a) return;
    const id = a.getAttribute('href');
    const target = id.length > 1 && document.querySelector(id);
    if (!target && id !== '#top') return;
    e.preventDefault();
    const anchor = target?.closest('.pin-spacer') || target;
    const y = id === '#top' ? 0 : anchor.getBoundingClientRect().top + scrollY;
    if (lenis) lenis.scrollTo(y, { duration: 1.5 }); else scrollTo({ top: y, behavior: 'smooth' });
  });
}
