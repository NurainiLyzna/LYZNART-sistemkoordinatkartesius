/* LYZNART - halaman AI Tutor (soal bertingkat + bidang koordinat + chat DeepSeek lewat backend) */
(function () {
  "use strict";
  const cfgEl = document.getElementById("tutorConfig");
  if (!cfgEl) return;
  const CFG = JSON.parse(cfgEl.textContent);
  const LOAD = CFG.load;
  const MAX_HINTS = CFG.maxHints;
  const $ = (id) => document.getElementById(id);
  const ic = (n) => window.LYZ.icon(n);
  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", "\"": "&quot;", "'": "&#39;" }[c]));
  const fmt = window.PlaneUtil.fmt;

  // ------------------------------------------------------------ penyimpanan progres (per akun, di perangkat)
  const KEY = "lyznart:tutor:" + (window.LYZ_USER || "tamu");
  const store = (() => {
    let s;
    try { s = JSON.parse(localStorage.getItem(KEY) || "null"); } catch (e) { s = null; }
    // last = diagnosis jawaban terakhir per soal {x, y, kind}, dipakai sebagai konteks AI
    // phase = fase RMT per soal {cur, done[], focus}; wrongTimes = waktu jawaban salah (indikasi coba-coba)
    return Object.assign({ solved: {}, attempts: {}, hints: {}, reflections: {}, last: {}, phase: {}, wrongTimes: {},
      current: null }, s || {});
  })();
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(store)); } catch (e) { /* penuh/diblokir */ } };

  // progres dari database (sumber utama); localStorage hanya cadangan di perangkat
  Object.entries(CFG.progress || {}).forEach(([pid, p]) => {
    if (typeof p.attempts === "number") store.attempts[pid] = p.attempts;
    if (typeof p.hints === "number") store.hints[pid] = p.hints;
    if (Array.isArray(p.solved)) store.solved[pid] = p.solved;
    if (p.last) store.last[pid] = p.last;
    if (p.reflection) store.reflections[pid] = p.reflection;
    if (p.phase) store.phase[pid] = p.phase;
  });
  save();
  function syncServer(pid, data) {
    post("/api/tutor/progress", Object.assign({ problem_id: pid }, data)).catch(() => { /* tersimpan lokal */ });
  }

  // ------------------------------------------------------------ request ke backend Flask
  async function post(url, data) {
    let res;
    try {
      res = await fetch((window.LYZ.base || "") + url, {
        method: "POST", credentials: "same-origin",
        headers: { "Content-Type": "application/json", "X-Requested-With": "LYZNART" },
        body: JSON.stringify(data),
      });
    } catch (e) {
      throw new Error("Tidak dapat terhubung ke server. Periksa koneksi internetmu.");
    }
    let body = null;
    try { body = await res.json(); } catch (e) { /* bukan JSON */ }
    if (!res.ok) throw new Error((body && body.error) || "Terjadi kesalahan (" + res.status + "). Coba lagi ya.");
    return body;
  }

  // ------------------------------------------------------------ soal & level (intrinsic load)
  const problems = CFG.problems;
  const levels = Object.keys(LOAD.intrinsic.levels).map(Number).sort((a, b) => a - b);
  const byLevel = (lv) => problems.filter((p) => p.level === lv);
  const solvedIn = (lv) => byLevel(lv).filter((p) => store.solved[p.id]).length;
  const unlocked = (lv) => lv === levels[0] || solvedIn(lv - 1) >= Math.min(LOAD.intrinsic.unlock_after, byLevel(lv - 1).length);

  let cur = problems.find((p) => p.id === store.current) || problems[0];
  if (!unlocked(cur.level)) cur = problems[0];
  let pick = null;          // titik jawaban siswa {x, y}
  let lastCheck = null;     // {x, y, kind}
  let sentReason = "";      // alasan terakhir yang sudah dikirim ke Kak Lyz (hindari kirim ganda)
  let chat = [];            // riwayat percakapan untuk soal ini (extraneous: dimulai ulang tiap soal)
  let busy = false;

  // ------------------------------------------------------------ bidang koordinat
  const canvas = $("tutorCanvas");
  const plane = new window.Plane(canvas, { range: 8 });
  plane.onResize = draw;

  function draw() {
    plane.draw();
    const solved = !!store.solved[cur.id];
    // jejak gerakan setelah benar (membantu refleksi): titik awal → mendatar → tegak
    if (solved && pick && cur.plot.length === 1) {
      const [sx, sy] = cur.plot[0];
      plane.line(sx, sy, pick.x, sy, { color: "#22d3ee", width: 3, dash: [6, 5] });
      plane.line(pick.x, sy, pick.x, pick.y, { color: "#22d3ee", width: 3, dash: [6, 5] });
    }
    cur.plot.forEach(([x, y, label]) => plane.point(x, y, { label: label + "(" + fmt(x) + ", " + fmt(y) + ")" }));
    if (pick) {
      if (!solved) {
        plane.line(pick.x, 0, pick.x, pick.y, { color: "#a78bfa", dash: [4, 4], width: 1.5 });
        plane.line(0, pick.y, pick.x, pick.y, { color: "#a78bfa", dash: [4, 4], width: 1.5 });
      }
      plane.point(pick.x, pick.y, { color: solved ? "#059669" : "#0891b2", r: 8,
        label: "(" + fmt(pick.x) + ", " + fmt(pick.y) + ")" });
    }
  }

  function setPick(x, y, fromInput) {
    const R = plane.range;
    x = Math.max(-R, Math.min(R, Math.round(x)));
    y = Math.max(-R, Math.min(R, Math.round(y)));
    pick = { x, y };
    if (!fromInput) { $("ansX").value = x; $("ansY").value = y; }
    $("tutorReadout").textContent = "Titikmu: (" + fmt(x) + ", " + fmt(y) + ")";
    draw();
  }

  canvas.addEventListener("pointerdown", (e) => {
    if (store.solved[cur.id]) return;
    const w = plane.eventToWorld(e);
    setPick(w.x, w.y);
  });
  ["ansX", "ansY"].forEach((id) => $(id).addEventListener("input", () => {
    const x = parseInt($("ansX").value, 10), y = parseInt($("ansY").value, 10);
    if (!isNaN(x) && !isNaN(y)) setPick(x, y, true);
  }));

  // ------------------------------------------------------------ tampilan soal
  function renderLevels() {
    document.querySelectorAll(".level-tab").forEach((b) => {
      const lv = Number(b.dataset.level);
      const open = unlocked(lv);
      b.classList.toggle("active", lv === cur.level);
      b.setAttribute("aria-selected", String(lv === cur.level));
      b.classList.toggle("locked", !open);
      b.querySelector(".lock").hidden = open;
      b.title = open ? LOAD.intrinsic.levels[lv].desc
        : "Selesaikan " + LOAD.intrinsic.unlock_after + " soal Level " + (lv - 1) + " dulu ya";
    });
  }

  function showProblem(p) {
    cur = p;
    store.current = p.id; save();
    const list = byLevel(p.level);
    const idx = list.indexOf(p);
    $("probTitle").textContent = "Soal " + (idx + 1) + " dari " + list.length;
    $("probTopic").textContent = p.topic;
    $("probCtx").hidden = !p.context;
    $("probText").textContent = p.text;
    $("probPrev").disabled = idx === 0;
    $("probNext").disabled = idx === list.length - 1;
    $("ansX").value = ""; $("ansY").value = "";
    const reason = $("ansReason"); if (reason) reason.value = "";
    pick = null; lastCheck = store.last[p.id] || null; sentReason = "";
    $("tutorReadout").textContent = "Ketuk bidang untuk menaruh titik jawabanmu.";
    $("feedback").hidden = true;
    $("hintList").innerHTML = "";
    const used = store.hints[p.id] || 0;
    $("hintCount").textContent = used + "/" + MAX_HINTS;
    $("btnHint").disabled = used >= MAX_HINTS;
    $("reflection").hidden = true;
    const solved = !!store.solved[p.id];
    $("btnCheck").disabled = solved;
    if (solved) {
      const [x, y] = store.solved[p.id];
      setPick(x, y);
      showFeedback(true, "Soal ini sudah kamu selesaikan. " + (store.reflections[p.id] ? "" : "Yuk tulis refleksinya!"));
      showReflection();
    }
    // petunjuk yang sudah dibuka ditampilkan lagi (diambil ulang dari server)
    for (let i = 0; i < used; i++) fetchHint(i, true).catch(() => {});
    renderLevels();
    resetChat();
    draw();
    RMT.render();
  }

  function showFeedback(ok, text) {
    const fb = $("feedback");
    fb.hidden = false;
    fb.className = "feedback " + (ok ? "good" : "try");
    fb.innerHTML = ic(ok ? "check" : "bulb") + " <span>" + esc(text) + "</span>";
  }

  function showReflection() {
    const prompts = LOAD.germane.reflection_prompts;
    const n = problems.indexOf(cur) % prompts.length;
    $("reflectPrompt").textContent = prompts[n];
    $("reflectText").value = store.reflections[cur.id] || "";
    const nextP = recommendNext();
    $("btnNextProb").hidden = !nextP;
    $("reflection").hidden = false;
  }

  // Rekomendasi adaptif setelah soal selesai (berdasarkan percobaan & petunjuk; indikasi, bukan kepastian)
  function recommendNext() {
    const efficient = (store.attempts[cur.id] || 0) <= 1 && (store.hints[cur.id] || 0) <= 1;
    const open = (p) => p && unlocked(p.level) && !store.solved[p.id];
    const sameLevel = byLevel(cur.level).filter(open);
    const harder = problems.filter((p) => p.level > cur.level && open(p));
    const contextual = problems.filter((p) => p.context && open(p));
    let next, text;
    if (efficient && (harder.length || contextual.length)) {
      next = contextual.find((p) => p.level >= cur.level) || harder[0] || contextual[0];
      text = "Kamu menyelesaikannya dengan sedikit bantuan. Siap mencoba " +
        (next.context ? "masalah kontekstual dari kehidupan sehari-hari" : "soal yang lebih menantang") + "?";
    } else if (sameLevel.length) {
      next = sameLevel[0];
      text = efficient ? "Mantap! Lanjutkan ke soal berikutnya di level ini."
        : "Kamu sudah berusaha keras. Coba satu soal lagi di level ini untuk memperkuat pemahamanmu.";
    } else {
      // siswa yang masih berjuang diarahkan ke soal non-kontekstual dulu (beban intrinsik lebih ringan)
      next = (efficient ? harder[0] : harder.find((p) => !p.context) || harder[0]) || contextual[0] || null;
      text = !next ? "Semua soal yang terbuka sudah kamu selesaikan. Hebat!"
        : efficient ? "Semua soal di level ini sudah selesai. Lanjut ke level berikutnya!"
          : "Semua soal di level ini sudah selesai. Lanjut pelan-pelan ke level berikutnya, dan pakai petunjuk bila perlu.";
    }
    $("recommend").innerHTML = ic(efficient ? "rocket" : "dumbbell") + " " + esc(text);
    $("btnNextProb").dataset.target = next ? next.id : "";
    $("btnNextProb").textContent = next ? "Ke soal yang disarankan →" : "";
    return next;
  }

  document.querySelectorAll(".level-tab").forEach((b) => b.addEventListener("click", () => {
    const lv = Number(b.dataset.level);
    if (!unlocked(lv)) { window.LYZ.toast(ic("lock") + " " + esc(b.title), "", true); return; }
    if (lv !== cur.level) showProblem(byLevel(lv).find((p) => !store.solved[p.id]) || byLevel(lv)[0]);
  }));
  $("probPrev").addEventListener("click", () => { const l = byLevel(cur.level); showProblem(l[Math.max(0, l.indexOf(cur) - 1)]); });
  $("probNext").addEventListener("click", () => { const l = byLevel(cur.level); showProblem(l[Math.min(l.length - 1, l.indexOf(cur) + 1)]); });
  $("btnNextProb").addEventListener("click", () => {
    const target = problems.find((p) => p.id === $("btnNextProb").dataset.target);
    if (!target) return;
    showProblem(target);
    $("probText").scrollIntoView({ behavior: "smooth", block: "center" });
  });

  // ------------------------------------------------------------ periksa jawaban
  $("answerForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const x = parseInt($("ansX").value, 10), y = parseInt($("ansY").value, 10);
    if (isNaN(x) || isNaN(y)) { showFeedback(false, "Isi nilai x dan y dulu, atau ketuk bidang koordinat."); return; }
    $("btnCheck").disabled = true;
    try {
      const r = await post("/api/tutor/check", { problem_id: cur.id, x, y });
      store.attempts[cur.id] = (store.attempts[cur.id] || 0) + 1;
      lastCheck = { x, y, kind: r.kind };
      store.last[cur.id] = lastCheck;
      const reason = $("ansReason") ? $("ansReason").value.trim() : "";
      if (r.correct) {
        store.solved[cur.id] = [x, y];
        // Output: jawaban benar; tahap lengkap bila siswa juga mengungkapkan alasannya
        RMT.set("output", { focus: null, complete: !!reason });
        showFeedback(true, reason && CFG.status.mode !== "off"
          ? "Tepat sekali! Kak Lyz akan menanggapi alasanmu di kolom percakapan." : r.feedback);
        showReflection();
        renderLevels();
        if (solvedIn(cur.level) === Math.min(LOAD.intrinsic.unlock_after, byLevel(cur.level).length) && levels.includes(cur.level + 1)) {
          window.LYZ.toast(ic("sparkle") + " Level " + (cur.level + 1) + " terbuka!", "", true);
        }
      } else {
        // diagnosis fase (kemungkinan) - kembali ke fase yang perlu diperkuat
        if (r.phase) RMT.set(r.phase, { back: true, focus: r.phase });
        const te = noteWrong();
        showFeedback(false, r.feedback + (te ? " Coba berhenti menebak sebentar: tulis dulu langkahmu satu per satu." : ""));
      }
      save(); renderProgress(); draw();
      discussReason(x, y, r.correct, reason);
    } catch (err) {
      showFeedback(false, err.message);
    } finally {
      $("btnCheck").disabled = !!store.solved[cur.id];
    }
  });

  // ------------------------------------------------------------ petunjuk bertahap (satu per satu)
  async function fetchHint(step, silent) {
    try {
      const r = await post("/api/tutor/hint", { problem_id: cur.id, step });
      const li = document.createElement("li");
      li.dataset.step = step;
      const stage = RMT.byId(r.phase);
      li.innerHTML = "<b>Petunjuk " + (step + 1) + (stage ? " · " + esc(stage.name) : "") + "</b> " + esc(r.hint);
      // urutkan (permintaan bisa selesai tidak berurutan)
      const after = [...$("hintList").children].find((c) => Number(c.dataset.step) > step);
      $("hintList").insertBefore(li, after || null);
      if (!silent) { li.classList.add("new"); if (r.phase) RMT.set(r.phase); }
    } catch (err) {
      if (!silent) showFeedback(false, err.message);
      throw err;
    }
  }
  $("btnHint").addEventListener("click", async () => {
    const used = store.hints[cur.id] || 0;
    if (used >= MAX_HINTS) return;
    $("btnHint").disabled = true;
    try {
      await fetchHint(used);
      store.hints[cur.id] = used + 1; save();
      $("hintCount").textContent = (used + 1) + "/" + MAX_HINTS;
      renderProgress();
    } catch (e) { /* pesan sudah ditampilkan */ }
    $("btnHint").disabled = (store.hints[cur.id] || 0) >= MAX_HINTS;
  });

  // ------------------------------------------------------------ refleksi (germane load)
  $("btnReflect").addEventListener("click", () => {
    const t = $("reflectText").value.trim();
    if (!t) { $("reflectText").focus(); return; }
    store.reflections[cur.id] = t; save(); renderProgress();
    syncServer(cur.id, { reflection: t });
    window.LYZ.toast(ic("heart") + " Refleksi tersimpan", "", true);
  });

  // ------------------------------------------------------------ chat dengan Kak Lyz
  const log = $("chatLog");
  function bubble(role, text, cls) {
    const el = document.createElement("div");
    el.className = "msg " + role + (cls ? " " + cls : "");
    // format ringan: **tebal** dan baris baru (teks selalu di-escape dulu)
    el.innerHTML = esc(text).replace(/\*\*(.+?)\*\*/g, "<b>$1</b>").replace(/\n/g, "<br>");
    log.appendChild(el);
    log.scrollTop = log.scrollHeight;
    return el;
  }
  // tingkat bantuan adaptif dari server (0 ringan, 1 sedang, 2 penuh)
  function showHelp(level) {
    const b = $("helpBadge");
    const names = ["Bantuan ringan", "Bantuan sedang", "Bantuan penuh"];
    b.hidden = !(level in names);
    if (!b.hidden) { b.textContent = names[level]; b.dataset.level = level; }
  }
  function resetChat() {
    showHelp(null);
    chat = [];
    log.innerHTML = "";
    bubble("assistant", "Hai! Aku Kak Lyz. Kita bahas soal ini bareng-bareng, ya. " +
      "Ceritakan dulu: apa yang kamu ketahui dari soal ini, dan apa yang ditanyakan?");
  }
  function tutorState() {
    const st = { attempts: store.attempts[cur.id] || 0, hints: store.hints[cur.id] || 0, solved: !!store.solved[cur.id],
      phase: RMT.phase().cur, trial_error: isTrialError() };
    if (lastCheck) { st.last = [lastCheck.x, lastCheck.y]; st.kind = lastCheck.kind; }
    return st;
  }
  // indikasi coba-coba (fase Output, Bab 4.3): beberapa jawaban salah dalam waktu singkat
  function recentWrong() {
    const win = (CFG.trialError.within_seconds || 90) * 1000, now = Date.now();
    return (store.wrongTimes[cur.id] || []).filter((t) => now - t < win);
  }
  function isTrialError() { return !store.solved[cur.id] && recentWrong().length >= CFG.trialError.wrong_attempts; }
  function noteWrong() {
    store.wrongTimes[cur.id] = recentWrong().concat(Date.now()).slice(-10);
    return isTrialError();
  }
  // Alasan siswa ikut dievaluasi Kak Lyz (germane load): dikirim sebagai pesan siswa, bukan ke system prompt
  function discussReason(x, y, correct, reason) {
    if (CFG.status.mode === "off") return;
    if (reason && reason !== sentReason) {
      if (busy) { bubble("system", "Kak Lyz masih menjawab. Setelah itu, tekan \"Cek alasanku\" ya."); return; }
      sentReason = reason;
      send("Aku menjawab (" + x + ", " + y + ")" + (correct ? " dan kata aplikasi jawabanku benar" : " tapi belum tepat") +
        ". Alasanku: " + reason);
    } else if (correct && !reason) {
      const ask = "Hebat, jawabanmu tepat! Sekarang coba jelaskan ke Kak Lyz: bagaimana caramu menemukan titik itu?";
      bubble("assistant", ask);
      chat.push({ role: "assistant", content: ask });
    }
  }

  async function send(text) {
    text = text.trim();
    if (!text || busy) return;
    if (CFG.status.mode === "off") { bubble("system", "AI tutor belum aktif di server ini."); return; }
    busy = true;
    $("chatSend").disabled = true;
    bubble("user", text);
    chat.push({ role: "user", content: text });
    const typing = bubble("assistant", "Kak Lyz sedang berpikir…", "typing");
    try {
      const solvedBefore = !!store.solved[cur.id];
      const r = await post("/api/tutor", { messages: chat.slice(-20), problem_id: cur.id, state: tutorState() });
      typing.remove();
      bubble("assistant", r.reply, r.mode === "mock" ? "mock" : "");
      chat.push({ role: "assistant", content: r.reply });
      // setelah benar, penjelasan siswa melengkapi fase Output; selain itu ikuti penanda fase dari AI (hanya maju)
      if (solvedBefore) RMT.set("output", { complete: true });
      else if (r.phase) RMT.set(r.phase);
      showHelp(r.help);
    } catch (err) {
      typing.remove();
      chat.pop(); // pesan gagal tidak dimasukkan ke riwayat
      bubble("system", err.message);
    } finally {
      busy = false;
      $("chatSend").disabled = false;
    }
  }
  $("chatForm").addEventListener("submit", (e) => {
    e.preventDefault();
    const t = $("chatInput").value;
    $("chatInput").value = "";
    autoGrow();
    send(t);
  });
  const input = $("chatInput");
  function autoGrow() { input.style.height = "auto"; input.style.height = Math.min(input.scrollHeight, 140) + "px"; }
  input.addEventListener("input", autoGrow);
  input.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); $("chatForm").requestSubmit(); }
  });
  $("chatReset").addEventListener("click", resetChat);
  document.querySelectorAll("#quickReplies [data-say]").forEach((b) => b.addEventListener("click", () => {
    if (b.dataset.say !== "reason") { send(b.dataset.say); return; }
    const reason = $("ansReason") && $("ansReason").value.trim();
    const ans = pick ? " Jawabanku (" + pick.x + ", " + pick.y + ")." : "";
    if (!reason) { $("ansReason").focus(); bubble("system", "Tulis dulu alasanmu di kolom \"Alasanmu\", lalu tekan tombol ini lagi."); return; }
    send("Tolong cek alasanku." + ans + " Alasanku: " + reason);
  }));

  // ------------------------------------------------------------ fase RMT Input-Elaborasi-Output (ringkasan dosen Bab 4.3/5.4)
  const RMT = {
    stages: CFG.rmt || [],
    ids() { return this.stages.map((s) => s.id); },
    byId(id) { return this.stages.find((s) => s.id === id) || null; },
    phase() {
      const ids = this.ids();
      if (!store.phase[cur.id]) store.phase[cur.id] = { cur: ids[0] || null, done: [], focus: null };
      return store.phase[cur.id];
    },
    // opts.back: boleh mundur (diagnosis); opts.focus: fase yang perlu diperkuat; opts.complete: semua fase tuntas
    set(id, opts) {
      opts = opts || {};
      const ids = this.ids(), ph = this.phase();
      const i = ids.indexOf(id), ci = ids.indexOf(ph.cur);
      if (i < 0 || (i < ci && !opts.back)) return;
      ph.cur = id;
      ph.done = opts.complete ? ids.slice() : ids.slice(0, i);
      if ("focus" in opts) ph.focus = opts.focus;
      if (opts.complete) ph.focus = null;
      save(); this.render(); renderProgress();
      syncServer(cur.id, { phase: ph });
    },
    render() {
      if (!this.stages.length) return;
      const ph = this.phase();
      document.querySelectorAll("#rmtBar [data-stage]").forEach((li) => {
        const id = li.dataset.stage, done = ph.done.includes(id);
        li.classList.toggle("done", done);
        li.classList.toggle("current", !done && id === ph.cur);
        li.classList.toggle("focus", !done && id === ph.focus);
      });
      const now = $("rmtNow");
      const s = this.byId(ph.cur);
      if (ph.done.length === this.stages.length) {
        now.innerHTML = ic("check") + " Ketiga tahap berpikir sudah kamu lalui untuk soal ini.";
      } else if (s) {
        now.innerHTML = "<b>Tahap " + esc(s.name) + ":</b> " + esc(s.student) +
          (ph.focus === s.id ? " <span class=\"rmt-focus\">Perlu dicek lagi di tahap ini.</span>" : "");
      }
    },
  };
  window.TutorRMT = RMT;

  // ------------------------------------------------------------ ringkasan perkembangan
  function renderProgress() {
    const stats = levels.map((lv) => "<div><span>Level " + lv + "</span><b>" + solvedIn(lv) + "/" + byLevel(lv).length + "</b></div>");
    const hintsUsed = Object.values(store.hints).reduce((a, b) => a + b, 0);
    const refl = Object.keys(store.reflections).length;
    if (RMT.stages.length) {
      const full = Object.values(store.phase).filter((p) => p.done && p.done.length === RMT.stages.length).length;
      stats.push("<div><span>Tahap I-E-O tuntas</span><b>" + full + "/" + problems.length + "</b></div>");
    }
    stats.push("<div><span>Petunjuk dipakai</span><b>" + hintsUsed + "</b></div>");
    stats.push("<div><span>Refleksi</span><b>" + refl + "</b></div>");
    $("progressStats").innerHTML = stats.join("");
  }

  renderProgress();
  showProblem(cur);
})();
