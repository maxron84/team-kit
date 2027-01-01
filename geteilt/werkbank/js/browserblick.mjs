// Die Hälfte des Blicks in den echten Browser, die im Browser läuft (vom T.E.A.M.-Kit, Kit-BL-777, Welle S122). Nicht
// von Hand ändern: Ein Update des Kits legt sie neu ab.
//
// browserblick.py liefert eine leere Rahmenseite mit diesem Skript aus. Es holt sich einen Auftrag nach dem anderen
// (GET /__blick/auftrag), lädt die Seite dafür in einem Rahmen mit der Breite eines Handys, Tablets oder PCs, hell oder
// dunkel, drückt die genannten Knöpfe, misst und schickt das Ergebnis zurück (POST /__blick/antwort). Hier wird nur
// gemessen; was davon ein Befund ist, entscheidet browserblick.py. Antwortet der Server nicht mehr, schließt sich das
// Fenster und damit der Browser.
const warte = (ms) => new Promise((fertig) => setTimeout(fertig, ms));
const MESSE = "*,*::before,*::after{transition:none!important;animation-duration:0s!important;"
  + "animation-delay:0s!important;scroll-behavior:auto!important}";
const leinwand = Object.assign(document.createElement("canvas"), { width: 1, height: 1 })
  .getContext("2d", { willReadFrequently: true });
const farben = new Map();

/** [r, g, b, a] zu einer berechneten Farbe, auch zu color(), lab() oder oklch(). */
function farbe(text) {
  if (!farben.has(text)) {
    const m = /^rgba?\((\d+), (\d+), (\d+)(?:, ([\d.]+))?\)$/.exec(text);
    if (m) {
      farben.set(text, [+m[1], +m[2], +m[3], m[4] === undefined ? 1 : +m[4]]);
    } else {
      leinwand.clearRect(0, 0, 1, 1);
      leinwand.fillStyle = "rgba(0, 0, 0, 0)";
      leinwand.fillStyle = text;
      leinwand.fillRect(0, 0, 1, 1);
      const [r, g, b, a] = leinwand.getImageData(0, 0, 1, 1).data;
      farben.set(text, [r, g, b, a / 255]);
    }
  }
  return farben.get(text);
}

const ueber = (oben, unten) => [0, 1, 2].map((i) => oben[i] * oben[3] + unten[i] * (1 - oben[3])).concat(1);
const hex = (f) => `#${f.slice(0, 3).map((z) => Math.round(z).toString(16).padStart(2, "0")).join("")}`;
const helligkeit = (f) => {
  const [r, g, b] = f.map((z) => (z / 255 <= 0.04045 ? z / 255 / 12.92 : ((z / 255 + 0.055) / 1.055) ** 2.4));
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
};
const kontrast = (a, b) => {
  const [x, y] = [helligkeit(a), helligkeit(b)];
  return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05);
};

/** Die Farbe, die auf diesem Grund genug Abstand hat (4,5 zu 1) und der bisherigen am nächsten liegt. */
function besser(schrift, grund) {
  const ziele = [[0, 0, 0], [255, 255, 255]].map((ziel) => {
    for (let t = 0; t <= 1; t += 0.02) {
      const f = schrift.slice(0, 3).map((z, i) => Math.round(z + (ziel[i] - z) * t));
      if (kontrast(f, grund) >= 4.6) return { t, f };
    }
    return { t: 9, f: ziel };
  });
  return hex(ziele.sort((a, b) => a.t - b.t)[0].f);
}

