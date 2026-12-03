// Shared helpers for the chat page and the directory page.

function esc(s) {
  return String(s ?? "").replace(/[&<>"']/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c]));
}

// Escape, then turn phone numbers and web addresses into links.
function linkify(text) {
  let s = esc(text);
  s = s.replace(/https?:\/\/[^\s<)]+[^\s<).,;]/g, url => `<a href="${url}" target="_blank" rel="noopener">${url}</a>`);
  s = s.replace(/(?<![\w/.-])((?:1-)?\(?\d{3}\)?[\s.-]\d{3}[-.]\d{4})(?:\s*(?:x|ext\.?)\s*(\d+))?/g, (m, num, ext) => {
    const digits = num.replace(/\D/g, "");
    const tel = (digits.length === 10 ? "+1" : "+") + digits + (ext ? "," + ext : "");
    return `<a href="tel:${tel}">${m}</a>`;
  });
  return s;
}

function contactList(contacts) {
  return contacts.map(c => `
    <li><strong>${esc(c.name)}</strong>: <a href="tel:${esc(c.phone.replace(/[^\d+]/g, ""))}">${esc(c.phone)}</a>
      ${c.website ? ` &middot; <a href="${esc(c.website)}" target="_blank" rel="noopener">${esc(c.website.replace(/^https?:\/\//, ""))}</a>` : ""}
      ${c.note ? `<br><span class="muted">${esc(c.note)}</span>` : ""}</li>`).join("");
}

function badge(text, cls) { return `<span class="badge ${cls || ""}">${esc(text)}</span>`; }

function renderCard(c) {
  const badges = [];
  if (c.status === "applications_closed") badges.push(badge("Applications closed right now", "warn"));
  if (c.verified === false) badges.push(badge("Not yet verified", "muted-badge"));
  if (c.directory_only) badges.push(badge("Listed for reference", "muted-badge"));
  if (c.type && c.kind !== "warming_center") badges.push(badge(c.type, "type"));
  const rows = [];
  if (c.status_note) rows.push(`<p class="status">${esc(c.status_note)}</p>`);
  if (c.what) rows.push(`<p>${esc(c.what)}</p>`);
  if (c.limits && c.limits.length) rows.push(`<p class="limits"><strong>Who it's for:</strong> ${c.limits.map(esc).join("; ")}</p>`);
  if (c.kind === "warming_center") {
    rows.push(`<p><strong>${esc(c.hours)}</strong> &middot; ${esc(c.address)} &middot; ${linkify(c.phone)}</p>`);
    if (c.call_ahead) rows.push(`<p>${esc(c.call_ahead)}</p>`);
    if (c.entry_rules) rows.push(`<p class="muted">${esc(c.entry_rules)}</p>`);
    if (c.accessibility) rows.push(`<p class="muted">${esc(c.accessibility)}</p>`);
    if (c.family_note) rows.push(`<p class="family">${esc(c.family_note)}</p>`);
  }
  if (c.how_to_reach) rows.push(`<p class="reach"><strong>How to reach them:</strong> ${linkify(c.how_to_reach)}</p>`);
  if (c.website) rows.push(`<p><a href="${esc(c.website)}" target="_blank" rel="noopener">Website</a></p>`);
  if (c.languages && !/^not listed|^none/i.test(c.languages)) rows.push(`<p class="muted">Languages: ${esc(c.languages)}</p>`);
  return `<article class="card"><h3>${esc(c.name)}</h3><div class="badges">${badges.join("")}</div>${rows.join("")}</article>`;
}
