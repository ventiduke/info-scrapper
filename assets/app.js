import * as gh from "./github.js";
import { SOURCE_TYPES, PLATFORMS, detectSource, slugify, safeUrl, renderMarkdown, splitFrontmatter, compact, clock, videoRequest, parseVideoNotes } from "./lib.js";

const view = document.getElementById("view");
const OUTPUTS = [
  ["summary", "Summary", "Main findings, themes, and where people disagree"],
  ["guide", "Guide", "Practical steps for someone who wants to act on it"],
  ["skill", "Draft skill", "The reusable know-how as a SKILL.md you can edit and install"],
  ["mentions", "Mentions", "What people name most: tools, products, techniques, places"],
];
// Runs started from this page that GitHub may not list yet: project id -> the run before it.
const justStarted = new Map();
const DEFAULTS = { days: 365, per_source: 25, similar_per_link: 8, comments: 20, repos: 12 };

// --- small helpers ---

/** h("a.button", {href}, "text", node…) builds an element. Text is always inserted as text. */
function h(tag, props, ...children) {
  const [name, ...classes] = tag.split(".");
  const el = document.createElement(name);
  if (classes.length) el.className = classes.join(" ");
  if (props && (typeof props !== "object" || props instanceof Node || Array.isArray(props))) { children.unshift(props); props = null; }
  for (const [key, value] of Object.entries(props || {})) {
    if (value === null || value === undefined || value === false) continue;
    if (key.startsWith("on")) el.addEventListener(key.slice(2), value);
    else if (key in el && key !== "list" && key !== "role") el[key] = value;
    else el.setAttribute(key, value === true ? "" : value);
  }
  el.append(...children.flat(3).filter((c) => c !== null && c !== undefined && c !== false));
  return el;
}

function show(...nodes) { view.replaceChildren(...nodes.flat().filter(Boolean)); }

let toastTimer;
function toast(message) {
  const el = document.getElementById("toast");
  el.textContent = message;
  el.classList.add("show");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.remove("show"), 4000);
}

function when(iso) {
  if (!iso) return "";
  const minutes = (Date.now() - new Date(iso)) / 60000;
  const relative = new Intl.RelativeTimeFormat("en", { numeric: "auto" });
  if (minutes < 60) return relative.format(-Math.round(minutes), "minute");
  if (minutes < 60 * 24) return relative.format(-Math.round(minutes / 60), "hour");
  if (minutes < 60 * 24 * 30) return relative.format(-Math.round(minutes / 1440), "day");
  return new Date(iso).toLocaleDateString("en", { year: "numeric", month: "short", day: "numeric" });
}

const day = (iso) => (iso ? new Date(`${iso.slice(0, 10)}T12:00`).toLocaleDateString("en", { year: "numeric", month: "short", day: "numeric" }) : "");
const plural = (n, word) => `${n.toLocaleString("en")} ${word}${n === 1 ? "" : "s"}`;
const external = (url, ...content) => (safeUrl(url) ? h("a", { href: safeUrl(url), target: "_blank", rel: "noopener noreferrer" }, ...content) : h("span", ...content));

/** Runs an action from a button: disables it, and shows any error next to it. */
async function busy(button, label, action) {
  const before = button.textContent;
  button.disabled = true;
  button.textContent = label;
  try { await action(); } catch (error) { toast(error.message); }
  button.disabled = false;
  button.textContent = before;
}

function needsConnection() {
  return h("div.notice", "To create or run projects, ", h("a", { href: "#/settings" }, "connect GitHub"), " first. You can look around without it.");
}

// --- home ---

async function home() {
  const projects = await gh.listProjects();
  projects.sort((a, b) => (b.finished || "9").localeCompare(a.finished || "9"));
  show(
    h("div.head.row.between", h("h1", "Projects"), h("a.button.primary", { href: "#/new" }, "New project")),
    !gh.connected() && needsConnection(),
    projects.length
      ? h("ul.projects", projects.map((p) => h("li", h("a", { href: `#/p/${p.id}` },
        h("strong", p.name),
        h("span.facts", p.finished ? [`${plural(p.items, "item")}, ${plural(p.reports, "report")}`, h("br"), `Updated ${when(p.finished)}`] : "Not run yet"),
        h("span.topic", p.topic || "")))))
      : h("div.card.empty", h("h2", "No projects yet"), h("p.muted", "A project is a subject plus the places to look for it."),
        h("a.button.primary", { href: "#/new" }, "Create your first project")),
  );
}

// --- create and edit ---

