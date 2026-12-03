// Chat page: send the situation/message and optional answers, then show what comes back.

const state = {message: "", situation: null, clarify_answer: null};
const results = document.getElementById("results");
const narrow = document.getElementById("narrow");
const panel = document.getElementById("results-panel");
const updateWrap = document.getElementById("update-wrap");

const ALERT_TITLES = {
  crisis: "If you're thinking about suicide or are in crisis, please reach out now",
  overdose: "If someone may be overdosing, call 911 now",
  domestic_violence: "If someone is hurting or threatening you, help is available 24/7",
  minor: "If you're under 18, call 211",
};

function answers() {
  const a = {};
  for (const name of ["household", "gender", "age_group", "veteran"]) {
    const el = narrow.querySelector(`input[name="${name}"]:checked`);
    if (el) a[name] = el.value;
  }
  return a;
}

async function send() {
  if (!panel.open) panel.showModal();
  updateWrap.hidden = true;
  results.innerHTML = `<p class="muted">Looking...</p>`;
  const body = {
    message: state.message, situation: state.situation, clarify_answer: state.clarify_answer,
    helping_other: document.getElementById("helping").checked, answers: answers(),
  };
  try {
    const res = await fetch("/api/chat", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(body)});
    if (!res.ok) throw new Error(res.status);
    render(await res.json());
  } catch (e) {
    results.innerHTML = `<p class="alert">Something went wrong. You can always call <a href="tel:211">211</a> for help finding resources.</p>`;
  }
}

function render(d) {
  const parts = [];
  for (const a of d.alerts) {
    parts.push(`<div class="alert"><h2>${esc(ALERT_TITLES[a.type] || "Help is available")}</h2><ul>${contactList(a.contacts)}</ul></div>`);
  }
  if (d.clarify) {
    parts.push(`<div class="clarify"><p><strong>${esc(d.clarify.question)}</strong></p>
      <div class="clarify-options">${d.clarify.options.map(o => `<button type="button" data-clarify="${esc(o.value)}">${esc(o.label)}</button>`).join("")}</div>
      <p class="small-print">If someone is hurting or threatening you:</p><ul class="small-print">${contactList(d.clarify.small_print)}</ul></div>`);
    results.innerHTML = parts.join("");
    panel.scrollTop = 0;
    return;
  }
  for (const n of d.notes) parts.push(`<p class="note">${esc(n)}</p>`);
  if (d.start_here.length) {
    parts.push(`<h2>Start here</h2>${d.start_here.map(renderCard).join("")}`);
  }
  if (d.warming_centers.length) {
    parts.push(`<h2>Walk-in warming centers open tonight</h2><p class="hint">No referral needed. Adults 18+. Call ahead to check there is space.</p>${d.warming_centers.map(renderCard).join("")}`);
  }
  if (d.other_options.length) {
    const first = d.other_options.slice(0, 4), rest = d.other_options.slice(4);
    parts.push(`<h2>Other options</h2>${first.map(renderCard).join("")}`);
    if (rest.length) parts.push(`<details><summary>Show ${rest.length} more</summary>${rest.map(renderCard).join("")}</details>`);
  }
  if (d.support.length) {
    const lines = d.support.filter(s => s.phone && !s.id);
    const cards = d.support.filter(s => s.id);
    parts.push(`<div class="support"><h2>If this is weighing on you</h2><p>Support is available for anyone, any time.</p><ul>${contactList(lines)}</ul>${cards.map(renderCard).join("")}</div>`);
  }
  if (d.small_print) {
    parts.push(`<p class="small-print">If someone is hurting or threatening you:</p><ul class="small-print">${contactList(d.small_print)}</ul>`);
  }
  if (d.matched_by === "ai") parts.push(`<p class="matched-by">Matched using AI.</p>`);
  if (d.matched_by === "keywords") parts.push(`<p class="matched-by">Matched using keywords.</p>`);
  results.innerHTML = parts.join("");
  panel.scrollTop = 0;
}

document.querySelectorAll("[data-situation]").forEach(btn => btn.addEventListener("click", () => {
  document.querySelectorAll("[data-situation]").forEach(b => b.setAttribute("aria-pressed", "false"));
  btn.setAttribute("aria-pressed", "true");
  state.situation = btn.dataset.situation;
  state.message = document.getElementById("message").value;
  state.clarify_answer = null;
  send();
}));

document.getElementById("ask").addEventListener("submit", e => {
  e.preventDefault();
  state.message = document.getElementById("message").value;
  state.situation = null;
  state.clarify_answer = null;
  document.querySelectorAll("[data-situation]").forEach(b => b.setAttribute("aria-pressed", "false"));
  send();
});

results.addEventListener("click", e => {
  const b = e.target.closest("[data-clarify]");
  if (b) { state.clarify_answer = b.dataset.clarify; send(); }
});

// Answers can be given before or after searching; after a search, a button shows updated results.
const searched = () => Boolean(state.situation || state.message.trim());
narrow.addEventListener("change", () => { if (searched()) updateWrap.hidden = false; });
document.getElementById("clear-answers").addEventListener("click", () => {
  narrow.querySelectorAll("input").forEach(i => { i.checked = false; });
  if (searched()) updateWrap.hidden = false;
});
document.getElementById("update-results").addEventListener("click", send);

// Results panel: close with the X, "Back to search", or Esc (built into <dialog>).
for (const id of ["close-results", "close-results-2"]) {
  document.getElementById(id).addEventListener("click", () => panel.close());
}
document.getElementById("refine").addEventListener("click", () => {
  panel.close();
  narrow.hidden = false;
  document.getElementById("narrow-reopen").hidden = true;
  narrow.scrollIntoView({behavior: "smooth", block: "start"});
  narrow.querySelector("input").focus({preventScroll: true});
});

// Skip: hide the questions and clear any answers; a link brings them back.
const reopen = document.getElementById("narrow-reopen");
document.getElementById("skip-questions").addEventListener("click", () => {
  narrow.querySelectorAll("input").forEach(i => { i.checked = false; });
  narrow.hidden = true;
  reopen.hidden = false;
  if (searched()) updateWrap.hidden = false;
});
document.getElementById("show-questions").addEventListener("click", () => {
  narrow.hidden = false;
  reopen.hidden = true;
});

// Privacy note: say plainly when messages go to the AI service.
fetch("/api/status").then(r => r.json()).then(s => {
  if (s.ai) {
    document.getElementById("privacy").textContent =
      "We don't save what you type. To find matching resources, your message is sent to an AI service " +
      "(Groq), which doesn't keep it. Please leave out names, addresses and other details that identify you.";
  }
}).catch(() => {});
