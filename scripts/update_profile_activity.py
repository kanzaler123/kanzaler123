from __future__ import annotations

import hashlib
import json
import os
import urllib.request
from collections import defaultdict
from pathlib import Path
from xml.sax.saxutils import escape as xml_escape


USERNAME = "kanzaler123"
REPO_NAME = f"{USERNAME}/{USERNAME}"
CDN_BASE = f"https://cdn.jsdelivr.net/gh/{REPO_NAME}@main/assets"
ASSETS_DIR = Path("assets")
README_PATH = Path("README.md")

PRIMARY_LIMIT = 5
EXTRA_LIMIT = 7
MONO_FONT = "'JetBrains Mono', ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, monospace"

# Native GitHub Light / macOS Light Terminal palette (seamless on #ffffff GitHub Light Mode)
TERM = {
    "bg": "#f6f8fa",
    "surface": "#ffffff",
    "chrome": "#eaeef2",
    "border": "#d0d7de",
    "divider": "#d8dee4",
    "fg": "#1f2328",
    "soft": "#424a53",
    "muted": "#656d76",
    "green": "#1a7f37",
    "blue": "#0969da",
    "violet": "#8250df",
    "coral": "#cf222e",
    "amber": "#bc4c00",
    "yellow": "#9a6700",
    "pink": "#bf3989",
    "teal": "#0e7490",
    "bar_empty": "#d8dee4",
}

LANG_COLORS = {
    "Python": "#0969da",
    "TypeScript": "#8250df",
    "JavaScript": "#bf8700",
    "HTML": "#bc4c00",
    "CSS": "#bf3989",
    "Rust": "#cf222e",
    "Astro": "#bf3989",
    "Shell": "#1a7f37",
    "C++": "#0e7490",
}

