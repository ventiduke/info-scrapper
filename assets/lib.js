// Pure helpers with no page or network access, so they can be tested on their own.

export const SOURCE_TYPES = {
  subreddit: { label: "Subreddit", space: true, needs: "reddit" },
  reddit_post: { label: "Reddit post", link: true, needs: "reddit" },
  youtube_channel: { label: "YouTube channel", space: true },
  youtube_video: { label: "YouTube video", link: true },
  hn_item: { label: "Hacker News post", link: true },
  repo: { label: "GitHub repo", link: true },
  web: { label: "Web page", link: true },
  search: { label: "Search" },
};

export const PLATFORMS = { reddit: "Reddit", youtube: "YouTube", hackernews: "Hacker News", github: "GitHub", web: "Web" };

/** Work out what kind of source one line of input is. Returns null for a blank line. */
export function detectSource(line) {
  const value = line.trim();
  if (!value) return null;
  const sub = value.match(/^\/?r\/([A-Za-z0-9_]{2,21})\/?$/);
  if (sub) return { type: "subreddit", value: `r/${sub[1]}` };
  if (/^@[\w.\-]{3,}$/.test(value)) return { type: "youtube_channel", value };

  let url = null;
  const bare = /^(www\.|old\.reddit|reddit\.com|youtube\.com|youtu\.be|news\.ycombinator|github\.com\/)/i.test(value);
  if (/^https?:\/\//i.test(value) || bare) {
    try { url = new URL(bare ? `https://${value}` : value); } catch { /* not a link: treat as a search */ }
  }
  if (!url) return { type: "search", value, where: ["reddit", "youtube", "hackernews"] };

  const host = url.hostname.toLowerCase().replace(/^(www|old|new|m)\./, "");
  const path = url.pathname;
  if (host === "reddit.com" || host === "redd.it") {
    if (host === "redd.it" || /\/comments\/|\/s\//.test(path)) return { type: "reddit_post", value: url.href };
    const name = path.match(/^\/r\/([A-Za-z0-9_]{2,21})/);
    if (name) return { type: "subreddit", value: `r/${name[1]}` };
  }
  if (host === "youtu.be" || host === "youtube.com") {
    if (host === "youtu.be" || url.searchParams.get("v") || /^\/(shorts|live|embed)\//.test(path)) {
      return { type: "youtube_video", value: url.href };
    }
    const handle = path.match(/^\/(@[^/]+)/);
    if (handle) return { type: "youtube_channel", value: decodeURIComponent(handle[1]) };
    if (/^\/channel\/UC/.test(path)) return { type: "youtube_channel", value: `https://www.youtube.com${path}` };
  }
  if (host === "github.com" && /^\/[a-z\d][a-z\d-]*\/[\w.-]+/i.test(path)
      && !/^\/(topics|orgs|sponsors|features|marketplace|collections|settings|search|apps|users|stars)\//i.test(path)) {
    return { type: "repo", value: url.href };
  }
  if (host === "news.ycombinator.com" && url.searchParams.get("id")) return { type: "hn_item", value: url.href };
  return { type: "web", value: url.href };
}

export function slugify(name) {
  return name.normalize("NFKD").replace(/\p{M}/gu, "").toLowerCase().replace(/[^a-z0-9]+/g, "-").slice(0, 50).replace(/^-+|-+$/g, "");
}

export function escapeHtml(text) {
  return String(text ?? "").replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);
}

/** Only ordinary web links are ever made clickable. */
export function safeUrl(url) {
  return /^https?:\/\//i.test(String(url ?? "").trim()) ? String(url).trim() : "";
}

