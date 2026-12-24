const EXAMPLES = {
  fr: ["fin ghadi?", "عافاك عاوني فهاد الخدمة", "ma3ndich lwa9t daba", "غدا غادي نمشي للسوق مع ماما"],
  ary: ["Je t'aime beaucoup", "Combien ça coûte ?", "Rencontrons-nous ce soir", "Je veux visiter le Maroc"],
};
const HOLDER = { fr: "Écris en darija", ary: "Écris en français" };
const STORE = "terjemli-recent";

export default function ({ parentElement, data, setTriggerValue }) {
  const root = parentElement.querySelector(".tj");
  if (!root) return;
  const $ = (s) => root.querySelector(s);
  let ui = root._ui;

  if (!ui) {
    // dir "fr" = darija -> french, "ary" = french -> darija
    ui = root._ui = { dir: "fr", id: 0, waiting: 0, timer: 0, slow: 0, last: "", recent: [] };
    const box = $("textarea"), out = $(".tj-result");
    const hasArabic = (t) => /[\u0600-\u06FF]/.test(t);

    // correction form
    const fix = $(".tj-fix"), better = $("#tj-better");
    const fixOpen = (open) => {
      fix.hidden = !open; $(".tj-wrong").setAttribute("aria-expanded", open);
      fix.querySelector(".tj-go").disabled = false;
    };
    $(".tj-wrong").onclick = () => {
      const open = fix.hidden; fixOpen(open); $(".tj-thanks").hidden = true;
      if (open) { better.value = out.textContent.replaceAll("\u00a0", " "); better.dir = hasArabic(better.value) ? "rtl" : "ltr"; better.focus(); better.select(); }
    };
    $(".tj-cancel").onclick = () => fixOpen(false);
    better.addEventListener("keydown", (e) => e.stopPropagation());
    better.addEventListener("input", () => { better.dir = hasArabic(better.value) ? "rtl" : "ltr"; });
    ui.thank = (text, bad) => { const t = $(".tj-thanks"); t.textContent = text; t.classList.toggle("bad", !!bad); t.hidden = false; };
    fix.addEventListener("submit", (e) => {
      e.preventDefault();
      const output = out.textContent.replaceAll("\u00a0", " "), correction = better.value.trim();
      if (!correction || correction === output) { ui.thank("Change la traduction avant de l'envoyer.", true); better.focus(); return; }
      ui.fixing = ++ui.id; $(".tj-thanks").hidden = true; fix.querySelector(".tj-go").disabled = true;
      ui.trigger("correction", { id: ui.fixing, source: ui.asked, output, correction, dir: ui.dir });
    });
    ui.fixed = (ok) => {
      ui.fixing = 0; fixOpen(!ok);
      if (ok) { $(".tj-wrong").hidden = true; ui.thank("Merci ! Ta correction est enregistrée."); }
      else ui.thank("La correction n'est pas partie. Essaie encore dans un moment.", true);
    };

    const grow = () => {
      const t = box.value;
      box.dir = hasArabic(t) ? "rtl" : "ltr";
      box.style.height = "auto"; box.style.height = box.scrollHeight + "px";
      $(".tj-clear").hidden = !t; $(".tj-count").textContent = t.length + " / 400";
    };
    ui.show = (text, kind = "") => {
      const shown = ui.dir === "fr" ? text.replace(/ ([?!:;])/g, "\u00a0$1") : text;
      out.textContent = shown;
      out.className = "tj-result " + kind + (text.length > 110 && !kind ? " long" : "");
      out.dir = !kind && hasArabic(text) ? "rtl" : "ltr";
      out.lang = !kind && ui.dir === "ary" ? "ary" : "fr";
      $(".tj-wait").hidden = true;
      $(".tj-actions").hidden = !text || !!kind;
      $(".tj-say").hidden = ui.dir !== "fr" || !("speechSynthesis" in window);
      $(".tj-said").textContent = "";
      fixOpen(false); $(".tj-thanks").hidden = true; $(".tj-wrong").hidden = !ui.canFix;
    };
    ui.read = (t) => { $(".tj-read").hidden = !t; $(".tj-read").textContent = (t || "").replaceAll("?", "؟"); };
    ui.done = () => { ui.waiting = 0; clearTimeout(ui.slow); out.classList.remove("busy"); };
    const empty = () => { clearTimeout(ui.timer); ui.done(); ui.last = ""; ui.read(""); ui.show(""); };

    ui.send = () => {
      clearTimeout(ui.timer);
      const text = box.value.trim();
      if (!text) { empty(); box.focus(); return; }
      if (ui.last === ui.dir + text) return;
      ui.last = ui.dir + text; ui.waiting = ++ui.id; ui.asked = text;
      if (out.textContent && !out.classList.contains("note")) out.classList.add("busy");
      else { ui.show(""); $(".tj-wait").hidden = false; }
      clearTimeout(ui.slow);
      ui.slow = setTimeout(() => ui.show("Le traducteur se réveille. La première traduction peut prendre une minute.", "note"), 7000);
      ui.trigger("request", { id: ui.id, text, dir: ui.dir });
    };
    // voice: the speech recognition of the browser writes the text, then we translate it
    const Speech = window.SpeechRecognition || window.webkitSpeechRecognition;
    const mic = $(".tj-mic");
    let ear = null;
    const micLook = (on) => {
      mic.classList.toggle("on", on); mic.setAttribute("aria-pressed", on);
      mic.querySelector("span").textContent = on ? "Arrêter" : "Parler";
      box.placeholder = on ? "Je t'écoute…" : HOLDER[ui.dir];
    };
    ui.stopMic = () => { if (ear) { const e = ear; ear = null; e.abort(); micLook(false); } };
    const MIC_ERRORS = {
      "not-allowed": "Le micro est bloqué. Autorise-le dans les réglages du navigateur, puis appuie sur Parler.",
      "service-not-allowed": "Ce navigateur ne permet pas la dictée ici. Essaie avec Chrome.",
      "language-not-supported": "Ce navigateur ne connaît pas l'arabe marocain. Essaie avec Chrome.",
      "audio-capture": "Aucun micro trouvé sur cet appareil.",
      "network": "La dictée a besoin d'Internet. Vérifie ta connexion.",
      "no-speech": "Je n'ai rien entendu. Appuie sur Parler et rapproche-toi du micro.",
    };
    if (Speech) {
      mic.hidden = false;
      mic.onclick = () => {
        if (ear) { ear.stop(); return; }              // finish and translate
        box.value = ""; grow(); empty();
        const me = ear = new Speech();
        me.lang = ui.dir === "fr" ? "ar-MA" : "fr-FR";
        me.interimResults = true; me.continuous = false; me.maxAlternatives = 1;
        let problem = "";
        me.onresult = (e) => {
          if (ear !== me) return;
          box.value = Array.from(e.results, (r) => r[0].transcript).join(" ").trim().slice(0, 400); grow();
        };
        me.onerror = (e) => { problem = e.error; };
        me.onend = () => {
          if (ear !== me) return;
          ear = null; micLook(false);
          if (box.value.trim()) ui.send();
          else ui.show(MIC_ERRORS[problem] || MIC_ERRORS["no-speech"], "note");
        };
        micLook(true);
        try { me.start(); } catch { ear = null; micLook(false); }
      };
    }
    ui.setDir = (dir) => {
      ui.dir = dir;
      ui.stopMic();
      $(".tj-from").textContent = dir === "fr" ? "Darija" : "Français";
      $(".tj-to").textContent = dir === "fr" ? "Français" : "Darija";
      box.placeholder = HOLDER[dir]; box.lang = dir === "fr" ? "ary" : "fr";
      $(".tj-examples").replaceChildren(...EXAMPLES[dir].map((e) => {
        const b = document.createElement("button"); b.type = "button"; b.textContent = e; b.dir = "auto";
        b.onclick = () => { box.value = e; grow(); ui.send(); };
        return b;
      }));
      grow();
    };

    // last translations: kept only in this browser
    const save = () => { try { localStorage.setItem(STORE, JSON.stringify(ui.recent)); } catch {} };
    const drawRecent = () => {
      $(".tj-recent").hidden = !ui.recent.length;
      $(".tj-recent ul").replaceChildren(...ui.recent.map((r) => {
        const li = document.createElement("li"), b = document.createElement("button"); b.type = "button";
        for (const t of [r.from, r.to]) { const x = document.createElement("bdi"); x.textContent = t; b.append(x); }
        b.onclick = () => {
          if (ui.dir !== r.dir) { $(".tj-swap").classList.toggle("turn"); empty(); ui.setDir(r.dir); }
          box.value = r.from; grow(); ui.send(); $(".tj-title").scrollIntoView({ block: "start" });
        };
        li.append(b); return li;
      }));
    };
    ui.keep = (from, to) => {
      ui.recent = [{ from, to, dir: ui.dir }, ...ui.recent.filter((r) => r.from !== from || r.dir !== ui.dir)].slice(0, 5);
      save(); drawRecent();
    };
    try { const r = JSON.parse(localStorage.getItem(STORE) || "[]"); if (Array.isArray(r)) ui.recent = r.filter((x) => x && x.from && x.to && EXAMPLES[x.dir]).slice(0, 5); } catch {}
    $(".tj-forget").onclick = () => { ui.recent = []; save(); drawRecent(); };

    box.addEventListener("input", () => {
      ui.stopMic();
      grow(); clearTimeout(ui.timer);
      if (!box.value.trim()) return empty();
      ui.timer = setTimeout(ui.send, 1100);
    });
    box.addEventListener("keydown", (e) => { e.stopPropagation(); if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); ui.send(); } });
    $(".tj-go").onclick = ui.send;
    $(".tj-clear").onclick = () => { ui.stopMic(); box.value = ""; grow(); empty(); box.focus(); };
    $(".tj-swap").onclick = (e) => {
      const text = $(".tj-actions").hidden ? "" : out.textContent.replaceAll("\u00a0", " ");
      e.currentTarget.classList.toggle("turn"); empty(); box.value = text;
      ui.setDir(ui.dir === "fr" ? "ary" : "fr");
      if (text) ui.send();
    };
    const say = (t) => { $(".tj-said").textContent = t; setTimeout(() => ($(".tj-said").textContent = ""), 1800); };
    const copy = async () => {
      try { await navigator.clipboard.writeText(out.textContent); $(".tj-copy").classList.add("ok"); say("Copié"); setTimeout(() => $(".tj-copy").classList.remove("ok"), 1800); }
      catch { getSelection().selectAllChildren(out); say("Texte sélectionné"); }
    };
    $(".tj-copy").onclick = copy;
    $(".tj-share").onclick = async () => {
      const text = box.value.trim() + "\n" + out.textContent;
      if (navigator.share) { try { await navigator.share({ text }); } catch {} }
      else window.open("https://wa.me/?text=" + encodeURIComponent(text), "_blank", "noopener");
    };
    $(".tj-say").onclick = () => {
      const u = new SpeechSynthesisUtterance(out.textContent); u.lang = "fr-FR"; u.rate = 0.95;
      speechSynthesis.cancel(); speechSynthesis.speak(u);
    };
    $(".tj-toabout").onclick = (e) => { e.preventDefault(); $(".tj-about").scrollIntoView({ behavior: "smooth" }); };
    let width = 0;
    new ResizeObserver(() => { if (root.offsetWidth !== width) { width = root.offsetWidth; grow(); } }).observe(root);
    ui.setDir("fr"); ui.show(""); drawRecent();
  }

  ui.trigger = setTriggerValue;
  const { answer, saved, corrections } = data || {};
  ui.canFix = !!corrections;
  if (saved && saved.id && saved.id === ui.fixing) ui.fixed(saved.ok);
  data = answer;
  if (data && data.id && data.id === ui.waiting) {
    ui.done(); ui.read(data.read_as);
    if (data.error) { ui.last = ""; ui.show("La traduction n'est pas arrivée. Appuie encore sur Traduire.", "note"); }
    else if (!data.text) ui.show("Écris au moins un mot à traduire.", "note");
    else { ui.show(data.text); ui.keep(ui.asked, data.text); }
  }
}
