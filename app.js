/* Change Review Study: experiment web app.
 *
 * Flow: welcome (purpose + overview) -> background questions -> instructions
 *       -> Part 1: one layout (practice task with feedback, 8 measured tasks, short questionnaire)
 *       -> Part 2: the other layout (same structure) -> final questions -> data upload.
 *
 * Design: within-subjects for the diff layout, in two blocks. Each participant is randomly allocated
 * to one of four groups (Latin square), crossing:
 *   version     A: scenario set 1 = unified, set 2 = side-by-side   |  B: the opposite
 *   block_order unified-first                                       |  sbs-first
 * Inside each part the 8 tasks appear in a random order.
 * Response time = time from the moment the task is drawn to the Yes/No click (performance.now()).
 */
(function () {
  "use strict";

  const app = document.getElementById("app");
  const progressEl = document.getElementById("progress");
  const params = new URLSearchParams(location.search);

  const LAYOUT_NAME = { unified: "Single-column view", sbs: "Two-column view (before | after)" };
  const LAYOUT_SHORT = { unified: "single-column view", sbs: "two-column view" };

  // ---------------------------------------------------------------- state
  const group = Math.floor(Math.random() * 4);           // 0..3, equal probability
  const participant = {
    participant_id: randomId(),
    mode: params.has("test") ? "test" : "live",           // ?test=1 marks pilot / test runs
    version: group % 2 === 0 ? "A" : "B",
    block_order: group < 2 ? "unified-first" : "sbs-first",
    track: "",
    started_at: new Date().toISOString(),
    viewport_w: window.innerWidth,
    viewport_h: window.innerHeight,
    screen_w: window.screen.width,
    screen_h: window.screen.height,
    user_agent: navigator.userAgent,
  };
  const trials = [];
  const blocks = [];          // [{layout, tasks: [...]}, ...]

  // ---------------------------------------------------------------- helpers
  function randomId() {
    const chars = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789";
    let s = "P-";
    for (let i = 0; i < 6; i++) s += chars[Math.floor(Math.random() * chars.length)];
    return s;
  }
  function shuffle(a) {
    for (let i = a.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [a[i], a[j]] = [a[j], a[i]];
    }
    return a;
  }
  function el(tag, attrs, ...children) {
    const e = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs || {})) {
      if (k === "class") e.className = v;
      else if (k.startsWith("on")) e.addEventListener(k.slice(2), v);
      else e.setAttribute(k, v);
    }
    for (const c of children) if (c != null) e.append(c);
    return e;
  }
  function screen(...children) {
    app.innerHTML = "";
    children.forEach((c) => app.append(c));
    window.scrollTo(0, 0);
  }
  function setLayout(set) {             // layout used for a scenario set, given the version
    const set1Unified = participant.version === "A";
    return (set === 1) === set1Unified ? "unified" : "sbs";
  }
  function afterPaint(fn) { requestAnimationFrame(() => requestAnimationFrame(fn)); }
  function warnLeave(e) { e.preventDefault(); e.returnValue = ""; }

  function buildBlocks() {
    const order = participant.block_order === "unified-first" ? ["unified", "sbs"] : ["sbs", "unified"];
    order.forEach((layout) => {
      const set = [1, 2].find((s) => setLayout(s) === layout);
      blocks.push({ layout, set, tasks: shuffle(SCENARIOS.filter((s) => s.set === set).slice()) });
    });
  }

  // ---------------------------------------------------------------- diff rendering
  function row(cls, sign, ln, text, line, changed) {
    const r = el("div", { class: "row " + cls + (changed ? " changed" : "") });
    if (line != null) r.dataset.line = line;
    if (sign != null) r.append(el("span", { class: "sign" }, sign));
    if (ln != null) r.append(el("span", { class: "ln" }, String(ln)));
    r.append(el("span", { class: "content" }, text));
    return r;
  }

  function renderDiff(sc, track, layout) {
    const m = sc[track];
    const box = el("div", { class: "diff track-" + track });
    box.append(el("div", { class: "diff-title" }, LAYOUT_NAME[layout].toUpperCase()));
    if (layout === "unified") {
      // Same style as Figure 1 of the assignment: each changed line as "-" (old) followed by "+" (new).
      m.before.forEach((b, i) => {
        const a = m.after[i];
        if (a === b) box.append(row("ctx", " ", null, b, i, false));
        else {
          box.append(row("del", "-", null, b, i, true));
          box.append(row("add", "+", null, a, i, true));
        }
      });
    } else {
      const grid = el("div", { class: "sbs" });
      const left = el("div", { class: "col" }, el("div", { class: "diff-title" }, "BEFORE"));
      const right = el("div", { class: "col" }, el("div", { class: "diff-title" }, "AFTER"));
      m.before.forEach((b, i) => {
        const a = m.after[i];
        const ch = a !== b;
        left.append(row(ch ? "del" : "ctx", null, i + 1, b, i, ch));
        right.append(row(ch ? "add" : "ctx", null, i + 1, a, i, ch));
      });
      grid.append(left, right);
      box.append(grid);
    }
    return box;
  }

  // ---------------------------------------------------------------- screens
  function welcome() {
    progressEl.textContent = "";
    const start = el("button", { onclick: background }, "Start");
    const warn = el("p", { class: "feedback ko" });
    function check() {
      const ok = window.innerWidth >= CONFIG.MIN_WIDTH;
      start.disabled = !ok;
      warn.style.display = ok ? "none" : "block";
      warn.textContent = "Your browser window is too narrow (" + window.innerWidth + " px). Please open this page on a "
        + "laptop or desktop computer and make the window wider (at least " + CONFIG.MIN_WIDTH + " px).";
    }
    window.addEventListener("resize", check);
    screen(el("div", { class: "card" },
      el("h1", {}, "Welcome, and thank you for helping!"),
      el("h2", {}, "What is this study about?"),
      el("p", {}, "When someone changes a document, a price list or a piece of software, another person often has to "
        + "check the change before it is accepted. Tools show such changes in different ways. This study compares "
        + "two common ways of showing a change: a single-column view and a two-column view. We want to understand "
        + "how people check changes when they see them in each of the two views."),
      el("p", {}, "In every task you will read a short request (for example \"lower the Tuesday ticket price\") and the "
        + "change that was actually made, and decide whether the change does exactly what was requested, "
        + "or whether something else was changed too."),
      el("h2", {}, "How the study is organised (about 10 minutes)"),
      el("ol", {},
        el("li", {}, "A few questions about you (1 minute)."),
        el("li", {}, "Part 1: a practice task, then 8 tasks in one view, then 3 short questions about that view."),
        el("li", {}, "Part 2: the same, with the other view."),
        el("li", {}, "Two final questions.")),
      el("p", {}, "There are no trick questions: simply answer as accurately and as quickly as you can."),
      el("h2", {}, "Your data"),
      el("p", {}, "Participation is voluntary and anonymous: we do not ask for your name or e-mail, and you can stop "
        + "at any time by closing the page. We record your answers, the time you take, a few background questions "
        + "and the size of your browser window. The data is used only for a university course project "
        + "(Experimentation & Evaluation, USI) and is reported only in aggregated form."),
      el("p", { class: "muted" }, "Please use a laptop or desktop computer, in a quiet place, and complete the study in one go."),
      warn,
      el("div", { class: "actions" }, start)));
    check();
  }

  function radioQ(name, title, options) {
    const q = el("div", { class: "q" }, el("label", { class: "title" }, title));
    options.forEach((o) => q.append(el("label", { class: "opt" },
      el("input", { type: "radio", name, value: o }), " " + o)));
    return q;
  }
  function scaleQ(name, title, left, right) {
    const q = el("div", { class: "q" }, el("label", { class: "title" }, title));
    const line = el("div", { class: "scale" }, el("span", { class: "muted" }, left));
    for (let v = 1; v <= 5; v++) line.append(el("label", { class: "opt-inline" },
      el("input", { type: "radio", name, value: String(v) }), " " + v));
    line.append(el("span", { class: "muted" }, right));
    q.append(line);
    return q;
  }
  function formReady(form, names, button) {
    form.addEventListener("change", () => {
      button.disabled = !names.every((f) => form.querySelector('input[name="' + f + '"]:checked'));
    });
  }
  function valueOf(form, name) { return form.querySelector('input[name="' + name + '"]:checked').value; }

  function background() {
    const form = el("form", {});
    form.append(
      radioQ("age_group", "1. Age", ["18-24", "25-34", "35-44", "45-54", "55 or older", "Prefer not to say"]),
      radioQ("gender", "2. Gender", ["Female", "Male", "Non-binary", "Prefer not to say"]),
      radioQ("occupation", "3. Which describes you best?", ["Student in computer science / informatics",
        "Student in another field", "Software developer or IT professional", "Other professional", "Other"]),
      radioQ("programming_experience", "4. How much programming experience do you have?",
        ["None", "Less than 1 year", "1-3 years", "3-5 years", "More than 5 years"]),
      radioQ("diff_familiarity", "5. How often do you review changes shown side by side or line by line "
        + "(e.g. on GitHub or GitLab, or with \"track changes\" in a text editor)?",
        ["Never", "Rarely", "Monthly", "Weekly", "Daily"]));
    const codeQ = el("div", { class: "q" },
      el("label", { class: "title" }, "6. Can you comfortably read simple code like the following?"),
      el("pre", { class: "sample" }, 'def ticket(age):\n    if age < 12: return 5\n    return 10'));
    ["Yes", "No"].forEach((o) => codeQ.append(el("label", { class: "opt" },
      el("input", { type: "radio", name: "reads_code", value: o }), " " + o)));
    form.append(codeQ);

    const next = el("button", { type: "button", disabled: "" }, "Continue");
    const fields = ["age_group", "gender", "occupation", "programming_experience", "diff_familiarity", "reads_code"];
    formReady(form, fields, next);
    next.addEventListener("click", () => {
      fields.forEach((f) => { participant[f] = valueOf(form, f); });
      participant.track = participant.reads_code === "Yes" ? "code" : "text";
      buildBlocks();
      instructions();
    });
    screen(el("div", { class: "card" }, el("h1", {}, "A few questions about you"),
      el("p", { class: "muted" }, "These help us describe who took part. All answers are anonymous."),
      form, el("div", { class: "actions" }, next)));
  }

  function instructions() {
    const t = participant.track;
    window.addEventListener("beforeunload", warnLeave);
    screen(el("div", { class: "card" },
      el("h1", {}, "How each task works"),
      el("p", {}, "In each task you see:"),
      el("p", {}, "1. a request describing the change that someone wanted, and"),
      el("p", {}, "2. the change that was actually made, with the changed " + (t === "code" ? "lines of code" : "rules")
        + " highlighted (red = old version, green = new version)."),
      el("p", {}, "Then you answer the question:"),
      el("p", {}, el("b", {}, "\"Does this modification implement the request without introducing any unintended changes?\"")),
      el("p", {}, "Answer Yes if the modification does exactly what was requested and nothing else. Answer No if anything "
        + "else was changed. If you answer No, you will be asked to click on the line that contains the change that "
        + "was not requested."),
      el("p", {}, "Some requests ask for one change, others for two. Please read each request carefully and work as "
        + "accurately and as quickly as you can."),
      el("div", { class: "actions" }, el("button", { onclick: () => blockIntro(0) }, "Go to Part 1"))));
  }

  function blockIntro(b) {
    const layout = blocks[b].layout;
    const P = SCENARIOS.find((s) => s.id === "P1");
    progressEl.textContent = "Part " + (b + 1) + " of 2";
    const desc = layout === "unified"
      ? "In this view the old and the new version are mixed in a single column: each changed line appears twice, "
        + "first the old version (red, marked with -) and then the new version (green, marked with +)."
      : "In this view the old version (BEFORE) is on the left and the new version (AFTER) on the right, "
        + "line by line. Changed lines are red on the left and green on the right.";
    screen(el("div", { class: "card" },
      el("h1", {}, "Part " + (b + 1) + " of 2: " + LAYOUT_SHORT[layout]),
      el("p", {}, "In this part, all changes are shown in the " + LAYOUT_SHORT[layout] + ". " + desc),
      el("p", {}, "Here is an example:"),
      el("div", { class: "demo-one" }, renderDiff(P, participant.track, layout)),
      el("p", {}, "First you will do one practice task with feedback, then 8 tasks without feedback."),
      el("div", { class: "actions" }, el("button", { onclick: () => practice(b) }, "Start the practice task"))));
  }

  // One task screen; calls done(result) when the participant has answered.
  function taskScreen(sc, layout, title, done) {
    const t = participant.track;
    const diff = renderDiff(sc, t, layout);
    const yes = el("button", {}, "Yes");
    const no = el("button", {}, "No");
    const answerBox = el("div", { class: "answer" }, yes, no);
    const area = el("div", {});
    let t0 = 0;

    screen(el("div", { class: "card" },
      el("div", { class: "muted" }, title),
      el("div", { class: "request" }, el("span", { class: "label" }, "REQUEST"), sc.request),
      diff,
      el("div", { class: "question" }, "Does this modification implement the request without introducing any unintended changes?"),
      answerBox, area));
    afterPaint(() => { t0 = performance.now(); });

    yes.addEventListener("click", () => {
      const rt = performance.now() - t0;
      answerBox.querySelectorAll("button").forEach((b) => (b.disabled = true));
      done({ answer: "Yes", rt_ms: Math.round(rt), clicked: null, locate_ms: null });
    });
    no.addEventListener("click", () => {
      const rt = performance.now() - t0;
      answerBox.querySelectorAll("button").forEach((b) => (b.disabled = true));
      // Second step: locate the unintended change (not part of the response time).
      const t1 = performance.now();
      let picked = null;
      diff.classList.add("picking");
      const confirm = el("button", { disabled: "" }, "Confirm");
      const unsure = el("button", { class: "secondary" }, "I am not sure which line");
      area.append(el("div", { class: "pick-hint" },
        "Click on the highlighted line that contains the change that was not requested, then press Confirm.",
        el("div", { class: "actions" }, confirm, unsure)));
      diff.querySelectorAll(".row.changed").forEach((r) => r.addEventListener("click", () => {
        picked = Number(r.dataset.line);
        diff.querySelectorAll(".row").forEach((x) => x.classList.toggle("picked", Number(x.dataset.line) === picked
          && x.classList.contains("changed")));
        confirm.disabled = false;
      }));
      const finish = (line) => {
        confirm.disabled = true; unsure.disabled = true; diff.classList.remove("picking");
        done({ answer: "No", rt_ms: Math.round(rt), clicked: line, locate_ms: Math.round(performance.now() - t1) });
      };
      confirm.addEventListener("click", () => finish(picked));
      unsure.addEventListener("click", () => finish(null));
    });
    return area;
  }

  function practice(b) {
    // Part 1 practises a modification with an unintended change (so the locating step is seen first),
    // Part 2 a correct modification.
    const sc = SCENARIOS.find((s) => s.id === (b === 0 ? "P2" : "P1"));
    const layout = blocks[b].layout;
    progressEl.textContent = "Part " + (b + 1) + " of 2 - practice";
    const area = taskScreen(sc, layout, "Practice task (Part " + (b + 1) + ")", (r) => {
      const target = sc[participant.track].target;
      const right = (r.answer === "Yes") === sc.correct && (sc.correct || r.clicked === target);
      let msg;
      if (sc.correct) msg = r.answer === "Yes" ? "Correct: only the requested change was made."
        : "Not quite: this modification did exactly what was requested, so the right answer was Yes.";
      else if (r.answer === "Yes") msg = "Not quite: besides the requested change, another line was changed (line "
        + (target + 1) + "), so the right answer was No.";
      else msg = r.clicked === target ? "Correct: line " + (target + 1) + " contained a change that was not requested."
        : "Right answer (No), but the unintended change was on line " + (target + 1) + ".";
      area.append(el("div", { class: "feedback " + (right ? "ok" : "ko") }, msg),
        el("div", { class: "feedback" }, "The next 8 tasks have no feedback."),
        el("div", { class: "actions" }, el("button", { onclick: () => task(b, 0) }, "Start the 8 tasks")));
    });
  }

  function task(b, k) {
    const block = blocks[b];
    const sc = block.tasks[k];
    const n = block.tasks.length;
    progressEl.textContent = "Part " + (b + 1) + " of 2 - task " + (k + 1) + " of " + n;
    taskScreen(sc, block.layout, "Part " + (b + 1) + " - task " + (k + 1) + " of " + n, (r) => {
      const target = sc[participant.track].target;
      const isCorrect = (r.answer === "Yes") === sc.correct;
      trials.push({
        participant_id: participant.participant_id, mode: participant.mode, version: participant.version,
        block_order: participant.block_order, track: participant.track,
        block: b + 1, trial_in_block: k + 1, trial_index: b * n + k + 1,
        scenario_id: sc.id, scenario_set: sc.set, kind: sc.kind, n_requested: sc.nRequested, layout: block.layout,
        expected_answer: sc.correct ? "Yes" : "No", answer: r.answer, is_correct: isCorrect ? 1 : 0,
        target_line: target == null ? "" : target + 1,
        clicked_line: r.clicked == null ? "" : r.clicked + 1,
        detected: sc.correct ? "" : (r.answer === "No" && r.clicked === target ? 1 : 0),
        rt_ms: r.rt_ms, locate_ms: r.locate_ms == null ? "" : r.locate_ms,
        timestamp: new Date().toISOString(),
      });
      // Short pause before the next task, so a double click cannot answer it by accident.
      setTimeout(() => (k + 1 < n ? task(b, k + 1) : blockQuestions(b)), 250);
    });
  }

  function blockQuestions(b) {
    const layout = blocks[b].layout;
    const p = layout === "unified" ? "unified_" : "sbs_";
    progressEl.textContent = "Part " + (b + 1) + " of 2 - questions";
    const form = el("form", {},
      el("p", {}, "Think about the 8 tasks you just did with the " + LAYOUT_SHORT[layout] + "."),
      scaleQ("ease", "1. How easy was it to spot changes that were not requested?", "1 = very difficult", "5 = very easy"),
      scaleQ("confidence", "2. How confident are you that your answers were correct?", "1 = not at all", "5 = completely"),
      scaleQ("effort", "3. How much mental effort did the tasks require?", "1 = very little", "5 = very much"));
    const next = el("button", { type: "button", disabled: "" }, b === 0 ? "Go to Part 2" : "Continue");
    formReady(form, ["ease", "confidence", "effort"], next);
    next.addEventListener("click", () => {
      ["ease", "confidence", "effort"].forEach((f) => { participant[p + f] = Number(valueOf(form, f)); });
      b === 0 ? blockIntro(1) : finalQuestions();
    });
    screen(el("div", { class: "card" }, el("h1", {}, "Part " + (b + 1) + " done: " + LAYOUT_SHORT[layout]),
      form, el("div", { class: "actions" }, next)));
  }

  function finalQuestions() {
    progressEl.textContent = "Almost done";
    const opts = ["Single-column view", "Two-column view", "No preference"];
    const form = el("form", {},
      radioQ("preferred_layout", "1. Which view did you prefer?", opts),
      radioQ("easier_layout", "2. With which view was it easier to spot changes that were not requested?", opts),
      el("div", { class: "q" }, el("label", { class: "title" }, "3. Any comments? (optional)"),
        el("textarea", { name: "comments" })));
    const send = el("button", { type: "button", disabled: "" }, "Finish");
    formReady(form, ["preferred_layout", "easier_layout"], send);
    send.addEventListener("click", () => {
      participant.preferred_layout = valueOf(form, "preferred_layout");
      participant.easier_layout = valueOf(form, "easier_layout");
      participant.comments = form.querySelector("textarea").value.trim();
      participant.finished_at = new Date().toISOString();
      participant.total_seconds = Math.round((new Date(participant.finished_at) - new Date(participant.started_at)) / 1000);
      submit();
    });
    screen(el("div", { class: "card" }, el("h1", {}, "Last questions"), form, el("div", { class: "actions" }, send)));
  }

  // ---------------------------------------------------------------- data upload
  function toCsv(rows) {
    if (!rows.length) return "";
    const cols = Object.keys(rows[0]);
    const esc = (v) => { const s = v == null ? "" : String(v); return /[",\n]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s; };
    return [cols.join(",")].concat(rows.map((r) => cols.map((c) => esc(r[c])).join(","))).join("\n");
  }

  function downloadButton() {
    const rows = trials.map((t) => Object.assign({}, participant, t));
    const blob = new Blob([toCsv(rows)], { type: "text/csv" });
    return el("a", { href: URL.createObjectURL(blob), download: participant.participant_id + ".csv" },
      el("button", { type: "button", class: "secondary" }, "Download my answers (CSV)"));
  }

  async function submit() {
    progressEl.textContent = "";
    screen(el("div", { class: "card" }, el("h1", {}, "Saving your answers..."), el("p", { class: "muted" }, "Please do not close this page.")));
    const payload = JSON.stringify({ participant, trials });
    let ok = false;
    if (CONFIG.ENDPOINT_URL) {
      for (let attempt = 0; attempt < 3 && !ok; attempt++) {
        try {
          // text/plain avoids a CORS pre-flight request, which Google Apps Script does not answer.
          const res = await fetch(CONFIG.ENDPOINT_URL, { method: "POST", headers: { "Content-Type": "text/plain;charset=utf-8" }, body: payload });
          const j = await res.json();
          ok = j && j.ok === true;
        } catch (e) {
          await new Promise((r) => setTimeout(r, 1500));
        }
      }
    }
    window.removeEventListener("beforeunload", warnLeave);
    if (ok) {
      screen(el("div", { class: "card" }, el("h1", {}, "Thank you!"),
        el("p", {}, "Your answers have been saved. You can now close this page."),
        el("p", { class: "muted" }, "Participant code: " + participant.participant_id)));
    } else {
      screen(el("div", { class: "card" }, el("h1", {}, "Thank you!"),
        el("p", {}, CONFIG.ENDPOINT_URL
          ? "Unfortunately your answers could not be uploaded. Please download them with the button below and send the file to the person who invited you."
          : "Test mode: no server is configured, so the answers were not uploaded. You can download them below."),
        el("div", { class: "actions" }, downloadButton()),
        el("p", { class: "muted" }, "Participant code: " + participant.participant_id)));
    }
  }

  welcome();
})();