K_BITMAP = [
    "110000011",
    "110000110",
    "110001100",
    "110011000",
    "111110000",
    "110011000",
    "110001100",
    "110000110",
    "110000011",
]

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    createdAt
    repositories(first: 100, ownerAffiliations: OWNER, privacy: PUBLIC, orderBy: {field: PUSHED_AT, direction: DESC}) {
      totalCount
      nodes {
        name
        isFork
        stargazerCount
        pushedAt
        languages(first: 6, orderBy: {field: SIZE, direction: DESC}) {
          edges {
            size
            node {
              name
              color
            }
          }
        }
      }
    }
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
          }
        }
      }
    }
  }
}
"""


def api_headers() -> dict[str, str]:
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": f"{USERNAME}-terminal-profile",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


def fetch_events() -> list[dict]:
    req = urllib.request.Request(
        f"https://api.github.com/users/{USERNAME}/events/public?per_page=30",
        headers=api_headers(),
    )
    with urllib.request.urlopen(req, timeout=25) as resp:
        return json.load(resp)


def fetch_profile_graphql() -> dict:
    payload = json.dumps({"query": GRAPHQL_QUERY, "variables": {"login": USERNAME}}).encode("utf-8")
    headers = api_headers()
    headers["Content-Type"] = "application/json"
    req = urllib.request.Request("https://api.github.com/graphql", data=payload, headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=25) as resp:
        data = json.load(resp)
    if "errors" in data:
        raise RuntimeError(f"GitHub GraphQL error: {data['errors']}")
    return data["data"]["user"]


def truncate(value: str, limit: int) -> str:
    normalized = " ".join(value.split())
    if len(normalized) <= limit:
        return normalized
    clipped = normalized[: limit - 1].rsplit(" ", 1)[0].rstrip(" ·—-:,;")
    return (clipped or normalized[: limit - 1]) + "…"


def escape_markdown(value: str) -> str:
    normalized = " ".join(value.split())
    return (
        normalized.replace("\\", "\\\\")
        .replace("[", r"\[")
        .replace("]", r"\]")
        .replace("(", r"\(")
        .replace(")", r"\)")
        .replace("*", r"\*")
        .replace("`", r"\`")
    )


def parse_event(event: dict) -> dict | None:
    """Use exact 4-char verbs (star/ship/push/note/pull/init/fork/open) so rows align cleanly in HTML."""
    event_type = event.get("type", "")
    repository = event.get("repo", {}).get("name", "")
    if not repository or repository.lower() == REPO_NAME.lower():
        return None

    repo_url = f"https://github.com/{repository}"
    repo_short = repository.removeprefix(f"{USERNAME}/")
    repo_leaf = repository.split("/")[-1]
    repo_md = escape_markdown(repo_short)
    repo_leaf_md = escape_markdown(repo_leaf)
    payload = event.get("payload", {})
    iso_date = event.get("created_at", "")[:10]

    if event_type == "PushEvent":
        count = (
            payload.get("size")
            or payload.get("distinct_size")
            or len(payload.get("commits") or [])
        )
        if count:
            noun = "commit" if count == 1 else "commits"
            md = f"- `{iso_date}` `push` [{repo_md}]({repo_url}) — {count} {noun}"
        else:
            md = f"- `{iso_date}` `push` [{repo_md}]({repo_url}) — updated"
        return {"repo": repository, "kind": "push", "short": repo_leaf, "md": md}

    if event_type == "ReleaseEvent":
        release = payload.get("release", {})
        name = release.get("name") or release.get("tag_name") or "release"
        tag_name = release.get("tag_name") or name.split("·")[0].strip()
        release_url = release.get("html_url", repo_url)
        md = f"- `{iso_date}` `ship` [{escape_markdown(truncate(name, 56))}]({release_url}) · [{repo_leaf_md}]({repo_url})"
        return {"repo": repository, "kind": "ship", "short": f"{repo_leaf} {tag_name}", "md": md}

    if event_type == "PullRequestEvent":
        pr = payload.get("pull_request", {})
        number = payload.get("number") or pr.get("number")
        raw_title = pr.get("title") or (f"PR #{number}" if number else "pull request")
        pr_url = pr.get("html_url") or (f"{repo_url}/pull/{number}" if number else repo_url)
        action = payload.get("action", "updated")
        md = f"- `{iso_date}` `pull` {escape_markdown(action)} [{escape_markdown(truncate(raw_title, 44))}]({pr_url}) · [{repo_md}]({repo_url})"
        return {"repo": repository, "kind": "pull", "short": f"{repo_leaf} #{number}" if number else repo_leaf, "md": md}

    if event_type == "IssuesEvent":
        issue = payload.get("issue", {})
        number = issue.get("number") or payload.get("number")
        raw_title = issue.get("title") or (f"issue #{number}" if number else "issue")
        issue_url = issue.get("html_url") or (f"{repo_url}/issues/{number}" if number else repo_url)
        action = payload.get("action", "updated")
        md = f"- `{iso_date}` `note` {escape_markdown(action)} [{escape_markdown(truncate(raw_title, 44))}]({issue_url}) · [{repo_leaf_md}]({repo_url})"
        return {"repo": repository, "kind": "note", "short": repo_leaf, "md": md}

    if event_type == "IssueCommentEvent":
        issue = payload.get("issue", {})
        raw_title = issue.get("title") or "discussion"
        issue_url = issue.get("html_url", repo_url)
        md = f"- `{iso_date}` `note` [{escape_markdown(truncate(raw_title, 50))}]({issue_url}) · [{repo_leaf_md}]({repo_url})"
        return {"repo": repository, "kind": "note", "short": repo_leaf, "md": md}

    if event_type == "WatchEvent":
        md = f"- `{iso_date}` `star` [{repo_md}]({repo_url})"
        return {"repo": repository, "kind": "star", "short": repo_leaf, "md": md}

    if event_type == "CreateEvent":
        ref_type = payload.get("ref_type", "branch")
        md = f"- `{iso_date}` `init` {escape_markdown(ref_type)} in [{repo_md}]({repo_url})"
        return {"repo": repository, "kind": "init", "short": repo_leaf, "md": md}

    if event_type == "ForkEvent":
        md = f"- `{iso_date}` `fork` [{repo_md}]({repo_url})"
        return {"repo": repository, "kind": "fork", "short": repo_leaf, "md": md}

    if event_type == "PublicEvent":
        md = f"- `{iso_date}` `open` open-sourced [{repo_md}]({repo_url})"
        return {"repo": repository, "kind": "open", "short": repo_leaf, "md": md}

    return None


def select_activities(events: list[dict]) -> tuple[list[dict], list[dict]]:
    ordered = sorted(events, key=lambda e: e.get("created_at", ""), reverse=True)
    parsed: list[dict] = []
    seen_md: set[str] = set()
    for ev in ordered:
        item = parse_event(ev)
        if not item or item["md"] in seen_md:
            continue
        seen_md.add(item["md"])
        parsed.append(item)

    primary: list[dict] = []
    primary_idx: set[int] = set()
    seen_repos: set[str] = set()
    for i, item in enumerate(parsed):
        if item["repo"] not in seen_repos:
            seen_repos.add(item["repo"])
            primary.append(item)
            primary_idx.add(i)
            if len(primary) == PRIMARY_LIMIT:
                break
    if len(primary) < PRIMARY_LIMIT:
        for i, item in enumerate(parsed):
            if i not in primary_idx:
                primary.append(item)
                primary_idx.add(i)
                if len(primary) == PRIMARY_LIMIT:
                    break

    extra = [item for i, item in enumerate(parsed) if i not in primary_idx][:EXTRA_LIMIT]
    return primary, extra


def compute_normalized_languages(repo_nodes: list[dict]) -> list[tuple[str, float, str]]:
    weights: dict[str, float] = defaultdict(float)
    colors: dict[str, str] = {}
    for node in repo_nodes:
        if node.get("isFork") or node.get("name") == USERNAME:
            continue
        edges = (node.get("languages") or {}).get("edges") or []
        total_bytes = sum(edge["size"] for edge in edges)
        if total_bytes <= 0:
            continue
        for edge in edges:
            lang = edge["node"]["name"]
            if lang in {"Batchfile", "NSIS", "Objective-C", "PowerShell"}:
                continue
            weights[lang] += edge["size"] / total_bytes
            colors[lang] = LANG_COLORS.get(lang) or edge["node"].get("color") or TERM["blue"]

    total_weight = sum(weights.values()) or 1.0
    ranked = sorted(weights.items(), key=lambda kv: kv[1], reverse=True)
    top = ranked[:4]
    other_weight = sum(v for _, v in ranked[4:])
    result = [(name, (val / total_weight) * 100.0, colors[name]) for name, val in top]
    if other_weight > 0 and (other_weight / total_weight) * 100.0 >= 2.0:
        result.append(("Other", (other_weight / total_weight) * 100.0, "#8c959f"))
    else:
        top_sum = sum(pct for _, pct, _ in result) or 100.0
        result = [(n, pct * 100.0 / top_sum, c) for n, pct, c in result]
    return result


def render_terminal_svg(
    created_ym: str,
    total_repos: int,
    own_repos: int,
    total_stars: int,
    total_contribs: int,
    last30_counts: list[int],
    active_days: int,
    languages: list[tuple[str, float, str]],
    recent_summary: str,
) -> str:
    c = TERM

    k_blocks: list[str] = []
    origin_x, origin_y = 66, 114
    cell = 15
    for r, row in enumerate(K_BITMAP):
        for col, ch in enumerate(row):
            if ch == "1":
                bx = origin_x + col * cell
                by = origin_y + r * cell
                k_blocks.append(f'<rect x="{bx}" y="{by}" width="12" height="12" rx="2.5" fill="url(#kGrad)"/>')

    swatches = [c["coral"], c["amber"], c["yellow"], c["green"], c["blue"], c["violet"], c["pink"], c["fg"]]
    swatch_svg = "".join(
        f'<rect x="{66 + i * 17}" y="302" width="13" height="13" rx="2.5" fill="{col}"/>'
        for i, col in enumerate(swatches)
    )

    peak = max(last30_counts) if last30_counts else 1
    peak = max(peak, 1)
    pulse_bars: list[str] = []
    bar_x0 = 406
    bar_base_y = 266
    max_h = 16
    for i, val in enumerate(last30_counts[-30:]):
        bx = bar_x0 + i * 7
        if val <= 0:
            bh = 3
            col = c["bar_empty"]
        else:
            ratio = val / peak
            bh = max(5, int(round(ratio * max_h)))
            col = c["green"] if ratio > 0.6 else (c["blue"] if ratio > 0.25 else c["violet"])
        pulse_bars.append(f'<rect x="{bx}" y="{bar_base_y - bh}" width="4.5" height="{bh}" rx="1.2" fill="{col}"/>')

    seg_x = 406.0
    seg_w_total = 210.0
    seg_svg: list[str] = []
    cx = seg_x
    for idx, (_, pct, col) in enumerate(languages):
        sw = max(4.0, (pct / 100.0) * seg_w_total)
        if idx == len(languages) - 1:
            sw = max(4.0, seg_x + seg_w_total - cx)
        seg_svg.append(f'<rect x="{cx:.1f}" y="282" width="{sw:.1f}" height="8" fill="{col}"/>')
        cx += sw

    short_names = {"TypeScript": "TS", "JavaScript": "JS"}
    lang_text = " · ".join(f"{short_names.get(name, name)} {pct:.0f}%" for name, pct, _ in languages[:3])
    last30_total = sum(last30_counts)
    recent_clean = truncate(recent_summary, 48)

    specs = [
        ("role", "AI Systems · GPU Kernels · Simulation", c["fg"]),
        ("focus", "Triton · MLIR/LLVM · Artificial Markets · Forge", c["soft"]),
        ("stack", "Python · TypeScript · C++ · CUDA/Triton · Rust", c["soft"]),
        ("site", "kanzaler123.github.io", c["blue"]),
        ("repos", f"{total_repos} public  ({own_repos} original · {total_stars} ★)", c["fg"]),
        ("commits", f"{total_contribs} (1y)  ·  {last30_total} (30d)  ·  {active_days} active days", c["green"]),
    ]

    spec_lines: list[str] = []
    y = 126
    for key, val, val_col in specs:
        weight = "600" if val_col in (c["fg"], c["green"], c["blue"]) else "500"
        spec_lines.append(
            f'<text x="292" y="{y}" fill="{c["blue"]}" font-family="{MONO_FONT}" font-size="13" font-weight="700">{key}</text>'
            f'<text x="388" y="{y}" fill="{c["muted"]}" font-family="{MONO_FONT}" font-size="13">:</text>'
            f'<text x="406" y="{y}" fill="{val_col}" font-family="{MONO_FONT}" font-size="13" font-weight="{weight}">{xml_escape(val)}</text>'
        )
        y += 23

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 402" width="960" height="402" role="img" aria-labelledby="term-title term-desc">
  <title id="term-title">kanzaler@github — fastfetch terminal profile</title>
  <desc id="term-desc">Light-mode terminal window displaying Kanzaler system specs, 30-day activity pulse, stack distribution, and recent work.</desc>
  <defs>
    <filter id="tShadow" x="-2%" y="-3%" width="104%" height="110%">
      <feDropShadow dx="0" dy="4" stdDeviation="4" flood-color="#1f2328" flood-opacity="0.10"/>
    </filter>
    <linearGradient id="kGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{c['blue']}"/>
      <stop offset="55%" stop-color="{c['violet']}"/>
      <stop offset="100%" stop-color="{c['coral']}"/>
    </linearGradient>
    <clipPath id="winClip">
      <rect x="8" y="4" width="944" height="386" rx="12"/>
    </clipPath>
    <clipPath id="stackClip">
      <rect x="406" y="282" width="210" height="8" rx="4"/>
    </clipPath>
    <style>
      .cursor {{ animation: curBlink 1.1s steps(1, end) infinite; }}
      .livePulse {{ animation: dotPulse 2.4s ease-in-out infinite; }}
      @keyframes curBlink {{
        0%, 49% {{ opacity: 1; }}
        50%, 100% {{ opacity: 0; }}
      }}
      @keyframes dotPulse {{
        0%, 100% {{ opacity: 1; }}
        50% {{ opacity: 0.35; }}
      }}
      @media (prefers-reduced-motion: reduce) {{
        .cursor, .livePulse {{ animation: none; }}
      }}
    </style>
  </defs>

  <rect x="8" y="4" width="944" height="386" rx="12" fill="{c['bg']}" filter="url(#tShadow)"/>
  <g clip-path="url(#winClip)">
    <!-- Terminal Body -->
    <rect x="8" y="4" width="944" height="386" fill="{c['bg']}"/>

    <!-- macOS Light Titlebar Chrome -->
    <rect x="8" y="4" width="944" height="36" fill="{c['chrome']}"/>
    <line x1="8" y1="40" x2="952" y2="40" stroke="{c['border']}" stroke-width="1"/>
    <circle cx="30" cy="22" r="5.5" fill="#ff5f56" stroke="#e0443e" stroke-width="0.6"/>
    <circle cx="48" cy="22" r="5.5" fill="#ffbd2e" stroke="#dea123" stroke-width="0.6"/>
    <circle cx="66" cy="22" r="5.5" fill="#27c93f" stroke="#1aab29" stroke-width="0.6"/>
    <text x="480" y="26" text-anchor="middle" fill="{c['soft']}" font-family="{MONO_FONT}" font-size="12" font-weight="600">kanzaler@github: ~ — zsh</text>
    <circle class="livePulse" cx="868" cy="22" r="3.6" fill="{c['green']}"/>
    <text x="879" y="26" fill="{c['muted']}" font-family="{MONO_FONT}" font-size="11" font-weight="600">auto-sync</text>

    <!-- Prompt 1 -->
    <text x="32" y="68" font-family="{MONO_FONT}" font-size="13.5">
      <tspan fill="{c['green']}" font-weight="700">kanzaler@github</tspan><tspan fill="{c['muted']}">:</tspan><tspan fill="{c['blue']}" font-weight="700">~</tspan><tspan fill="{c['muted']}">$ </tspan><tspan fill="{c['fg']}" font-weight="600">fastfetch --profile</tspan>
    </text>

    <!-- Left Panel: Framed Geometric K Emblem + Palette Swatches -->
    <rect x="38" y="90" width="190" height="176" rx="8" fill="{c['surface']}" stroke="{c['border']}" stroke-width="1"/>
    {''.join(k_blocks)}
    <text x="133" y="286" text-anchor="middle" fill="{c['muted']}" font-family="{MONO_FONT}" font-size="10.5" font-weight="600" letter-spacing="1.2">since {xml_escape(created_ym)}</text>
    {swatch_svg}

    <!-- Vertical Subtle Rule -->
    <line x1="258" y1="90" x2="258" y2="332" stroke="{c['divider']}" stroke-width="1"/>

    <!-- Right Panel Header -->
    <text x="292" y="100" font-family="{MONO_FONT}" font-size="13.5" font-weight="700">
      <tspan fill="{c['violet']}">kanzaler</tspan><tspan fill="{c['muted']}">@</tspan><tspan fill="{c['blue']}">github.com</tspan>
    </text>
    <line x1="292" y1="109" x2="916" y2="109" stroke="{c['border']}" stroke-width="1" stroke-dasharray="4 3"/>

    <!-- Fastfetch Key-Value Specs -->
    {''.join(spec_lines)}

    <!-- 30-day Pulse Row -->
    <text x="292" y="264" fill="{c['blue']}" font-family="{MONO_FONT}" font-size="13" font-weight="700">pulse_30d</text>
    <text x="388" y="264" fill="{c['muted']}" font-family="{MONO_FONT}" font-size="13">:</text>
    {''.join(pulse_bars)}
    <text x="626" y="264" fill="{c['muted']}" font-family="{MONO_FONT}" font-size="12" font-weight="600">peak {peak}/d</text>

    <!-- Stack Mix Row -->
    <text x="292" y="290" fill="{c['blue']}" font-family="{MONO_FONT}" font-size="13" font-weight="700">stack_mix</text>
    <text x="388" y="290" fill="{c['muted']}" font-family="{MONO_FONT}" font-size="13">:</text>
    <rect x="406" y="282" width="210" height="8" rx="4" fill="{c['bar_empty']}"/>
    <g clip-path="url(#stackClip)">{''.join(seg_svg)}</g>
    <text x="626" y="290" fill="{c['soft']}" font-family="{MONO_FONT}" font-size="11.5" font-weight="600">{xml_escape(lang_text)}</text>

    <!-- Latest Activity Row -->
    <text x="292" y="316" fill="{c['blue']}" font-family="{MONO_FONT}" font-size="13" font-weight="700">recent</text>
    <text x="388" y="316" fill="{c['muted']}" font-family="{MONO_FONT}" font-size="13">:</text>
    <text x="406" y="316" fill="{c['amber']}" font-family="{MONO_FONT}" font-size="13" font-weight="600">{xml_escape(recent_clean)}</text>

    <!-- Bottom Interactive Prompt + Blinking Cursor -->
    <rect x="8" y="346" width="944" height="44" fill="{c['surface']}" fill-opacity="0.72"/>
    <line x1="8" y1="346" x2="952" y2="346" stroke="{c['divider']}" stroke-width="1"/>
    <text x="32" y="373" font-family="{MONO_FONT}" font-size="13.5">
      <tspan fill="{c['green']}" font-weight="700">kanzaler@github</tspan><tspan fill="{c['muted']}">:</tspan><tspan fill="{c['blue']}" font-weight="700">~</tspan><tspan fill="{c['muted']}">$ </tspan><tspan fill="{c['soft']}" font-weight="500">ls ~/projects &amp;&amp; head -n 5 ~/activity.log </tspan><tspan class="cursor" fill="{c['green']}">█</tspan>
    </text>
  </g>
  <rect x="8" y="4" width="944" height="386" rx="12" fill="none" stroke="{c['border']}" stroke-width="1.25"/>
</svg>
"""


