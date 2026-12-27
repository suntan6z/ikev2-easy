// ikev2-easy, AGPL-3.0-only, Copyright (C) 2026 Lorenzo Loconsole. Icons: Lucide (ISC). See NOTICE.md.
"use strict";
/* ---------- small helpers ---------- */
const P = {
  out: '<path d="M7 7h10v10"/><path d="M7 17 17 7"/>',
  image: '<rect width="18" height="18" x="3" y="3" rx="3"/><circle cx="9" cy="9" r="2"/><path d="m21 15-3.1-3.1a2 2 0 0 0-2.8 0L6 21"/>', check: '<path d="M20 6 9 17l-5-5"/>',
  laptop: '<rect width="16" height="11" x="4" y="4" rx="2"/><path d="M2 19h20"/>',
  server: '<rect width="20" height="8" x="2" y="2" rx="2"/><rect width="20" height="8" x="2" y="14" rx="2"/><path d="M6 6h.01"/><path d="M6 18h.01"/>',
  sun: '<circle cx="12" cy="12" r="4"/><path d="M12 2v2"/><path d="M12 20v2"/><path d="m4.93 4.93 1.41 1.41"/><path d="m17.66 17.66 1.41 1.41"/><path d="M2 12h2"/><path d="M20 12h2"/><path d="m6.34 17.66-1.41 1.41"/><path d="m19.07 4.93-1.41 1.41"/>',
  moon: '<path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/>',
  save: '<path d="M12 13v8"/><path d="m8 17 4 4 4-4"/><path d="M4.4 15.3A7 7 0 1 1 15.7 8h1.8a4.5 4.5 0 0 1 2.4 8.3"/>',
  chart: '<path d="M5 21v-6"/><path d="M12 21V9"/><path d="M19 21V3"/>',
  down: '<path d="M12 5v14"/><path d="m19 12-7 7-7-7"/>', up: '<path d="m5 12 7-7 7 7"/><path d="M12 19V5"/>',
  chevron: '<path d="m6 9 6 6 6-6"/>', plus: '<path d="M5 12h14"/><path d="M12 5v14"/>', x: '<path d="M18 6 6 18"/><path d="m6 6 12 12"/>',
  sliders: '<path d="M10 5H3"/><path d="M12 19H3"/><path d="M14 3v4"/><path d="M16 17v4"/><path d="M21 12h-9"/><path d="M21 19h-5"/><path d="M21 5h-7"/><path d="M8 10v4"/><path d="M8 12H3"/>',
  search: '<path d="m21 21-4.34-4.34"/><circle cx="11" cy="11" r="8"/>',
  checks: '<path d="m3 17 2 2 4-4"/><path d="m3 7 2 2 4-4"/><path d="M13 6h8"/><path d="M13 12h8"/><path d="M13 18h8"/>',
  edit: '<path d="M12 3H5a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/><path d="M18.375 2.625a1 1 0 0 1 3 3l-9.013 9.014a2 2 0 0 1-.853.505l-2.873.84a.5.5 0 0 1-.62-.62l.84-2.873a2 2 0 0 1 .506-.852z"/>',
  qr: '<rect width="5" height="5" x="3" y="3" rx="1"/><rect width="5" height="5" x="16" y="3" rx="1"/><rect width="5" height="5" x="3" y="16" rx="1"/><path d="M21 16h-3a2 2 0 0 0-2 2v3"/><path d="M21 21v.01"/><path d="M12 7v3a2 2 0 0 1-2 2H7"/><path d="M3 12h.01"/><path d="M12 3h.01"/><path d="M12 16v.01"/><path d="M16 12h1"/><path d="M21 12v.01"/><path d="M12 21v-1"/>',
  download: '<path d="M12 15V3"/><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="m7 10 5 5 5-5"/>',
  link: '<path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/>',
  logout: '<path d="m16 17 5-5-5-5"/><path d="M21 12H9"/><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/>',
  power: '<path d="M12 2v10"/><path d="M18.4 6.6a9 9 0 1 1-12.77.04"/>',
  powerOff: '<path d="M18.36 6.64A9 9 0 0 1 20.77 15"/><path d="M6.16 6.16a9 9 0 1 0 12.68 12.68"/><path d="M12 2v4"/><path d="m2 2 20 20"/>',
  trash: '<path d="M10 11v6"/><path d="M14 11v6"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6"/><path d="M3 6h18"/><path d="M8 6V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/>',
  back: '<circle cx="12" cy="12" r="10"/><path d="m12 8-4 4 4 4"/><path d="M16 12H8"/>',
  ok: '<circle cx="12" cy="12" r="10"/><path d="m9 12 2 2 4-4"/>', alert: '<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3"/><path d="M12 9v4"/><path d="M12 17h.01"/>',
  loader: '<path d="M21 12a9 9 0 1 1-6.219-8.56"/>', clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>', copy: '<rect width="14" height="14" x="8" y="8" rx="2"/><path d="M4 16c-1.1 0-2-.9-2-2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2"/>',
  share: '<path d="M4 12v8a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-8"/><polyline points="16 6 12 2 8 6"/><line x1="12" x2="12" y1="2" y2="15"/>'
};
function icon(name, cls = "") {
  const t = document.createElement("template");
  t.innerHTML = `<svg class="i ${cls}" viewBox="0 0 24 24" aria-hidden="true">${P[name]}</svg>`;
  return t.content.firstChild;
}
/* h("div.a.b", {attr, onclick}, children...) - text always goes in as text, never as HTML */
function h(sel, props, ...kids) {
  const [tag, ...cls] = sel.split(".");
  const e = document.createElement(tag || "div");
  if (cls.length) e.className = cls.join(" ");
  for (const [k, v] of Object.entries(props || {})) {
    if (v == null || v === false) continue;
    if (k.startsWith("on")) e.addEventListener(k.slice(2), v);
    else if (k in e && !/^(list|form|type|role|for)$/.test(k) && typeof v !== "string") e[k] = v;
    else e.setAttribute(k, v === true ? "" : v);
  }
  e.append(...kids.flat(Infinity).filter(k => k != null && k !== false));
  return e;
}
const $ = id => document.getElementById(id);
const bytes = n => { const u = ["B", "KB", "MB", "GB", "TB"]; let i = 0; n = Math.max(0, n || 0); while (n >= 1024 && i < 4) { n /= 1024; i++; } return (i ? n.toFixed(2) : Math.round(n)) + " " + u[i]; };
const rtf = new Intl.RelativeTimeFormat("en", { numeric: "auto" });
function ago(t) {
  const s = Math.round(t - Date.now() / 1000), a = Math.abs(s);
  return a < 45 ? rtf.format(0, "second") : a < 3570 ? rtf.format(Math.round(s / 60), "minute") : a < 84600 ? rtf.format(Math.round(s / 3600), "hour") : rtf.format(Math.round(s / 86400), "day");
}
const dt = t => new Date(t * 1000).toLocaleString(undefined, { dateStyle: "long", timeStyle: "short" });
const SOON = 3 * 86400;
function left(t) {      // what is left of a client's time, in the largest unit that still says something
  const s = t - Date.now() / 1000, n = (v, u) => `${v} ${u}${v === 1 ? "" : "s"}`;
  return s <= 0 ? "Expired" : (s < 3570 ? n(Math.max(1, Math.round(s / 60)), "minute") : s < 47.5 * 3600 ? n(Math.round(s / 3600), "hour") : n(Math.round(s / 86400), "day")) + " left";
}
function expiry(t) {
  const soon = t && t - Date.now() / 1000 < SOON;
  return t ? h("span.left-time" + (soon ? ".soon" : ""), { title: (t * 1000 < Date.now() ? "Expired on " : "Expires on ") + dt(t) }, soon && icon("clock", "s12"), left(t)) : h("span.forever", { title: "Never expires", role: "img", "aria-label": "Never expires" }, "∞");
}
const initials = n => n.split(/[\s@._-]+/).filter(Boolean).slice(0, 2).map(w => [...w][0].toUpperCase()).join("") || "?";
const toLocalInput = t => { if (!t) return ""; const d = new Date(t * 1000); return new Date(d - d.getTimezoneOffset() * 60000).toISOString().slice(0, 16); };
const fromLocalInput = v => v ? Math.floor(new Date(v).getTime() / 1000) : null;
const pref = { get: k => { try { return localStorage.getItem(k); } catch { return null; } }, set: (k, v) => { try { localStorage.setItem(k, v); } catch { /* private mode */ } } };

async function api(path, body, method) {
  let r;
  try {
    r = await fetch("api/" + path, body === undefined && !method ? { cache: "no-store" } :
      { method: method || "POST", headers: { "Content-Type": "application/json", "X-Requested-With": "vpn" }, body: JSON.stringify(body || {}) });
  } catch { throw new Error("The server did not answer. Check your connection."); }
  const j = await r.json().catch(() => ({}));
  if (!r.ok) {
    if (r.status === 401 && session.user) { session.user = null; route(); }
    throw Object.assign(new Error(j.error || "Something went wrong."), { status: r.status });
  }
  return j;
}
function toast(message, bad) {
  const t = h("div.surface.toast", null, icon(bad ? "alert" : "ok", "s20 " + (bad ? "accent" : "success")),
    h("div", null, h("b", null, bad ? "Error" : "Success"), h("span", null, message)),
    h("button", { type: "button", "aria-label": "Close", onclick: () => t.remove() }, icon("x", "s12")));
  const box = $("toasts");
  box.append(t);
  if (box.showPopover) { if (box.matches(":popover-open")) box.hidePopover(); box.showPopover(); }   // in front of any open dialog
  setTimeout(() => t.remove(), bad ? 9000 : 4000);
}

/* ---------- theme ---------- */
function applyTheme() {
  const t = pref.get("theme") || "system";
  document.documentElement.classList.toggle("dark", t === "dark" || (t === "system" && matchMedia("(prefers-color-scheme: dark)").matches));
  const b = document.querySelector(".theme-btn"); if (b) { b.repaint(); drawCharts(); }
}
applyTheme();
matchMedia("(prefers-color-scheme: dark)").addEventListener("change", applyTheme);
const deviceDark = matchMedia("(prefers-color-scheme: dark)");
function themeButton() {
  const b = h("button.header-control.theme-btn", { type: "button" }), dark = () => document.documentElement.classList.contains("dark");
  const paint = () => { b.replaceChildren(icon(dark() ? "sun" : "moon")); b.title = b.ariaLabel = dark() ? "Switch to light" : "Switch to dark"; };
  // Back to what the device uses = follow the device again
  b.onclick = () => { const want = dark() ? "light" : "dark"; pref.set("theme", (want === "dark") === deviceDark.matches ? "system" : want); applyTheme(); };
  b.repaint = paint; paint();
  return b;
}

/* ---------- liquid glass ----------
   Every browser gets the frosted glass from app.css. Chromium can also bend what is behind an
   element, so there the header and the menus get a real lens: a map that says, for each pixel
   near the rim, how far towards the middle to look. */
const canBend = !!(navigator.userAgentData && navigator.userAgentData.brands.some(b => b.brand === "Chromium")) && !matchMedia("(prefers-reduced-transparency: reduce)").matches;
const SVGNS = "http://www.w3.org/2000/svg", lenses = new Map();
const svgEl = (tag, attrs) => { const e = document.createElementNS(SVGNS, tag); for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v); return e; };
let lensRoot = null, lensCount = 0;
function lensMap(w, hgt, radius, rim) {
  const k = document.createElement("canvas"); k.width = w; k.height = hgt;
  const x = k.getContext("2d"), img = x.createImageData(w, hgt), r = Math.min(radius, w / 2, hgt / 2);
  for (let j = 0, p = 0; j < hgt; j++) for (let i = 0; i < w; i++, p += 4) {
    const cx = i + .5 - w / 2, cy = j + .5 - hgt / 2, qx = Math.abs(cx) - w / 2 + r, qy = Math.abs(cy) - hgt / 2 + r;
    const ox = Math.max(qx, 0), oy = Math.max(qy, 0), len = Math.hypot(ox, oy), depth = r - len - Math.min(Math.max(qx, qy), 0);
    let nx = 0, ny = 0;
    if (len > 0) { nx = ox / len * Math.sign(cx); ny = oy / len * Math.sign(cy); } else if (qx > qy) nx = Math.sign(cx); else ny = Math.sign(cy);
    const t = Math.max(0, 1 - Math.max(0, depth) / rim), bend = 1 - Math.sqrt(1 - t * t);
    img.data[p] = 128 - nx * bend * 127; img.data[p + 1] = 128 - ny * bend * 127; img.data[p + 2] = 128; img.data[p + 3] = 255;
  }
  x.putImageData(img, 0, 0);
  return k.toDataURL();
}
function lens(el, blur = 6) {
  if (!canBend) return;
  for (const [old, l] of lenses) if (!old.isConnected) { l.watch.disconnect(); l.filter.remove(); lenses.delete(old); }
  if (!lensRoot) { lensRoot = svgEl("svg", { width: 0, height: 0, "aria-hidden": "true", style: "position:absolute" }); document.body.append(lensRoot); }
  const id = "lens" + ++lensCount, filter = svgEl("filter", { id, filterUnits: "userSpaceOnUse", "color-interpolation-filters": "sRGB" });
  const img = svgEl("feImage", { x: 0, y: 0, result: "map", preserveAspectRatio: "none" });
  filter.append(img, svgEl("feDisplacementMap", { in: "SourceGraphic", in2: "map", scale: 56, xChannelSelector: "R", yChannelSelector: "G" }));
  lensRoot.append(filter);
  let wait, size = "";
  const draw = () => {
    const w = el.offsetWidth, hgt = el.offsetHeight;
    if (!w || !hgt || size === w + "x" + hgt) return;
    size = w + "x" + hgt;
    for (const f of [filter, img]) { f.setAttribute("width", w); f.setAttribute("height", hgt); }
    filter.setAttribute("x", 0); filter.setAttribute("y", 0);
    img.setAttribute("href", lensMap(w, hgt, parseFloat(getComputedStyle(el).borderTopLeftRadius) || 0, Math.min(22, hgt / 2)));
    el.style.backdropFilter = `blur(${blur}px) url(#${id}) saturate(1.7)`;
  };
  const watch = new ResizeObserver(() => { clearTimeout(wait); wait = setTimeout(draw, size ? 120 : 0); });
  watch.observe(el);
  lenses.set(el, { watch, filter });
}
function glass(el) { const bg = h("div.glass-bg"); el.prepend(bg); lens(bg, 12); }