async function edit(id) {
  const existing = id ? await gh.readJson(`projects/${id}/project.json`) : null;
  if (id && !existing) return notFound();
  const project = existing || { name: "", topic: "", sources: [], outputs: OUTPUTS.map((o) => o[0]), questions: "", watch: [], settings: {} };
  const settings = { ...DEFAULTS, ...project.settings };
  const sources = structuredClone(project.sources);

  const name = h("input", { type: "text", value: project.name, required: true, maxLength: 80, placeholder: "Home espresso on a budget" });
  const topic = h("textarea", { rows: 3, value: project.topic || "", placeholder: "Which machines and grinders under $500 people still like after a year, and the mistakes beginners make" });
  const entry = h("textarea", { rows: 4, id: "entry", placeholder: "r/espresso\nhttps://www.youtube.com/@JamesHoffmann\nhttps://www.reddit.com/r/espresso/comments/…\nbest budget espresso grinder" });
  const list = h("ul.sources");
  const problem = h("p.error", { role: "alert" });

  function drawSources() {
    list.replaceChildren(...sources.map((source, n) => {
      const type = SOURCE_TYPES[source.type] || { label: source.type };
      const options = [];
      if (type.link) {
        options.push(h("label.check.inline", h("input", { type: "checkbox", checked: Boolean(source.similar), onchange: (e) => { source.similar = e.target.checked; } }), "Also find similar links"));
      }
      if (type.space) {
        options.push(h("input", { type: "text", value: source.query || "", "aria-label": `Only posts about, in ${source.value}`, placeholder: "Only posts about… (optional)", oninput: (e) => { source.query = e.target.value.trim(); } }));
      }
      if (source.type === "search") {
        for (const where of ["reddit", "youtube", "hackernews"]) {
          options.push(h("label.check.inline", h("input", {
            type: "checkbox", checked: source.where.includes(where),
            onchange: (e) => { source.where = e.target.checked ? [...source.where, where] : source.where.filter((w) => w !== where); },
          }), PLATFORMS[where]));
        }
      }
      return h("li", h("div.row", h("div.what", h("span.type", type.label), h("span.value", source.value)),
        h("button.quiet", { type: "button", "aria-label": `Remove ${source.value}`, onclick: () => { sources.splice(n, 1); drawSources(); } }, "Remove")),
      h("div.options", options));
    }));
  }

  function addEntered() {
    for (const line of entry.value.split("\n")) {
      const found = detectSource(line);
      if (found && !sources.some((s) => s.type === found.type && s.value.toLowerCase() === found.value.toLowerCase())) sources.push(found);
    }
    entry.value = "";
    drawSources();
  }

  const checks = OUTPUTS.map(([key, label, about]) => [key, h("input", { type: "checkbox", checked: project.outputs.includes(key) }), label, about]);
  const questions = h("textarea", { rows: 3, value: project.questions || "", placeholder: "Is it worth buying the grinder first?" });
  const watch = h("input", { type: "text", value: (project.watch || []).join(", "), placeholder: "Baratza, Fellow, 1Zpresso" });
  const days = h("select", [[31, "Past month"], [92, "Past 3 months"], [365, "Past year"], [1095, "Past 3 years"], [0, "Any time"]]
    .map(([value, label]) => h("option", { value, selected: value === (settings.days || 0) }, label)));
  const number = (key, max) => h("input", { type: "number", min: key === "comments" || key === "repos" ? 0 : 1, max, value: settings[key], required: true });
  const perSource = number("per_source", 100);
  const perLink = number("similar_per_link", 25);
  const comments = number("comments", 100);
  const repos = number("repos", 40);

  async function save(run) {
    addEntered();
    problem.textContent = "";
    const newId = id || slugify(name.value);
    if (!newId) { problem.textContent = "Give the project a name with some letters or numbers."; name.focus(); return; }
    if (!sources.length) { problem.textContent = "Add at least one source."; entry.focus(); return; }
    if (sources.some((s) => s.type === "search" && !s.where.length)) { problem.textContent = "Each search needs at least one place to look."; return; }
    if (![perSource, perLink, comments, repos].every((i) => i.reportValidity())) return;
    try {
      if (!id && await gh.readText(`projects/${newId}/project.json`) !== null) { problem.textContent = "There is already a project with that name."; name.focus(); return; }
      const data = {
        id: newId, name: name.value.trim(), topic: topic.value.trim(), sources,
        outputs: checks.filter(([, box]) => box.checked).map(([key]) => key), questions: questions.value.trim(),
        watch: watch.value.split(",").map((w) => w.trim()).filter(Boolean),
        settings: { days: Number(days.value) || null, per_source: Number(perSource.value), similar_per_link: Number(perLink.value), comments: Number(comments.value), repos: Number(repos.value) },
        created: project.created || new Date().toISOString(),
      };
      await gh.writeFile(`projects/${newId}/project.json`, `${JSON.stringify(data, null, 1)}\n`, `${id ? "Update" : "Add"} project: ${data.name}`);
      if (run) await start(newId);
      toast(run ? "Saved. The run is starting." : "Saved");
      location.hash = `#/p/${newId}`;
    } catch (error) { problem.textContent = error.message; }
  }

  const saveButton = h("button", { type: "button", disabled: !gh.connected(), onclick: (e) => busy(e.target, "Saving…", () => save(false)) }, "Save");
  const runButton = h("button.primary", { type: "button", disabled: !gh.connected(), onclick: (e) => busy(e.target, "Saving…", () => save(true)) }, "Save and run");
  drawSources();
  show(
    h("a.back", { href: id ? `#/p/${id}` : "#/" }, id ? `← ${project.name}` : "← Projects"),
    h("div.head", h("h1", id ? "Edit project" : "New project")),
    !gh.connected() && needsConnection(),
    h("div.card",
      h("label.field", h("span", "Name"), name),
      h("label.field", h("span", "What do you want to know?"), h("span.hint", "Guides the reports and the search for similar links."), topic)),
    h("div.card",
      h("label", { htmlFor: "entry" }, h("span.fieldname", "Sources"),
        h("span.hint", "One per line: links, subreddits (r/name), YouTube channels (@name), GitHub repos, or words to search for.")),
      entry,
      h("button", { type: "button", onclick: addEntered }, "Add"),
      list),
    h("div.card",
      h("h2", "What to produce"),
      checks.map(([, box, label, about]) => h("label.check", box, h("span", h("strong", label), h("br"), h("span.muted.small", about)))),
      h("p"),
      h("label.field", h("span", "Questions to answer"), h("span.hint", "Optional. One per line."), questions)),
    h("div.card", h("details", h("summary", "Limits and counting"),
      h("div.numbers",
        h("label", h("span.hint", "How far back"), days),
        h("label", h("span.hint", "Most items per source"), perSource),
        h("label", h("span.hint", "Similar links per example"), perLink),
        h("label", h("span.hint", "Comments read per item"), comments),
        h("label", h("span.hint", "GitHub repos to add from mentions"), repos)),
      h("p"),
      h("label.field", h("span", "Always count these names"), h("span.hint", "Optional, separated by commas."), watch))),
    problem,
    h("div.row", runButton, saveButton),
  );
  if (!id) name.focus();
}