def write_hashed_svg(prefix: str, content: str) -> str:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256(content.encode("utf-8")).hexdigest()[:8]
    filename = f"{prefix}-{digest}.svg"
    for old in ASSETS_DIR.glob(f"{prefix}*.svg"):
        if old.name != filename:
            old.unlink()
    path = ASSETS_DIR / filename
    path.write_text(content, encoding="utf-8", newline="\n")
    return filename


def build_readme(term_filename: str, primary_events: list[dict], extra_events: list[dict]) -> str:
    term_url = f"{CDN_BASE}/{term_filename}"

    if primary_events:
        primary_md = "\n".join(item["md"] for item in primary_events)
    else:
        primary_md = "- No public activity in the latest window."

    activity_blocks = [primary_md]
    if extra_events:
        extra_md = "\n".join(item["md"] for item in extra_events)
        activity_blocks.append(
            "\n".join(
                [
                    "<details>",
                    f"<summary><code>tail -n +6 ~/activity.log</code> ({len(extra_events)} more)</summary>",
                    "",
                    extra_md,
                    "",
                    "</details>",
                ]
            )
        )
    activity_body = "\n\n".join(activity_blocks)

    return f"""<p align="center">
  <a href="https://kanzaler123.github.io" title="kanzaler123.github.io">
    <img src="{term_url}" alt="kanzaler@github — fastfetch terminal profile" width="100%">
  </a>
</p>

<p align="center">
  <code>$ open</code>
  &nbsp;<a href="https://kanzaler123.github.io">portfolio ↗</a>
  &nbsp;·&nbsp;<a href="https://github.com/kanzaler123?tab=repositories">repositories ↗</a>
  &nbsp;·&nbsp;<a href="https://kanzaler123.github.io/financial-ABM/">policy-desk ↗</a>
  &nbsp;·&nbsp;<a href="https://kanzaler123.github.io/ai-infra-study/">ai-simulators ↗</a>
</p>

### `~/projects`

- **[financial-ABM](https://github.com/kanzaler123/financial-ABM)** `Python` · [live ↗](https://kanzaler123.github.io/financial-ABM/) — Multi-agent artificial financial market for ESG &amp; greenwashing.
- **[DLBlas](https://github.com/kanzaler123/DLBlas)** `Triton` — GPU operator library that searches, selects, and caches faster kernels.
- **[ghost-rehearsal](https://github.com/kanzaler123/ghost-rehearsal)** `TypeScript` · [live ↗](https://kanzaler123.github.io/ghost-rehearsal/) — Browser discrete-event simulator comparing parallel event flows.
- **[QueueLab](https://github.com/kanzaler123/QueueLab)** `TypeScript` — Atlassian Forge app for pre-flight JQL &amp; SLA queue verification.
- **[False-Balance](https://github.com/kanzaler123/False-Balance)** `HTML` · [live ↗](https://kanzaler123.github.io/False-Balance/) — Offline CSV payout reconciler with independent export verification.
- **[ai-infra-study](https://github.com/kanzaler123/ai-infra-study)** `Python` · [26 sims ↗](https://kanzaler123.github.io/ai-infra-study/) — Open-source AI &amp; Agent Infra guide (66 labs, 26 simulators).

<details>
<summary><code>ls ~/more</code> — AI-fundamentals, mathmodel-paper-skill, fdu-course-resources</summary>

- **[AI-fundamentals](https://github.com/kanzaler123/AI-fundamentals)** — Notebook covering GPU architecture, CUDA, LLM systems, and optimization.
- **[mathmodel-paper-skill](https://github.com/kanzaler123/mathmodel-paper-skill)** — Turn modeling results into complete competition papers with figures and QA.
- **[fdu-course-resources](https://github.com/kanzaler123/fdu-course-resources)** · [index ↗](https://kanzaler123.github.io/#course-resources) — Organized notes, slides, problem sets, and references.

</details>

### `~/activity.log`

<!--START_SECTION:activity-->
{activity_body}
<!--END_SECTION:activity-->

---

<p align="center">
  <sub><code># evidence &gt; hype · reproducible &gt; screenshot · useful &gt; decorative</code></sub>
</p>
"""