/* ---------- menus and dialogs ---------- */
let openMenu = null;
function closeMenu() { if (openMenu) { openMenu.menu.remove(); openMenu.button.setAttribute("aria-expanded", "false"); openMenu = null; } }
document.addEventListener("click", e => { if (openMenu && !openMenu.wrap.contains(e.target)) closeMenu(); });
document.addEventListener("keydown", e => { if (e.key === "Escape" && openMenu) { const b = openMenu.button; closeMenu(); b.focus(); } });
function menu(button, items) {
  const wrap = h("div.menu-wrap", null, button);
  button.setAttribute("aria-haspopup", "menu");
  button.addEventListener("click", () => {
    if (openMenu && openMenu.button === button) return closeMenu();
    closeMenu();
    const m = h("div.ui-menu", { role: "menu" }, items().map(i => i instanceof Node ? i :
      h(i.href ? "a.ui-menu-item" : "button.ui-menu-item", { class: "ui-menu-item" + (i.red ? " red" : ""), role: "menuitem", href: i.href, download: i.download, type: i.href ? null : "button", disabled: i.disabled,
        onclick: () => { closeMenu(); i.run && i.run(); } }, i.icon && icon(i.icon), i.label)));
    wrap.append(m);
    glass(m);
    button.setAttribute("aria-expanded", "true");
    openMenu = { wrap, menu: m, button };
  });
  return wrap;
}
function dialog({ title, body, actions, onclose }) {
  const d = h("dialog", { "aria-label": title });
  const close = () => d.close();
  d.append(h("h2", null, title), h("div.body", null, body), h("div.actions", null, actions(close)),
    h("button.icon-button.close", { type: "button", "aria-label": "Close", onclick: close }, icon("x")));
  d.addEventListener("close", () => { d.remove(); onclose && onclose(); });
  d.addEventListener("mousedown", e => { if (e.target === d) { const r = d.getBoundingClientRect(); if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) close(); } });
  document.body.append(d);
  d.showModal();
  return d;
}
const cancelBtn = close => h("button.ui-button.secondary", { type: "button", onclick: close }, "Cancel");
async function busy(button, work) {
  if (button.disabled) return false;
  button.disabled = true;
  const was = [...button.childNodes];
  button.prepend(icon("loader", "spin"));
  try { await work(); return true; }
  catch (e) { toast(e.message, true); return false; }
  finally { button.disabled = false; button.replaceChildren(...was); }
}
function confirmDialog({ title, text, label, done, work }) {
  dialog({
    title, body: text, actions: close => [cancelBtn(close),
      h("button.ui-button.secondary.danger", { class: "ui-button danger", type: "button", onclick: async e => { if (await busy(e.currentTarget, work)) { close(); done && toast(done); } } }, label)]
  });
}
function field(id, label, input, hint) {
  input.id = id;
  return h("div.field", null, h("label", { for: id }, label), input, hint && h("span.hint", null, hint));
}
const input = (type, props) => h("input.ui-input", { type, ...props });
const VPN_HINT = "What the VPN is called on the device.";
/* A profile needs a VPN name. Clients made before that was asked get it here, on first use. */
function named(c, then) {
  if (c.vpnName) return then();
  const vpn = input("text", { maxlength: "64", autocomplete: "off", required: true }); vpn.value = data.vpnName;
  const go = h("button.ui-button.primary", { type: "submit", form: "vpn-form" }, "Continue");
  const form = h("form", { id: "vpn-form" }, field("ask-vpn", "VPN Name", vpn, VPN_HINT));
  const d = dialog({ title: "Name this VPN", body: form, actions: close => [cancelBtn(close), go] });
  form.onsubmit = async e => { e.preventDefault(); if (await busy(go, async () => { await api("clients/" + c.id, { vpnName: vpn.value }); await load(); })) { d.close(); then(); } };
  vpn.focus();
}

/* iPhone and iPad install an Apple profile as soon as it is downloaded. That is right for a client tagged
   iPhone or iPad, and wrong for a Mac, PC or other device: there the file has to be sent on. */
const handheld = /iP(hone|ad|od)/.test(navigator.userAgent) || (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);
const installsHere = c => c.device === "iphone" || c.device === "ipad";
const shareOut = c => handheld && !installsHere(c);
const heldFiles = new Map(), heldReady = new Map();
const fileLabel = (disp, fallback) => ((/filename="([^"]+)"/.exec(disp || "") || [])[1] || fallback);
const canShareFile = file => { try { return !!(navigator.canShare && navigator.canShare({ files: [file] })); } catch { return false; } };
function holdFile(href) {
  if (!heldFiles.has(href)) heldFiles.set(href, fetch(href, { cache: "no-store" }).then(async r => {
    if (!r.ok) {
      if (r.status === 401 && session.user) { session.user = null; route(); }
      throw new Error((await r.json().catch(() => ({}))).error || "Something went wrong.");
    }
    const blob = await r.blob(), name = fileLabel(r.headers.get("Content-Disposition"), "configuration");
    const typed = new File([blob], name, { type: blob.type || "application/octet-stream" });
    const file = canShareFile(typed) ? typed : new File([blob], name, { type: "application/octet-stream" });
    heldReady.set(href, file);
    return file;
  }).catch(e => { heldFiles.delete(href); heldReady.delete(href); throw e instanceof Error ? e : new Error("The server did not answer. Check your connection."); }));
  return heldFiles.get(href);
}
function saveHeld(file) {
  const u = URL.createObjectURL(file);
  h("a", { href: u, download: file.name }).click();
  setTimeout(() => URL.revokeObjectURL(u), 30000);
}
function shareWhenReady(file) {
  dialog({
    title: "Send the file",
    body: h("p.gap", null, "The file is ready. Send it with AirDrop, or save it in Files. Do not open it on this device."),
    actions: close => [h("button.ui-button.secondary", { type: "button", onclick: close }, "Close"),
      h("button.ui-button.primary", { type: "button", onclick: () => { navigator.share({ files: [file] }).then(close).catch(e => { if (e.name !== "AbortError") { saveHeld(file); close(); } }); } }, icon("share"), "Share")]
  });
}
function offerFile(file, gesture) {
  if (handheld && canShareFile(file)) {
    if (!gesture) { shareWhenReady(file); return; }
    return navigator.share({ files: [file] }).catch(e => {
      if (e.name === "AbortError") return;
      if (e.name === "NotAllowedError") shareWhenReady(file);
      else { saveHeld(file); toast("Saved. Open Files to send it on, for example with AirDrop. Do not open the file on this device."); }
    });
  }
  saveHeld(file);
  if (handheld) toast("Saved. Open Files to send it on, for example with AirDrop. Do not open the file on this device.");
}
/* Share must start in the tap itself, or iPhone refuses it. If the file is not here yet, ask again once it is. */
function giveFile(href) {
  const ready = heldReady.get(href);
  if (ready) return Promise.resolve(offerFile(ready, true));
  return holdFile(href).then(file => offerFile(file, false)).catch(e => { toast(e.message, true); });
}
const takeFile = (c, href) => shareOut(c) ? giveFile(href) : h("a", { href, download: "" }).click();
function fileAction(c, f, cls, label) {
  if (!shareOut(c) && f.href) return h("a" + cls, { href: f.href, download: "" }, icon("download"), label || f.label);
  return h("button" + cls, { type: "button", onclick: e => f.run ? f.run() : busy(e.currentTarget, () => giveFile(f.href)) }, icon(shareOut(c) ? "share" : "download"), label || f.label);
}

/* file = which download it takes (none: depends on the model); words = what else it can be found by */
const DEVICES = {
  iphone: { name: "iPhone", file: "apple", qr: true, words: "ios apple phone mobile" },
  ipad: { name: "iPad", file: "apple", qr: true, words: "ipados ios apple tablet" },
  android: { name: "Android phone", file: "android", qr: true, words: "google pixel samsung galaxy mobile" },
  tablet: { name: "Android tablet", file: "android", qr: true, words: "google samsung galaxy tab" },
  mac: { name: "Mac", file: "apple", words: "macos macbook imac apple laptop computer desktop" },
  windows: { name: "Windows PC", file: "windows", words: "microsoft laptop computer desktop" },
  linux: { name: "Linux PC", file: "windows", words: "ubuntu debian laptop computer desktop server" },
  other: { name: "Other", words: "", hint: "Take the file for the system it runs." }
};
const MORE_ART = { "iphone-home": "iPhone with Home button", "ipad-home": "iPad with Home button" };
const APPLE = new Set(["iphone", "ipad", "mac"]);
/* The kind of device a name suggests, e.g. "Anna's iPad" */
const GUESS = [["iphone", /iphone/i], ["ipad", /ipad/i], ["mac", /\b(i?mac|macbook)\b|macbook/i], ["tablet", /tablet|\btab\b/i], ["android", /android|pixel|galaxy|phone/i], ["windows", /windows|\bpc\b|thinkpad|surface/i], ["linux", /linux|ubuntu|debian|raspberry/i]];
const guess = name => (GUESS.find(([, re]) => re.test(name)) || [""])[0];
const usesQr = d => !d || !!DEVICES[d].qr;
function devicePicker(value) {
  const s = h("select.ui-input", null, !value && h("option", { value: "" }, "Not chosen"), Object.entries(DEVICES).map(([k, v]) => h("option", { value: k }, v.name)));
  s.value = value; return s;
}
/* A few options with an explanation each */
function choice(id, options, value) {
  const s = h("div.choice", { id, role: "radiogroup" }, Object.entries(options).map(([k, [label, hint]]) =>
    h("label", null, h("input", { type: "radio", name: id, value: k, checked: k === value }), h("span", null, h("b", null, label), h("small", null, hint)))));
  Object.defineProperty(s, "value", { get: () => s.querySelector("input:checked").value });
  return s;
}
const picker = (options, value) => { const s = h("select.ui-input", null, Object.entries(options).map(([v, t]) => h("option", { value: v }, t))); s.value = value; return s; };
function toggle(label, on, changed) {
  const b = h("button.switch", { type: "button", role: "switch", "aria-label": label, "aria-checked": String(!!on), onclick: () => { b.on = !b.on; changed && changed(); } });
  Object.defineProperty(b, "on", { get: () => b.getAttribute("aria-checked") === "true", set: v => b.setAttribute("aria-checked", String(!!v)) });
  return b;
}
/* Automatic connection and what goes through the VPN: the same controls for a new and an existing client. */
function options(c, device, prefix) {
  const wifi = input("text", { autocomplete: "off", placeholder: "Home Wi-Fi name", maxlength: "340" }), traffic = choice(prefix + "traffic", {
    all: ["Everything", "Browsing and all apps use your home internet. Everything at home can be reached."],
    home: ["Only my home network", `Everything at home can be reached (${data.homeNet}). Browsing stays on the device’s own connection.`],
    some: ["Only what I choose", "Just the addresses you enter. Nothing else at home can be reached, and browsing stays on the device’s own connection."]
  }, c.traffic || "all");
  const reach = input("text", { autocomplete: "off", autocapitalize: "off", spellcheck: "false", inputmode: "text", placeholder: "e.g. 192.168.1.20, 192.168.1.30", maxlength: "600", "aria-label": "Addresses this device may reach" });
  reach.value = (c.reach || []).map(x => x.replace(/\/32$/, "")).join(", ");
  const reached = () => reach.value.split(/[\s,;]+/).filter(Boolean);
  const addLan = h("button.text-btn", { type: "button", onclick: () => { reach.value = [...reached(), data.lan].join(", "); paint(); } }, icon("plus", "s14"), "This server (" + data.lan + ")");
  const reachBox = h("div.opt-more", null, reach, h("p.hint", null, "Separate several with a comma. A range works too, such as 192.168.1.0/28."), addLan);
  wifi.value = (c.wifi && c.wifi.length ? c.wifi : data.wifi).join(", "); wifi.id = prefix + "wifi";
  const auto = toggle("Connect automatically", c.auto, () => { paint(); if (auto.on) wifi.focus(); });
  const wifiBox = h("div.opt-more", null, h("label.sr", { for: wifi.id }, "Home Wi-Fi name"), wifi, h("p.hint", null, "On when away from this Wi-Fi, off at home. Type the name exactly; separate several with a comma."));
  const autoTip = h("p.hint");
  const autoRow = h("div.opt", null, h("div.opt-line", null, h("span", null, "Connect automatically"), auto), wifiBox, autoTip);
  const trafficRow = h("div.opt", null, h("span.opt-title", { id: prefix + "traffic-title" }, "What this device can use the VPN for"), traffic, reachBox); traffic.setAttribute("aria-labelledby", prefix + "traffic-title");
  function paint() {
    const d = device();
    auto.hidden = !APPLE.has(d); wifiBox.hidden = auto.hidden || !auto.on; autoTip.hidden = !auto.hidden;
    autoTip.textContent = d === "android" || d === "tablet" ? "Set on the device: Settings → Network → VPN → strongSwan → Always-on VPN." : d ? "Set on the device itself, if it can." : "Choose the device type first.";
    trafficRow.hidden = d === "windows";
    reachBox.hidden = traffic.value !== "some"; addLan.hidden = !data.lan || reached().includes(data.lan);
  }
  traffic.addEventListener("change", () => { paint(); if (traffic.value === "some") reach.focus(); }); reach.addEventListener("input", paint); paint();
  return { nodes: [autoRow, trafficRow], paint, read: () => ({ device: device(), traffic: traffic.value, reach: traffic.value === "some" ? reached() : [], auto: !auto.hidden && auto.on, wifi: wifi.value.split(",").map(w => w.trim()).filter(Boolean) }) };
}
const EXPIRES = { "": "Never", 1: "In 1 day", 7: "In 1 week", 30: "In 1 month", date: "On a date…" };
/* "Never" is a choice of its own, because the date field of an iPhone cannot be emptied */
function expiryPicker(t = null) {
  const when = picker(EXPIRES, t ? "date" : ""), exp = input("datetime-local", { max: "9999-12-31T23:59", "aria-label": "Expiry date" });
  exp.value = toLocalInput(t);
  const paint = () => { if (when.value === "date" && !exp.value) exp.value = toLocalInput(Date.now() / 1000 + 7 * 86400); exp.hidden = when.value !== "date"; };
  when.addEventListener("change", paint); paint();
  return { when, exp, read: () => {
    if (!when.value) return null;
    if (when.value !== "date") return Math.floor(Date.now() / 1000) + when.value * 86400;
    if (!exp.value) throw new Error("Choose the expiry date.");
    return exp.value === toLocalInput(t) ? t : fromLocalInput(exp.value);
  } };
}
function createDialog() {
  const name = input("text", { maxlength: "64", autocomplete: "off", placeholder: "e.g. My phone" }), ends = expiryPicker();
  const vpn = input("text", { maxlength: "64", autocomplete: "off", placeholder: "e.g. Home" }); vpn.value = data ? data.vpnName : "";
  const kind = devicePicker(pref.get("device") in DEVICES ? pref.get("device") : "iphone"), kindHint = h("span.hint");
  const o = options({}, () => kind.value, "new-"), more = h("div.opts", { hidden: true }, field("new-when", "Expires", ends.when), ends.exp, o.nodes);
  const moreBtn = h("button.disclose.more-options", { type: "button", "aria-expanded": "false", onclick: () => { more.hidden = !more.hidden; moreBtn.setAttribute("aria-expanded", String(!more.hidden)); } }, "More options", icon("chevron", "turn"));
  const go = h("button.ui-button.primary", { type: "submit", form: "create", disabled: true }, "Create Client");
  const ready = () => { go.disabled = !name.value.trim() || !vpn.value.trim();};
  let chosenKind = false;
  const kindChanged = () => { o.paint(); kindHint.textContent = DEVICES[kind.value].hint || ""; kindHint.hidden = !kindHint.textContent; };
  name.oninput = () => { const g = !chosenKind && guess(name.value); if (g && g !== kind.value) { kind.value = g; kindChanged(); } ready(); };
  vpn.oninput = ready; kind.onchange = () => { chosenKind = true; kindChanged(); }; kindChanged(); ready();
  const form = h("form", { id: "create" }, field("new-name", "Device Name", name), field("new-kind", "Device Type", kind), kindHint, field("new-vpn", "VPN Name", vpn, VPN_HINT), moreBtn, more);
  const d = dialog({ title: "New Client", body: form, actions: close => [cancelBtn(close), go] });
  form.onsubmit = async e => {
    e.preventDefault();
    if (go.disabled) return;
    let id;
    if (await busy(go, async () => {
      id = (await api("clients", { name: name.value, vpnName: vpn.value, expiresAt: ends.read(), ...o.read() })).id; pref.set("device", kind.value); await load();
    })) { d.close(); const c = data.clients.find(x => x.id === id); if (c) install(c); }
  };
  name.focus();
}