// --- one project ---

async function projectPage(id, tab, part) {
  const [project, run, plan, toolkit] = await Promise.all([gh.readJson(`projects/${id}/project.json`), gh.readJson(`projects/${id}/run.json`), gh.readText(`projects/${id}/start.md`), gh.readJson(`projects/${id}/toolkit.json`)]);
  if (!project) return notFound();
  const reports = run?.reports || [];
  const has = Boolean(run?.items);
  // Finished skills replace the draft one, so only they are shown.
  const kit = [...(toolkit?.guides?.length ? [["setup", "Setup guides"]] : []), ...(toolkit?.skills?.length ? [["skills", "Skills"]] : [])];
  const tabs = [...kit, ...reports.filter((r) => r.key !== "skill" || !toolkit?.skills?.length).map((r) => [r.key, r.title]), ...(has ? [["stats", "Stats"], ...(run.videos ? [["videos", "Videos"]] : []), ["items", "Items"]] : []), ...(plan ? [["start", "Start here"]] : []), ["sources", "Sources"]];
  const current = tabs.some(([key]) => key === tab) ? tab : tabs[0][0];
  const status = h("span.status.muted.small", run ? `Updated ${when(run.finished)}` : "Not run yet");
  const runButton = h("button.primary", { onclick: (e) => busy(e.target, "Starting…", async () => {
    await start(id);
    follow(id, status, runButton);
  }) }, run ? "Run again" : "Run");

  const body = h("div", h("p.muted", "Loading…"));
  show(
    h("a.back", { href: "#/" }, "← Projects"),
    h("div.head",
      h("div.row.between", h("h1", project.name),
        h("div.row", status, gh.connected() && [h("a.button", { href: `#/p/${id}/edit` }, "Edit"), runButton])),
      !part && project.topic && h("p.muted", project.topic)),
    !part && run?.problems?.length ? h("div.notice", h("details", { open: !run.ok }, h("summary", run.ok ? `The last run finished with ${plural(run.problems.length, "note")}` : "The last run did not finish"),
      h("ul", run.problems.map((p) => h("li", p))))) : null,
    h("nav.tabs", tabs.map(([key, label]) => h("a", { href: `#/p/${id}/${key}`, "aria-current": key === current ? "page" : null }, label))),
    body,
  );
  const active = view.querySelector(".tabs [aria-current]");
  active.parentElement.scrollLeft = active.offsetLeft - active.parentElement.offsetLeft - 40;
  if (gh.connected()) follow(id, status, runButton);

  if (current === "stats") body.replaceChildren(...statsView(await gh.readJson(`projects/${id}/stats.json`)));
  else if (current === "items") body.replaceChildren(...itemsView(await gh.readJson(`projects/${id}/items.json`)));
  else if (current === "videos") {
    const [items, notes] = await Promise.all([gh.readJson(`projects/${id}/items.json`), gh.readJson(`projects/${id}/video-notes.json`)]);
    body.replaceChildren(...videosView(id, project, items, notes || {}));
  } else if (current === "sources") body.replaceChildren(...sourcesView(project, run));
  else if (current === "setup") body.replaceChildren(...await setupView(id, toolkit.guides, part));
  else if (current === "skills") body.replaceChildren(...await skillsView(id, toolkit.skills, part));
  else if (current === "start") body.replaceChildren(...reportView(current, plan, run));
  else body.replaceChildren(...reportView(current, await gh.readText(`projects/${id}/reports/${current}.md`), run));
}

async function start(id) {
  const before = await gh.latestRun(id);
  await gh.startRun(id);
  justStarted.set(id, before?.id ?? null);
}