function inline(raw) {
  // Code is set aside first so nothing inside it is formatted.
  const kept = [];
  const keep = (html) => `\u0000${kept.push(html) - 1}\u0000`;
  let text = raw.replace(/\u0000/g, "").replace(/(`+)(.+?)\1/g, (_, __, code) => keep(`<code>${escapeHtml(code.trim())}</code>`));
  text = text.replace(/\[([^\]]+)\]\(([^()\s]+)\)/g, (whole, label, url) => {
    const href = safeUrl(url);
    if (!href) return whole;
    const cite = /^#\d+$/.test(label);
    return keep(`<a ${cite ? 'class="cite" ' : ""}href="${escapeHtml(href)}" target="_blank" rel="noopener noreferrer">`)
      + (cite ? label.slice(1) : label) + keep("</a>");
  });
  text = escapeHtml(text)
    .replace(/\*\*(?=\S)(.+?)(?<=\S)\*\*/g, "<strong>$1</strong>")
    .replace(/(^|[^\w*])\*(?=\S)([^*]+?)(?<=\S)\*(?![\w*])/g, "$1<em>$2</em>")
    .replace(/(^|[^\w])_(?=\S)([^_]+?)(?<=\S)_(?!\w)/g, "$1<em>$2</em>");
  return text.replace(/\u0000(\d+)\u0000/g, (_, n) => kept[n]);
}

/** Markdown to HTML. All text is escaped; raw HTML in the source is shown, never run. */
export function renderMarkdown(source) {
  const lines = String(source).replace(/\r\n?/g, "\n").split("\n");
  const out = [];
  let i = 0;
  const LIST = /^(\s*)([-*+]|\d+[.)])\s+(.*)$/;

  function list(indent) {
    const ordered = /\d/.test(lines[i].match(LIST)[2]);
    const start = ordered ? parseInt(lines[i].match(LIST)[2], 10) : 1;
    let html = ordered ? `<ol${start > 1 ? ` start="${start}"` : ""}>` : "<ul>";
    while (i < lines.length) {
      const m = lines[i].match(LIST);
      if (!m || m[1].length < indent || (m[1].length === indent && /\d/.test(m[2]) !== ordered)) break;
      let body = m[3];
      let nested = "";
      i++;
      while (i < lines.length) {
        const next = lines[i].match(LIST);
        if (next) {
          if (next[1].length <= indent) break;
          nested += list(next[1].length);
        } else if (/^\s*```/.test(lines[i]) && /^\s/.test(lines[i])) {
          nested += fence();
        } else if (lines[i].trim() && /^\s/.test(lines[i])) {
          if (nested) nested += `<p>${inline(lines[i++].trim())}</p>`;
          else body += ` ${lines[i++].trim()}`;
        } else if (!lines[i].trim() && /^\s+\S/.test(lines[i + 1] ?? "") ) {
          i++;
        } else break;
      }
      html += `<li>${inline(body)}${nested}</li>`;
      // A blank line between items does not end the list.
      if (!lines[i]?.trim() && LIST.test(lines[i + 1] ?? "") && lines[i + 1].match(LIST)[1].length === indent
          && /\d/.test(lines[i + 1].match(LIST)[2]) === ordered) i++;
    }
    return html + (ordered ? "</ol>" : "</ul>");
  }

  function fence() {
    const [, pad, ticks] = lines[i++].match(/^(\s*)(`{3,})/);
    const code = [];
    while (i < lines.length && !lines[i].trim().startsWith(ticks)) code.push(lines[i++].replace(new RegExp(`^\\s{0,${pad.length}}`), ""));
    i++;
    return `<pre><code>${escapeHtml(code.join("\n"))}</code></pre>`;
  }

  const cells = (row) => row.trim().replace(/^\||\|$/g, "").split(/(?<!\\)\|/).map((c) => inline(c.trim().replace(/\\\|/g, "|")));

  while (i < lines.length) {
    const line = lines[i];
    if (!line.trim()) { i++; continue; }
    if (/^\s*```/.test(line)) { out.push(fence()); continue; }
    const heading = line.match(/^(#{1,6})\s+(.*?)\s*#*$/);
    if (heading) {
      const level = Math.min(heading[1].length + 1, 6);
      out.push(`<h${level}>${inline(heading[2])}</h${level}>`);
      i++;
      continue;
    }
    if (/^\s*([-*_])(\s*\1){2,}\s*$/.test(line)) { out.push("<hr>"); i++; continue; }
    if (/^\s*>/.test(line)) {
      const quote = [];
      while (i < lines.length && /^\s*>/.test(lines[i])) quote.push(lines[i++].replace(/^\s*>\s?/, ""));
      out.push(`<blockquote>${renderMarkdown(quote.join("\n"))}</blockquote>`);
      continue;
    }
    if (line.includes("|") && /^\s*\|?\s*:?-+:?\s*(\|\s*:?-+:?\s*)+\|?\s*$/.test(lines[i + 1] ?? "")) {
      const head = cells(line);
      i += 2;
      let rows = "";
      while (i < lines.length && lines[i].includes("|") && lines[i].trim()) {
        rows += `<tr>${cells(lines[i++]).map((c) => `<td>${c}</td>`).join("")}</tr>`;
      }
      out.push(`<div class="scroll"><table><thead><tr>${head.map((c) => `<th>${c}</th>`).join("")}</tr></thead><tbody>${rows}</tbody></table></div>`);
      continue;
    }
    if (LIST.test(line)) { out.push(list(line.match(LIST)[1].length)); continue; }
    const paragraph = [];
    while (i < lines.length && lines[i].trim() && !/^(#{1,6}\s|\s*```|\s*>)/.test(lines[i]) && !(paragraph.length && LIST.test(lines[i]))) {
      paragraph.push(lines[i++].trim());
    }
    out.push(`<p>${inline(paragraph.join(" "))}</p>`);
  }
  return out.join("\n");
}

/** A length in seconds as 4:35 or 1:02:03. */
export function clock(seconds) {
  if (!seconds) return "";
  const parts = [Math.floor(seconds / 3600), Math.floor(seconds / 60) % 60, Math.floor(seconds % 60)];
  if (!parts[0]) parts.shift();
  return parts.map((n, i) => (i ? String(n).padStart(2, "0") : n)).join(":");
}

/** The list of videos to hand to Gemini. The full instructions come first unless its skill has them. */
export function videoRequest(project, videos, instructions = "") {
  const lines = [instructions ? splitFrontmatter(instructions).body.trim() + "\n\n---\n" : "Use the youtube-video-notes skill to write video notes on the videos below.\n",
    `Subject: ${project.name}`];
  if (project.topic) lines.push(`What I want to know: ${project.topic}`);
  if (project.questions) lines.push("Questions:", ...project.questions.split("\n").filter((q) => q.trim()).map((q) => `- ${q.trim()}`));
  lines.push("", `Videos (${videos.length}):`);
  videos.forEach((v, i) => {
    const facts = [v.title.replace(/\s+/g, " "), v.space, clock(v.seconds)].filter(Boolean).join(" | ");
    lines.push(`${i + 1}. id ${v.id.split(":")[1]} | ${facts}`, `   ${v.url}`);
  });
  return lines.join("\n");
}

/**
 * Reads Gemini's answer back into notes per video. `videos` are the project's items.
 * Anything that looks unwatched or invented is turned away with a reason.
 */
export function parseVideoNotes(answer, videos) {
  const known = new Map(videos.map((v) => [v.id.split(":")[1], v]));
  const text = answer.replace(/\r\n?/g, "\n").replace(/\\([_\-=*[\]])/g, "$1");
  const heads = [...text.matchAll(/^[^\w\n]*VIDEO[ :]+<?([\w-]{11})(?![\w-]).*$/gim)];
  const notes = {};
  const rejected = [];
  heads.forEach((head, i) => {
    const id = head[1];
    const video = known.get(id);
    let body = text.slice(head.index + head[0].length, heads[i + 1]?.index ?? text.length);
    body = body.split(/^[^\w\n]*END(?: VIDEO)?[^\w\n]*$/im)[0].trim();
    const reject = (why) => rejected.push({ id, title: video?.title || id, why });
    if (!video) return reject("this video is not in the project");
    if (/^\W*Watched\W+no\b/im.test(body)) return reject("Gemini said it could not watch it");
    if (body.split(/\s+/).length < 80) return reject("the notes are too short to be useful");
    const times = [...body.matchAll(/\[(?:(\d+):)?(\d{1,2}):(\d{2})\b/g)].map(([, h, m, s]) => (h || 0) * 3600 + m * 60 + Number(s));
    if (video.seconds && times.some((t) => t > video.seconds + 5)) {
      return reject(`it mentions moments after the video ends (${clock(video.seconds)}), so it may be made up`);
    }
    notes[id] = body;
  });
  return { notes, rejected };
}

/** Splits the YAML block off the top of a SKILL.md so it can be shown as text. */
export function splitFrontmatter(text) {
  const m = text.match(/^---\n([\s\S]*?)\n---\n?/);
  return m ? { frontmatter: m[1], body: text.slice(m[0].length) } : { frontmatter: "", body: text };
}

export function compact(n) {
  if (n === null || n === undefined) return "";
  return new Intl.NumberFormat("en", { notation: "compact", maximumFractionDigits: 1 }).format(n);
}
