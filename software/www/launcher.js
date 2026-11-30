/* ZOCKZIEGEL Spielemenue.
 *
 * Bedienung ausschliesslich ueber Tastaturereignisse – die Hardwaretasten melden
 * sich beim Betriebssystem als Tastatur (siehe docs/04_software.md):
 *   Steuerkreuz = Pfeiltasten, A = Leertaste, B = Z, X = X, Y = C,
 *   START = Enter, SELECT = Escape.
 * Die MENU-Taste wird vom Server (evdev) erkannt und kommt hier als
 * Server-Sent-Event "menu" an, weil ein laufendes Spiel (iframe mit eigener
 * Herkunft) die Tastatureingaben sonst allein erhaelt.
 */
(() => {
  'use strict';

  const KEY = {
    up: ['ArrowUp'], down: ['ArrowDown'], left: ['ArrowLeft'], right: ['ArrowRight'],
    ok: ['Space', 'Enter', 'NumpadEnter'],      // A oder START
    a: ['Space'], start: ['Enter', 'NumpadEnter'],
    back: ['KeyZ', 'Escape', 'Backspace'],      // B oder SELECT
  };
  const $ = (id) => document.getElementById(id);
  const el = {
    menu: $('menu'), games: $('games'), empty: $('empty'), status: $('status'),
    stage: $('stage'), frame: $('frame'), overlay: $('overlay'),
    overlayTitle: $('overlay-title'), overlayItems: $('overlay-items'), overlayInfo: $('overlay-info'),
    notice: $('notice'), noticeTitle: $('notice-title'), noticeText: $('notice-text'),
  };

  const state = {
    games: [], sel: 0,
    running: null,          // aktuell laufendes Spiel (Objekt) oder null
    overlay: null,          // {title, items, sel, info}
    volume: null, status: {},
    halted: false,
    loadTimer: null,
  };

  // ---------------------------------------------------------------- API ---
  async function api(path, body) {
    const opt = body === undefined ? {} : {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'X-Zockziegel': '1' },
      body: JSON.stringify(body),
    };
    const res = await fetch(path, opt);
    if (!res.ok) throw new Error(path + ' -> HTTP ' + res.status);
    return res.json();
  }

  async function loadGames() {
    try {
      const data = await api('/api/games');
      state.games = data.games || [];
    } catch (err) {
      state.games = [];
      console.error(err);
    }
    let last = null;
    try { last = localStorage.getItem('zz.lastGame'); } catch (e) { /* egal */ }
    const idx = state.games.findIndex((g) => g.id === last);
    state.sel = idx >= 0 ? idx : Math.min(state.sel, Math.max(0, state.games.length - 1));
    renderGames();
  }

  async function refreshStatus() {
    try {
      state.status = await api('/api/status');
      if (typeof state.status.volume === 'number') state.volume = state.status.volume;
    } catch (err) { /* Server kurz nicht erreichbar */ }
    renderStatus();
    if (state.overlay) renderOverlay();
  }

  async function setVolume(delta) {
    try {
      const data = await api('/api/volume', { delta });
      state.volume = data.volume;
    } catch (err) { console.error(err); }
    renderStatus();
    if (state.overlay) renderOverlay();
  }

  // ------------------------------------------------------------- Anzeige ---
  function volumeText() {
    if (typeof state.volume !== 'number') return 'nicht verfügbar';
    const blocks = Math.round(state.volume / 10);
    return '█'.repeat(blocks) + '░'.repeat(10 - blocks) + ' ' + String(state.volume).padStart(3) + '%';
  }

  function renderStatus() {
    const s = state.status;
    const parts = [];
    if (s.undervoltage_now) parts.push('<span class="warn">AKKU/SPANNUNG!</span>');
    if (s.throttled_now) parts.push('<span class="warn">HEISS</span>');
    if (typeof s.temp_c === 'number') parts.push(Math.round(s.temp_c) + '°C');
    if (typeof state.volume === 'number') parts.push('Vol ' + state.volume + '%');
    el.status.innerHTML = parts.join(' · ');
  }

  function renderGames() {
    el.games.textContent = '';
    el.empty.hidden = state.games.length > 0;
    state.games.forEach((g, i) => {
      const li = document.createElement('li');
      li.className = 'game' + (i === state.sel ? ' sel' : '');
      const is3d = g.type.toLowerCase() === '3d';
      const badge = document.createElement('span');
      badge.className = 'badge' + (is3d ? ' t3d' : '');
      badge.textContent = is3d ? '3D' : (g.type.toLowerCase() === 'tool' ? 'TEST' : '2D');
      const title = document.createElement('span');
      title.className = 'title';
      title.textContent = g.title;
      const desc = document.createElement('span');
      desc.className = 'desc';
      desc.textContent = g.description || g.controls || '';
      li.append(badge, title, desc);
      el.games.append(li);
    });
    const cur = el.games.children[state.sel];
    if (cur) cur.scrollIntoView({ block: 'nearest' });
  }

  function renderOverlay() {
    const ov = state.overlay;
    el.overlay.hidden = !ov;
    if (!ov) return;
    el.overlayTitle.textContent = ov.title;
    el.overlayItems.textContent = '';
    ov.items.forEach((item, i) => {
      const li = document.createElement('li');
      if (i === ov.sel) li.className = 'sel';
      const label = document.createElement('span');
      label.textContent = item.label;
      li.append(label);
      if (item.value) {
        const value = document.createElement('span');
        value.className = 'value';
        value.textContent = item.value();
        li.append(value);
      }
      el.overlayItems.append(li);
    });
    el.overlayInfo.textContent = ov.info ? ov.info() : '';
  }

  function showNotice(title, text) {
    el.noticeTitle.textContent = title;
    el.noticeText.textContent = text;
    el.notice.hidden = false;
  }
  function hideNotice() { el.notice.hidden = true; }

  // ------------------------------------------------------------ Overlays ---
  function infoText() {
    const s = state.status;
    const lines = ['ZOCKZIEGEL ' + (s.version || '?')];
    if (typeof s.temp_c === 'number') lines.push('Temperatur ' + s.temp_c + ' °C');
    if (typeof s.mem_available_mb === 'number') lines.push('RAM frei ' + s.mem_available_mb + ' MB');
    if (s.input_available === false) lines.push('MENU-Taste: Dienst nicht aktiv');
    return lines.join(' · ');
  }

  const volumeItem = () => ({
    label: 'Lautstärke', value: volumeText,
    left: () => setVolume(-6), right: () => setVolume(+6),
  });

  function confirmOverlay(title, question, action) {
    openOverlay({
      title,
      items: [
        { label: 'Nein, zurück', ok: closeOverlayToParent },
        { label: 'Ja', ok: action },
      ],
      info: () => question,
      parent: state.overlay,
    });
  }

  function powerItems() {
    return [
      { label: 'Neu starten', ok: () => confirmOverlay('Neu starten?', 'Nicht gespeicherte Spielstände gehen verloren.', () => power('reboot')) },
      { label: 'Ausschalten', ok: () => confirmOverlay('Ausschalten?', 'Danach den Schiebeschalter erst umlegen, wenn die grüne LED aus ist.', () => power('poweroff')) },
    ];
  }

  function settingsOverlay() {
    openOverlay({
      title: 'Einstellungen',
      items: [
        volumeItem(),
        { label: 'Spieleliste neu laden', ok: async () => { await loadGames(); closeOverlay(); } },
        ...powerItems(),
        { label: 'Schließen', ok: closeOverlay },
      ],
      info: infoText,
    });
  }

  function pauseOverlay() {
    openOverlay({
      title: state.running ? state.running.title : 'Pause',
      items: [
        { label: 'Weiter spielen', ok: closeOverlay },
        volumeItem(),
        { label: 'Spiel neu starten', ok: () => { const g = state.running; closeOverlay(); startGame(g); } },
        { label: 'Zurück zum Menü', ok: () => { closeOverlay(); stopGame(); } },
        ...powerItems(),
      ],
      info: () => (state.running && state.running.controls) || infoText(),
    });
  }

  function openOverlay(ov) {
    ov.sel = 0;
    state.overlay = ov;
    renderOverlay();
    // Tastatur vom Spiel (iframe) zurueck ins Menue holen:
    el.frame.blur();
    window.focus();
    el.overlay.focus();
    refreshStatus();
  }

  function closeOverlayToParent() {
    const parent = state.overlay && state.overlay.parent;
    if (parent) { state.overlay = parent; renderOverlay(); } else { closeOverlay(); }
  }

  function closeOverlay() {
    state.overlay = null;
    renderOverlay();
    if (state.running) focusGame();
  }

  async function power(action) {
    state.halted = true;
    state.overlay = null;
    renderOverlay();
    if (state.running) el.frame.src = 'about:blank';
    showNotice(action === 'reboot' ? 'Neustart …' : 'Wird ausgeschaltet …',
      action === 'reboot' ? 'Bitte warten.'
        : 'Bitte warten, bis die grüne LED am Raspberry Pi\ndauerhaft aus ist (etwa 15 Sekunden).\nErst dann den Schiebeschalter auf AUS stellen.');
    try { await api('/api/power', { action }); } catch (err) {
      state.halted = false;
      showNotice('Fehler', 'Ausschalten nicht möglich:\n' + err.message + '\n\nB = zurück');
    }
  }

  // --------------------------------------------------------------- Spiel ---
  function focusGame() {
    try { el.frame.focus(); if (el.frame.contentWindow) el.frame.contentWindow.focus(); } catch (e) { /* fremde Herkunft */ }
  }

  async function startGame(game) {
    if (!game) return;
    state.running = game;
    try { localStorage.setItem('zz.lastGame', game.id); } catch (e) { /* egal */ }
    try { await api('/api/session', { game: game.id }); } catch (err) { console.error(err); }
    el.menu.hidden = true;
    el.stage.hidden = false;
    clearTimeout(state.loadTimer);
    state.loadTimer = setTimeout(() => {
      if (state.running === game) {
        stopGame();
        showNotice('Spiel lädt nicht', game.title + ' hat nicht innerhalb von 30 s geantwortet.\n\nB = zurück');
      }
    }, 30000);
    el.frame.onload = () => {
      if (el.frame.getAttribute('src') === 'about:blank') return;
      clearTimeout(state.loadTimer);
      if (!state.overlay) focusGame();
    };
    el.frame.src = game.url;
  }

  async function stopGame() {
    clearTimeout(state.loadTimer);
    state.running = null;
    el.frame.onload = null;
    el.frame.src = 'about:blank';
    el.stage.hidden = true;
    el.menu.hidden = false;
    window.focus();
    document.body.focus();
    try { await api('/api/session', { game: null }); } catch (err) { console.error(err); }
    renderGames();
  }

  // Eigene Spiele duerfen das Menue per postMessage ansprechen:
  //   parent.postMessage({ zockziegel: 'exit' }, '*')   -> zurueck zum Menue
  //   parent.postMessage({ zockziegel: 'menu' }, '*')   -> Pausenmenue oeffnen
  window.addEventListener('message', (ev) => {
    if (!state.running || ev.source !== el.frame.contentWindow) return;
    const msg = ev.data && ev.data.zockziegel;
    if (msg === 'exit') { state.overlay = null; renderOverlay(); stopGame(); }
    if (msg === 'menu' && !state.overlay) pauseOverlay();
  });

  function onMenuButton() {
    if (state.halted) return;
    if (!el.notice.hidden) { hideNotice(); return; }
    if (state.overlay) { closeOverlay(); return; }
    if (state.running) pauseOverlay(); else settingsOverlay();
  }
  window.zzMenuButton = onMenuButton;   // fuer Tests am PC: zzMenuButton() in der Konsole

  // --------------------------------------------------------------- Tasten ---
  const is = (ev, name) => KEY[name].includes(ev.code);
  let repeatTimer = null;

  function navigate(ev) {
    if (state.halted) return;
    if (!el.notice.hidden) {
      if (is(ev, 'back') || is(ev, 'ok')) hideNotice();
      return;
    }
    const ov = state.overlay;
    if (ov) {
      const item = ov.items[ov.sel];
      if (is(ev, 'up')) ov.sel = (ov.sel + ov.items.length - 1) % ov.items.length;
      else if (is(ev, 'down')) ov.sel = (ov.sel + 1) % ov.items.length;
      else if (is(ev, 'left') && item.left) item.left();
      else if (is(ev, 'right') && item.right) item.right();
      else if (is(ev, 'ok') && item.ok) { item.ok(); return; }
      else if (is(ev, 'back')) { closeOverlayToParent(); return; }
      renderOverlay();
      return;
    }
    if (state.running) return;   // Spiel hat den Fokus; nichts tun
    const n = state.games.length;
    if (is(ev, 'up') && n) state.sel = (state.sel + n - 1) % n;
    else if (is(ev, 'down') && n) state.sel = (state.sel + 1) % n;
    else if (is(ev, 'left') && n) state.sel = Math.max(0, state.sel - 4);
    else if (is(ev, 'right') && n) state.sel = Math.min(n - 1, state.sel + 4);
    else if (is(ev, 'a') && n) { startGame(state.games[state.sel]); return; }
    else if (is(ev, 'start')) { settingsOverlay(); return; }
    renderGames();
  }

  window.addEventListener('keydown', (ev) => {
    const known = Object.values(KEY).some((codes) => codes.includes(ev.code));
    if (!known) return;
    ev.preventDefault();
    if (ev.repeat) return;                 // eigene Wiederholung, s. u.
    navigate(ev);
    clearTimeout(repeatTimer);
    if (is(ev, 'up') || is(ev, 'down') || is(ev, 'left') || is(ev, 'right')) {
      const again = () => { navigate(ev); repeatTimer = setTimeout(again, 140); };
      repeatTimer = setTimeout(again, 420);
    }
  });
  window.addEventListener('keyup', () => clearTimeout(repeatTimer));
  window.addEventListener('blur', () => clearTimeout(repeatTimer));

  // ------------------------------------------------------------ Ereignisse ---
  function connectEvents() {
    const es = new EventSource('/api/events');
    es.addEventListener('menu', onMenuButton);
    es.addEventListener('volume', (ev) => {
      try { state.volume = JSON.parse(ev.data).volume; } catch (e) { return; }
      renderStatus();
      if (state.overlay) renderOverlay();
    });
  }

  // ----------------------------------------------------------------- Start ---
  document.body.tabIndex = -1;
  document.body.focus();
  loadGames();
  refreshStatus();
  setInterval(refreshStatus, 20000);
  connectEvents();
})();