/** Shows a run's progress and reloads the page when it ends. Stops when the user moves on. */
async function follow(id, status, button) {
  const ignore = justStarted.get(id);
  justStarted.delete(id);
  const here = location.hash;
  let seen = false;
  for (let tries = 0; location.hash === here && status.isConnected; tries++) {
    let run;
    try { run = await gh.latestRun(id); } catch { return; } // progress is a nicety: the page still works
    if (location.hash !== here || !status.isConnected) return;
    const waiting = ignore !== undefined && (!run || run.id === ignore) && tries < 12;
    if (run && run.id !== ignore && run.status !== "completed" || waiting) {
      seen = true;
      button.disabled = true;
      const label = waiting || run.status === "queued" ? "Waiting to start" : `Running, started ${when(run.run_started_at)}`;
      status.replaceChildren(h("span.spinner"), waiting ? label : external(run.html_url, label));
    } else {
      if (seen) {
        toast(run?.conclusion === "success" ? "The run finished" : "The run ended with a problem");
        return route();
      }
      if (run?.conclusion === "failure") status.append(" · ", external(run.html_url, "last run failed"));
      return;
    }
    await new Promise((resolve) => setTimeout(resolve, 6000));
  }
}

function reportView(key, text, run) {
  if (text === null) return [h("p.muted", "This report is missing. Run the project again.")];
  const { frontmatter, body } = splitFrontmatter(text);
  const article = h("div.prose");
  article.innerHTML = renderMarkdown(body); // renderMarkdown escapes everything it is given
  const file = key === "skill" ? "SKILL.md" : `${key}.md`;
  const a = key !== "start" && run?.analysis;
  return [
    h("div.row.between", h("p.muted.small", key === "skill" ? "A draft written from strangers’ posts. Read it through before you install it."
      : a && `Written by ${a.by === "Claude Code" ? a.by : "Claude"} from ${plural(a.items_read, "item")}${a.items_left_out ? `; ${a.items_left_out} did not fit` : ""}${a.items_shortened ? `; ${a.items_shortened} long ones shortened` : ""}. Numbers link to sources.${a.estimated_cost_usd ? ` About $${a.estimated_cost_usd.toFixed(2)}.` : ""}`),
    h("div.row",
      h("button.quiet", { onclick: () => copyText(text) }, "Copy"),
      h("button.quiet", { onclick: () => {
        const link = h("a", { href: URL.createObjectURL(new Blob([text], { type: "text/markdown" })), download: file });
        link.click();
        setTimeout(() => URL.revokeObjectURL(link.href), 1000);
      } }, `Download ${file}`))),
    h("article.report", frontmatter && h("div.prose", h("pre", h("code", frontmatter))), article),
  ];
}

// --- setup guides and skills ---

const GUIDE_TAGS = new Set("H2 H3 P UL OL LI PRE CODE STRONG EM A TABLE THEAD TBODY TR TH TD ASIDE SPAN BR".split(" "));

function copyText(text) {
  return navigator.clipboard.writeText(text).then(() => toast("Copied"), () => toast("Your browser did not allow copying"));
}

/** Gives every block of code or prompt text its own Copy button. */
function addCopyButtons(root) {
  for (const block of root.querySelectorAll("pre")) {
    const text = block.textContent;
    const box = h("div.copybox");
    block.replaceWith(box);
    box.append(block, h("button.quiet", { type: "button", onclick: () => copyText(text) }, "Copy"));
  }
}

/** The body of a guide's HTML file, with only plain formatting and links let through. */
function guideBody(html, id) {
  const body = new DOMParser().parseFromString(html, "text/html").querySelector("main");
  if (!body) return null;
  body.querySelector("h1")?.remove(); // shown by the page
  for (const el of [...body.querySelectorAll("*")]) {
    if (!GUIDE_TAGS.has(el.tagName)) { el.remove(); continue; }
    const href = el.getAttribute("href") || "";
    for (const { name } of [...el.attributes]) if (name !== "class") el.removeAttribute(name);
    const inside = href.match(/^([a-z0-9-]+)\.html$/);
    if (inside) el.href = `#/p/${id}/setup/${inside[1]}`;
    else if (safeUrl(href)) Object.assign(el, { href: safeUrl(href), target: "_blank", rel: "noopener noreferrer" });
  }
  return h("div.prose.guide", ...body.childNodes);
}

const ticksKey = (id, guide) => `ticks:${id}/${guide}`;
function readTicks(id, guide) {
  try { return new Set(JSON.parse(localStorage.getItem(ticksKey(id, guide))) || []); } catch { return new Set(); }
}

async function setupView(id, guides, chosen) {
  const guide = guides.find((g) => g.id === chosen);
  if (!guide) {
    return [h("p.muted", "Do these in order. Your ticks are kept in this browser."),
      h("ol.projects", guides.map((g, n) => {
        const done = readTicks(id, g.id).size;
        return h("li", h("a", { href: `#/p/${id}/setup/${g.id}` }, h("strong", `${n + 1}. ${g.title}`),
          h("span.facts", `About ${g.minutes} minutes`, done > 0 && [h("br"), `${plural(done, "step")} done`]), h("span.topic", g.about)));
      }))];
  }
  const html = await gh.readText(`projects/${id}/guides/${guide.id}.html`);
  const body = html && guideBody(html, id);
  if (!body) return [h("p.muted", "This guide is missing.")];
  addCopyButtons(body);
  const steps = [...body.querySelectorAll("ol.tasks > li")];
  const ticks = readTicks(id, guide.id);
  const count = h("span.muted.small", { role: "status" });
  const tell = () => { count.textContent = `${ticks.size} of ${plural(steps.length, "step")} done`; };
  steps.forEach((step, n) => {
    const box = h("input", { type: "checkbox", checked: ticks.has(n), "aria-label": `Step ${n + 1} done`, onchange: () => {
      ticks[box.checked ? "add" : "delete"](n);
      step.classList.toggle("done", box.checked);
      localStorage.setItem(ticksKey(id, guide.id), JSON.stringify([...ticks]));
      tell();
    } });
    step.classList.toggle("done", box.checked);
    step.replaceChildren(box, h("div.what", ...step.childNodes));
  });
  tell();
  return [h("div.row.between", h("a.back", { href: `#/p/${id}/setup` }, "← All setup guides"), count),
    h("article.report", h("h2.title", guide.title), body)];
}