/* What to do next for this device: a code for a phone, a file for a computer. */
const install = c => usesQr(c.device) ? qrDialog(c) : fileDialog(c);
const STEPS = {
  mac: ["Open the downloaded file on the Mac.", "Open System Settings, search for “Device Management”, and double-click the profile to install it.", "Turn the VPN on in System Settings → VPN."],
  windows: ["Open the downloaded .p12 file, choose Local Machine, and leave the password empty.", "Add an IKEv2 VPN to the server below that signs in with a certificate."],
  linux: ["Install strongSwan for NetworkManager.", "Add an IKEv2 VPN to the server below with this .p12 file. Its password is empty."]
};
function setupLink(c) {
  const box = h("div.setup-link");
  if (/^(localhost|127\.|\[::1\])/.test(location.hostname)) {
    box.append(h("p.hint", null, "This page is open as “" + location.hostname + "”, so the computer cannot use a link. Share the file instead."));
    return box;
  }
  box.append(h("p.hint", null, "Preparing a link…"));
  api("clients/" + c.id + "/link", {}).then(r => {
    const copy = h("button.text-btn", { type: "button", onclick: async () => {
      try { await navigator.clipboard.writeText(r.url); toast("Link copied. Open it on the computer while it is on the home Wi-Fi."); }
      catch { toast("The link could not be copied.", true); }
    } }, icon("copy", "s14"), "Copy");
    box.replaceChildren(
      h("p.hint", null, "If the computer is on the home Wi-Fi, open this link there. It works for 5 minutes, and not from the internet."),
      h("div.otl", null, h("a.link", { href: r.url, target: "_blank", rel: "noreferrer" }, r.url), copy));
  }).catch(e => { box.replaceChildren(h("p.hint", null, e.message)); });
  return box;
}
function fileDialog(c) {
  const files = downloads(c), href = `api/clients/${c.id}/configuration`, handoff = shareOut(c);
  if (handoff) DEVICES[c.device].file ? holdFile(href).catch(() => {}) : files.forEach(f => f.href && holdFile(f.href).catch(() => {}));
  if (!DEVICES[c.device].file) return dialog({
    title: "Set Up " + c.name, body: [h("p.gap", null, DEVICES[c.device].hint), handoff && h("p.hint", null, "Send the file to that device. Do not open it here."), files.map(f => fileAction(c, f, ".ui-button.secondary.wide.file")), handoff && setupLink(c)],
    actions: close => [h("button.ui-button.secondary", { type: "button", onclick: close }, "Close")]
  });
  const win = c.device === "windows", guide = "https://github.com/hwdsl2/setup-ipsec-vpn/blob/master/docs/ikev2-howto.md#configure-ikev2-vpn-clients";
  const steps = handoff ? [
    "If " + c.name + " is nearby, tap Share and send the file with AirDrop. Do not open it on this phone: it holds that computer’s key.",
    "If " + c.name + " is on the home Wi-Fi, open the link below on that computer, or open this page there and download the file.",
    ...STEPS[c.device]
  ] : STEPS[c.device];
  dialog({
    title: "Set Up " + c.name, body: [h("ol.steps", null, steps.map(t => h("li", null, t))), c.device !== "mac" && h("p.hint", null, "Server: ", h("strong", null, data.server), ". ", h("a.link", { href: guide, target: "_blank", rel: "noreferrer" }, win ? "Step-by-step guide for Windows" : "Step-by-step guide for Linux")), handoff && setupLink(c)],
    actions: close => [h("button.ui-button.secondary", { type: "button", onclick: close }, "Close"), handoff
      ? h("button.ui-button.primary", { type: "button", onclick: e => busy(e.currentTarget, () => giveFile(href)) }, icon("share"), "Share")
      : h("a.ui-button.primary", { href, download: "" }, icon("download"), "Download")]
  });
}

/* ---------- backup ---------- */
const readFile = f => new Promise((res, rej) => { const r = new FileReader(); r.onload = () => res(r.result.slice(r.result.indexOf(",") + 1)); r.onerror = () => rej(new Error("The file could not be read.")); r.readAsDataURL(f); });
function backupDialog() {
  const pw = input("password", { autocomplete: "current-password" }), ask = field("bk-pw", "Your Password", pw), hint = h("p.hint");
  const open = toggle("Unencrypted", false, () => paint());
  const go = h("button.ui-button.primary", { type: "submit", form: "backup" }, icon("download"), "Download");
  const form = h("form", { id: "backup" }, h("p.gap", null, "One file with everything: clients, keys, settings and history."),
    data.backupOld && h("p.gap.small", null, "Your password has changed since your last backup. Download a new one, so that a new server opens it with your new password."),
    h("div.opt", null, h("div.opt-line", null, h("span", null, "Unencrypted"), open), hint), ask);
  function paint() {
    hint.className = open.on ? "hint warn" : "hint";
    hint.textContent = open.on ? "Anyone who gets this file can use your VPN. Enter your password to allow it." : "Off: the file opens only with your admin password.";
    ask.hidden = !open.on && data.backupReady; pw.required = !ask.hidden;
    if (!open.on && !data.backupReady) hint.textContent += " Enter it once to set this up.";
  }
  paint();
  const d = dialog({
    title: "Backup", actions: close => [cancelBtn(close), go],
    body: [form, h("p.hint.split", null, data.backupAt ? "Last backup: " + ago(data.backupAt) + "." : "No backup yet.", h("button.text-btn", { type: "button", onclick: () => { d.close(); restoreDialog(); } }, "Restore a backup"))]
  });
  form.onsubmit = async e => {
    e.preventDefault();
    if (await busy(go, async () => {
      const r = await fetch("api/backup", { method: "POST", headers: { "Content-Type": "application/json", "X-Requested-With": "vpn" }, body: JSON.stringify({ unencrypted: open.on, password: ask.hidden ? "" : pw.value }) }).catch(() => { throw new Error("The server did not answer. Check your connection."); });
      if (!r.ok) throw new Error((await r.json().catch(() => ({}))).error || "Something went wrong.");
      const u = URL.createObjectURL(await r.blob()), day = new Date(Date.now() - new Date().getTimezoneOffset() * 60000).toISOString().slice(0, 10);
      h("a", { href: u, download: `ikev2-easy-${day}${open.on ? "-unencrypted.tar.gz" : ".backup"}` }).click(); setTimeout(() => URL.revokeObjectURL(u), 30000);
    })) { d.close(); toast("Backup downloaded. Keep it somewhere other than the server."); load(); }
  };
  go.focus();
}
function restoreDialog() {
  const fresh = session.needsSetup, file = h("input.ui-input", { type: "file", required: true });
  const askCode = fresh && session.needsCode && !setupCode, codeIn = input("text", { autocomplete: "off", required: askCode });
  const pw = input("password", { autocomplete: fresh ? "off" : "current-password", required: true }), own = input("password", { autocomplete: "off" });
  const ask = field("rs-pw", fresh ? "Password" : "Your Password", pw, fresh ? "The admin password from the day of the backup." : "The one you sign in with now."), askOwn = field("rs-own", "Password of This File", own, "The admin password from the day it was made, on the server that made it."); askOwn.hidden = true;
  // On a new installation an unencrypted file needs no password at all
  file.onchange = async () => { const b = file.files[0] && new Uint8Array(await file.files[0].slice(0, 2).arrayBuffer()); askOwn.hidden = true; own.required = false; own.value = ""; ask.hidden = fresh && !!b && b[0] === 0x1f && b[1] === 0x8b; pw.required = !ask.hidden; };
  const go = h("button.ui-button", { class: "ui-button " + (fresh ? "primary" : "danger"), type: "submit", form: "restore" }, "Restore");
  const form = h("form", { id: "restore" }, !fresh && h("p.gap", null, "This replaces all clients, settings and history with those in the backup. Clients deleted since then come back; clients added since then are removed. Your sign-in stays the same."),
    askCode && field("rs-code", "Setup Code", codeIn, CODE_HINT), field("rs-file", "Backup File", file), ask, askOwn);
  const d = dialog({ title: "Restore a Backup", body: form, actions: close => [cancelBtn(close), go] });
  form.onsubmit = async e => {
    e.preventDefault();
    if (await busy(go, async () => {
      if (file.files[0].size > 32 * 1048576) throw new Error("This is not an ikev2-easy backup.");
      try { await api("restore", { file: await readFile(file.files[0]), password: pw.value, filePassword: own.value, code: setupCode || codeIn.value }); }
      catch (x) { if (x.status === 409) { askOwn.hidden = false; own.required = true; own.focus(); } throw x; }
    })) {
      d.close(); data = null; today = null; history.replaceState(null, "", "#/"); session = await api("session"); route(); toast(fresh ? "Backup restored. Sign in with the account from the backup." : "Backup restored");
    }
  };
}

