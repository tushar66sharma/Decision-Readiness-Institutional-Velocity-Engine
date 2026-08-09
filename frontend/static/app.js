// Think9 Brain — decision card UI.
//
// Deliberate security properties of this file:
//   * every value reaching the DOM goes through textContent or the `el()` helper.
//     There is no innerHTML with interpolated content anywhere.
//   * markdown is NOT rendered, and no <img> or external <a> is ever created.
//     That is a data-exfiltration control, not a styling choice: the documented
//     attack is an injected image tag whose URL carries stolen data, which the
//     browser silently fetches on render.

const $ = (id) => document.getElementById(id);

function el(tag, opts = {}, children = []) {
  const node = document.createElement(tag);
  if (opts.class) node.className = opts.class;
  if (opts.text !== undefined) node.textContent = opts.text; // never innerHTML
  for (const child of children) if (child) node.appendChild(child);
  return node;
}

function field(label, value) {
  if (!value) return null;
  return el("div", { class: "field" }, [
    el("h3", { text: label }),
    el("p", { text: value }),
  ]);
}

function badge(text, kind) {
  return el("span", { class: `badge ${kind || ""}`.trim(), text });
}

// ---------------------------------------------------------------- personas

async function loadPersonas() {
  const res = await fetch("/api/personas");
  const data = await res.json();
  const sel = $("persona");
  for (const p of data.personas) {
    const opt = document.createElement("option");
    opt.value = p.person_id;
    opt.textContent = `${p.name} — ${p.role} (${p.scope})`;
    sel.appendChild(opt);
  }
  sel.value = "p_priya";
}

// ---------------------------------------------------------------- rendering

function renderDecision(d) {
  const authoritative = d.is_authoritative_now;
  const card = el("div", {
    class: `card ${authoritative ? "authoritative" : "superseded"}`,
  });

  card.appendChild(el("h2", { text: d.title }));

  const badges = el("div", { class: "badges" });
  badges.appendChild(badge(String(d.status || "").toUpperCase(),
    d.status === "active" ? "good" : d.status === "disputed" ? "bad" : ""));
  badges.appendChild(badge(authoritative ? "AUTHORITATIVE NOW" : "NOT AUTHORITATIVE",
    authoritative ? "good" : "warn"));
  if (d.brand_id) badges.appendChild(badge(d.brand_id.toUpperCase()));
  if (d.domain) badges.appendChild(badge(d.domain));
  if (d.decided_on) badges.appendChild(badge(`decided ${d.decided_on}`));
  card.appendChild(badges);

  card.appendChild(field("Decision", d.decision));
  card.appendChild(field("Why", d.rationale));

  if (d.alternatives && d.alternatives.length) {
    const list = el("ul", { class: "alts" });
    for (const a of d.alternatives) {
      list.appendChild(el("li", {}, [
        el("span", { text: a.option }),
        el("span", { class: "why", text: ` — ${a.why_rejected}` }),
      ]));
    }
    card.appendChild(el("div", { class: "field" }, [
      el("h3", { text: "Alternatives considered" }), list,
    ]));
  }

  if (d.assumptions && d.assumptions.length) {
    const wrap = el("div", { class: "field" }, [el("h3", { text: "Assumptions" })]);
    for (const a of d.assumptions) {
      const cls = a.still_holds === false ? "failed"
                : a.still_holds === null || a.still_holds === undefined ? "unvalidated"
                : "holds";
      const item = el("div", { class: `assume ${cls}` }, [
        el("span", { text: a.assumption }),
      ]);
      if (a.still_holds === false) {
        item.appendChild(el("span", {
          class: "note",
          text: `FAILED${a.invalidated_by ? ` — invalidated by ${a.invalidated_by}` : ""}`,
        }));
      } else if (a.still_holds === null || a.still_holds === undefined) {
        item.appendChild(el("span", { class: "note", text: "NEVER VALIDATED" }));
      } else if (a.last_checked) {
        item.appendChild(el("span", { class: "note", text: `holds — last checked ${a.last_checked}` }));
      }
      if (a.note) item.appendChild(el("span", { class: "note", text: a.note }));
      wrap.appendChild(item);
    }
    card.appendChild(wrap);
  }

  if (d.supersedes && d.supersedes.length) {
    card.appendChild(field("Supersedes", d.supersedes.join(", ")));
  }
  if (!authoritative && d.authoritative_id) {
    card.appendChild(field("Current authoritative record", d.authoritative_id));
  }
  card.appendChild(field("Outcome", d.actual_outcome));
  if (d.approver) card.appendChild(field("Accountable", d.approver));

  return card;
}

function renderLearning(g) {
  const card = el("div", { class: "card learning" });
  card.appendChild(el("h2", { text: "Cross-brand learning" }));

  const badges = el("div", { class: "badges" });
  badges.appendChild(badge(`EVIDENCE: ${String(g.evidence_strength).toUpperCase()}`,
    g.evidence_strength === "low" ? "warn" : ""));
  if (g.source_brand_redacted) badges.appendChild(badge("SOURCE BRAND REDACTED"));
  card.appendChild(badges);

  card.appendChild(field("Pattern", g.pattern));

  const ctx = el("div", { class: "ctx" }, [
    el("h4", { text: "Read this before applying it" }),
  ]);
  const add = (title, items) => {
    if (!items || !items.length) return;
    ctx.appendChild(el("h3", { class: "", text: title }));
    const ul = el("ul", { class: "plain" });
    for (const i of items) ul.appendChild(el("li", { text: `• ${i}` }));
    ctx.appendChild(ul);
  };
  add("Held under these conditions", g.conditions_under_which_it_held);
  add("May NOT hold when", g.conditions_under_which_it_may_not_hold);
  if (g.what_did_NOT_transfer) {
    ctx.appendChild(el("h3", { text: "What did NOT transfer" }));
    ctx.appendChild(el("p", { text: g.what_did_NOT_transfer }));
  }
  if (g.evidence_note) {
    ctx.appendChild(el("h3", { text: "Evidence strength" }));
    ctx.appendChild(el("p", { text: g.evidence_note }));
  }
  card.appendChild(ctx);
  return card;
}