async function skillsView(id, skills, chosen) {
  const folder = `projects/${id}/skills`;
  const skill = skills.find((s) => s.id === chosen);
  if (!skill) {
    const install = h("div", h("pre", `Copy-Item -Recurse -Force "$HOME\\GitHub\\${gh.REPO.split("/")[1]}\\projects\\${id}\\skills\\*" "$HOME\\.claude\\skills"`));
    addCopyButtons(install);
    return [h("p.muted", "Claude Code picks the right one from what you ask. They are listed in the order you would use them."),
      h("ul.projects", skills.map((s) => h("li", h("a", { href: `#/p/${id}/skills/${s.id}` }, h("strong", s.id),
        h("span.facts", plural(s.files.length, "file")), h("span.topic", s.about))))),
      h("div.card.after", h("h2", "Install or update them"), h("p", "Run this in PowerShell. It replaces older copies. ",
        h("a", { href: `#/p/${id}/setup` }, "The first setup guide"), " explains each step."), install)];
  }
  const text = await gh.readText(`${folder}/${skill.id}/SKILL.md`);
  if (text === null) return [h("p.muted", "This skill is missing.")];
  const { frontmatter, body } = splitFrontmatter(text);
  const article = h("div.prose");
  article.innerHTML = renderMarkdown(body); // renderMarkdown escapes everything it is given
  addCopyButtons(article);
  const others = skill.files.filter((f) => f !== "SKILL.md");
  return [h("a.back", { href: `#/p/${id}/skills` }, "← All skills"),
    h("article.report", h("div.prose", h("pre.wrap", h("code", frontmatter))), article),
    others.length > 0 && h("div.card.after", h("h2", "Files that come with it"),
      h("ul", others.map((f) => h("li", external(`https://github.com/${gh.REPO}/blob/${gh.BRANCH}/${folder}/${skill.id}/${f}`, f)))))].filter(Boolean);
}

// --- stats ---

function tooltip(el, text) {
  let tip;
  const place = (x, y) => {
    tip.style.left = `${Math.max(8, Math.min(x + 12, innerWidth - tip.offsetWidth - 8))}px`;
    tip.style.top = `${Math.max(8, y - tip.offsetHeight - 10)}px`;
  };
  const open = (x, y) => { document.getElementById("tip")?.remove(); tip = h("div", { id: "tip" }, text); document.body.append(tip); place(x, y); };
  const close = () => tip?.remove();
  el.addEventListener("pointerenter", (e) => open(e.clientX, e.clientY));
  el.addEventListener("pointermove", (e) => tip && place(e.clientX, e.clientY));
  el.addEventListener("pointerleave", close);
  return el;
}

function bars(rows, describe) {
  const max = Math.max(...rows.map((r) => r.items));
  return h("div.bars", rows.map((r) => {
    const fill = h("span.fill");
    fill.style.width = `${(r.items / max) * 80}%`;
    return h("div.bar", h("span.name", r.name), tooltip(h("span.track", fill, h("span.n", r.items)), describe(r)));
  }));
}

function mentionsCard(stats) {
  const rows = stats.mentions;
  const categories = [...new Set(rows.map((r) => r.category).filter(Boolean))].sort();
  const box = h("div");
  let all = false;
  const pick = h("select", { "aria-label": "Category", onchange: draw }, h("option", { value: "" }, "All categories"), categories.map((c) => h("option", c)));
  function draw() {
    const matching = rows.filter((r) => !pick.value || r.category === pick.value);
    const shown = all ? matching : matching.slice(0, 15);
    box.replaceChildren(
      bars(shown, (r) => `${r.name}: named in ${plural(r.items, "item")}, ${plural(r.mentions, "time")} in total${r.category ? ` (${r.category})` : ""}`),
      matching.length > 15 ? h("button.quiet", { onclick: () => { all = !all; draw(); } }, all ? "Show fewer" : `Show all ${matching.length}`) : "");
  }
  if (!rows.length) return h("div.card", h("h2", "Most mentioned"), h("p.muted", "Nothing came up in more than one item."));
  draw();
  return h("div.card", h("div.row.between", h("h2", "Most mentioned"), categories.length > 1 && h("div", pick)),
    h("p.muted.small", `Number of items that name each one, comments and transcripts included.${stats.mentions_from === "claude" ? "" : " Names were picked out by their capital letters, so expect a few odd ones until Claude has analysed the project."}`),
    box);
}