function qrDialog(c) {
  // The code holds this page's own address, and "localhost" means something else on a phone
  if (/^(localhost|127\.|\[::1\])/.test(location.hostname)) {
    if (shareOut(c)) holdFile(`api/clients/${c.id}/configuration`).catch(() => {});
    return dialog({
    title: "Set Up " + c.name, body: [h("p.gap", null, "A phone cannot open this page under the address “" + location.hostname + "”, so there is no QR code. Download the file and send it to the device privately, for example with AirDrop or a cable: it holds the device’s key.")],
    actions: close => [h("button.ui-button.secondary", { type: "button", onclick: close }, "Close"), shareOut(c)
      ? h("button.ui-button.primary", { type: "button", onclick: e => busy(e.currentTarget, () => giveFile(`api/clients/${c.id}/configuration`)) }, icon("share"), "Share")
      : h("a.ui-button.primary", { href: `api/clients/${c.id}/configuration`, download: "" }, icon("download"), "Download")]
    });
  }
  const box = h("div.qr", null, icon("loader", "spin s20")), time = h("span.qr-time", null, "");
  let timer, svg = null, svgText = "";
  const png = () => new Promise((res, rej) => {
    const img = new Image();
    img.onload = () => { const k = document.createElement("canvas"); k.width = k.height = 1000; const x = k.getContext("2d"); x.fillStyle = "#fff"; x.fillRect(0, 0, 1000, 1000); x.imageSmoothingEnabled = false; x.drawImage(img, 0, 0, 1000, 1000); k.toBlob(b => b ? res(b) : rej(new Error("The picture could not be made.")), "image/png"); };
    img.onerror = () => rej(new Error("The picture could not be made."));
    img.src = "data:image/svg+xml," + encodeURIComponent(svgText);
  });
  const dl = h("button.ui-button.secondary", { type: "button", title: "Download PNG", disabled: true, onclick: async () => { try { const u = URL.createObjectURL(await png()); h("a", { href: u, download: c.identity + "-qr.png" }).click(); setTimeout(() => URL.revokeObjectURL(u), 5000); } catch (e) { toast(e.message, true); } } }, icon("download", "s20"), "PNG");
  const d = dialog({
    title: "Show QR Code",
    body: [box, h("p.qr-note", null, "Scan it with the camera of ", h("strong", null, c.name), " on your home Wi-Fi to add the VPN “" + c.vpnName + "”. Valid for ", time, "."),
      h("p.hint", null, { apple: "Then open Settings → Profile Downloaded → Install.", android: "Install the strongSwan app first, then open the file with it." }[c.device && DEVICES[c.device].file] || "iPhone: then Settings → Profile Downloaded → Install. Android: install the strongSwan app first.")],
    actions: close => [dl, h("button.ui-button.secondary", { type: "button", onclick: close }, "Close")], onclose: () => clearInterval(timer)
  });
  api("clients/" + c.id + "/qrcode", {}).then(r => {
    svgText = r.svg;
    svg = new DOMParser().parseFromString(r.svg, "image/svg+xml").documentElement;
    box.replaceChildren(document.importNode(svg, true)); dl.disabled = false;
    const tick = () => { const s = Math.max(0, Math.round(r.expires - Date.now() / 1000)); time.textContent = Math.floor(s / 60) + ":" + String(s % 60).padStart(2, "0"); if (!s) { clearInterval(timer); dl.disabled = true; box.replaceChildren(h("button.ui-button.primary", { type: "button", onclick: () => { d.close(); qrDialog(c); } }, "Create a new code")); } };
    tick(); timer = setInterval(tick, 1000);
  }).catch(e => { d.close(); toast(e.message, true); });
}
const downloads = c => [["Apple (iPhone, iPad, Mac)", "apple"], ["Android (strongSwan)", "android"], ["Windows or Linux (.p12)", "windows"]].filter(([, os]) => !c.device || !DEVICES[c.device].file || DEVICES[c.device].file === os)
  .map(([label, os]) => {
    const href = `api/clients/${c.id}/configuration?os=${os}`, ic = shareOut(c) ? "share" : "download";
    return c.vpnName ? (shareOut(c) ? { label, icon: ic, href, run: () => giveFile(href) } : { label, icon: ic, href, download: "" })
      : { label, icon: ic, run: () => named(c, () => takeFile(c, href)) };
  });
const warmFiles = (c, items) => { if (shareOut(c)) items.forEach(f => f.href && holdFile(f.href).catch(() => {})); return items; };
const deleteDialog = (c, after) => confirmDialog({
  title: "Delete Client", label: "Delete Client", done: "Client deleted",
  text: ["Are you sure you want to delete ", h("strong", null, c.name), "? This action cannot be undone."],
  work: async () => { await api("clients/" + c.id, {}, "DELETE"); await load(); after && after(); }
});

/* ---------- pictures ----------
   Drawn here, one per kind of device, and shown as images so that nothing in them can clash with the page. */