function renderContradiction(c) {
  const card = el("div", { class: "card alert" });
  card.appendChild(el("h2", { text: "Contradiction detected" }));
  card.appendChild(el("div", { class: "badges" }, [
    badge(String(c.severity).toUpperCase(), "bad"),
    badge(c.type),
  ]));
  card.appendChild(field("Decision", `${c.decision_title} (decided ${c.decided_on})`));
  card.appendChild(field("Relies on", c.cited_title));
  card.appendChild(field(
    "Which was superseded",
    `on ${String(c.cited_valid_until || "").slice(0, 10)} by: ${c.superseding_title}`,
  ));
  card.appendChild(el("div", {
    class: "review",
    text: "Routed to the domain owner for review. This system flags contradictions; it does not adjudicate them.",
  }));
  return card;
}

function renderCitations(citations) {
  if (!citations.length) return null;
  const card = el("div", { class: "card" });
  card.appendChild(el("h2", { text: "Evidence" }));
  const seen = new Set();
  for (const c of citations) {
    if (seen.has(c.evidence_id)) continue;
    seen.add(c.evidence_id);
    const block = el("div", { class: "cite" }, [
      el("b", { text: `[${c.doc_id}] ` }),
      el("span", { text: c.doc_title }),
      el("span", { class: "snippet", text: c.snippet }),
    ]);
    card.appendChild(block);
  }
  return card;
}

function render(data) {
  const out = $("results");
  out.textContent = "";

  if (data.abstained) {
    const card = el("div", { class: "card abstain" });
    card.appendChild(el("h2", { text: "No answer — insufficient evidence" }));
    card.appendChild(el("div", { class: "badges" }, [
      badge("ABSTAINED", "warn"),
      badge(`ASKED BY: ${data.asked_by}`, "human"),
    ]));
    card.appendChild(el("p", { text: data.answer }));
    out.appendChild(card);
    return;
  }

  for (const c of data.contradictions) out.appendChild(renderContradiction(c));
  for (const d of data.decisions) out.appendChild(renderDecision(d));
  for (const g of data.learnings) out.appendChild(renderLearning(g));

  const cites = renderCitations(data.citations);
  if (cites) out.appendChild(cites);

  const summary = el("div", { class: "card" });
  summary.appendChild(el("div", { class: "badges" }, [
    // WHO asked is the first thing shown, not an afterthought. Without it, two
    // permission-scoped results look identical and a correct system reads as broken.
    badge(`ASKED BY: ${data.asked_by}`, "human"),
    badge(`CONFIDENCE: ${String(data.confidence).toUpperCase()}`,
      data.confidence === "high" ? "good" : data.confidence === "low" ? "warn" : ""),
    badge(`intent: ${data.intent}`),
    badge(`${data.decisions.length} decision(s)`),
    badge(`${data.latency_ms} ms`),
  ]));
  if (data.needs_human_review) {
    summary.appendChild(el("div", { class: "review", text: `Human review required — ${data.review_reason}` }));
  }
  out.appendChild(summary);
}

// ---------------------------------------------------------------- ask

async function ask() {
  const question = $("q").value.trim();
  if (!question) return;

  const status = $("status");
  status.hidden = false;
  status.className = "status";
  status.textContent = "Running agent pipeline…";
  $("results").textContent = "";

  try {
    const res = await fetch("/api/ask", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-Think9-User": $("persona").value, // identity in the header, never the body
      },
      body: JSON.stringify({ question }),
    });

    if (!res.ok) {
      status.className = "status err";
      status.textContent = res.status === 403
        ? "Not authorised."
        : `Request failed (${res.status}).`;
      return;
    }

    const data = await res.json();
    status.hidden = true;
    render(data);
    $("trace").textContent = data.trace.join("\n");
  } catch (err) {
    status.className = "status err";
    status.textContent = "Could not reach the API. Is the server running?";
  }
}

$("go").addEventListener("click", ask);
$("q").addEventListener("keydown", (e) => { if (e.key === "Enter") ask(); });
// Demo chips set BOTH the persona and the question, because each scenario only
// makes sense as that identity. But silently reassigning the identity is a real
// usability trap: a user who deliberately picks a persona, then clicks a chip, gets
// a different identity than the one on screen a moment ago — and concludes the
// permission model is broken when it is working correctly.
// So: if the chip changes the persona, say so visibly.
for (const chip of document.querySelectorAll(".chip")) {
  chip.addEventListener("click", () => {
    const sel = $("persona");
    const before = sel.value;
    sel.value = chip.dataset.persona;
    $("q").value = chip.dataset.q;

    if (before !== sel.value) {
      const name = sel.options[sel.selectedIndex].textContent.split("—")[0].trim();
      const note = $("persona-note");
      note.textContent = `Identity switched to ${name} for this scenario`;
      note.hidden = false;
      sel.classList.add("changed");
      setTimeout(() => sel.classList.remove("changed"), 1600);
    } else {
      $("persona-note").hidden = true;
    }
    ask();
  });
}

// Choosing a persona by hand clears the chip's notice — the user is now in control.
$("persona").addEventListener("change", () => { $("persona-note").hidden = true; });

loadPersonas();