function timelineCard({ unit, buckets, older, undated }) {
  if (buckets.length < 2) return null;
  const max = Math.max(...buckets.map((b) => b.items));
  const label = (iso) => new Date(`${iso}T12:00`).toLocaleDateString("en", unit === "month" ? { month: "short", year: "numeric" } : { month: "short", day: "numeric" });
  const notes = [older && `${older} older not shown`, undated && `${undated} without a date`].filter(Boolean).join(", ");
  return h("div.card", h("h2", `Items by ${unit}`),
    h("div.cols", { role: "img", "aria-label": buckets.map((b) => `${label(b.start)}: ${b.items}`).join(", ") }, buckets.map((b) => {
      const fill = h("span.fill");
      fill.style.height = `${(b.items / max) * 100}%`;
      return tooltip(h("div.col", fill), `${unit === "week" ? "Week of " : ""}${label(b.start)}: ${plural(b.items, "item")}`);
    })),
    h("div.axis", h("span", label(buckets[0].start)), h("span", `Highest: ${max}`), h("span", label(buckets.at(-1).start))),
    notes && h("p.muted.small", notes));
}

function statsView(stats) {
  if (!stats) return [h("p.muted", "No stats yet.")];
  const tile = (n, label) => h("div.tile", h("b", compact(n)), h("span.muted.small", label));
  const spaces = stats.by_space.slice(0, 10);
  return [
    h("div.tiles", tile(stats.items, "items"), tile(stats.comments, "comments read"), tile(stats.words, "words read"), tile(stats.by_space.length, stats.by_space.length >= 15 ? "top places" : "places")),
    mentionsCard(stats),
    h("div.two",
      h("div.card", h("h2", "Where items came from"), bars(spaces, (r) => `${r.name}: ${plural(r.items, "item")}`)),
      h("div.card", h("h2", "Common words"), h("p.muted.small", "Number of items that use each one."), bars(stats.terms.slice(0, 15).map((t) => ({ name: t.term, items: t.items })), (r) => `“${r.name}” is used in ${plural(r.items, "item")}`)),
    ),
    timelineCard(stats.timeline),
  ].filter(Boolean);
}

// --- videos ---

const BATCH = 10;
const SKILL_FILE = "gemini/youtube-video-notes/SKILL.md";

function videosView(id, project, items, notes) {
  const videos = items.filter((i) => i.source === "youtube");
  const key = (v) => v.id.split(":")[1];
  const read = videos.filter((v) => notes[key(v)] || v.watched);
  const waiting = videos.filter((v) => !notes[key(v)] && !v.watched).sort((a, b) => (b.importance ?? 0) - (a.importance ?? 0));
  const unused = videos.filter((v) => notes[key(v)] && v.watched !== "notes").length;
  const chosen = new Set(waiting.slice(0, BATCH));

  const total = h("span.muted.small");
  const copy = h("button.primary", { onclick: async () => {
    const list = waiting.filter((v) => chosen.has(v));
    try {
      const instructions = installed.checked ? "" : await gh.readText(SKILL_FILE);
      await navigator.clipboard.writeText(videoRequest(project, list, instructions));
      toast("Copied. Paste it into a new Gemini chat.");
    } catch { toast("Your browser did not allow copying"); }
  } });
  const installed = h("input", { type: "checkbox", checked: localStorage.getItem("gemini-skill") === "yes",
    onchange: (e) => localStorage.setItem("gemini-skill", e.target.checked ? "yes" : "no") });
  function count() {
    const picked = [...chosen];
    const seconds = picked.reduce((sum, v) => sum + (v.seconds || 0), 0);
    copy.textContent = `Copy message for ${plural(picked.length, "video")}`;
    copy.disabled = !picked.length;
    total.textContent = seconds ? `${clock(seconds)} of video` : "";
  }

  const rows = h("tbody");
  let all = false;
  const more = h("button.quiet", { onclick: () => { all = !all; draw(); } });
  function draw() {
    rows.replaceChildren(...waiting.slice(0, all ? undefined : BATCH * 2).map((v) => h("tr",
      h("td", h("input", { type: "checkbox", checked: chosen.has(v), "aria-label": `Include ${v.title}`, onchange: (e) => { chosen[e.target.checked ? "add" : "delete"](v); count(); } })),
      h("td", external(v.url, v.title), h("div.excerpt", [v.space, day(v.created), clock(v.seconds), v.views && `${compact(v.views)} views`].filter(Boolean).join(" · "))),
      h("td.num", v.importance ?? ""))));
    more.hidden = waiting.length <= BATCH * 2;
    more.textContent = all ? "Show fewer" : `Show all ${waiting.length}`;
  }

  const answer = h("textarea", { rows: 7, "aria-label": "Gemini’s answer", placeholder: "=== VIDEO … ===" });
  const outcome = h("div", { role: "status" });
  const save = h("button.primary", { disabled: !gh.connected(), onclick: (e) => busy(e.target, "Saving…", async () => {
    const found = parseVideoNotes(answer.value, videos);
    const ids = Object.keys(found.notes);
    if (!ids.length && !found.rejected.length) {
      outcome.replaceChildren(h("p.error", "No notes found. Copy Gemini’s whole answer, including the lines that start with === VIDEO."));
      return;
    }
    if (ids.length) {
      const path = `projects/${id}/video-notes.json`;
      const saved = (await gh.readJson(path)) || {}; // read again, in case another tab saved meanwhile
      for (const video of ids) saved[video] = { text: found.notes[video], added: new Date().toISOString() };
      await gh.writeFile(path, `${JSON.stringify(saved, null, 1)}\n`, `Add notes on ${plural(ids.length, "video")}`);
      view.querySelector("[data-videos]").replaceWith(h("div", { "data-videos": "" }, videosView(id, project, items, saved)));
    }
    const result = view.querySelector("[data-outcome]") || outcome;
    result.replaceChildren(...[
      ids.length && h("p", h("strong", `Saved notes on ${plural(ids.length, "video")}.`)),
      found.rejected.length && h("div.notice", "Not saved, and still in the list:", h("ul", found.rejected.map((r) => h("li", h("strong", r.title), `: ${r.why}.`)))),
    ].filter(Boolean));
    result.scrollIntoView({ block: "center" });
  }) }, "Save notes");
  outcome.setAttribute("data-outcome", "");

  count();
  draw();
  return [h("div", { "data-videos": "" },
    h("p", h("strong", `${read.length} of ${plural(videos.length, "video")} read.`), " YouTube does not let this app read what is said in a video, so Gemini watches the important ones for you. Ten at a time is plenty: you do not need to do them all."),
    unused > 0 && h("div.notice", `Notes on ${plural(unused, "video")} are saved but not in the results yet. Run the project again, or ask Claude Code to analyze it.`),
    h("div.card", h("h2", "1. Hand a batch to Gemini"),
      h("details", h("summary", "First time: teach Gemini the format"),
        h("ol.steps",
          h("li", h("a", { href: SKILL_FILE, download: "SKILL.md" }, "Download SKILL.md"), "."),
          h("li", "In Gemini, open ", h("strong", "Customize"), ", then ", h("strong", "Skills"), ", ", h("strong", "Create"), " and ", h("strong", "Upload"), ", and choose the file."),
          h("li", "Tick the box below. Until you do, the full instructions are included in every message."))),
      waiting.length ? [
        h("label.check", installed, h("span", "Gemini has the skill")),
        h("div.row", copy, h("a.button", { href: "https://gemini.google.com/app", target: "_blank", rel: "noopener noreferrer" }, "Open Gemini"), total),
        h("div.scroll", h("table.items", h("thead", h("tr", h("th", ""), h("th", "Most promising first"), h("th.num", "Score"))), rows)), more,
      ] : h("p", "Every video has been read.")),
    h("div.card", h("h2", "2. Paste the answer back"),
      h("p.muted.small", "Copy Gemini’s whole answer. Each video’s notes are checked and filed separately. They are public, like the rest of this project."),
      answer, h("div.row", save, !gh.connected() && h("a", { href: "#/settings" }, "Connect GitHub to save")), outcome),
    read.length > 0 && h("div.card", h("h2", "Videos read"), read.map((v) => {
      const note = notes[key(v)];
      if (!note) return h("p", external(v.url, v.title), h("span.muted.small", " from its transcript"));
      const text = h("div.prose");
      text.innerHTML = renderMarkdown(note.text); // escapes everything it is given
      return h("details", h("summary", v.title), h("p", external(v.url, "Open the video")), text);
    })))];
}

