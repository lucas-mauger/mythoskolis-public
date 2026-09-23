"use strict";

const $ = (selector, root = document) => root.querySelector(selector);
const escapeHtml = (value) =>
  String(value ?? "").replace(
    /[&<>"']/g,
    (char) =>
      ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[
        char
      ],
  );
let state;
let selectedId = "aube";
let catalog = [];

async function readJson(response) {
  const body = await response.json();
  if (!response.ok) throw new Error(body.error || `HTTP ${response.status}`);
  return body;
}

async function action(route, payload = {}) {
  const response = await fetch(route, {
    method: "POST",
    headers: { "Content-Type": "application/json", "X-Inspector-Request": "1" },
    body: JSON.stringify(payload),
  });
  return readJson(response);
}

function status(message, isError = false) {
  const element = $("#status");
  element.textContent = message;
  element.classList.toggle("error", isError);
}

function entityName(id) {
  const item = (state?.document?.entities || []).find(
    (entity) => entity.id === id,
  );
  return item?.name?.display_fr || item?.name?.fr || id;
}

function groupName(id) {
  const item = (state?.document?.narrative_groups || []).find(
    (group) => group.id === id,
  );
  return item?.labels?.fr || id;
}

function nodeName(id) {
  return (state?.document?.narrative_groups || []).some(
    (group) => group.id === id,
  )
    ? groupName(id)
    : entityName(id);
}

function participantIds(participant) {
  if (participant?.entity) return [participant.entity];
  if (participant?.group)
    return [participant.group.id, ...(participant.group.members || [])];
  if (participant?.one_of) return participant.one_of.flatMap(participantIds);
  return [];
}

function containsNode(participants, id) {
  return (participants || []).some((participant) =>
    participantIds(participant).includes(id),
  );
}

function participantLabel(participant) {
  if (participant?.entity) return entityName(participant.entity);
  if (participant?.group) {
    const members = (participant.group.members || [])
      .map(entityName)
      .join(", ");
    return `${groupName(participant.group.id)}${members ? ` [${members}]` : ""}`;
  }
  if (participant?.one_of)
    return `one_of(${participant.one_of.map(participantLabel).join(" | ")})`;
  return "?";
}

function card(section, index, entry, perspective, peers) {
  const sources = (entry.sources || []).filter(Boolean);
  const retained = sources.some((source) => source.consensus !== false);
  const uncertain = peers.some((participant) => participant?.one_of);
  const source = sources
    .map((item) =>
      [item.author, item.work, item.passage].filter(Boolean).join(" · "),
    )
    .join(" ; ");
  const title = {
    parents: "Parents",
    siblings: "Fratrie",
    consorts: "Consorts",
    children: "Enfants",
  }[perspective];
  const chips = peers
    .map(
      (participant) =>
        `<span class="participant ${participant?.one_of ? "uncertain" : ""}">${escapeHtml(participantLabel(participant))}</span>`,
    )
    .join("");
  return `<article class="relation-card ${retained ? "" : "alternative"}"><div class="card-head"><strong>${title}${uncertain ? " · 1 incertain" : ""}</strong><div class="card-actions"><button class="mini-button" data-edit="${section}:${index}">Éditer</button><button class="mini-button danger" data-delete="${section}:${index}">Supprimer</button></div></div><div class="participants">${chips}</div><div class="source-line"><span>${escapeHtml(source || "Sans citation")}</span><em>${retained ? "retenu" : "alternative"}</em></div></article>`;
}

function projectedCards(id) {
  const result = { parents: [], siblings: [], consorts: [], children: [] };
  (state.document.nuclear_families || []).forEach((entry, index) => {
    if (containsNode(entry.children, id)) {
      result.parents.push(
        card("nuclear_families", index, entry, "parents", entry.parents || []),
      );
      const others = (entry.children || []).filter(
        (participant) => !participantIds(participant).includes(id),
      );
      if (others.length)
        result.siblings.push(
          card("nuclear_families", index, entry, "siblings", others),
        );
    }
    if (containsNode(entry.parents, id)) {
      result.children.push(
        card(
          "nuclear_families",
          index,
          entry,
          "children",
          entry.children || [],
        ),
      );
      const others = (entry.parents || []).filter(
        (participant) => !participantIds(participant).includes(id),
      );
      if (others.length)
        result.consorts.push(
          card("nuclear_families", index, entry, "consorts", others),
        );
    }
  });
  (state.document.consorts || []).forEach((entry, index) => {
    if (containsNode(entry.partners, id))
      result.consorts.push(
        card(
          "consorts",
          index,
          entry,
          "consorts",
          (entry.partners || []).filter(
            (participant) => !participantIds(participant).includes(id),
          ),
        ),
      );
  });
  (state.document.siblings || []).forEach((entry, index) => {
    if (containsNode(entry.members, id))
      result.siblings.push(
        card(
          "siblings",
          index,
          entry,
          "siblings",
          (entry.members || []).filter(
            (participant) => !participantIds(participant).includes(id),
          ),
        ),
      );
  });
  return result;
}

function renderProjection() {
  const node = [
    ...(state.document.entities || []),
    ...(state.document.narrative_groups || []),
  ].find((item) => item.id === selectedId);
  if (!node) selectedId = "aube";
  const isGroup = (state.document.narrative_groups || []).some(
    (group) => group.id === selectedId,
  );
  const current = isGroup
    ? state.document.narrative_groups.find((group) => group.id === selectedId)
    : state.document.entities.find((entity) => entity.id === selectedId);
  $("#node-kind").textContent = isGroup ? "groupe narratif" : "entité";
  const tags = [
    selectedId,
    isGroup ? "groupe" : "entité",
    current?.slug?.default || "",
    current?.alter_target
      ? `Alter ego → ${entityName(current.alter_target)}`
      : "",
  ]
    .filter(Boolean)
    .map((label) => `<span class="tag">${escapeHtml(label)}</span>`)
    .join("");
  const cards = projectedCards(selectedId);
  const quadrants = [
    ["parents", "Parents"],
    ["siblings", "Fratrie"],
    ["consorts", "Consorts"],
    ["children", "Enfants"],
  ]
    .map(
      ([key, label]) =>
        `<section class="perspective"><h3>${label}<span>${cards[key].length}</span></h3>${cards[key].length ? cards[key].join("") : '<div class="empty">Aucune attestation.</div>'}</section>`,
    )
    .join("");
  $("#node-view").innerHTML =
    `<div class="node-summary"><span class="node-name">${escapeHtml(nodeName(selectedId))}</span><div class="identity-tags">${tags}</div></div><div class="perspectives">${quadrants}</div>`;
}

function renderSearch() {
  const term = $("#node-search").value.trim().toLocaleLowerCase("fr");
  const nodes = [
    ...(state.document.entities || []),
    ...(state.document.narrative_groups || []),
  ];
  const matches = nodes
    .filter(
      (node) =>
        !term ||
        `${node.id} ${nodeName(node.id)}`
          .toLocaleLowerCase("fr")
          .includes(term),
    )
    .slice(0, 12);
  $("#search-results").innerHTML = matches
    .map(
      (node) =>
        `<button type="button" data-node="${escapeHtml(node.id)}">${escapeHtml(nodeName(node.id))}</button>`,
    )
    .join("");
}

function render() {
  $("#file-path").textContent = state.local_file;
  $("#undo-btn").disabled = !state.history.can_undo;
  $("#redo-btn").disabled = !state.history.can_redo;
  renderSearch();
  renderProjection();
}

function options(items, current, emptyLabel = "Sélectionner…") {
  return `<option value="">${escapeHtml(emptyLabel)}</option>${items.map((item) => `<option value="${escapeHtml(item.id)}" ${item.id === current ? "selected" : ""}>${escapeHtml(item.label)}</option>`).join("")}`;
}

function entityOptions(current = "") {
  return options(
    (state.document.entities || [])
      .filter((entity) => !entity.alter_self)
      .map((entity) => ({ id: entity.id, label: entityName(entity.id) })),
    current,
  );
}

function groupOptions(current = "") {
  return options(
    (state.document.narrative_groups || []).map((group) => ({
      id: group.id,
      label: groupName(group.id),
    })),
    current,
  );
}

function addParticipantEditor(container, seed = null) {
  const row = document.createElement("div");
  row.className = "participant-row";
  row.innerHTML = `<div class="row-grid"><div class="field"><label>Type</label><select data-kind><option value="entity">Entité</option><option value="one_of">one_of</option><option value="group">Groupe</option></select></div><div class="field" data-primary></div><div class="field" data-secondary></div><button class="mini-button danger" type="button" data-remove>Retirer</button></div><div class="field" data-members style="margin-top:8px"></div>`;
  container.appendChild(row);
  const kind = $("[data-kind]", row);
  kind.value = seed?.one_of ? "one_of" : seed?.group ? "group" : "entity";
  const seedIds = seed?.one_of?.map((item) => item.entity) || [];
  const draw = () => {
    const primary = $("[data-primary]", row);
    const secondary = $("[data-secondary]", row);
    const members = $("[data-members]", row);
    secondary.style.display = kind.value === "one_of" ? "" : "none";
    members.style.display = kind.value === "group" ? "" : "none";
    primary.innerHTML =
      kind.value === "group"
        ? `<label>Groupe narratif</label><select data-value>${groupOptions(seed?.group?.id || "")}</select>`
        : `<label>${kind.value === "one_of" ? "Candidat 1" : "Entité"}</label><select data-value>${entityOptions(kind.value === "one_of" ? seedIds[0] : seed?.entity)}</select>`;
    secondary.innerHTML =
      kind.value === "one_of"
        ? `<label>Candidat 2</label><select data-second>${entityOptions(seedIds[1])}</select>`
        : "";
    members.innerHTML =
      kind.value === "group"
        ? `<label>Membres projetés du groupe (optionnel)</label><input data-group-members placeholder="orage, eclair" value="${escapeHtml((seed?.group?.members || []).join(", "))}" />`
        : "";
  };
  kind.addEventListener("change", () => {
    seed = null;
    draw();
  });
  $("[data-remove]", row).addEventListener("click", () => row.remove());
  draw();
  row.read = () => {
    const id = $("[data-value]", row)?.value;
    if (!id) throw new Error("Chaque participant doit être sélectionné.");
    if (kind.value === "entity") return { entity: id };
    if (kind.value === "one_of") {
      const second = $("[data-second]", row)?.value;
      if (!second || second === id)
        throw new Error("one_of exige deux entités distinctes.");
      return { one_of: [{ entity: id }, { entity: second }] };
    }
    const members =
      $("[data-group-members]", row)
        ?.value.split(",")
        .map((item) => item.trim())
        .filter(Boolean) || [];
    return { group: { id, ...(members.length ? { members } : {}) } };
  };
  return row;
}

function participantSection(
  title,
  seeds,
  allowOneOf = true,
  startBlank = true,
) {
  const section = document.createElement("section");
  section.className = "form-section";
  section.innerHTML = `<h3>${escapeHtml(title)}</h3><div data-rows></div><button class="button ghost" type="button" data-add>+ Participant</button>`;
  const rows = $("[data-rows]", section);
  (seeds || []).forEach((seed) => addParticipantEditor(rows, seed));
  if (!seeds?.length && startBlank) addParticipantEditor(rows);
  $("[data-add]", section).addEventListener("click", () =>
    addParticipantEditor(rows),
  );
  if (!allowOneOf) {
    section.addEventListener("change", (event) => {
      if (
        event.target.matches("[data-kind]") &&
        event.target.value === "one_of"
      ) {
        event.target.value = "entity";
        event.target.dispatchEvent(new Event("change"));
        status("one_of n’est pas admis dans cette section.", true);
      }
    });
  }
  section.read = () => [...rows.children].map((row) => row.read());
  return section;
}

function addSourceEditor(container, seed = null) {
  const row = document.createElement("div");
  row.className = "source-row";
  row.innerHTML = `<div class="form-grid"><div class="field"><label>Auteur fictif</label><input data-author value="${escapeHtml(seed?.author || "")}" placeholder="Maélis des Brumes" /></div><div class="field"><label>Œuvre fictive</label><input data-work value="${escapeHtml(seed?.work || "")}" placeholder="Le Chant des premières lisières" /></div><div class="field field-wide"><label>Passage ou référence par offsets</label><input data-passage value="${escapeHtml(seed?.passage || "")}" placeholder="D-002 ou identifiant-[début:fin]" /></div></div><label class="checkbox-line"><input type="checkbox" data-retained ${seed?.consensus !== false ? "checked" : ""} /> Source retenue (décocher pour une tradition alternative)</label><div class="assistant-actions"><button class="mini-button" type="button" data-assistant>Assistant texte source</button><button class="mini-button danger" type="button" data-remove>Retirer cette source</button></div><div data-assistant-body></div>`;
  container.appendChild(row);
  $("[data-remove]", row).addEventListener("click", () => row.remove());
  $("[data-assistant]", row).addEventListener("click", () => {
    const area = $("[data-assistant-body]", row);
    if (area.childElementCount) {
      area.replaceChildren();
      return;
    }
    area.innerHTML = `<div class="source-assistant"><div class="field"><label>Texte fictif</label><select data-text-id>${options(
      catalog.map((item) => ({
        id: item.id,
        label: `${item.author} — ${item.title}`,
      })),
      "",
    )}</select></div><p class="assistant-meta" data-meta>Sélectionnez un texte, puis un passage dans la zone ci-dessous.</p><textarea data-source-body readonly spellcheck="false"></textarea><div class="assistant-actions"><span class="tag" data-offset>Aucune sélection</span><button class="button primary" type="button" data-apply disabled>Appliquer</button></div></div>`;
    const textSelect = $("[data-text-id]", area);
    const body = $("[data-source-body]", area);
    const offset = $("[data-offset]", area);
    const apply = $("[data-apply]", area);
    textSelect.addEventListener("change", async () => {
      body.value = "";
      apply.disabled = true;
      if (!textSelect.value) return;
      try {
        const response = await readJson(
          await fetch(
            `/api/source-texts?id=${encodeURIComponent(textSelect.value)}`,
          ),
        );
        body.value = response.item.text;
        $("[data-meta]", area).textContent =
          `${response.item.author} · ${response.item.period} · ${response.item.language.toUpperCase()}`;
      } catch (error) {
        status(error.message, true);
      }
    });
    const selected = () => {
      const start = body.selectionStart;
      const end = body.selectionEnd - 1;
      apply.disabled = !textSelect.value || end < start;
      offset.textContent = apply.disabled
        ? "Aucune sélection"
        : `${textSelect.value}-[${start}:${end}]`;
    };
    body.addEventListener("select", selected);
    body.addEventListener("mouseup", selected);
    body.addEventListener("keyup", selected);
    apply.addEventListener("click", () => {
      if (apply.disabled) return;
      $("[data-passage]", row).value = offset.textContent;
      status("Référence locale appliquée à la source fictive.");
    });
  });
  row.read = () => {
    const author = $("[data-author]", row).value.trim();
    const work = $("[data-work]", row).value.trim();
    const passage = $("[data-passage]", row).value.trim();
    if (!author || !work || !passage)
      throw new Error("Auteur, œuvre et passage fictifs sont requis.");
    return {
      author,
      work,
      passage,
      consensus: $("[data-retained]", row).checked,
    };
  };
  return row;
}

function sourceSection(seeds) {
  const section = document.createElement("section");
  section.className = "form-section";
  section.innerHTML = `<h3>Sources et provenance</h3><p>Le catalogue contient seulement deux récits fictifs. Les offsets sont calculés sur le texte sélectionné.</p><div data-rows></div><button class="button ghost" type="button" data-add>+ Source</button>`;
  const rows = $("[data-rows]", section);
  (seeds || []).forEach((seed) => addSourceEditor(rows, seed));
  if (!seeds?.length) addSourceEditor(rows, { consensus: false });
  $("[data-add]", section).addEventListener("click", () =>
    addSourceEditor(rows, { consensus: false }),
  );
  section.read = () => [...rows.children].map((row) => row.read());
  return section;
}

function closeEditor() {
  $("#editor-dialog").close();
}

function openEditor(section, index = null) {
  const existing = index === null ? null : state.document[section]?.[index];
  const names = {
    nuclear_families: "famille nucléaire",
    consorts: "relation de consorts",
    siblings: "fratrie",
  };
  $("#modal-title").textContent =
    `${existing ? "Éditer" : "Nouvelle"} ${names[section]}`;
  $("#modal-subtitle").textContent =
    "Participants, incertitude et attestations restent attachés à un seul schéma.";
  const body = $("#modal-body");
  body.replaceChildren();
  const parts = [];
  if (section === "nuclear_families") {
    parts.push(["parents", participantSection("Parents", existing?.parents)]);
    parts.push([
      "children",
      participantSection("Enfants", existing?.children, false),
    ]);
  } else if (section === "consorts") {
    parts.push([
      "partners",
      participantSection("Partenaires", existing?.partners),
    ]);
  } else {
    parts.push([
      "members",
      participantSection("Membres de la fratrie", existing?.members),
    ]);
    parts.push([
      "from",
      participantSection("Issus de (optionnel)", existing?.from, false, false),
    ]);
  }
  parts.forEach(([, element]) => body.appendChild(element));
  const sources = sourceSection(existing?.sources);
  body.appendChild(sources);
  $("#modal-save").onclick = async () => {
    try {
      const next = {};
      parts.forEach(([key, element]) => {
        next[key] = element.read();
      });
      if (section === "siblings" && !next.from.length) delete next.from;
      if (
        section === "nuclear_families" &&
        (!next.parents.length || !next.children.length)
      )
        throw new Error("Une famille exige parent et enfant.");
      if (
        section !== "nuclear_families" &&
        next[section === "consorts" ? "partners" : "members"].length < 2
      )
        throw new Error("Deux participants au moins sont requis.");
      next.sources = sources.read();
      const document = structuredClone(state.document);
      document[section] ||= [];
      if (index === null) document[section].push(next);
      else document[section][index] = next;
      state = await action("/api/save", {
        document,
        label: `${existing ? "Mise à jour" : "Ajout"} d’une ${names[section]}`,
      });
      closeEditor();
      render();
      status("Document validé, copie YAML et projection locale actualisées.");
    } catch (error) {
      status(error.message, true);
    }
  };
  $("#editor-dialog").showModal();
}

async function removeDeclaration(section, index) {
  if (
    !confirm(
      "Supprimer cette déclaration fictive ? Le changement restera restaurable par Annuler.",
    )
  )
    return;
  try {
    const document = structuredClone(state.document);
    document[section].splice(index, 1);
    state = await action("/api/save", {
      document,
      label: "Suppression d’une déclaration",
    });
    render();
    status("Déclaration retirée de la copie locale. Annuler reste disponible.");
  } catch (error) {
    status(error.message, true);
  }
}

function openCheck() {
  const { errors, warnings, stats } = state.report;
  const figures = [
    ["entity_count", "Entités"],
    ["narrative_group_count", "Groupes"],
    ["declaration_count", "Déclarations"],
    ["extended_graph_relation_count", "Arêtes étendues"],
    ["unique_citation_count", "Citations uniques"],
    ["validation_rule_count", "Règles"],
  ]
    .map(
      ([key, label]) =>
        `<div class="stat"><strong>${escapeHtml(stats[key] ?? 0)}</strong><span>${label}</span></div>`,
    )
    .join("");
  $("#check-body").innerHTML =
    `<div class="${errors.length ? "check-error" : "check-success"}">${errors.length ? `${errors.length} erreur(s) bloquante(s)` : "Document valide · écriture contrôlée"}</div><div class="stats-grid">${figures}</div>${errors.length ? `<h3>À corriger</h3><ul>${errors.map((error) => `<li>${escapeHtml(error)}</li>`).join("")}</ul>` : ""}${warnings.length ? `<h3>Avertissements</h3><ul>${warnings.map((warning) => `<li>${escapeHtml(warning)}</li>`).join("")}</ul>` : ""}`;
  $("#check-dialog").showModal();
}

async function historyAction(route, success) {
  try {
    state = await action(route);
    render();
    status(success);
  } catch (error) {
    status(error.message, true);
  }
}

async function boot() {
  try {
    [state, catalog] = await Promise.all([
      readJson(await fetch("/api/state")),
      readJson(await fetch("/api/source-texts")),
    ]);
    catalog = catalog.items;
    render();
    status(
      "Copie locale prête. Le YAML versionné et le corpus de production restent intacts.",
    );
  } catch (error) {
    status(error.message, true);
  }
}

$("#node-search").addEventListener("input", () => state && renderSearch());
$("#search-results").addEventListener("click", (event) => {
  const button = event.target.closest("[data-node]");
  if (!button) return;
  selectedId = button.dataset.node;
  renderProjection();
});
$("#node-view").addEventListener("click", (event) => {
  const edit = event.target.closest("[data-edit]");
  const remove = event.target.closest("[data-delete]");
  if (edit) {
    const [section, index] = edit.dataset.edit.split(":");
    openEditor(section, Number(index));
  }
  if (remove) {
    const [section, index] = remove.dataset.delete.split(":");
    removeDeclaration(section, Number(index));
  }
});
$("#add-family-btn").addEventListener("click", () =>
  openEditor("nuclear_families"),
);
$("#add-consort-btn").addEventListener("click", () => openEditor("consorts"));
$("#add-sibling-btn").addEventListener("click", () => openEditor("siblings"));
$("#check-btn").addEventListener("click", openCheck);
$("#undo-btn").addEventListener("click", () =>
  historyAction("/api/undo", "Modification annulée dans la copie locale."),
);
$("#redo-btn").addEventListener("click", () =>
  historyAction("/api/redo", "Modification rétablie dans la copie locale."),
);
$("#reset-btn").addEventListener("click", () => {
  if (
    confirm(
      "Revenir au YAML de départ ? L’état actuel restera accessible via Annuler.",
    )
  )
    historyAction(
      "/api/reset",
      "Exemple initial restauré dans la copie locale.",
    );
});
$("#modal-close").addEventListener("click", closeEditor);
$("#modal-cancel").addEventListener("click", closeEditor);
$("#check-close").addEventListener("click", () => $("#check-dialog").close());
$("#check-done").addEventListener("click", () => $("#check-dialog").close());
boot();
