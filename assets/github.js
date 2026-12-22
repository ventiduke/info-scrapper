// Reads and writes the repo. With a token everything goes through GitHub's API, so results show up
// as soon as a run commits them. Without one, the app shows the copies published with the site.

const KEY = "info-scrapper-token";
const onPages = location.hostname.endsWith(".github.io");
export const REPO = onPages
  ? `${location.hostname.split(".")[0]}/${location.pathname.split("/")[1]}`
  : "ventiduke/info-scrapper";
export const BRANCH = "main";

let token = localStorage.getItem(KEY) || "";
export const connected = () => Boolean(token);
export function setToken(value) {
  token = value.trim();
  if (token) localStorage.setItem(KEY, token);
  else localStorage.removeItem(KEY);
}

export class GitHubError extends Error {
  constructor(status, message) { super(message); this.status = status; }
}

async function api(path, { method = "GET", body, raw = false } = {}) {
  const response = await fetch(`https://api.github.com/repos/${REPO}${path}`, {
    method,
    cache: "no-store",
    headers: {
      Accept: raw ? "application/vnd.github.raw+json" : "application/vnd.github+json",
      "X-GitHub-Api-Version": "2022-11-28",
      Authorization: `Bearer ${token}`,
    },
    body: body ? JSON.stringify(body) : undefined,
  });
  if (!response.ok) {
    const detail = await response.json().catch(() => ({}));
    const reason = {
      401: "GitHub did not accept the token. It may have expired.",
      403: "The token is not allowed to do that. Check its permissions in Settings.",
    }[response.status];
    throw new GitHubError(response.status, reason || detail.message || `GitHub returned ${response.status}`);
  }
  if (response.status === 204) return null;
  return raw ? response.text() : response.json();
}

const contents = (path) => `/contents/${path.split("/").map(encodeURIComponent).join("/")}`;

/** The file's text, or null if it does not exist. */
export async function readText(path) {
  if (connected()) {
    try {
      return await api(`${contents(path)}?ref=${BRANCH}`, { raw: true });
    } catch (error) {
      if (error.status === 404) return null;
      throw error;
    }
  }
  const response = await fetch(path, { cache: "no-cache" });
  if (response.status === 404) return null;
  if (!response.ok) throw new GitHubError(response.status, `Could not load ${path}`);
  return response.text();
}

export async function readJson(path) {
  const text = await readText(path);
  return text === null ? null : JSON.parse(text);
}

export async function listProjects() {
  const index = (await readJson("projects/index.json")) || [];
  if (!connected()) return index;
  // Projects that have not been run yet are not in the index.
  const known = new Map(index.map((p) => [p.id, p]));
  const entries = (await api(`${contents("projects")}?ref=${BRANCH}`)).filter((e) => e.type === "dir");
  const all = await Promise.all(entries.map(async ({ name }) => {
    if (known.has(name)) return known.get(name);
    const project = await readJson(`projects/${name}/project.json`);
    return project && { id: name, name: project.name, topic: project.topic, sources: project.sources.length, items: 0, finished: "", reports: 0 };
  }));
  return all.filter(Boolean);
}

export async function writeFile(path, text, message) {
  let sha;
  try {
    sha = (await api(`${contents(path)}?ref=${BRANCH}`)).sha;
  } catch (error) {
    if (error.status !== 404) throw error;
  }
  const bytes = new TextEncoder().encode(text);
  let binary = "";
  bytes.forEach((b) => { binary += String.fromCharCode(b); });
  await api(contents(path), { method: "PUT", body: { message, content: btoa(binary), branch: BRANCH, sha } });
}

export const startRun = (project, analyze = true) =>
  api("/actions/workflows/run-project.yml/dispatches", { method: "POST", body: { ref: BRANCH, inputs: { project, analyze: String(analyze) } } });

export async function latestRun(project) {
  const { workflow_runs: runs } = await api("/actions/workflows/run-project.yml/runs?per_page=30");
  return runs.find((r) => r.display_title === `Run ${project}`) || null;
}

/** Checks a token before it is kept. */
export async function checkToken(value) {
  const before = token;
  token = value.trim();
  try {
    const repo = await api("");
    if (!repo.permissions?.push) throw new GitHubError(403, `This token cannot write to ${REPO}.`);
    await api("/actions/workflows?per_page=1");
  } finally {
    token = before;
  }
}