// --- items and sources ---

function itemsView(items) {
  const search = h("input", { type: "search", placeholder: "Filter by word", "aria-label": "Filter by word", oninput: draw });
  const present = [...new Set(items.map((i) => i.source))];
  const pick = h("select", { "aria-label": "Source", onchange: draw }, h("option", { value: "" }, "All sources"), present.map((s) => h("option", { value: s }, PLATFORMS[s])));
  const newest = items.reduce((max, i) => (i.first_seen > max ? i.first_seen : max), "");
  const someOld = items.some((i) => i.first_seen !== newest);
  const how = { link: "Your link", space: "From a source", search: "From a search", similar: "Similar to your link", found: "Mentioned in other items" };
  const numbers = new Map(items.map((i) => [i.id, i]));
  const mentions = (i) => i.mentioned_by?.length && h("div.excerpt", "Mentioned in ", i.mentioned_by.slice(0, 6).filter((m) => numbers.has(m)).map((m, n) => [n ? ", " : "", external(numbers.get(m).url, `#${numbers.get(m).n}`)]), i.mentioned_by.length > 6 ? ` and ${i.mentioned_by.length - 6} more` : "");
  const safety = (i) => i.warnings?.length && h(i.held ? "div.warning.held" : "div.warning", h("strong", i.held ? "Held back: " : "Before you install: "), i.warnings.join("; "), ".");
  const rows = h("tbody");
  const count = h("span.muted.small");
  function draw() {
    const word = search.value.trim().toLowerCase();
    const shown = items.filter((i) => (!pick.value || i.source === pick.value) && (!word || `${i.title} ${i.space} ${i.excerpt}`.toLowerCase().includes(word)));
    count.textContent = plural(shown.length, "item");
    rows.replaceChildren(...shown.map((i) => h("tr",
      h("td", i.n),
      h("td", external(i.url, i.title || i.url), " ", someOld && i.first_seen === newest && h("span.badge", "New"),
        h("div.excerpt", [i.space, day(i.created), how[i.via]].filter(Boolean).join(" · ")), mentions(i), safety(i), !i.held && h("div.excerpt.hide", i.excerpt)),
      h("td.num", compact(i.score)), h("td.num.hide", compact(i.views)), h("td.num.hide", compact(i.comment_count)))));
  }
  draw();
  const filters = h("div.row", search, pick, count);
  return [h("div.card", filters, h("div.scroll", h("table.items", h("thead", h("tr", h("th", "#"), h("th", "Item"), h("th.num", "Likes or stars"), h("th.num.hide", "Views"), h("th.num.hide", "Comments"))), rows)))];
}