const ART = (() => {
  const wave = (a, b, c, d) => `<linearGradient id="g" x1="0" y1="0" x2=".6" y2="1"><stop offset="0" stop-color="${a}"/><stop offset="1" stop-color="${b}"/></linearGradient><linearGradient id="h" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="${c}"/><stop offset="1" stop-color="${d}"/></linearGradient>`;
  const dusk = wave("#4a5a70", "#131a26", "#8d6b4b", "#f6e6cf"), sea = wave("#2f8f86", "#0d2b33", "#1c6d74", "#c9f2d8"), sky = wave("#2c6fd6", "#0b1d4d", "#2a7be8", "#bfe1ff"), plum = wave("#6a5a9a", "#1c1533", "#a2559b", "#ffd2c2");
  const body = `<linearGradient id="m" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#8b9098"/><stop offset=".5" stop-color="#3a3d43"/><stop offset="1" stop-color="#1b1d21"/></linearGradient><linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#eef0f2"/><stop offset="1" stop-color="#a9afb6"/></linearGradient>`;
  const paper = `<rect width="100" height="100" fill="url(#g)"/><path d="M-5 78C22 46 48 92 105 22V50C62 104 34 66-5 104Z" fill="url(#h)"/><path d="M-5 60C24 34 52 70 105 2V14C58 78 30 48-5 72Z" fill="url(#h)" opacity=".45"/><path d="M-5 104C34 70 60 106 105 60V105H-5Z" fill="#000" opacity=".28"/>`;
  const screen = (x, y, w, h, r, over = "") => `<clipPath id="c"><rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}"/></clipPath><g clip-path="url(#c)"><svg x="${x}" y="${y}" width="${w}" height="${h}" viewBox="0 0 100 100" preserveAspectRatio="none">${paper}</svg>${over}</g>`;
  const slab = (x, y, w, h, r, edge = 1.3) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="url(#m)"/><rect x="${x + .5}" y="${y + .5}" width="${w - 1}" height="${h - 1}" rx="${r - .5}" fill="#08090b"/>` + screen(x + edge, y + edge, w - 2 * edge, h - 2 * edge, r - edge);
  // With a Home button: straight screen corners, and a wider edge above and below
  const button = (x, y, w, h, r, edge) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="url(#m)"/><rect x="${x + .5}" y="${y + .5}" width="${w - 1}" height="${h - 1}" rx="${r - .5}" fill="#08090b"/>` + screen(x + 1.3, y + edge, w - 2.6, h - 2 * edge, .3) + `<circle cx="${x + w / 2}" cy="${y + h - edge / 2 - .1}" r="${edge * .32}" fill="#141519" stroke="#6d7178" stroke-width=".4"/>`;
  const lid = (edge = 1.2) => slab(14, 17, 36, 24, 2.6, edge), deck = (a = "url(#s)") => `<path d="M8 41.5H56V42.6A2.6 2.6 0 0 1 53.4 45.2H10.6A2.6 2.6 0 0 1 8 42.6Z" fill="${a}"/><path d="M28 41.5H36V42A1 1 0 0 1 35 43H29A1 1 0 0 1 28 42Z" fill="#000" opacity=".22"/>`;
  const stand = `<path d="M28.5 43H35.5L36.5 50H27.5Z" fill="#7f858c"/><rect x="22" y="49.5" width="20" height="2" rx="1" fill="url(#s)"/>`;
  return {
    iphone: dusk + body + slab(22, 11, 20, 42, 5.4, 1.2) + `<rect x="28.8" y="13.6" width="6.4" height="1.9" rx=".95" fill="#050506"/>`,
    ipad: dusk + body + slab(16, 12, 32, 41, 4, 2.2),
    "iphone-home": dusk + body + button(22, 11.5, 20, 41, 3.8, 5.2) + `<rect x="29.7" y="13.8" width="4.6" height=".8" rx=".4" fill="#3b3e44"/>`,
    "ipad-home": dusk + body + button(17, 12.5, 30, 40, 3, 4) + `<circle cx="32" cy="14.5" r=".5" fill="#3b3e44"/>`,
    android: sea + body + slab(22, 11, 20, 42, 3.8, 1.2) + `<circle cx="32" cy="14.7" r="1" fill="#050506"/>`,
    tablet: sea + body + slab(9, 17, 46, 30, 3.6, 2) + `<circle cx="32" cy="18" r=".5" fill="#333"/>`,
    mac: dusk + body + lid() + `<path d="M29.5 18.2H34.5V19A.7.7 0 0 1 33.8 19.7H30.2A.7.7 0 0 1 29.5 19Z" fill="#08090b"/>` + deck(),
    windows: sky + body + slab(10, 14, 44, 28.5, 2.2, 1.3) + stand,
    linux: plum + body + slab(10, 14, 44, 28.5, 2.2, 1.3) + `<rect x="17" y="20" width="22" height="14" rx="1.6" fill="#0d0b16" opacity=".88"/><path d="M20 24.5 22.6 26.8 20 29.1M24.5 29.6H29" fill="none" stroke="#b9f3c5" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/>` + stand,
    other: dusk + body + `<g transform="translate(-4 -1)">${lid()}${deck()}</g><g transform="translate(20.5 13) scale(.72)"><rect x="21" y="10" width="22" height="44" rx="6" fill="#f3f4f5"/>${slab(22, 11, 20, 42, 5.4, 1.2).replaceAll("#c)", "#d)").replace('id="c"', 'id="d"')}</g>`
  };
})();
const artCache = {};
const art = kind => artCache[kind] || (artCache[kind] = "data:image/svg+xml," + encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="${/^(iphone|ipad|android)/.test(kind) ? "6 6 52 52" : "0 0 64 64"}">${ART[kind]}</svg>`));
/* Shows a photo, a drawing or, failing both, initials. */
function face(el, src, name) {
  if (el.dataset.src === (src || name)) return;
  el.dataset.src = src || name;
  el.classList.toggle("pic", !!src); el.classList.toggle("photo", !!src && !src.startsWith("data:"));
  el.replaceChildren(src ? h("img", { src, alt: "", draggable: "false" }) : initials(name));
}
const photoUrl = (id, avatar) => `api/avatar/${id}?v=${avatar.slice(6)}`;
const clientPicture = c => { const a = c.avatar || ""; if (a.startsWith("photo:")) return photoUrl(c.id, a); const kind = a.startsWith("art:") ? a.slice(4) : c.device || guess(c.name); return kind ? art(kind) : ""; };
const personUrl = name => "api/people/" + name;
const myPicture = () => { const a = session.user.avatar || ""; return a.startsWith("photo:") ? photoUrl("me", a) : a.startsWith("person:") ? personUrl(a.slice(7)) : ""; };
/* Square, small and without the camera's data: the server only ever gets this copy. */
async function shrink(file) {
  let img; try { img = await createImageBitmap(file, { imageOrientation: "from-image" }); } catch { throw new Error("This picture cannot be read. Use a JPEG or PNG."); }
  const k = document.createElement("canvas"), n = 256, side = Math.min(img.width, img.height); k.width = k.height = n;
  const x = k.getContext("2d"); x.fillStyle = "#fff"; x.fillRect(0, 0, n, n); x.imageSmoothingQuality = "high";
  x.drawImage(img, (img.width - side) / 2, (img.height - side) / 2, side, side, 0, 0, n, n);
  return k.toDataURL("image/jpeg", .86).split(",")[1];
}
/* choices = [{ src, label, value }]; key = what the value is called when it is sent */
function pictureDialog({ title, path, current, fallback, fallbackName, key, choices, done }) {
  const pick = h("input", { type: "file", accept: "image/*", hidden: true });
  const tile = (src, label, body, on) => { const a = h("span.avatar"); face(a, src, fallbackName); return h("button.pick", { type: "button", title: label, "aria-label": label, "aria-pressed": String(on), onclick: e => { const b = e.currentTarget; if (!b.disabled) { b.disabled = true; api(path, body()).then(async r => { d.close(); await done(r); }).catch(x => { b.disabled = false; toast(x.message, true); }); } } }, a); };
  const up = h("button.ui-button.primary", { type: "button", onclick: () => pick.click() }, icon("image"), "Upload");
  const d = dialog({
    title, body: [h("div.picks", null, tile(fallback, "Default", () => ({ [key]: "" }), !current || choices.some(c => current === key + ":" + c.value && c.src === fallback)), choices.filter(c => c.src !== fallback).map(c => tile(c.src, c.label, () => ({ [key]: c.value }), current === key + ":" + c.value))), pick],
    actions: close => [cancelBtn(close), up]
  });
  pick.onchange = async () => { const f = pick.files[0]; pick.value = ""; if (f) await busy(up, async () => { const r = await api(path, { photo: await shrink(f) }); d.close(); await done(r); }); };
  return d;
}

/* ---------- where a connection comes from ---------- */
const REGIONS = (() => { try { return new Intl.DisplayNames(["en"], { type: "region" }); } catch { return null; } })();
const country = w => { try { return REGIONS ? REGIONS.of(w.country) : w.country; } catch { return w.country; } };
const place = w => !w ? "" : w.local ? "Local network" : [...new Set([w.city, w.region, w.country && country(w)].filter(Boolean))].join(", ");
const network = w => w && w.net ? w.net + (w.asn ? " (AS" + w.asn + ")" : "") : "";
const flag = w => w && w.country ? h("span.flag", { role: "img", "aria-label": country(w), title: [place(w), w.net].filter(Boolean).join(" · ") }, String.fromCodePoint(...[...w.country].map(l => 0x1F1A5 + l.charCodeAt(0)))) : null;
const placeLine = w => h("span.place", null, flag(w), place(w) || "Unknown");
const credit = () => { const p = $("geo-credit"); if (p) p.hidden = !(data && data.geo.ready); };
function geoDialog() {
  const box = h("div", { "aria-live": "polite" }), act = h("button.ui-button.primary", { type: "button" });
  let poll, was = data.geo.ready;
  const size = n => Math.round(n / 1048576) + " MB";
  const paint = () => {
    const g = data.geo;
    act.textContent = g.on ? "Turn Off" : "Turn On"; act.className = "ui-button " + (g.on ? "secondary" : "primary");
    box.replaceChildren(g.error && !g.busy ? h("p.hint.warn", null, g.error) : g.busy ? h("p.hint", null, icon("loader", "spin s14"), " Downloading… " + size(g.got) + (g.size ? " of " + size(g.size) : "")) : g.ready ? h("p.hint", null, "On. Database of " + new Date(g.month + "-15").toLocaleDateString("en", { month: "long", year: "numeric" }) + ".") : "");
  };
  const step = async () => { await load(); if (!data) return; paint(); if (data.geo.ready && !was) { was = true; toast("Locations are on"); d.close(); route(); } };
  act.onclick = () => busy(act, async () => { const on = !data.geo.on; await api("geo", { on }); was = false; await load(); if (!on) { d.close(); toast("Locations are off"); route(); } }).then(() => d.isConnected && paint());
  const d = dialog({
    title: "Locations", onclose: () => clearInterval(poll),
    body: [h("p.gap", null, "Shows the country, city and network operator each device connects from."),
      h("p.gap", null, "Addresses are looked up on your own server and never sent to anyone. For that, the server downloads a free database from ", h("a.link", { href: "https://db-ip.com", target: "_blank", rel: "noreferrer" }, "DB-IP"), " (about 65 MB) and renews it every month."),
      h("p.hint", null, "A location is an estimate. Mobile networks often show another city."), box],
    actions: close => [h("button.ui-button.secondary", { type: "button", onclick: close }, "Close"), act]
  });
  paint(); poll = setInterval(step, 1500);
}

/* ---------- app frame ---------- */
let session = { user: null, needsSetup: false, title: "ikev2-easy" };
let data = null, timer = null, view = null, problem = false;
let showCharts = pref.get("charts") !== "0";

/* The name as a wordmark: what follows its last hyphen or space is the easy part */
function wordmark(title) {
  const [, a, dash, b] = title.match(/^(.+)([-\s])([^-\s]+)$/) || [, title, "", ""];
  return h("span.logo-text", { "aria-hidden": "true" }, h("b", null, a), b && [h("i.dash", null, dash === "-" ? "-" : "\u00a0"), h("i", null, b)]);
}
const HOME = "https://github.com/suntan6z/ikev2-easy";
function footer() {
  const link = (href, t, props) => h("a", { href, target: "_blank", rel: "noreferrer", ...props }, t, icon("out", "s12"));
  return h("footer", null,
    h("div", null, h("b", null, "ikev2-easy"), session.version && h("span.version", null, "v" + session.version), h("span", null, "© 2026 Lorenzo Loconsole")),
    h("nav", { "aria-label": "About this software" }, link("https://db-ip.com", "IP Geolocation by DB-IP", { id: "geo-credit", hidden: true }), link(HOME + "#readme", "Documentation"),
      h("a", { href: "https://www.gnu.org/licenses/agpl-3.0.html", target: "_blank", rel: "noreferrer license" }, "AGPL-3.0-only"), h("button", { type: "button", onclick: aboutDialog }, "About")));
}
function frame(main) {
  const right = h("div.header-right", null, themeButton()), bg = h("div.glass-bg");
  if (session.user) {
    const u = session.user, mini = h("span.mini.avatar"); face(mini, myPicture(), u.name);
    const b = h("button.header-control.user-btn", { type: "button", "aria-label": "Account" }, mini);
    right.append(menu(b, () => [h("div.who-label", null, h("b", null, u.name), "@" + u.username), { label: "Clients", href: "#/" }, { label: "Statistics", href: "#/stats" }, { label: "Account", href: "#/me" },
      { label: "Backup", href: null, run: backupDialog }, ...(data ? [{ label: "Locations", run: geoDialog }] : []), { label: "Set-Up Guide", run: guideDialog }, { label: "About", run: aboutDialog },
      // Only where there is one to see: the list, once a client has used the VPN
      ...(view && data && data.clients.some(c => c.tx || c.rx) ? [{ label: showCharts ? "Hide Live Charts" : "Show Live Charts", run: () => { showCharts = !showCharts; pref.set("charts", showCharts ? "1" : "0"); drawCharts(); } }] : []), h("hr"),
      { label: "Logout", icon: "logout", red: true, run: async () => { try { await api("logout", {}); } catch { /* signed out already */ } session.user = null; data = null; history.replaceState(null, "", "#/"); route(); } }]));
  }
  $("app").replaceChildren(h("header", null, bg, h("a.logo", { href: "#/", "aria-label": session.title }, wordmark(session.title)), right), main, footer());
  credit(); lens(bg);
}

/* ---------- sign in ---------- */
function pwFields(prefix, label) {
  const a = input("password", { autocomplete: "new-password", minlength: "12", required: true }), b = input("password", { autocomplete: "new-password", required: true });
  return { a, b, nodes: [field(prefix + "1", label, a, "At least 12 characters."), field(prefix + "2", "Confirm Password", b)] };
}
/* The installer prints a link that ends in #setup=<code>, so that only its reader can create the account */
const CODE_HINT = "The installer showed it. It is also in the file .env, as SETUP_CODE.";
let setupCode = "";
{
  const m = /^#setup=([\w-]+)$/.exec(location.hash);
  if (m) { setupCode = m[1]; history.replaceState(null, "", "#/"); }
}
function setupView() {
  const user = input("text", { autocomplete: "username", required: true }), pw = pwFields("pw", "Password"), go = h("button.ui-button.primary.wide", null, "Create Account");
  const askCode = session.needsCode && !setupCode, code = input("text", { autocomplete: "off", required: askCode });
  const form = h("form", { onsubmit: async e => {
    e.preventDefault();
    await busy(go, async () => {
      let r; try { r = await api("setup", { username: user.value, password: pw.a.value, confirmPassword: pw.b.value, code: setupCode || code.value }); }
      catch (x) { if (x.status === 403 && setupCode) { setupCode = ""; setupView(); } throw x; }
      session.user = r.user; session.needsSetup = false; setupCode = ""; route(); if (r.guide) guideDialog();
    });
  } }, askCode && field("sc", "Setup Code", code, CODE_HINT), field("su", "Username", user), pw.nodes, go);
  frame(h("main.center", null, h("div.surface.panel", null, h("h1", null, "Welcome"), h("p.lead", null, "Create the admin account for this page."), form, h("button.text-btn.restore", { type: "button", onclick: restoreDialog }, "Restore from a backup"))));
  (askCode ? code : user).focus();
}

/* ---------- first steps and about ---------- */
async function guideDialog() {
  let g; try { g = await api("guide"); } catch (e) { return toast(e.message, true); }
  const b = t => h("strong", null, t), isIp = /^[\d.]+$/.test(g.server);
  const d = dialog({
    title: "Set-Up Guide",
    body: h("ol.steps", null,
      h("li", null, b("Open your router. "), "Forward the UDP ports ", b("500"), " and ", b("4500"), " to ", g.lan ? b(g.lan) : "this server", ". A cloud server has no router: open the two ports in its firewall instead."),
      h("li", null, b("Check the address. "), ...(isIp ? ["Devices connect to ", b(g.server), ". It has to be your public address, and it must not change."] : g.address ? ["Devices connect to ", b(g.server), ", which now leads to ", b(g.address), ". That has to be your public address. If yours changes from time to time, use dynamic DNS."] : [b(g.server), " does not lead anywhere yet. Create a DNS record for it that points to your public address."])),
      h("li", null, b("Add a device. "), "Choose New Client, then scan the code with the phone, or open the downloaded file on a computer. From a phone, share a Mac or PC file with AirDrop, or open its short-lived link on that computer while it is on the home Wi-Fi."),
      h("li", null, b("Try it from outside. "), "Switch the phone to mobile data and turn the VPN on. It shows here as Online.")),
    actions: close => [h("button.ui-button.secondary", { type: "button", onclick: close }, "Close"), h("button.ui-button.primary", { type: "button", onclick: () => { d.close(); location.hash = "#/"; (async () => { if (!data) await load(); createDialog(); })(); } }, icon("plus"), "New Client")]
  });
}
function aboutDialog() {
  const link = (href, t) => h("a.link", { href, target: "_blank", rel: "noreferrer" }, t);
  dialog({
    title: "ikev2-easy " + (session.version || ""),
    body: [h("p.gap", null, "Free software under the ", link("https://www.gnu.org/licenses/agpl-3.0.html", "GNU AGPL 3.0"), ", without any warranty. You may use, change and share it under the same terms."),
      h("p.gap", null, "The page is modelled on ", link("https://github.com/wg-easy/wg-easy", "wg-easy"), ". The VPN is ", link("https://libreswan.org", "Libreswan"), ", set up by ", link("https://github.com/hwdsl2/setup-ipsec-vpn", "hwdsl2’s IPsec VPN"), ". Icons by ", link("https://lucide.dev", "Lucide"), ", profile pictures from ", link("https://github.com/microsoft/fluentui-emoji", "Fluent Emoji"), ". Locations, when turned on, by ", link("https://db-ip.com", "DB-IP"), "."),
      h("p.hint", null, "An independent project, not affiliated with any of these, nor with Apple, Google or Microsoft.")],
    actions: close => [h("button.ui-button.secondary", { type: "button", onclick: close }, "Close"), h("a.ui-button.primary", { href: "source.tar.gz", download: "" }, icon("download"), "Source Code")]
  });
}
function loginView() {
  const user = input("text", { autocomplete: "username", placeholder: "Username", required: true }), pw = input("password", { autocomplete: "current-password", placeholder: "Password", required: true });
  const code = input("text", { inputmode: "numeric", autocomplete: "one-time-code", maxlength: "7" }), codeField = field("code", "TOTP Code", code); codeField.hidden = true;
  const rem = h("button.switch", { type: "button", role: "switch", "aria-checked": "false", "aria-label": "Remember me", onclick: () => rem.setAttribute("aria-checked", String(rem.ariaChecked !== "true")) });
  const go = h("button.ui-button.primary.wide", null, "Sign In");
  const form = h("form", {
    onsubmit: async e => {
      e.preventDefault();
      await busy(go, async () => {
        const r = await api("login", { username: user.value, password: pw.value, code: code.value, remember: rem.getAttribute("aria-checked") === "true" });
        if (r.totpRequired) { codeField.hidden = false; code.focus(); return; }
        session.user = r.user; route();
      });
    }
  }, field("lu", "Username", user), field("lp", "Password", pw), codeField, h("div.remember", { title: "Stay logged after closing the browser" }, rem, h("span", null, "Remember me")), go);
  frame(h("main.center", null, h("div.surface.panel", null, h("h1", null, "Sign In"), form)));
  user.focus();
}

/* ---------- client list ---------- */
const SORT = { "name:asc": "Name: A–Z", "name:desc": "Name: Z–A", "createdAt:desc": "Newest first", "createdAt:asc": "Oldest first", "address:asc": "IPv4 address: low to high", "address:desc": "IPv4 address: high to low", "expiresAt:asc": "Expiry: soonest first", "expiresAt:desc": "Expiry: latest first" };
const STATUS = { all: "All statuses", enabled: "Enabled", disabled: "Disabled", online: "Online", offline: "Offline" };
const EXPIRY = { all: "Any expiry", permanent: "Never expires", expiring: "Expires in 7 days", expired: "Expired" };
const q = { text: "", status: "all", expiry: "all", sort: pref.get("sort") in SORT ? pref.get("sort") : "name:asc" };
let searching = false;
const chosen = new Set(), cards = new Map(), hist = {}, POINTS = 50;

function select(id, label, options, key, cls = "") {
  const s = h("select.ui-input", { id }, Object.entries(options).map(([v, t]) => h("option", { value: v }, t)));
  s.value = q[key];
  s.onchange = () => { q[key] = s.value; if (key === "sort") pref.set("sort", s.value); renderList(); };
  return h("div.filter", { class: "filter " + cls }, h("label", { for: id }, label), s);
}
function listView() {
  cards.clear();
  const s = input("search", { id: "q", placeholder: "Search by name, device or address", "aria-label": "Search by name, device or address" }); s.value = q.text;
  // A small round button next to the figures; opened, it takes their place and shows the filters
  const opener = h("button.find-open", { type: "button", title: "Search and filter", "aria-label": "Search and filter", onclick: () => openSearch(true) }, icon("search"));
  const closer = h("button.icon-button.find-close", { type: "button", title: "Close search", "aria-label": "Close search", onclick: () => openSearch(false) }, icon("x"));
  s.oninput = () => { q.text = s.value; renderList(); };
  s.onkeydown = e => { if (e.key === "Escape") { e.preventDefault(); openSearch(false); } };
  function openSearch(on) {
    searching = on;
    if (!on) { s.value = q.text = ""; for (const [k, sel] of [["status", "f-status"], ["expiry", "f-exp"]]) { q[k] = "all"; $(sel).value = "all"; } renderList(); }
    paintSearch(); (on ? s : opener).focus();
  }
  const paintSearch = () => { view.top.classList.toggle("open", searching); view.filters.inert = !searching; s.inert = closer.inert = !searching; opener.inert = searching; view.sum.inert = searching; };
  const cell = (l, t) => { const b = h("b", null, "–"); return [b, h("span.tile-cell", { title: t }, h("span", null, l), b)]; }, [onl, c1] = cell("Online"), [dwn, c2] = cell([icon("down", "s12 dl-ink"), "Today"], "Download today"), [upl, c3] = cell([icon("up", "s12 ul-ink"), "Today"], "Upload today");
  view = {
    onl, dwn, upl, sum: h("a.surface.summary", { href: "#/stats", hidden: true, "aria-label": "Statistics", title: "Statistics" }, c1, c2, c3, icon("chevron", "go")),
    note: h("div.surface.note", { hidden: true, role: "status" }, icon("alert", "warn"), h("span", null, h("b", null, "Restart the VPN to finish restoring. "), "On your server, restart the VPN’s container, or the service ipsec if it runs without Docker.")),
    total: h("span", null, ""), filters: h("div.filters-wrap", null, h("div.filters", null, select("f-status", "Status", STATUS, "status"), select("f-exp", "Expiry", EXPIRY, "expiry", "exp"), select("f-sort", "Sort by", SORT, "sort", "sort"))), list: h("div.list"), refresh: h("span.refresh"), bulkBar: h("div.bulk", { hidden: true }),
    clear: h("button.text-btn.red", { type: "button", hidden: true, onclick: () => { Object.assign(q, { text: "", status: "all", expiry: "all" }); searching = false; listView(); } }, icon("x", "s14"), "Clear filters")
  };
  view.find = h("div.surface.find", null, opener, s, closer); view.top = h("div.topline", null, view.sum, view.find); paintSearch();
  frame(h("main.page-container", null,
    h("div.page-head", null, h("div", null, h("h1.page-title", null, "Clients"), h("p.page-desc", null, view.refresh, view.total, view.clear)),
      h("button.ui-button.primary", { type: "button", onclick: createDialog }, icon("plus"), "New Client")),
    view.note, view.top, view.filters, view.bulkBar, view.list));
  renderList(); loadToday();
}
const finds = c => { const d = DEVICES[c.device || guess(c.name)]; return [c.name, c.identity, c.address, c.endpoint, c.vpnName, place(c.where), c.where && c.where.net, d && d.name + " " + d.words].join(" ").toLowerCase(); };
const ipNum = a => a ? a.split(".").reduce((n, p) => n * 256 + +p, 0) : Infinity;
function visible() {
  const now = Date.now() / 1000, t = q.text.trim().toLowerCase();
  const out = data.clients.filter(c =>
    (!t || t.split(/\s+/).every(w => finds(c).includes(w))) &&
    (q.status === "all" || { enabled: c.enabled, disabled: !c.enabled, online: c.online, offline: !c.online }[q.status]) &&
    (q.expiry === "all" || { permanent: !c.expiresAt, expiring: c.expiresAt > now && c.expiresAt < now + 7 * 86400, expired: !!c.expiresAt && c.expiresAt <= now }[q.expiry]));
  const [k, dir] = q.sort.split(":"), sign = dir === "asc" ? 1 : -1;
  return out.sort((a, b) => {
    if (k === "name") return sign * a.name.localeCompare(b.name, undefined, { numeric: true });
    const v = c => k === "address" ? ipNum(c.address) : k === "expiresAt" ? c.expiresAt || Infinity : c[k];
    const x = v(a), y = v(b);
    return (x === y ? 0 : x === Infinity ? 1 : y === Infinity ? -1 : sign * (x - y)) || a.name.localeCompare(b.name);
  });
}
function makeCard(id) {
  const e = {}, cur = () => data.clients.find(c => c.id === id);
  e.avatar = h("span.avatar"); e.presence = h("span.presence");
  e.pick = h("button.avatar-wrap", { type: "button", onclick: () => { chosen.has(id) ? chosen.delete(id) : chosen.add(id); renderList(); } }, e.avatar, h("span.tick", null, icon("check", "s20")), e.presence);
  e.name = h("a.name", { href: "#/clients/" + id }); e.status = h("span.status");
  e.addr = h("div.addr"); e.seen = h("div.seen");
  const tr = (label, ic, cls) => { const r = h("span"), t = h("span.tot"); return { r, t, el: h("div", null, h("span.eyebrow", null, label), h("span.rate", null, icon(ic, "s12 " + cls), r), t) }; };
  e.tx = tr("Download", "down", "dl-ink"); e.rx = tr("Upload", "up", "ul-ink"); e.charts = h("div.charts", { "aria-hidden": "true" });
  e.transfer = h("div.transfer", null, h("div.traffic", null, e.tx.el, e.rx.el), e.charts);
  e.sw = h("button.switch", {
    type: "button", role: "switch", onclick: async () => {
      const on = !cur().enabled;
      e.busy = true; e.sw.disabled = true; e.sw.setAttribute("aria-checked", String(on));
      try { await api("clients/" + id, { enabled: on }); } catch (x) { toast(x.message, true); }
      e.busy = false; e.sw.disabled = false; await load();
    }
  });
  const ib = (title, ic, run) => h("button.icon-button", { type: "button", title, "aria-label": title, onclick: run }, icon(ic));
  e.qr = ib("Show QR Code", "qr", () => named(cur(), () => install(cur())));
  e.otlBtn = ib("Generate short one time link", "link", () => named(cur(), async () => { try { await api("clients/" + id + "/link", {}); await load(); } catch (x) { toast(x.message, true); } }));
  e.otlA = h("a", { target: "_blank", rel: "noreferrer" }); e.otl = h("div.otl", { hidden: true }, icon("link", "accent"), e.otlA);
  e.root = h("article.surface.card", null, h("div.grid", null,
    h("div.left", null, e.pick, h("div.who", null, h("div.name-row", null, e.name, e.status), e.addr, e.seen)),
    e.transfer,
    h("div.controls", null, h("div.enable", null, e.sw), h("div.btns", null, h("a.icon-button", { href: "#/clients/" + id, title: "Edit", "aria-label": "Edit" }, icon("edit")), e.qr,
      menu(ib("Download Configuration", "download"), () => warmFiles(cur(), downloads(cur()))), e.otlBtn))), e.otl);
  // The whole row opens the client; its picture selects it, and its buttons do what they say
  e.root.addEventListener("click", x => { if (!x.target.closest("a, button, .controls, .otl") && !String(getSelection())) location.hash = "#/clients/" + id; });
  return e;
}
const text = (n, t) => { if (n.textContent !== t) n.textContent = t; };
function fillCard(e, c) {
  e.root.className = "surface card" + (c.enabled ? "" : " off") + (chosen.has(c.id) ? " sel" : "");
  const on = chosen.has(c.id), kind = c.device && DEVICES[c.device].name;
  e.pick.setAttribute("aria-pressed", String(on)); e.pick.title = (on ? "Deselect" : "Select") + (kind ? " · " + kind : ""); e.pick.ariaLabel = "Select " + c.name;
  face(e.avatar, clientPicture(c), c.name); e.presence.className = "presence" + (c.online ? " on" : "");
  text(e.name, c.name); e.name.title = "Created on " + dt(c.createdAt);
  text(e.status, !c.enabled ? "Disabled" : c.online ? "Online" : "Offline"); e.status.className = "status" + (c.online ? " on" : "");
  const addr = [c.address, c.online && c.endpoint && "from " + c.endpoint].filter(Boolean);
  e.addr.hidden = !addr.length;
  const from = c.online ? c.where : null, key = addr.join() + place(from) + network(from);
  if (e.addr.dataset.v !== key) { e.addr.dataset.v = key; e.addr.replaceChildren(...addr.flatMap((a, i) => [i && h("span.sep", null, "/"), h("span", null, a, a !== c.address && from && from.country && [" ", flag(from)])].filter(Boolean))); }
  const seen = [c.online ? "Connected " + ago(c.since) : c.lastSeen ? ago(c.lastSeen) : "Never connected", c.expiresAt ? left(c.expiresAt) : "∞", c.expiresAt];
  if (e.seen.dataset.v !== seen.join()) { e.seen.dataset.v = seen.join(); e.seen.replaceChildren(h("span", { title: c.lastSeen ? "Last seen on " + dt(c.lastSeen) : null }, seen[0]), h("span", { "aria-hidden": "true" }, "·"), expiry(c.expiresAt)); }
  e.transfer.hidden = !(c.tx || c.rx);
  text(e.tx.r, bytes(c.txRate) + "/s"); text(e.tx.t, bytes(c.tx)); e.tx.el.title = "Total Download: " + bytes(c.tx);
  text(e.rx.r, bytes(c.rxRate) + "/s"); text(e.rx.t, bytes(c.rx)); e.rx.el.title = "Total Upload: " + bytes(c.rx);
  if (!e.busy) { e.sw.setAttribute("aria-checked", String(c.enabled)); e.sw.title = e.sw.ariaLabel = c.enabled ? "Disable Client" : "Enable Client"; }
  e.qr.disabled = e.otlBtn.disabled = !c.enabled;
  const pc = !usesQr(c.device); if (e.qr.pc !== pc) { e.qr.pc = pc; e.qr.replaceChildren(icon(pc ? "laptop" : "qr")); e.qr.title = e.qr.ariaLabel = pc ? "How to set up" : "Show QR Code"; }
  e.link = c.link; paintLink(e);
}
function paintLink(e) {
  const left = e.link ? Math.round(e.link.expires - Date.now() / 1000) : 0;
  e.otl.hidden = left <= 0;
  if (left > 0) { const u = location.origin + "/cnf/" + e.link.token; e.otlA.href = u; e.otlA.textContent = `${u} (${String(Math.floor(left / 60)).padStart(2, "0")}:${String(left % 60).padStart(2, "0")})`; }
}
setInterval(() => cards.forEach(paintLink), 1000);

function spark(series, color, id) {
  const w = 80, H = 28, max = Math.max(...series, 1), pt = series.map((v, i) => [i * w / (series.length - 1), H - v / max * (H - 2)]);
  let d = "M0," + pt[0][1].toFixed(1);
  for (let i = 1; i < pt.length; i++) { const [x0, y0] = pt[i - 1], [x1, y1] = pt[i], m = ((x0 + x1) / 2).toFixed(1); d += ` C${m},${y0.toFixed(1)} ${m},${y1.toFixed(1)} ${x1.toFixed(1)},${y1.toFixed(1)}`; }
  return `<svg viewBox="0 0 80 28" preserveAspectRatio="none"><defs><linearGradient id="${id}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${color}" stop-opacity=".9"/><stop offset="1" stop-color="${color}" stop-opacity="0"/></linearGradient></defs><path d="${d} L80,28 L0,28 Z" fill="url(#${id})"/></svg>`;
}
function drawCharts() {
  const css = getComputedStyle(document.documentElement), tx = css.getPropertyValue("--chart-tx").trim(), rx = css.getPropertyValue("--chart-rx").trim();
  cards.forEach((e, id) => { e.charts.hidden = !showCharts; const s = hist[id]; if (showCharts && s) e.charts.innerHTML = spark(s.tx, tx, "t" + id) + spark(s.rx, rx, "r" + id); });
}
function bulkMenu(ids) {
  const picked = data.clients.filter(c => chosen.has(c.id)), n = picked.length, s = n === 1 ? "client" : "clients";
  const act = (action, title, text, done) => confirmDialog({ title, text, label: title.replace("?", ""), done, work: async () => { await api("bulk", { action, ids: [...chosen] }); chosen.clear(); await load(); } });
  return [
    { label: "Enable selected", icon: "power", disabled: !picked.some(c => !c.enabled), run: () => act("enable", `Enable ${n} selected ${s}?`, "The selected clients will be allowed to connect to the VPN. Expired clients must have their expiration dates updated first.", `Enabled ${n} ${s}.`) },
    { label: "Disable selected", icon: "powerOff", disabled: !picked.some(c => c.enabled), run: () => act("disable", `Disable ${n} selected ${s}?`, "The selected clients will lose VPN access. You can enable them again later.", `Disabled ${n} ${s}.`) },
    h("hr"),
    { label: "Delete selected", icon: "trash", red: true, disabled: !n, run: () => act("delete", `Delete ${n} selected ${s}?`, "These clients will lose VPN access and their configurations and one-time links will be permanently deleted. This cannot be undone.", `Deleted ${n} ${s}.`) }];
}
function renderList() {
  if (!view) return;
  const bad = problem || (data && !data.ok);
  view.refresh.className = "refresh" + (bad ? " warn" : "");
  view.refresh.replaceChildren(h("span.dot"), problem ? "Connection interrupted" : bad ? "The VPN service is not responding" : "Live");
  if (!data) { view.list.replaceChildren(h("div.surface.loading", null, icon("loader", "spin s20"))); return; }
  const all = data.clients, ids = new Set(all.map(c => c.id)), shown = visible(), active = q.text.trim() || q.status !== "all" || q.expiry !== "all";
  for (const id of [...chosen]) if (!ids.has(id)) chosen.delete(id);
  const bulk = chosen.size > 0;
  view.note.hidden = !data.restart; view.top.hidden = view.filters.hidden = !all.length; view.sum.hidden = false; text(view.onl, all.filter(c => c.online).length + " of " + all.length);
  if (today) { text(view.dwn, shortBytes(today.down)); text(view.upl, shortBytes(today.up)); }
  const unit = all.length === 1 ? " client" : " clients";
  text(view.total, (active ? shown.length + " of " : "") + all.length + unit); view.clear.hidden = !active;
  view.bulkBar.hidden = !bulk;
  const key = bulk && [...chosen].join() + "|" + shown.map(c => c.id).join();
  if (bulk && view.bulkBar.dataset.k !== key) {
    view.bulkBar.dataset.k = key;
    const page = h("input.check", { type: "checkbox", onchange: () => { shown.forEach(c => page.checked ? chosen.add(c.id) : chosen.delete(c.id)); renderList(); } });
    const n = shown.filter(c => chosen.has(c.id)).length; page.checked = n > 0 && n === shown.length; page.indeterminate = n > 0 && n < shown.length;
    view.bulkBar.replaceChildren(h("label", null, page, "Select all"), h("span", { role: "status" }, chosen.size + " selected"),
      menu(h("button.text-btn", { type: "button", disabled: !chosen.size }, "Bulk actions", icon("chevron", "s14")), bulkMenu),
      chosen.size ? h("button.text-btn", { type: "button", onclick: () => { chosen.clear(); renderList(); } }, "Clear selection") : null);
  }
  for (const id of cards.keys()) if (!ids.has(id)) cards.delete(id);
  const nodes = shown.map(c => { let e = cards.get(c.id); if (!e) cards.set(c.id, e = makeCard(c.id)); fillCard(e, c); return e.root; });
  if (!nodes.length) nodes.push(h("div.empty", null, h("div.tile", null, icon("server", "s20")), h("p", null, active ? "No clients match your search or filters." : "There are no clients yet."), active ? null : h("button.ui-button.primary", { type: "button", onclick: createDialog }, icon("plus"), "New Client")));
  const kids = [...view.list.children];
  if (kids.length !== nodes.length || kids.some((k, i) => k !== nodes[i])) view.list.replaceChildren(...nodes);
  drawCharts();
}

/* ---------- statistics and history ----------
   One block, used for everything on the Statistics page and for one device on its own page. */
const DAY = 86400, RANGES = { "24h": ["24 h", "hour", 24], "7d": ["7 days", "day", 7], "30d": ["30 days", "day", 30], "90d": ["90 days", "week", 13] };
const midnight = (daysAgo = 0) => { const d = new Date(); d.setHours(0, 0, 0, 0); d.setDate(d.getDate() - daysAgo); return d.getTime() / 1000; };
function slots(range) {
  const [, unit, n] = RANGES[range], hour = Math.floor(Date.now() / 3600000) * 3600;
  return Array.from({ length: n }, (_, i) => { const back = n - 1 - i; return { t: unit === "hour" ? hour - back * 3600 : midnight(unit === "day" ? back : back * 7 + 6), down: 0, up: 0 }; });
}
const fmt = (t, o) => new Date(t * 1000).toLocaleString(undefined, o);
const clock = t => fmt(t, { hour: "2-digit", minute: "2-digit" });
const dayName = t => t >= midnight() ? "Today" : t >= midnight(1) ? "Yesterday" : fmt(t, { day: "numeric", month: "short" });
function dur(s) {
  const m = Math.round(s / 60);
  return m < 1 ? "under 1 min" : m < 60 ? m + " min" : m < 1440 ? Math.floor(m / 60) + " h" + (m % 60 ? " " + m % 60 + " min" : "") : Math.floor(m / 1440) + " d" + (Math.floor(m % 1440 / 60) ? " " + Math.floor(m % 1440 / 60) + " h" : "");
}
function slotName(range, t) {
  const unit = RANGES[range][1], d = { weekday: "short", day: "numeric", month: "short" };
  return unit === "hour" ? dayName(t) + ", " + clock(t) + " – " + clock(t + 3600) : unit === "day" ? fmt(t, d) : fmt(t, { day: "numeric", month: "short" }) + " – " + fmt(t + 6.5 * DAY, { day: "numeric", month: "short" });
}
function niceTop(max) {     // axis top and middle that read as round numbers
  let unit = 1; while (max >= unit * 1024) unit *= 1024;
  return unit * [1, 2, 4, 10, 20, 40, 100, 200, 400, 1024].find(k => k * unit >= max);
}
const shortBytes = n => { let i = 0; while (n >= 1024 && i < 4) { n /= 1024; i++; } return +n.toFixed(1) + " " + ["B", "KB", "MB", "GB", "TB"][i]; };

function trafficChart(range, rows) {
  const box = h("div.plot", { tabindex: "0", role: "img", "aria-label": "Download and upload per " + RANGES[range][1] + ". Use the arrow keys to read the values, or show the table." });
  const tip = h("div.tip", { hidden: true }), H = 190, base = H - 22, top = 8;
  const max = niceTop(Math.max(...rows.map(r => r.down + r.up), 1));
  let W = 0, at = -1, left = 52, step = 1, band;
  const y = v => base - v / max * (base - top);
  const show = i => {
    at = i; tip.hidden = i < 0; band.setAttribute("opacity", i < 0 ? 0 : 1);
    if (i < 0) return;
    const r = rows[i], line = (cls, v, l) => h("div.tip-row", null, h("span.key." + cls), h("b", null, bytes(v)), l);
    band.setAttribute("x", left + i * step);
    tip.replaceChildren(h("div.tip-head", null, slotName(range, r.t)), line("dl", r.down, "Download"), line("ul", r.up, "Upload"));
    const mid = left + (i + .5) * step, half = tip.offsetWidth / 2;
    tip.style.left = Math.min(Math.max(mid, half), W - half) + "px";
  };
  const draw = () => {
    if (!box.clientWidth || box.clientWidth === W) return;
    W = box.clientWidth; step = (W - left) / rows.length;
    const svg = svgEl("svg", { width: W, height: H, "aria-hidden": "true" }), bar = Math.min(24, Math.max(2, step - (step > 12 ? 6 : 2)));
    for (const v of [0, max / 2, max]) {
      svg.append(svgEl("line", { x1: left, x2: W, y1: y(v), y2: y(v), class: "grid-line" }));
      const t = svgEl("text", { x: left - 8, y: y(v) + 4, "text-anchor": "end" }); t.textContent = v ? shortBytes(v) : "0"; svg.append(t);
    }
    band = svgEl("rect", { y: top, width: step, height: base - top, rx: 6, class: "band", opacity: 0 }); svg.append(band);
    const piece = (x, y1, y2, cls, end) => {
      const k = end ? Math.min(4, bar / 2, y2 - y1) : 0;
      svg.append(svgEl("path", { class: cls, d: `M${x},${y2}V${y1 + k}Q${x},${y1} ${x + k},${y1}H${x + bar - k}Q${x + bar},${y1} ${x + bar},${y1 + k}V${y2}Z` }));
    };
    const every = Math.ceil(64 / step);
    rows.forEach((r, i) => {
      const x = left + i * step + (step - bar) / 2, total = r.down + r.up;
      if (total) {
        const all = Math.max(2, base - y(total)), up = r.up && r.down ? Math.round((all - 2) * r.up / total) : 0;
        if (up >= 1 && all > 6) { piece(x, base - all + up + 2, base, "dl"); piece(x, base - all, base - all + up, "ul", true); }
        else piece(x, base - all, base, r.down >= r.up ? "dl" : "ul", true);
      }
      if ((rows.length - 1 - i) % every === 0 && left + (i + .5) * step < W - 14) {
        const t = svgEl("text", { x: left + (i + .5) * step, y: H - 4, "text-anchor": "middle" });
        t.textContent = range === "24h" ? clock(r.t) : range === "7d" ? fmt(r.t, { weekday: "short" }) : fmt(r.t, { day: "numeric", month: "short" }); svg.append(t);
      }
    });
    box.replaceChildren(svg, tip); show(-1);
  };
  const pick = e => { const i = Math.floor((e.clientX - box.getBoundingClientRect().left - left) / step); show(i >= 0 && i < rows.length ? i : -1); };
  box.addEventListener("pointermove", pick); box.addEventListener("pointerdown", pick);
  box.addEventListener("pointerleave", () => show(-1)); box.addEventListener("blur", () => show(-1));
  box.addEventListener("keydown", e => { const d = { ArrowLeft: -1, ArrowRight: 1 }[e.key]; if (!d) return; e.preventDefault(); show(Math.min(rows.length - 1, Math.max(0, at < 0 ? rows.length - 1 : at + d))); });
  queueMicrotask(draw);     // now, then again whenever the width changes
  new ResizeObserver(draw).observe(box);
  return box;
}
function trafficTable(range, rows) {
  const used = rows.filter(r => r.down || r.up).reverse();
  return h("div.table-wrap", null, h("table", null, h("thead", null, h("tr", null, ["When", "Download", "Upload"].map(t => h("th", { scope: "col" }, t)))),
    h("tbody", null, used.map(r => h("tr", null, h("td", null, slotName(range, r.t)), h("td", null, bytes(r.down)), h("td", null, bytes(r.up)))))));
}

const EVENTS = {
  "admin.created": "Admin account created", "signin": "Signed in", "signin.failed": "Failed sign-in", "password": "Password changed", "totp.on": "Two-factor sign-in turned on", "totp.off": "Two-factor sign-in turned off",
  "client.created": "created", "client.enabled": "enabled", "client.disabled": "disabled", "client.expired": "expired", "client.deleted": "deleted", "client.unlimited": "disconnected: the VPN did not limit what it may reach", "profile": ": profile downloaded", "link": ": QR code or link used",
  "refused": "Device refused by the VPN", "vpn.down": "VPN stopped responding", "vpn.up": "VPN is back", "backup.saved": "Backup downloaded", "backup.restored": "Backup restored", "history.cleared": "History cleared", "geo.on": "Locations turned on", "geo.off": "Locations turned off"
};
const WARN = new Set(["signin.failed", "refused", "vpn.down", "client.unlimited"]);
/* A list that loads a page at a time. */
function pager(path, client, row, none) {
  const list = h("div.rows"), more = h("button.text-btn.more", { type: "button", hidden: true, onclick: () => busy(more, () => get(false)) }, "Show more");
  let last = null, pages = 0;
  async function get(first) {
    const size = first ? 5 : 20, r = await api(`${path}?limit=${size}${client ? "&client=" + client : ""}${first ? "" : "&before=" + last}`);
    const nodes = r.items.map(row);
    if (first) { list.replaceChildren(...(nodes.length ? nodes : [h("p.hint.none", null, none)])); pages = 1; } else { list.append(...nodes); pages++; }
    if (r.items.length) last = r.items[r.items.length - 1].id;
    more.hidden = !r.more;
  }
  // Leaves the list alone once somebody is reading further down
  return { el: h("div", null, list, more), refresh: () => pages > 1 || list.querySelector("[aria-expanded=true]") ? null : get(true) };
}
function connectionRow(c, showName) {
  const now = c.end == null, end = now ? Date.now() / 1000 : c.end, sameDay = new Date(c.start * 1000).toDateString() === new Date(end * 1000).toDateString();
  const when = dayName(c.start) + ", " + clock(c.start) + (now ? "" : " – " + (sameDay ? "" : dayName(c.end) + ", ") + clock(c.end));
  const length = now ? h("span.status.on", null, "Connected now") : dur(end - c.start);
  const more = h("dl.facts", { hidden: true }, [["Started", dt(c.start)], ["Ended", now ? "Still connected" : dt(c.end)], ["Connected from", c.remote], ...(c.where ? [["Location", placeLine(c.where)], ...(c.where.net ? [["Network", network(c.where)]] : [])] : []), ["VPN address", c.lease || "–"], ["Download", bytes(c.tx)], ["Upload", bytes(c.rx)]].map(([k, v]) => h("div", null, h("dt", null, k), h("dd", null, v))));
  const b = h("button.row", { type: "button", "aria-expanded": "false", onclick: () => { more.hidden = !more.hidden; b.setAttribute("aria-expanded", String(!more.hidden)); } },
    h("span.row-main", null, showName && h("b", null, c.name), h(showName ? "span.sub" : "b", null, when, showName && " · ", showName && length), !showName && h("span.sub", null, length, c.where && !c.where.local && place(c.where) && [" · ", flag(c.where), " ", c.where.city || country(c.where)])),
    h("span.row-end", null, bytes(c.rx + c.tx)), icon("chevron", "s14 turn"));
  return h("div", null, b, more);
}
function eventRow(e) {
  const t = e.until || e.t, label = EVENTS[e.kind] || e.kind;
  return h("div.row", null, h("span.row-main", null, h("b", null, WARN.has(e.kind) && icon("alert", "s14 warn"), e.name ? e.name + (label[0] === ":" ? "" : " ") + label : label, e.n > 1 ? " ×" + e.n : ""),
    h("span.sub", null, [{ open: "Unencrypted", apple: "Apple", android: "Android", windows: "Windows or Linux" }[e.detail], e.ip && "from " + e.ip, e.where && !e.where.local && place(e.where)].filter(Boolean).join(" · "))), h("span.row-end", null, dayName(t) + ", " + clock(t)));
}
function statsBlock(client) {
  let range = pref.get("range") in RANGES ? pref.get("range") : "7d", table = false, rows = [], timer, n = 0;
  const seg = h("div.seg", { role: "group", "aria-label": "Period" }, Object.entries(RANGES).map(([k, [label]]) => h("button", { type: "button", "data-k": k, onclick: () => { range = k; pref.set("range", k); refresh(); } }, label)));
  const tiles = h("div.tiles"), plot = h("div"), devices = h("div.rows"), devicesBox = h("section.surface.box", { hidden: true }, h("h2", null, "By device"), devices);
  const asTable = h("button.text-btn", { type: "button", onclick: () => { table = !table; paintPlot(); } });
  const conns = pager("connections", client, c => connectionRow(c, !client), "No connections yet."), events = pager("events", client, eventRow, "Nothing yet.");
  const eventsBox = h("div", { hidden: true }, events.el);
  const toggle = h("button.disclose", { type: "button", "aria-expanded": "false", onclick: () => { eventsBox.hidden = !eventsBox.hidden; toggle.setAttribute("aria-expanded", String(!eventsBox.hidden)); if (!eventsBox.hidden) Promise.resolve(events.refresh()).catch(e => toast(e.message, true)); } }, h("h2", null, "Activity"), icon("chevron", "turn"));
  function paintPlot() {
    const any = rows.some(r => r.down || r.up);
    asTable.hidden = !any; asTable.textContent = table ? "Show chart" : "Show table";
    plot.replaceChildren(!any ? h("p.hint.none", null, "No traffic in this period.") : table ? trafficTable(range, rows) : trafficChart(range, rows));
  }
  const root = h("div.stats", null, seg, tiles,
    h("section.surface.box", null, h("div.box-head", null, h("h2", null, "Traffic"), h("span.legend", null, h("span.key.dl"), "Download", h("span.key.ul"), "Upload"), asTable), plot),
    devicesBox, h("section.surface.box", null, h("h2", null, "Connections"), conns.el), h("section.surface.box", null, toggle, eventsBox));
  async function refresh() {
    const mine = ++n, r0 = slots(range), asked = range;
    for (const b of seg.children) b.setAttribute("aria-pressed", String(b.dataset.k === range));
    root.classList.add("stale");
    try {
      const [s] = await Promise.all([api(`stats?since=${Math.floor(r0[0].t)}${client ? "&client=" + client : ""}`), conns.refresh(), eventsBox.hidden ? null : events.refresh()]);
      if (mine !== n) return;
      for (const [t, rx, tx] of s.hours) { let i = r0.length - 1; while (i > 0 && r0[i].t > t) i--; r0[i].down += tx; r0[i].up += rx; }
      const changed = asked !== root.dataset.range || JSON.stringify(r0) !== JSON.stringify(rows); root.dataset.range = asked; rows = r0;
      const sum = k => s.clients.reduce((a, c) => a + c[k], 0), tile = (l, v) => h("div.tile-cell", null, h("span", null, l), h("b", null, v));
      tiles.replaceChildren(tile("Download", bytes(sum("tx"))), tile("Upload", bytes(sum("rx"))), tile("Time connected", sum("count") ? dur(sum("seconds")) : "–"), tile("Connections", String(sum("count"))));
      if (s.refused) tiles.append(h("div.tile-cell", { title: "Switched-off, expired or unknown devices that tried to connect" }, h("span", null, icon("alert", "s12 warn"), "Refused attempts"), h("b", null, String(s.refused))));
      if (changed && !plot.querySelector(".tip:not([hidden])")) paintPlot();
      const list = s.clients.sort((a, b) => b.rx + b.tx - a.rx - a.tx || b.seconds - a.seconds), top = Math.max(1, ...list.map(c => c.rx + c.tx));
      devicesBox.hidden = !!client || !list.length;
      devices.replaceChildren(...list.map(c => h(c.exists ? "a" : "div", { class: "row", href: c.exists ? "#/clients/" + c.client : null },
        h("span.row-main", null, h("b", null, c.name, !c.exists && h("span.sub", null, " (deleted)")), h("span.share", { title: `Download ${bytes(c.tx)}, upload ${bytes(c.rx)}` }, c.tx > 0 && h("i.dl", { style: `width:${c.tx / top * 100}%` }), c.rx > 0 && h("i.ul", { style: `width:${c.rx / top * 100}%` })),
          h("span.sub", null, dur(c.seconds) + " · " + c.count + (c.count === 1 ? " connection" : " connections"))), h("span.row-end", null, bytes(c.rx + c.tx)))));
    } catch (e) { if (session.user && mine === n && !root.dataset.range) toast(e.message, true); }
    finally { if (mine === n) root.classList.remove("stale"); }
  }
  refresh();
  timer = setInterval(() => { if (!root.isConnected) clearInterval(timer); else if (!document.hidden) refresh(); }, 30000);
  return root;
}
function statsView() {
  view = null;
  frame(h("main.page-container", null, h("a.back", { href: "#/" }, icon("back"), "Clients"), h("h1.page-title", null, "Statistics"), statsBlock(""),
    h("p.hint.foot", null, "Kept on your server for 90 days. ", h("button.text-btn.red", { type: "button", onclick: () => confirmDialog({ title: "Clear History", label: "Clear History", done: "History cleared", text: "Past connections, traffic per hour and activity will be deleted. Clients and their totals stay.", work: async () => { await api("history", {}, "DELETE"); statsView(); } }) }, "Clear history"))));
}
/* The one-line summary above the client list */
let today = null;
async function loadToday() { try { const s = await api("stats?since=" + Math.floor(midnight())); today = { down: s.clients.reduce((a, c) => a + c.tx, 0), up: s.clients.reduce((a, c) => a + c.rx, 0) }; renderList(); } catch { /* the list shows connection problems */ } }
setInterval(() => { if (view && session.user && !document.hidden) loadToday(); }, 30000);

/* ---------- one client ---------- */
function pictureButton(src, name, run) { const a = h("span.avatar"); face(a, src, name); return h("button.avatar-wrap.big", { type: "button", title: "Change picture", "aria-label": "Change picture", onclick: run }, a, h("span.badge", null, icon("edit", "s12"))); }
function clientView(id) {
  const c = data && data.clients.find(x => x.id === id);
  view = null;
  if (!data) return frame(h("main.page-container", null, h("div.surface.loading", null, icon("loader", "spin s20"))));
  if (!c) { location.hash = "#/"; return; }
  const name = input("text", { maxlength: "64", autocomplete: "off" }), ends = expiryPicker(c.expiresAt), remaining = c.expiresAt ? expiry(c.expiresAt) : null;
  if (remaining) ends.when.onchange = ends.exp.oninput = () => { remaining.hidden = ends.when.value !== "date" || ends.exp.value !== toLocalInput(c.expiresAt); };
  const vpn = input("text", { maxlength: "64", autocomplete: "off", placeholder: "e.g. Home" });
  name.id = "name"; ends.when.id = "exp"; vpn.id = "vpn";
  const kind = devicePicker(c.device); kind.id = "kind";
  const o = options(c, () => kind.value, "c-"), was = JSON.stringify(o.read()), changed = () => JSON.stringify(o.read()) !== was;
  kind.onchange = o.paint;
  const sw = h("button.switch", { id: "en", type: "button", role: "switch", "aria-label": "Enabled", onclick: () => sw.setAttribute("aria-checked", String(sw.getAttribute("aria-checked") !== "true")) });
  const revert = again => { if (again) return clientView(id); name.value = c.name; vpn.value = c.vpnName;  sw.setAttribute("aria-checked", String(c.enabled)); };
  revert();
  const save = h("button.ui-button.primary", null, "Save");
  const info = (l, v) => [h("label", null, l), h("span.val", null, v)];
  const form = h("form.settings", {
    onsubmit: async e => {
      e.preventDefault();
      const body = { name: name.value, enabled: sw.getAttribute("aria-checked") === "true" };
      if (vpn.value !== c.vpnName) body.vpnName = vpn.value;
      if (changed()) Object.assign(body, o.read());
      if (await busy(save, async () => { const t = ends.read(); if (t !== c.expiresAt) body.expiresAt = t; await api("clients/" + id, body); await load(); })) { const n = o.read(), again = c.vpnName && (vpn.value !== c.vpnName || (APPLE.has(n.device) && (n.auto !== c.auto || (n.auto && n.wifi.join() !== c.wifi.join()))));
        toast(again ? "Saved. Install the profile again on this device to apply it." : "Saved"); clientView(id); }
    }
  },
    h("section.surface.form-group", null, h("h2", null, "General"), h("label", { for: "name" }, "Device Name"), name, h("label", { for: "en" }, "Enabled"), h("div", null, sw), h("label", { for: "kind" }, "Device Type"), kind, h("label", { for: "exp" }, "Expires"), h("div.exp-cell", null, ends.when, ends.exp, remaining), h("label", { for: "vpn" }, "VPN Name"), vpn, h("div.full.opts", null, o.nodes)),
    h("section.surface.form-group", null, h("h2", null, "Connection"), info("IPv4", c.address || "Given when it connects"), info("Endpoint", c.online ? c.endpoint : c.endpoint ? c.endpoint + ", last time" : "Client not connected"), c.endpoint && (data.geo.ready ? [info("Location", placeLine(c.where)), c.where && c.where.net && info("Network", network(c.where))] : info("Location", h("button.text-btn.geo-on", { type: "button", onclick: geoDialog }, data.geo.busy ? "Downloading…" : "Show where it connects from"))), info("Last seen", c.lastSeen ? dt(c.lastSeen) : "Never"), info("Total Download", bytes(c.tx)), info("Total Upload", bytes(c.rx))),
    h("section.surface.form-group.full", null, h("h2", null, "Certificate"), info("Identity", c.identity), info("Serial number", c.serial), info("Server", data.server), info("Created on", dt(c.createdAt))),
    h("div.form-actions.full", null, h("button.ui-button.secondary", { type: "button", onclick: () => revert(true) }, "Revert"), save));
  const past = h("div", { hidden: true }), pastBtn = h("button.surface.disclose.big", { type: "button", "aria-expanded": "false", onclick: () => { past.hidden = !past.hidden; pastBtn.setAttribute("aria-expanded", String(!past.hidden)); past.replaceChildren(...(past.hidden ? [] : [statsBlock(id)])); } }, h("h2", null, "History and statistics"), icon("chevron", "turn"));
  const dl = h("button.ui-button.secondary", { type: "button" }, icon("download"), "Download Configuration", icon("chevron", "s14"));
  frame(h("main.page-container", null, h("a.back", { href: "#/" }, icon("back"), "Clients"), h("div.title-row", null, pictureButton(clientPicture(c), c.name, () => pictureDialog({ title: "Picture for " + c.name, path: "clients/" + id + "/avatar", current: c.avatar, fallback: clientPicture({ ...c, avatar: "" }), fallbackName: c.name, key: "art", choices: ["iphone", "iphone-home", "ipad", "ipad-home", ...Object.keys(DEVICES).slice(2)].map(k => ({ src: art(k), label: MORE_ART[k] || DEVICES[k].name, value: k })), done: async () => { await load(); clientView(id); } })), h("h1.page-title", null, c.name)), form, pastBtn, past,
    h("section.surface.form-group", { style: "margin-top:12px" }, h("h2", null, "Actions"), h("div.act.full", null, h("button.ui-button.secondary", { type: "button", disabled: !c.enabled, onclick: () => named(c, () => install(data.clients.find(x => x.id === id))) }, icon(usesQr(c.device) ? "qr" : "laptop"), usesQr(c.device) ? "Show QR Code" : "How to Set Up"), menu(dl, () => warmFiles(c, downloads(c))),
      h("button.ui-button.danger", { type: "button", onclick: () => deleteDialog(c, () => { location.hash = "#/"; }) }, "Delete")))));
}

/* ---------- account ---------- */
function accountView() {
  view = null;
  const u = session.user, name = input("text", { maxlength: "64" }); name.id = "me-name"; name.value = u.name;
  const group = (title, kids, submit) => h("form", { onsubmit: e => { e.preventDefault(); submit && submit(e.submitter); } }, h("section.surface.form-group", null, h("h2", null, title), kids));
  const row = (id, label, el) => { el.id = id; return [h("label", { for: id }, label), el]; };
  const pw = (ac = "new-password") => input("password", { autocomplete: ac, required: true });
  const cur = pw("current-password"), n1 = pw(), n2 = pw(), hidden = () => h("input", { type: "text", name: "username", autocomplete: "username", hidden: true, value: u.username });
  const two = h("div");
  const acts = b => h("div.form-actions", null, b);
  const paint2fa = setup => {
    if (u.totp) {
      const p = pw("current-password"), code = input("text", { inputmode: "numeric", autocomplete: "one-time-code", maxlength: "7", required: true });
      two.replaceChildren(group("Two Factor Authentication", [hidden(), h("p.hint.full", null, "Enter your password and a code from your authenticator app to disable Two Factor Authentication."), row("tp", "Current Password", p), row("tc", "TOTP Code", code), acts(h("button.ui-button.secondary", null, "Disable Two Factor Authentication"))],
        b => busy(b, async () => { session.user = (await api("me/totp", { step: "disable", currentPassword: p.value, code: code.value })).user; toast("Saved"); accountView(); })));
    } else if (!setup) {
      const p = pw("current-password");
      two.replaceChildren(group("Two Factor Authentication", [hidden(), h("p.hint.full", null, "Enter your password to enable Two Factor Authentication."), row("tp", "Current Password", p), acts(h("button.ui-button.secondary", null, "Enable Two Factor Authentication"))], b => busy(b, async () => { const r = await api("me/totp", { step: "start", currentPassword: p.value }); setTimeout(() => paint2fa(r)); })));
    } else {
      const code = input("text", { inputmode: "numeric", autocomplete: "one-time-code", maxlength: "7", required: true }), key = input("text", { readonly: "" }); key.value = setup.key;
      const pic = h("div.totp-qr"); pic.append(document.importNode(new DOMParser().parseFromString(setup.svg, "image/svg+xml").documentElement, true));
      two.replaceChildren(group("Two Factor Authentication", [h("p.hint.full", null, "Scan the QR code with your authenticator app or enter the key manually."), h("div.full", null, pic), row("tk", "TOTP Key", key), h("p.hint.full", null, "Enter the code from your authenticator app."), row("tc", "TOTP Code", code), acts(h("button.ui-button.primary", null, "Enable Two Factor Authentication"))],
        b => busy(b, async () => { session.user = (await api("me/totp", { step: "confirm", code: code.value })).user; toast("Saved"); accountView(); })));
      code.focus();
    }
  };
  paint2fa();
  frame(h("main.page-container.narrow", null, h("div.title-row", null, pictureButton(myPicture(), u.name, async () => {
    let names = []; try { names = (await api("people")).people; } catch (e) { return toast(e.message, true); }
    const label = n => { const t = n.slice(n.indexOf("-") + 1).replace(/-/g, " "); return t[0].toUpperCase() + t.slice(1); };
    pictureDialog({ title: "Your Picture", path: "me/avatar", current: u.avatar, fallback: "", fallbackName: u.name, key: "person", choices: names.map(n => ({ src: personUrl(n), label: label(n), value: n })), done: r => { session.user = r.user; accountView(); } });
  }), h("h1.page-title", null, "Account")), h("div.settings", { style: "grid-template-columns:minmax(0,1fr)" },
    group("General", [row("me-name", "Name", name), acts(h("button.ui-button.primary", null, "Save"))], b => busy(b, async () => { session.user = (await api("me", { name: name.value })).user; toast("Saved"); setTimeout(accountView); })),
    group("Password", [hidden(), row("p0", "Current Password", cur), row("p1", "New Password", n1), row("p2", "Confirm Password", n2), acts(h("button.ui-button.primary", null, "Update Password"))],
      b => busy(b, async () => { await api("me/password", { currentPassword: cur.value, password: n1.value, confirmPassword: n2.value }); cur.value = n1.value = n2.value = ""; toast("Saved"); await load(); if (data && data.backupOld) setTimeout(backupDialog); })), two)));
}

/* ---------- data and routing ---------- */
let seq = 0;
async function load() {
  if (!session.user) return;
  const n = ++seq;
  try {
    const d = await api("clients");
    if (n !== seq) return;          // a newer answer is on its way
    const first = !data;
    data = d; problem = false;
    for (const c of d.clients) { const s = hist[c.id] || (hist[c.id] = { tx: Array(POINTS).fill(0), rx: Array(POINTS).fill(0), at: 0 }); if (d.now - s.at > 1.5) { s.at = d.now; s.tx.push(c.txRate); s.rx.push(c.rxRate); s.tx.shift(); s.rx.shift(); } }
    if (first && !view) return route();
  } catch (e) { if (!session.user) return; if (n === seq) problem = true; }
  credit(); renderList();
}
function route() {
  closeMenu();
  document.querySelectorAll("dialog").forEach(d => d.close());
  document.title = session.title;
  view = null;
  clearInterval(timer);
  if (session.needsSetup) return setupView();
  if (!session.user) return loginView();
  timer = setInterval(() => { if (!document.hidden) load(); }, 2000);
  const m = location.hash.match(/^#\/clients\/([0-9a-f]{12})$/);
  if (m) clientView(m[1]); else if (location.hash === "#/me") accountView(); else if (location.hash === "#/stats") statsView(); else listView();
  if (!data) load();
  scrollTo(0, 0);
}
addEventListener("hashchange", route);
document.addEventListener("visibilitychange", () => { if (!document.hidden) load(); });
(async () => {
  try { session = await api("session"); route(); }
  catch (e) { frame(h("main.center", null, h("div.empty", null, h("p", null, e.message), h("button.ui-button.secondary", { type: "button", onclick: () => location.reload() }, "Retry")))); }
})();