/** Alles, was an einer geladenen Seite gemessen wird; w ist das Fenster des Rahmens. */
function messer(w, breite, hoehe) {
  const d = w.document;
  const stil = (e, teil) => w.getComputedStyle(e, teil);
  const oben = (e) => e === d.documentElement || e === d.body;
  const einmal = (wahl) => {
    try {
      return d.querySelectorAll(wahl).length === 1;
    } catch {
      return false;
    }
  };

  /** Ein Selektor, der genau dieses Element trifft: seine id, sonst seine Klasse, sonst der Weg ab der nächsten id. */
  function wahl(e) {
    const teile = [];
    for (let k = e; k && !oben(k); k = k.parentElement) {
      if (k.id && einmal(`#${w.CSS.escape(k.id)}`)) return [`#${w.CSS.escape(k.id)}`, ...teile].join(" > ");
      const klasse = [...k.classList].map((c) => `.${w.CSS.escape(c)}`).find((c) => einmal(c));
      if (klasse) return [klasse, ...teile].join(" > ");
      const art = k.localName;
      if (einmal(art)) return [art, ...teile].join(" > ");
      const gleiche = [...k.parentElement.children].filter((x) => x.localName === art);
      teile.unshift(gleiche.length > 1 ? `${art}:nth-of-type(${gleiche.indexOf(k) + 1})` : art);
    }
    return teile.length ? ["body", ...teile].join(" > ") : e.localName;
  }

  /** Wie der Mensch das Element nennt. */
  function name(e) {
    const feld = /^(input|select|textarea)$/.test(e.localName);
    const text = (feld ? e.labels?.[0]?.textContent : e.innerText || e.textContent) || e.getAttribute("aria-label")
      || e.placeholder || e.value || e.title || e.querySelector?.("img[alt]")?.alt || e.name || e.id || e.localName;
    const kurz = String(text).replace(/\s+/g, " ").trim() || e.localName;
    return kurz.length > 60 ? `${kurz.slice(0, 57)} …` : kurz;
  }

  /** Der Teil eines Elements, den der Mensch sieht, in Pixeln des Fensters: ohne das, was ein Element darüber
   *  abschneidet. null, wenn nichts davon zu sehen ist. */
  function kasten(e, rechteck) {
    const r = rechteck || [...e.getClientRects()].find((x) => x.width > 0 && x.height > 0);
    if (!r) return null;
    let [l, o, re, u] = [r.left, r.top, r.right, r.bottom];
    let lage = stil(e).position;
    for (let a = e.parentElement; a && !oben(a); a = a.parentElement) {
      const s = stil(a);
      const halt = s.transform !== "none" || s.filter !== "none";
      if ((lage === "fixed" && !halt) || (lage === "absolute" && s.position === "static" && !halt)) continue;
      const b = a.getBoundingClientRect();
      if (s.overflowX !== "visible") [l, re] = [Math.max(l, b.left), Math.min(re, b.right)];
      if (s.overflowY !== "visible") [o, u] = [Math.max(o, b.top), Math.min(u, b.bottom)];
      lage = s.position;
    }
    return re - l >= 2 && u - o >= 2 ? { l, o, r: re, u } : null;
  }

  const durchsichtig = (e) => {
    let deckt = 1;
    let klickbar = stil(e).pointerEvents !== "none";
    for (let a = e; a; a = a.parentElement) deckt *= +stil(a).opacity;
    return deckt < 0.05 && !klickbar;
  };

  /** Rollt zu einem Element, wie der Mensch es kann: Was overflow: hidden abschneidet, bleibt abgeschnitten. */
  function hin(e) {
    const fest = [];
    for (let a = e.parentElement; a && !oben(a); a = a.parentElement) {
      if (/hidden|clip/.test(stil(a).overflowX + stil(a).overflowY)) fest.push([a, a.scrollLeft, a.scrollTop]);
    }
    e.scrollIntoView({ block: "center", inline: "nearest", behavior: "instant" });
    for (const [a, links, hoch] of fest) {
      if (a.scrollLeft !== links || a.scrollTop !== hoch) [a.scrollLeft, a.scrollTop] = [links, hoch];
    }
  }

  /** Der Kasten eines Elements, das der Mensch sieht oder zu dem er rollen kann, sonst null. */
  function zuSehen(e) {
    if (!e.checkVisibility({ visibilityProperty: true }) || durchsichtig(e)) return null;
    hin(e);
    const k = kasten(e);
    return k && k.r > 1 && k.l < breite - 1 && k.u > 1 && k.o < hoehe - 1 ? k : null;
  }

  /** Das Element selbst oder das darüber, das am Fenster klebt (fixed, sticky); sonst null. */
  function schwebt(e) {
    for (let a = e; a && !oben(a); a = a.parentElement) {
      if (/fixed|sticky/.test(stil(a).position)) return a;
    }
    return null;
  }

  /** Wie das Ziel eines Verweises heißt: #id auf der Seite, sonst seine Adresse; leer, wenn er nicht zählt. */
  function ziel(e) {
    const roh = (e.getAttribute("href") || "").trim();
    if (!roh || /^#(top|oben)?$/i.test(roh)) return "";
    let adresse;
    try {
      adresse = new URL(roh, d.baseURI);
    } catch {
      return "";
    }
    if (!/^(https?|mailto):$/.test(adresse.protocol)) return "";  // tel: gibt es oft nur auf dem Handy
    if (adresse.origin !== w.location.origin) return adresse.href;
    if (adresse.pathname === w.location.pathname) return adresse.hash || "";
    return adresse.pathname + adresse.search;
  }

  /** Die Selektoren der Regeln, die etwas zeigen, wenn die Maus oder die Tastatur darauf steht, ohne dieses Wenn: ein
   *  Untermenü, das beim Zeigen aufgeht. */
  let zeigen = null;
  function beimZeigen() {
    if (zeigen) return zeigen;
    zeigen = [];
    const lies = (regeln, darum) => {
      for (const r of regeln) {
        let wen = darum;
        if (r.selectorText) {  // eine Regel in einer Regel meint mit & die äußere
          const innen = r.selectorText;
          wen = !darum ? innen : innen.includes("&") ? innen.replaceAll("&", `:is(${darum})`) : `:is(${darum}) ${innen}`;
          const s = r.style;
          const zeigt = (s.display && s.display !== "none") || s.visibility === "visible" || +s.opacity > 0
            || s.maxHeight || s.height;
          if (zeigt && /:(hover|focus)/.test(wen)) {
            zeigen.push(wen.replace(/:(hover|focus-within|focus-visible|focus)(?![\w-])/g, ""));
          }
        }
        if (r.cssRules && (!r.media || w.matchMedia(r.media.mediaText).matches)) lies(r.cssRules, wen);
      }
    };
    for (const blatt of d.styleSheets) {
      try {
        lies(blatt.cssRules, "");
      } catch {
        // ein Stil von einem anderen Server lässt sich nicht lesen
      }
    }
    return zeigen;
  }

  /** Ob ein verstecktes Element zu sehen ist, sobald man auf etwas zeigt. */
  function gehtBeimZeigenAuf(e) {
    for (let a = e; a && !oben(a); a = a.parentElement) {
      const s = stil(a);
      const zu = s.display === "none" || s.visibility === "hidden" || +s.opacity < 0.05
        || (s.overflowY !== "visible" && a.clientHeight < 2);
      if (zu && beimZeigen().some((x) => {
        try {
          return a.matches(x);
        } catch {
          return false;
        }
      })) return true;
    }
    return false;
  }

  const feldname = (e) => e.name || e.id || name(e);
  const KEIN_FELD = /^(hidden|submit|button|reset|image)$/;

  /** Verweise und Felder: [{art, ziel, name, wahl, sicht, zu}]; zu nennt, was sie versteckt, neben: am Rand (aside). */
  function erreichbar() {
    const raus = [];
    const dazu = (e, art, wohin, sicht) => {
      let zu = null;
      if (!sicht) {
        for (let a = e; a && !oben(a); a = a.parentElement) if (stil(a).display === "none") zu = a;
      }
      let anders = "";
      if (zu?.hasAttribute("hidden")) {  // was es ohne hidden wäre
        zu.removeAttribute("hidden");
        anders = stil(zu).display;
        zu.setAttribute("hidden", "");
      }
      raus.push({ art, ziel: wohin, name: name(e), wahl: wahl(e), sicht: Boolean(sicht), zu: zu && wahl(zu),
        hidden: Boolean(zu?.hasAttribute("hidden")), anders, neben: Boolean(e.closest("aside")) });
    };
    for (const e of [...d.querySelectorAll("a[href], area[href]")].slice(0, 150)) {
      const wohin = ziel(e);
      if (wohin) dazu(e, "link", wohin, zuSehen(e) || gehtBeimZeigenAuf(e));
    }
    for (const e of [...d.querySelectorAll("input, select, textarea")].slice(0, 60)) {
      if (KEIN_FELD.test(e.type)) continue;
      dazu(e, "feld", feldname(e), zuSehen(e) || [...(e.labels || [])].some((x) => zuSehen(x)));
    }
    return raus;
  }

  /** Was ein Druck öffnen oder umschalten kann: [{wahl, name}], von vielen gleichen nur eins. */
  function knoepfe() {
    const gruppen = new Map();
    for (const e of d.querySelectorAll("summary, button, [role=button], [aria-expanded], a[href='#']")) {
      const schickt = e.form && (e.type || "submit") === "submit";
      if (schickt || e.disabled || (e.localName === "a" && e.getAttribute("href") !== "#")) continue;
      const k = `${e.localName}.${e.classList[0] || ""} ${e.id ? "" : e.parentElement?.className}`;
      gruppen.set(k, [...(gruppen.get(k) || []), e]);
    }
    const alle = [...gruppen.values()].flatMap((g) => (g.length < 4 ? g : g.slice(0, 1)));
    return alle.filter((e) => zuSehen(e)).slice(0, 6).map((e) => ({ wahl: wahl(e), name: name(e) }));
  }

  /** Lässt sich die Seite zur Seite schieben: um wie viel, und welche Teile hinausragen. */
  function quer() {
    w.scrollTo(400, 0);
    const weit = w.scrollX;
    w.scrollTo(0, 0);
    if (weit <= 4) return null;
    const rand = d.documentElement.clientWidth;
    const abgeschnitten = (e) => {
      for (let a = e.parentElement; a && !oben(a); a = a.parentElement) {
        if (stil(a).overflowX !== "visible") return true;
      }
      return false;
    };
    const alle = [...d.body.querySelectorAll("*")];
    let breit = alle.filter((e) => {
      const r = e.getBoundingClientRect();
      return r.width > 0 && r.right > rand + 4 && stil(e).position !== "fixed" && !abgeschnitten(e);
    });
    breit = breit.filter((e) => !breit.includes(e.parentElement));
    if (!breit.length) {  // ein langes Wort in einem Kasten, der selbst passt
      breit = alle.filter((e) => e.clientWidth && e.scrollWidth > e.clientWidth + 4 && stil(e).overflowX === "visible");
      breit = breit.filter((e) => !breit.some((x) => x !== e && e.contains(x)));
    }
    breit.sort((a, b) => b.getBoundingClientRect().right - a.getBoundingClientRect().right);
    return { px: Math.round(weit), teile: breit.slice(0, 3).map((e) => ({ wahl: wahl(e), name: name(e),
      breit: Math.round(Math.max(e.getBoundingClientRect().width, e.scrollWidth)) })) };
  }

  /** Ob etwas, das auf zwei Zeilen steht, dort auch bleibt, wenn der Browser nur mit Strich trennen darf. Der Kasten behält
   *  dabei seine Breite; geht das nicht, lässt es sich nicht sagen, und es zählt als mit Strich getrennt. */
  function mitStrich(e, zweiZeilen) {
    let fest = e;
    while (!oben(fest) && /^(inline|contents)$/.test(stil(fest).display)) fest = fest.parentElement;
    const davor = [e, fest].map((x) => x.getAttribute("style"));
    const breit = stil(fest).width;
    for (const [k, wert] of [["width", breit], ["min-width", "0"], ["max-width", "none"], ["flex", "none"]]) {
      fest.style.setProperty(k, wert, "important");
    }
    for (const k of ["overflow-wrap", "word-break"]) e.style.setProperty(k, "normal", "important");
    const bleibt = Math.abs(parseFloat(stil(fest).width) - parseFloat(breit)) > 1 || zweiZeilen();
    [e, fest].forEach((x, i) => (davor[i] === null ? x.removeAttribute("style") : x.setAttribute("style", davor[i])));
    return bleibt;
  }

  /** Wörter, die mitten durchbrechen, weil ihr Kasten zu schmal ist, etwa „Inspektio“ und „n“ (Welle S132, Kit-BL-808):
   *  [{wahl, wort, vorn}], je Element eins. Was der Browser mit Strich trennt, zählt nicht, und eine Adresse, ein Name im
   *  Code oder ein Wort, das auf keinem Handy Platz hat, darf brechen. */
  function gebrochen() {
    const raus = [];
    const um = d.createRange();
    const zweiZeilen = (t, von, bis) => {
      um.setStart(t, von);
      um.setEnd(t, bis);
      const teile = [...um.getClientRects()].filter((r) => r.width > 0);
      return teile.some((r) => r.top > teile[0].top + 4);
    };
    const gang = d.createTreeWalker(d.body, w.NodeFilter.SHOW_TEXT);
    for (let t = gang.nextNode(), n = 0; t && n < 400 && raus.length < 6; t = gang.nextNode()) {
      const e = t.parentElement;
      const st = stil(e);
      if (!/anywhere|break/.test(`${st.overflowWrap} ${st.wordBreak}`) || e.closest("code, pre, kbd, samp, [aria-hidden=true]")
        || !zweiZeilen(t, 0, t.length)) continue;
      n += 1;
      for (const stueck of t.data.matchAll(/\S+/g)) {
        if (/[\d@/\\_]|\p{L}[.:]\p{L}/u.test(stueck[0])) continue;
        const m = [...stueck[0].matchAll(/\p{L}+/gu)].find((x) => /^\p{Script=Latin}{4,25}$/u.test(x[0])
          && zweiZeilen(t, stueck.index + x.index, stueck.index + x.index + x[0].length));
        if (!m) continue;
        const von = stueck.index + m.index;
        if (!zuSehen(e) || mitStrich(e, () => zweiZeilen(t, von, von + m[0].length))) continue;
        let vorn = 1;
        while (!zweiZeilen(t, von, von + vorn + 1)) vorn += 1;
        raus.push({ wahl: wahl(e), wort: m[0], vorn: m[0].slice(0, vorn) });
        break;
      }
    }
    w.scrollTo(0, 0);
    return raus;
  }

  /** Welcher Teil klebt am Fenster und verdeckt immer, auch beim Rollen, so viel der Höhe: {anteil, wahl, name}. */
  function leiste() {
    const weit = d.documentElement.scrollHeight - hoehe;
    if (weit < hoehe * 0.3) return null;  // nichts dahinter, wozu man rollen müsste
    let immer = null;
    let punkte = 0;
    for (const y of [0, weit / 2, weit]) {
      w.scrollTo(0, y);
      const hier = new Map();
      punkte = 0;
      for (let py = 5; py < hoehe; py += 10) {
        for (const px of [0.1, 0.5, 0.9]) {
          punkte += 1;
          const e = d.elementFromPoint(px * breite, py);
          const s = e && schwebt(e);
          if (s) hier.set(s, (hier.get(s) || 0) + 1);
        }
      }
      immer = immer
        ? new Map([...immer].filter(([s]) => hier.has(s)).map(([s, n]) => [s, Math.min(n, hier.get(s))])) : hier;
    }
    w.scrollTo(0, 0);
    const [groesste] = [...immer].sort((a, b) => b[1] - a[1]);
    if (!groesste || groesste[1] / punkte >= 0.9) return null;  // was alles verdeckt, ist ein Fenster und keine Leiste
    return { anteil: groesste[1] / punkte, wahl: wahl(groesste[0]), name: name(groesste[0]) };
  }

  /** Wie viel unter der Leiste leer bleibt, bis der Mensch etwas sieht (Welle S131, Kit-BL-803): {px, klebt, hoch, wahl,
   *  name, abstand}. Eine Fläche mit eigenem Grund, ein Bild oder ein Rahmen zählt wie Schrift: Ein großer Anfang ist keine
   *  Lücke. abstand ist der größte zwischen zwei Abschnitten, denn so luftig ist die Seite sonst. */
  function luecke() {
    w.scrollTo(0, 0);
    const da = d.elementFromPoint(breite / 2, 3);
    const fest = da && schwebt(da);
    const leiste = fest || d.querySelector("header, nav");
    if (!leiste) return null;
    const { bottom: unten, height: hoch } = leiste.getBoundingClientRect();
    const seite = [d.documentElement, d.body].map((e) => stil(e).backgroundColor);
    const schrift = [];
    const dinge = [];
    for (const e of d.body.querySelectorAll("*")) {
      if (leiste.contains(e) || e.contains(leiste) || schwebt(e) || !e.checkVisibility({ visibilityProperty: true,
        opacityProperty: true })) continue;
      const r = kasten(e);
      if (!r) continue;
      for (const t of e.childNodes) {
        if (t.nodeType !== 3 || !t.data.trim()) continue;
        const um = d.createRange();
        um.selectNodeContents(t);
        for (const k of um.getClientRects()) if (k.width > 1) schrift.push({ o: k.top, u: k.bottom, e });
      }
      const s = stil(e);
      const gefaerbt = farbe(s.backgroundColor)[3] > 0.05 && !seite.includes(s.backgroundColor);
      if (gefaerbt || s.backgroundImage !== "none" || parseFloat(s.borderTopWidth) > 0 || s.boxShadow !== "none"
        || /^(img|svg|canvas|video|iframe|input|select|textarea|hr|object)$/.test(e.localName)) dinge.push(r);
    }
    if (dinge.some((r) => r.o < unten + 2 && r.u > unten + 8)) return null;  // gleich darunter beginnt eine Fläche
    const erst = schrift.filter((t) => t.o >= unten - 2).sort((a, b) => a.o - b.o)[0];
    if (!erst) return null;
    const anfang = Math.min(erst.o, ...dinge.filter((r) => r.o >= unten - 2).map((r) => r.o));
    const koepfe = [...d.querySelectorAll("h1, h2")].map((e) => schrift.find((t) => t.e === e || e.contains(t.e)))
      .filter((t) => t && t !== erst && t.o > erst.o);
    const abstaende = koepfe.map((k) => k.o - Math.max(...schrift.filter((t) => t.u <= k.o + 2).map((t) => t.u)));
    return { px: Math.round(anfang - unten), klebt: fest ? stil(fest).position : "", hoch: Math.ceil(hoch), wahl: wahl(leiste),
      name: name(erst.e), abstand: Math.round(Math.max(0, ...abstaende)) };
  }

  /** Was am Fenster klebt, nicht zum Element gehört und überall über seinem Kasten liegt; sonst null. */
  function daraufliegt(e, k) {
    let decke = null;
    for (const [fx, fy] of [[0.5, 0.5], [0.15, 0.3], [0.85, 0.3], [0.15, 0.7], [0.85, 0.7]]) {
      const x = Math.min(breite - 1, Math.max(0, k.l + (k.r - k.l) * fx));
      const y = k.o + (k.u - k.o) * fy;
      if (y < 0 || y >= hoehe) return null;
      const da = d.elementFromPoint(x, y);
      if (!da || da === e || e.contains(da)) return null;
      const s = schwebt(da);
      if (!s || s.contains(e)) return null;
      decke = s;
    }
    return decke;
  }

  /** Verweise, Knöpfe, Überschriften und Absätze, die immer unter etwas Festem liegen. */
  function verdeckt() {
    const raus = [];
    for (const e of [...d.querySelectorAll("a[href], button, h1, h2, h3, p")].slice(0, 250)) {
      const k = zuSehen(e);
      const decke = k && daraufliegt(e, k);
      if (!decke) continue;
      const r = decke.getBoundingClientRect();
      if (r.width * r.height > 0.5 * breite * hoehe) return [];  // ein Fenster darüber, das der Mensch erst schließt
      const unten = r.top > hoehe / 2;  // dann hilft nur Platz am Ende der Seite
      raus.push({ wahl: wahl(e), name: name(e), decke: wahl(decke), unten, hoch: Math.ceil(unten ? hoehe - r.top : r.height) });
    }
    return raus;
  }

  /** Wie verdeckt, am Ende der Seite und nach einem echten Rollen: Mancher Knopf kommt erst dann und legt sich dort auf
   *  die letzte Zeile. Hier zählt nur, was beim Laden noch nicht da war und sich nicht selbst schließen lässt. */
  async function ende() {
    const klebt = () => [...d.body.querySelectorAll("*")].filter((e) => /fixed|sticky/.test(stil(e).position)
      && e.checkVisibility({ visibilityProperty: true, opacityProperty: true }));
    const weit = d.documentElement.scrollHeight - hoehe;
    if (weit <= 20) return [];
    w.scrollTo(0, 0);
    await bild(w);
    const vorher = klebt();
    w.scrollTo(0, weit);
    await bild(w);
    const neu = klebt().filter((e) => !vorher.includes(e) && (e.matches("a, button") || !e.querySelector("a, button")));
    const raus = neu.length ? verdeckt().filter((v) => neu.map(wahl).includes(v.decke)) : [];
    w.scrollTo(0, 0);
    await bild(w);
    return raus;
  }

  /** Springt jeden Verweis auf dieser Seite an, wie der Mensch: welches Ziel danach unter etwas Festem liegt. */
  async function spruenge() {
    const raus = [];
    const alle = new Map();
    for (const e of d.querySelectorAll("a[href]")) {
      const wohin = ziel(e);
      if (wohin.startsWith("#") && !alle.has(wohin)) alle.set(wohin, e);
    }
    for (const [wohin, e] of [...alle].slice(0, 12)) {
      let punkt;
      try {
        punkt = d.getElementById(decodeURIComponent(wohin.slice(1)));
      } catch {
        continue;
      }
      if (!punkt?.checkVisibility()) continue;
      w.scrollTo(0, 0);
      e.click();
      let davor = -1;
      for (let i = 0; i < 40 && davor !== w.scrollY; i += 1) {
        davor = w.scrollY;
        await warte(i ? 25 : 5);
      }
      const kopf = [punkt, ...punkt.querySelectorAll("h1, h2, h3, h4, legend, p, li, img, input")].find((x) =>
        /^(h\d|legend|p|li|img|input)$/.test(x.localName) && x.checkVisibility());
      if (!kopf) continue;
      const bereich = d.createRange();
      bereich.selectNodeContents(kopf);
      const r = bereich.getClientRects()[0] || kopf.getBoundingClientRect();
      const decke = r.height && daraufliegt(kopf, { l: r.left, o: r.top, r: r.right, u: r.bottom });
      if (decke) {
        const flaeche = decke.getBoundingClientRect();
        if (flaeche.width * flaeche.height > 0.5 * breite * hoehe) return [];  // wie bei verdeckt
        raus.push({ ziel: wohin, name: name(kopf), decke: wahl(decke), hoch: Math.round(flaeche.height) });
      }
    }
    w.scrollTo(0, 0);
    return raus;
  }

  /** Wie viel ein Element von dem durchlässt, was hinter ihm liegt: 1 ohne Grund, 0 mit deckender Farbe, einem Bild, einem
   *  Verlauf oder Milchglas; was sich mit Absicht mischt, zählt wie ein Grund. */
  function durchlass(q) {
    const st = stil(q);
    if (st.backgroundImage !== "none" || st.backdropFilter !== "none" || st.mixBlendMode !== "normal"
      || /^(img|video|canvas|svg|iframe|picture|object|embed)$/.test(q.localName)) return 0;
    for (const teil of ["::before", "::after"]) {
      const vor = stil(q, teil);
      if (vor.content !== "none" && vor.content !== "normal" && /absolute|fixed/.test(vor.position)
        && (farbe(vor.backgroundColor)[3] > 0 || vor.backgroundImage !== "none" || vor.backdropFilter !== "none")) return 0;
    }
    return 1 - farbe(st.backgroundColor)[3];
  }

  const schriftAn = (q, x, y) => [...q.childNodes].some((t) => {
    if (t.nodeType !== 3 || !/[\p{L}\p{N}]/u.test(t.data)) return false;
    const bereich = d.createRange();
    bereich.selectNodeContents(t);
    return [...bereich.getClientRects()].some((r) => x >= r.left && x <= r.right && y >= r.top && y <= r.bottom);
  });

  /** Ob an dieser Stelle unter s Schrift der Seite durchscheint: s liegt oben, und dazwischen deckt nichts. stumm: was in
   *  s einen Grund hat und die Maus nicht sieht. */
  function scheint(s, stumm, x, y) {
    const stapel = d.elementsFromPoint(x, y);
    if (!stapel.length || !s.contains(stapel[0]) || stumm.some((r) => x >= r.left && x <= r.right && y >= r.top
      && y <= r.bottom)) return false;
    let rest = 1;
    for (const q of stapel) {
      if (!s.contains(q) && !schwebt(q) && schriftAn(q, x, y)) return true;
      rest *= durchlass(q);
      if (rest <= 0.5) return false;
    }
    return false;
  }

  /** Schrift, die am Fenster klebt und keinen eigenen Grund hat, während der Text der Seite darunter durchrollt:
   *  [{wahl, name, einzeln}], je Element am Fenster einmal, und genannt wird der größte Teil davon, der dort über der
   *  Seite liegt. Nach jedem Stück kommt erst das Programm dran: Manchen Knopf zeigt es nur beim Rollen, und manche
   *  Leiste bekommt ihren Grund erst dann. */
  async function durch() {
    const klebt = [...d.body.querySelectorAll("*")].filter((e) => /fixed|sticky/.test(stil(e).position)
      && /\S/.test(e.textContent)).slice(0, 40);
    const weit = d.documentElement.scrollHeight - hoehe;
    const raus = new Map();
    for (const teil of klebt.length && weit > 20 ? [0.04, 0.2, 0.37, 0.55, 0.73, 0.9, 1] : []) {
      w.scrollTo(0, weit * teil);
      await bild(w);
      for (const s of klebt) {
        if (raus.has(s) || !s.checkVisibility({ visibilityProperty: true, opacityProperty: true })) continue;
        const stumm = [...s.querySelectorAll("*")].slice(0, 60)
          .filter((q) => stil(q).pointerEvents === "none" && durchlass(q) <= 0.5).map((q) => q.getBoundingClientRect());
        const gang = d.createTreeWalker(s, w.NodeFilter.SHOW_TEXT);
        let gefunden = null;
        for (let t = gang.nextNode(), n = 0; t && n < 12; t = gang.nextNode()) {
          const e = t.parentElement;
          const zeichen = e.closest("a, button") ? /[^\s\p{P}]/u : /[\p{L}\p{N}]{2}/u;  // ein Pfeil auf einem Knopf zählt
          if (!zeichen.test(t.data) || schwebt(e) !== s || e.closest("[aria-hidden=true]")
            || !e.checkVisibility({ visibilityProperty: true, opacityProperty: true })) continue;
          let deckt = 1;
          for (let a = e; a; a = a.parentElement) deckt *= +stil(a).opacity;
          if (deckt < 0.5) continue;  // ein Wasserzeichen
          n += 1;
          const bereich = d.createRange();
          bereich.selectNodeContents(t);
          const k = [...bereich.getClientRects()].map((r) => kasten(e, r)).find(Boolean);
          if (!k || k.o < 0 || k.u > hoehe) continue;
          let hier = 0;
          for (const fx of [0.1, 0.3, 0.5, 0.7, 0.9]) {
            for (const fy of [0.35, 0.65]) hier += scheint(s, stumm, k.l + (k.r - k.l) * fx, k.o + (k.u - k.o) * fy);
          }
          if (hier < 2) continue;
          const [x, y] = [(k.l + k.r) / 2, (k.o + k.u) / 2];
          for (gefunden = e; gefunden !== s; gefunden = gefunden.parentElement) {
            const r = gefunden.parentElement.getBoundingClientRect();
            if (x < r.left || x > r.right || y < r.top || y > r.bottom) break;
          }
          break;
        }
        if (gefunden) {
          const teile = [...gefunden.querySelectorAll("*")].filter((q) => /\S/.test(q.textContent));
          raus.set(s, { wahl: wahl(gefunden), name: name(gefunden), einzeln: teile.length < 2 });
        }
      }
    }
    w.scrollTo(0, 0);
    await bild(w);
    return [...raus.values()];
  }

  /** Der Grund unter einem Element an einer Stelle, wie der Mensch ihn sieht; null, wenn er sich nicht sicher sagen
   *  lässt: ein Bild, ein Verlauf, etwas Halbes darüber. */
  function grund(e, x, y) {
    const stapel = d.elementsFromPoint(x, y);
    const i = stapel.indexOf(e);
    if (i < 0) return null;
    if (stapel.slice(0, i).some((s) => !e.contains(s) && (farbe(stil(s).backgroundColor)[3] > 0
      || stil(s).backgroundImage !== "none"))) return null;
    const schichten = [];
    for (const s of stapel.slice(i)) {
      const st = stil(s);
      if (/^(img|video|canvas|svg|iframe|picture|object|embed)$/.test(s.localName)) return null;
      if (st.backgroundImage !== "none" || st.filter !== "none" || st.mixBlendMode !== "normal"
        || st.backdropFilter !== "none") return null;
      for (const teil of ["::before", "::after"]) {
        const vor = stil(s, teil);
        if (vor.content !== "none" && vor.content !== "normal" && /absolute|fixed/.test(vor.position)
          && (farbe(vor.backgroundColor)[3] > 0 || vor.backgroundImage !== "none")) return null;
      }
      if (+st.opacity < 1) return null;
      const f = farbe(st.backgroundColor);
      if (f[3] > 0) schichten.push(f);
      if (f[3] === 1) break;
    }
    if (schichten.at(-1)?.[3] !== 1) {  // bis auf den Grund des Browsers, der im dunklen Modus dunkel sein kann
      const probe = d.createElement("i");
      probe.style.cssText = "position:absolute;background:Canvas";
      d.documentElement.append(probe);
      schichten.push(farbe(stil(probe).backgroundColor));
      probe.remove();
    }
    return schichten.reduceRight((unten, f) => (unten ? ueber(f, unten) : f), null);
  }

  /** Schrift, die sich kaum vom Grund abhebt: [{wahl, name, wert, schrift, grund, besser}], je Farbpaar die erste. */
  function kontraste(grenze) {
    const raus = new Map();
    const gang = d.createTreeWalker(d.body, w.NodeFilter.SHOW_TEXT);
    const gesehen = new Set();
    for (let t = gang.nextNode(), n = 0; t && n < 400; t = gang.nextNode()) {
      const e = t.parentElement;
      if (!/[\p{L}\p{N}]{2}/u.test(t.data) || gesehen.has(e)
        || /^(script|style|noscript|option|template)$/.test(e.localName)) continue;
      gesehen.add(e);
      n += 1;
      const st = stil(e);
      if (e.closest(":disabled, [aria-disabled=true], [aria-hidden=true]") || st.textShadow !== "none"
        || /text/.test(st.backgroundClip) || !e.checkVisibility({ visibilityProperty: true })) continue;
      const bereich = d.createRange();
      bereich.selectNodeContents(t);
      const lies = () => [...bereich.getClientRects()].find((r) => r.width > 1 && r.height > 1);
      let r = lies();
      if (!r) continue;
      if (r.top < 0 || r.bottom > hoehe) {
        hin(e);
        r = lies();
      }
      const k = r && kasten(e, r);
      if (!k || k.o < 0 || k.u > hoehe || k.l < 0 || k.r > breite + 1) continue;
      const hinten = grund(e, (k.l + k.r) / 2, (k.o + k.u) / 2);
      if (!hinten) continue;
      const vorn = ueber(farbe(st.webkitTextFillColor || st.color), hinten);
      const wert = kontrast(vorn, hinten);
      const paar = `${hex(vorn)} ${hex(hinten)}`;
      if (wert < grenze && !raus.has(paar)) {
        raus.set(paar, { wahl: wahl(e), name: name(e), wert: Math.round(wert * 10) / 10, schrift: hex(vorn),
          grund: hex(hinten), besser: besser(vorn, hinten) });
      }
    }
    w.scrollTo(0, 0);
    return [...raus.values()];
  }

  /** Wie hell die Seite ist, und auf einer dunklen die hellen, farblosen Flächen über die ganze Breite. */
  function hell() {
    const probe = d.createElement("i");
    probe.style.background = "Canvas";
    d.documentElement.append(probe);
    let seite = farbe(stil(probe).backgroundColor);
    probe.remove();
    for (const e of [d.documentElement, d.body]) seite = ueber(farbe(stil(e).backgroundColor), seite);
    const teile = [];
    for (const e of helligkeit(seite) < 0.18 ? d.body.querySelectorAll("*") : []) {
      const f = farbe(stil(e).backgroundColor);
      const r = e.getBoundingClientRect();
      if (f[3] < 1 || helligkeit(f) < 0.5 || Math.max(...f.slice(0, 3)) - Math.min(...f.slice(0, 3)) > 40
        || r.width < 0.9 * breite || r.height < 40
        || /^(input|select|textarea|button|img|svg|canvas)$/.test(e.localName)
        || !e.checkVisibility({ visibilityProperty: true }) || !/[\p{L}\p{N}]/u.test(e.innerText || "")) continue;
      if (!teile.some((x) => x.e.contains(e))) teile.push({ e, wahl: wahl(e), name: name(e), farbe: hex(f) });
    }
    return { seite: helligkeit(seite), grund: hex(seite), teile: teile.slice(0, 5).map(({ e, ...rest }) => rest) };
  }

  /** Ob noch zu sehen ist, was am Fenster klebte: Einen Hinweis, den ein Knopf schließt, nimmt der Mensch selbst weg. */
  function noch(wahlen) {
    return Object.fromEntries(wahlen.map((x) => [x, d.querySelector(x)]).map(([x, e]) => [x, Boolean(e && zuSehen(e))]));
  }

  return { erreichbar, knoepfe, quer, gebrochen, leiste, luecke, verdeckt, ende, spruenge, durch, kontraste, hell, noch };
}

/** Zwei Bilder: Was das Programm nach einem Rollen oder Klick ändert, steht dann da. */
function bild(w) {
  return new Promise((fertig) => {
    w.requestAnimationFrame(() => w.requestAnimationFrame(fertig));
    setTimeout(fertig, 120);
  });
}

/** Wartet, bis die Seite steht: zwei Bilder, und keine Datei mehr, die gerade erst dazukam. */
async function steht(w) {
  for (let i = 0, davor = -1; i < 20; i += 1) {
    await bild(w);
    const jetzt = w.performance.getEntriesByType("resource").length;
    if (jetzt === davor || i > 0 && !jetzt) return;
    davor = jetzt;
  }
}

async function ansicht({ seite, breite, hoehe, schema, klicks, speicher, messen, grenze, noch }) {
  document.body.textContent = "";
  localStorage.clear();
  sessionStorage.clear();
  for (const [k, wert] of Object.entries(speicher || {})) localStorage.setItem(k, wert);
  const rahmen = document.createElement("iframe");
  rahmen.style.cssText = `border:0;display:block;width:${breite}px;height:${hoehe}px;color-scheme:${schema}`;
  const geladen = new Promise((fertig) => rahmen.addEventListener("load", fertig, { once: true }));
  rahmen.src = seite;
  document.body.append(rahmen);
  await Promise.race([geladen, warte(8000)]);
  const w = rahmen.contentWindow;
  const messe = new w.CSSStyleSheet();
  messe.replaceSync(MESSE);
  w.document.adoptedStyleSheets = [...w.document.adoptedStyleSheets, messe];
  await steht(w);
  const m = messer(w, breite, hoehe);
  const raus = { fehler: w.__blick || [], geklickt: [] };
  for (const wahl of klicks || []) {
    const knopf = w.document.querySelector(wahl);
    if (!knopf) return { ...raus, weg: true };
    knopf.click();
    await steht(w);
    if (rahmen.contentWindow.location.pathname !== new URL(seite, location).pathname) return { ...raus, weg: true };
  }
  for (const was of messen) raus[was] = await m[was](grenze);
  raus.noch = m.noch(noch);
  const meta = w.document.querySelector('meta[name="viewport" i]');
  return { ...raus, handy: /width\s*=\s*device-width/i.test(meta?.content || ""), fehler: w.__blick || [] };
}

for (;;) {
  let auftrag;
  try {
    auftrag = await (await fetch("/__blick/auftrag", { cache: "no-store" })).json();
  } catch {
    break;
  }
  if (auftrag.nichts) continue;
  if (auftrag.ende) break;
  let antwort;
  try {
    antwort = { wert: await ansicht(auftrag) };
  } catch (fehler) {
    antwort = { fehler: `${fehler?.name}: ${fehler?.message} ${fehler?.stack || ""}`.slice(0, 600) };
  }
  try {
    await fetch("/__blick/antwort", { method: "POST", body: JSON.stringify({ nr: auftrag.nr, ...antwort }) });
  } catch {
    break;
  }
}
window.close();