function sourcesView(project, run) {
  const s = { ...DEFAULTS, ...project.settings };
  return [h("div.card", h("h2", "Where this project looks"),
    h("ul.sources", project.sources.map((source) => {
      const extra = [source.similar && "also finds similar links", source.query && `only posts about “${source.query}”`,
        source.where && `on ${source.where.map((w) => PLATFORMS[w]).join(", ")}`].filter(Boolean).join(", ");
      return h("li", h("span.type", [SOURCE_TYPES[source.type]?.label || source.type, extra].filter(Boolean).join(", ")),
        h("span.value", safeUrl(source.value) ? external(source.value, source.value) : source.value));
    })),
    h("p"),
    h("p.muted.small", `Up to ${s.per_source} items per source and ${s.comments} comments per item, ${s.days ? `from the past ${plural(s.days, "day")}` : "from any time"}.${s.repos ? ` Also up to ${plural(s.repos, "GitHub repo")} that those items mention.` : ""}`)),
  !run && h("p.muted", "Run the project to collect these and get your reports.")].filter(Boolean);
}

// --- settings ---

function settings() {
  const input = h("input", { type: "password", autocomplete: "off", placeholder: "github_pat_…", "aria-label": "GitHub token" });
  const problem = h("p.error", { role: "alert" });
  const [owner, name] = gh.REPO.split("/");
  const secret = (key, about) => h("tr", h("td", h("code", key)), h("td", about));
  show(
    h("a.back", { href: "#/" }, "← Projects"),
    h("div.head", h("h1", "Settings")),
    h("div.card", h("h2", "GitHub connection"),
      gh.connected()
        ? [h("p", "Connected to ", h("strong", gh.REPO), "."), h("button", { onclick: () => { gh.setToken(""); route(); } }, "Disconnect and forget the token")]
        : [h("p", "The app saves projects and starts runs in ", h("strong", gh.REPO), " as you, using a token that only works for that repository."),
          h("ol.steps",
            h("li", external("https://github.com/settings/personal-access-tokens/new", "Create a fine-grained token"), ` with ${owner} as the resource owner.`),
            h("li", "Under Repository access, choose Only select repositories, then ", h("strong", name), "."),
            h("li", "Under Permissions, set ", h("strong", "Contents"), " and ", h("strong", "Actions"), " to Read and write."),
            h("li", "Paste it here. It is kept in this browser and sent only to GitHub.")),
          h("form.row", { onsubmit: (e) => {
            e.preventDefault();
            problem.textContent = "";
            busy(e.target.querySelector("button"), "Checking…", async () => {
              try { await gh.checkToken(input.value); } catch (error) { problem.textContent = error.message; return; }
              gh.setToken(input.value);
              toast("Connected");
              route();
            });
          } }, h("div.what", input), h("button.primary", { type: "submit" }, "Connect")), problem]),
    h("div.card", h("h2", "Keys for the sources and Claude"),
      h("p", "These are stored as ", external(`https://github.com/${gh.REPO}/settings/secrets/actions`, "repository secrets on GitHub"), ", never in this app. Each one is optional."),
      h("div.scroll", h("table", h("tbody",
        secret("REDDIT_CLIENT_ID", "Needed for anything on Reddit, together with the next one"),
        secret("REDDIT_CLIENT_SECRET", "Needed for anything on Reddit"),
        secret("YOUTUBE_API_KEY", "Makes YouTube reliable from GitHub, where requests without a key are often blocked"),
        secret("ANTHROPIC_API_KEY", "Lets Claude write the reports during a run. Without it, items and stats still work")))),
      h("p.muted.small", "Where to get each one is in the ", external(`https://github.com/${gh.REPO}#keys`, "README"), ".")),
    h("p.muted.small", "This repository is public: anyone can see your projects and their results."),
  );
}

// --- routing ---

function notFound() { show(h("a.back", { href: "#/" }, "← Projects"), h("h1", "Not found"), h("p.muted", "There is no project here. It may have been renamed or deleted.")); }

async function route() {
  document.getElementById("tip")?.remove();
  document.getElementById("connection").textContent = gh.connected() ? "Connected" : "Connect GitHub";
  const [page, id, tab, part] = location.hash.replace(/^#\/?/, "").split("/").map(decodeURIComponent);
  const asked = location.hash;
  try {
    if (!page) await home();
    else if (page === "new") await edit(null);
    else if (page === "settings") settings();
    else if (page === "p" && /^[a-z0-9-]+$/.test(id || "")) await (tab === "edit" ? edit(id) : projectPage(id, tab, part));
    else notFound();
  } catch (error) {
    if (location.hash === asked) show(h("h1", "Something went wrong"), h("p", error.message), error.status === 401 && h("a.button", { href: "#/settings" }, "Open settings"));
  }
}

window.addEventListener("hashchange", () => { scrollTo(0, 0); route(); });
route();
