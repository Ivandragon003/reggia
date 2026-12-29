const $ = (s) => document.querySelector(s), $$ = (s) => [...document.querySelectorAll(s)], fermo = matchMedia('(prefers-reduced-motion: reduce)').matches;
const tappe = $$('.tappa'), apri = $('.apri'), nav = $('#nav'), stanze = (v) => { nav.classList.toggle('aperta', v); apri.setAttribute('aria-expanded', v); }; let mondo = null, volo = 0;
apri.addEventListener('click', () => stanze(!nav.classList.contains('aperta'))); addEventListener('keydown', (e) => { if (e.key === 'Escape' && nav.classList.contains('aperta')) { stanze(false); apri.focus(); } });

/* ---------- la pagina che scorre muove la camera; i link volano da una stanza all'altra ---------- */
const passo = () => tappe[1].offsetTop - tappe[0].offsetTop, dove = () => scrollY / passo();
let alto = 0; const passo2 = () => (alto ||= passo()); addEventListener('resize', () => { alto = 0; });
function scorri() { const v = scrollY / passo2(); mondo?.vai(v); const q = Math.round(v); tappe.forEach((t, i) => { const o = Math.round(Math.max(0, Math.min(1, 1 - (Math.abs(v - i) - .16) / .26)) * 50) / 50; if (t._o === o) return; t._o = o; const s = t.firstElementChild.style; s.opacity = o; s.visibility = o < .02 ? 'hidden' : 'visible'; }); if (q !== scorri.q) { scorri.q = q; $$('nav a').forEach((a) => (a.hash === '#' + tappe[q]?.id || a.dataset.anche?.split(' ').includes(tappe[q]?.id) ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current'))); } }
addEventListener('scroll', scorri, { passive: true }); addEventListener('resize', scorri);
const buio = $('#buio'); let saltando = false;
function arrivato(i) { history.replaceState(null, '', '#' + tappe[i].id); const h = tappe[i].querySelector('h1, h2'); h.setAttribute('tabindex', '-1'); h.focus({ preventScroll: true }); }
// tra tappe lontane, o tornando indietro, si sfuma e si riappare: niente corse per tutto l'hotel
function sfuma(i) {
  if (saltando) { saltando = i; return; } saltando = i; cancelAnimationFrame(volo); buio.classList.add('su'); mondo?.molla();
  setTimeout(() => { const k = saltando; scrollTo({ top: k * passo(), behavior: 'instant' }); mondo?.vai(k); mondo?.arriva(fermo || !k ? 0 : -.07); scorri(); setTimeout(() => { buio.classList.remove('su'); saltando = false; arrivato(k); }, 90); }, fermo ? 0 : 380);
}
function vola(id) {
  const i = tappe.findIndex((t) => t.id === id); if (i < 0) return; stanze(false); const qui = Math.round(dove()); if (fermo || i !== qui + 1) return i === qui && Math.abs(dove() - i) < .02 ? undefined : sfuma(i);
  const da = scrollY, a = i * passo(), t0 = performance.now(), ms = 2600; cancelAnimationFrame(volo); mondo?.molla();
  const f = (t) => { const k = Math.min(1, (t - t0) / ms), e = k < .5 ? 2 * k * k : 1 - (-2 * k + 2) ** 2 / 2; scrollTo({ top: da + (a - da) * e, behavior: 'instant' }); if (k < 1) volo = requestAnimationFrame(f); else arrivato(i); }; volo = requestAnimationFrame(f);
}
// anche scorrendo molto in fretta: se la camera resta troppo indietro si sfuma sul punto d'arrivo
let quieto = 0; addEventListener('scroll', () => { clearTimeout(quieto); quieto = setTimeout(() => { if (mondo && !saltando && mondo.distanza() > 1.3) { buio.classList.add('su'); setTimeout(() => { mondo.arriva(0); buio.classList.remove('su'); }, 380); } }, 130); }, { passive: true });
document.addEventListener('click', (e) => { const a = e.target.closest('a[href^="#"]'); if (a) { e.preventDefault(); vola(a.hash.slice(1)); } }); for (const ev of ['wheel', 'touchstart']) addEventListener(ev, () => cancelAnimationFrame(volo), { passive: true });
addEventListener('keydown', (e) => { if (e.target.closest('input, select, button, a')) return; const d = { ArrowRight: 1, ArrowDown: 1, PageDown: 1, ArrowLeft: -1, ArrowUp: -1, PageUp: -1 }[e.key]; if (d) { e.preventDefault(); vola(tappe[Math.max(0, Math.min(tappe.length - 1, Math.round(dove()) + d))].id); } });

/* ---------- guardarsi intorno e toccare ---------- */
let giu = null, mosso = 0; const area = $('main');
area.addEventListener('pointerdown', (e) => { if (e.target.closest('.scritta')) return; giu = [e.clientX, e.clientY, e.pointerType]; mosso = 0; });
addEventListener('pointermove', (e) => { if (giu) { const dx = e.clientX - giu[0], dy = e.clientY - giu[1]; mosso += Math.abs(dx) + Math.abs(dy); mondo?.gira(-dx * .0032, giu[2] === 'touch' ? 0 : -dy * .0024); giu[0] = e.clientX; giu[1] = e.clientY; if (mosso > 30) $('#aiuto').classList.add('via'); } else if (e.pointerType === 'mouse') { const x = e.clientX / innerWidth * 2 - 1, y = e.clientY / innerHeight * 2 - 1; mondo?.mouse(x, y); area.style.cursor = !e.target.closest?.('.scritta') && mondo?.sopra(x, -y) ? 'pointer' : 'grab'; } });
for (const ev of ['pointerup', 'pointercancel']) addEventListener(ev, (e) => { if (giu && mosso < 8 && ev === 'pointerup') mondo?.tocca(e.clientX / innerWidth * 2 - 1, -(e.clientY / innerHeight * 2 - 1)); giu = null; });
const festa = $('#festa'); festa.addEventListener('click', () => { const v = festa.getAttribute('aria-pressed') !== 'true'; festa.setAttribute('aria-pressed', v); festa.textContent = v ? 'Basta festa' : 'Modalità festa'; mondo?.festa(v); }); if (fermo) festa.hidden = true;

/* ---------- prenotazione di prova ---------- */
const f = $('#modulo'), c = f.elements, oggi = new Intl.DateTimeFormat('sv-SE', { timeZone: 'Europe/Rome' }).format(new Date()), piu = (i, n) => { const d = new Date(i + 'T12:00Z'); d.setUTCDate(d.getUTCDate() + n); return d.toISOString().slice(0, 10); }, g = (i) => new Date(i + 'T12:00Z').getUTCDay();
c.giorno.min = piu(oggi, 1); c.giorno.max = piu(oggi, 60); c.giorno.value = c.giorno.min;
const camera = () => c.cosa.value === 'camera', euro = (n) => new Intl.NumberFormat('it-IT', { style: 'currency', currency: 'EUR', maximumFractionDigits: 0, useGrouping: 'always' }).format(n), nomeCamera = () => c.camera.selectedOptions[0].textContent;
function conto() { const k = camera(), n = +c.notti.value; $$('[data-per]').forEach((d) => { d.hidden = d.dataset.per !== c.cosa.value; }); $('#l-giorno').textContent = k ? 'Arrivo' : 'Giorno'; $('#invia').textContent = k ? 'Prenota la camera' : 'Prenota il tavolo'; $('#conto').textContent = k ? `${nomeCamera()}, ${n} ${n === 1 ? 'notte' : 'notti'}: ${euro(n * c.camera.value)}, colazione compresa` : ''; } f.addEventListener('change', conto); conto();
f.addEventListener('submit', (e) => { e.preventDefault(); const v = c.giorno.value, male = !v || v < c.giorno.min || v > c.giorno.max ? [c.giorno, 'Scegli un giorno da domani in poi, entro due mesi.'] : !camera() && g(v) === 1 ? [c.giorno, 'Il lunedì il ristorante è chiuso. Scegli un altro giorno.'] : camera() && +c.persone.value > (+c.camera.value >= 440 ? 4 : 2) ? [c.persone, +c.camera.value >= 440 ? 'In suite si sta al massimo in quattro.' : 'In questa camera si sta in due. Per più persone scegli una suite.'] : !c.nome.value.trim() ? [c.nome, 'Scrivi il nome per la prenotazione.'] : null;
  for (const x of [c.giorno, c.persone, c.nome]) x.setAttribute('aria-invalid', male?.[0] === x); $('#errore').textContent = male ? male[1] : ''; if (male) return male[0].focus({ preventScroll: true }); const d = new Intl.DateTimeFormat('it-IT', { weekday: 'long', day: 'numeric', month: 'long', timeZone: 'UTC' }).format(new Date(v + 'T12:00Z'));
  const D = `${d[0].toUpperCase()}${d.slice(1)}`, chi = `${c.persone.value} ${c.persone.value === '1' ? 'persona' : 'persone'} a nome ${c.nome.value.trim()}`; $('#riepilogo').textContent = camera() ? `${nomeCamera()} da ${d}, ${c.notti.value} ${c.notti.value === '1' ? 'notte' : 'notti'}, ${chi}. Totale ${euro(c.notti.value * c.camera.value)}.` : `${D} alle ${c.ora.value}, tavolo per ${chi}.`; f.hidden = true; $('#fatto').hidden = false; $('#fatto').focus({ preventScroll: true }); });
$('#cambia').addEventListener('click', () => { $('#fatto').hidden = true; f.hidden = false; c.giorno.focus({ preventScroll: true }); });

/* ---------- accensione ---------- */
if ('scrollRestoration' in history) history.scrollRestoration = 'manual'; const id = location.hash.slice(1); scrollTo(0, Math.max(0, tappe.findIndex((t) => t.id === id)) * passo()); scorri();
(async () => { try { const { creaMondo } = await import('./mondo.js'); mondo = await creaMondo($('#mondo'), { fermo, tocco: (id) => { if (id !== 'ferdinando') return vola(id); $('#cavallo p').textContent = 'Fortuna presa. Se ne vuoi ancora, toccalo di nuovo.'; }, avanza: (k) => { $('#barra').style.transform = `scaleX(${Math.min(1, k)})`; } }); window.__mondo = mondo; mondo.vai(dove()); if (dove() > .1) mondo.salta(); document.body.classList.add('acceso'); } catch (e) { console.warn('3D non disponibile:', e.message); document.body.classList.add('acceso', 'piatto'); } })();