def main() -> None:
    events = fetch_events()
    profile = fetch_profile_graphql()

    created_raw = profile.get("createdAt") or "2025-01"
    created_ym = created_raw[:7]

    repo_nodes = (profile.get("repositories") or {}).get("nodes") or []
    total_repos = (profile.get("repositories") or {}).get("totalCount") or len(repo_nodes)
    own_repos = sum(1 for n in repo_nodes if not n.get("isFork"))
    total_stars = sum(n.get("stargazerCount", 0) for n in repo_nodes)

    calendar = (profile.get("contributionsCollection") or {}).get("contributionCalendar") or {}
    total_contribs = calendar.get("totalContributions", 0)
    days = [
        day
        for week in (calendar.get("weeks") or [])
        for day in (week.get("contributionDays") or [])
    ]
    active_days = sum(1 for d in days if d.get("contributionCount", 0) > 0)
    last30_counts = [d.get("contributionCount", 0) for d in days[-30:]]

    primary_events, extra_events = select_activities(events)
    languages = compute_normalized_languages(repo_nodes)

    # Prefer engineering events (ship/push/pull/note) first for clean, non-truncated recent summary
    ranked_recent = [e for e in primary_events if e["kind"] != "star"] + [
        e for e in primary_events if e["kind"] == "star"
    ]
    recent_parts: list[str] = []
    for item in ranked_recent:
        short = item["short"]
        if short not in recent_parts:
            candidate = " · ".join(recent_parts + [short])
            if len(candidate) <= 44:
                recent_parts.append(short)
        if len(recent_parts) == 3:
            break
    recent_summary = " · ".join(recent_parts) if recent_parts else "building"

    term_svg = render_terminal_svg(
        created_ym=created_ym,
        total_repos=total_repos,
        own_repos=own_repos,
        total_stars=total_stars,
        total_contribs=total_contribs,
        last30_counts=last30_counts,
        active_days=active_days,
        languages=languages,
        recent_summary=recent_summary,
    )
    term_filename = write_hashed_svg("terminal", term_svg)
    README_PATH.write_text(build_readme(term_filename, primary_events, extra_events), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
