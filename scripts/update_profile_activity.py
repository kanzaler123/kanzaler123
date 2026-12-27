from __future__ import annotations

import hashlib
import json
import os
import urllib.request
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from xml.sax.saxutils import escape as xml_escape


USERNAME = "kanzaler123"
REPO_NAME = f"{USERNAME}/{USERNAME}"
CDN_BASE = f"https://cdn.jsdelivr.net/gh/{REPO_NAME}@main/assets"
ASSETS_DIR = Path("assets")
README_PATH = Path("README.md")

PRIMARY_LIMIT = 5
EXTRA_LIMIT = 7

SERIF_FONT = "Georgia, 'Times New Roman', serif"
SANS_FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO_FONT = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, monospace"

# High-contrast architectural Light Mode tokens (inspired by kanzaler123.github.io)
THEME = {
    "hero_bg_0": "#f3f5fe",
    "hero_bg_1": "#e9eefc",
    "hero_bg_2": "#f2eafd",
    "card_bg_0": "#ffffff",
    "card_bg_1": "#f3f6fe",
    "sub_bg": "#eaeffd",
    "sub_border": "#c5cef0",
    "border": "#bcc6eb",
    "divider": "#d5dcf6",
    "shadow_color": "#0d1345",
    "ink": "#0c113d",
    "ink_soft": "#2d3566",
    "ink_muted": "#505a8f",
    "accent_blue": "#2d52dc",
    "accent_violet": "#6346eb",
    "accent_warm": "#d45a3b",
    "chip_bg": "#e6ebfd",
    "chip_border": "#b9c5f0",
    "chip_text": "#1e2c82",
    "hero_pill_bg": "#11164f",
    "hero_pill_border": "#2a337a",
    "hero_pill_text": "#eef1ff",
    "hero_live_dot": "#34d399",
    "live_bg": "#dcfce7",
    "live_border": "#6ee7b7",
    "live_dot": "#059669",
    "live_text": "#065f46",
    "pill_bg_0": "#f7f9ff",
    "pill_bg_1": "#e9eefc",
    "pill_border": "#adb9e8",
    "pill_text": "#0f154a",
    "star_fill": "#2d52dc",
    "grid_dot": "#2d52dc",
    "grad_text_0": "#1f42c4",
    "grad_text_1": "#5e41e6",
    "grad_text_2": "#cc5135",
    "bar_track": "#d8dff7",
    "badge_colors": {
        "RELEASE": ("#ebe5ff", "#bfb0fa", "#4c2db8"),
        "STAR": ("#fef0d8", "#f4c67c", "#9a4308"),
        "PUSH": ("#dfebff", "#a4c4fc", "#1842b8"),
        "PR": ("#daf8ea", "#7ddbb4", "#06664b"),
        "COMMENT": ("#fce4f1", "#f3a8d2", "#a61658"),
        "CREATE": ("#dff3fe", "#93d5fa", "#075985"),
        "FORK": ("#ede9fe", "#c4b5fd", "#5b21b6"),
        "OPEN": ("#daf8ea", "#7ddbb4", "#06664b"),
    },
}

LANG_COLORS = {
    "Python": "#2563eb",
    "TypeScript": "#5b42e8",
    "JavaScript": "#ca8a04",
    "HTML": "#ea580c",
    "CSS": "#9333ea",
    "Rust": "#dc2626",
    "Astro": "#db2777",
    "Shell": "#059669",
    "C++": "#0891b2",
}

FEATURED_PROJECTS = [
    {
        "id": "01",
        "slug": "card-01",
        "repo": "financial-ABM",
        "title": "financial-ABM",
        "url": "https://github.com/kanzaler123/financial-ABM",
        "badge": "LIVE DESK",
        "is_live": True,
        "accent": "#2d52dc",
        "line1": "Auditable multi-agent artificial market studying ESG",
        "line2": "transition, disclosure rules, and greenwashing.",
        "fallback_lang": "Python",
        "tags": ["Research", "Artificial Market"],
    },
    {
        "id": "02",
        "slug": "card-02",
        "repo": "DLBlas",
        "title": "DLBlas",
        "url": "https://github.com/kanzaler123/DLBlas",
        "badge": "TRITON OPS",
        "is_live": False,
        "accent": "#6d48ed",
        "line1": "Triton operator library that searches better kernels,",
        "line2": "selects them per input, and caches what worked.",
        "fallback_lang": "Python",
        "tags": ["Triton", "GPU Kernels"],
    },
    {
        "id": "03",
        "slug": "card-03",
        "repo": "ghost-rehearsal",
        "title": "Ghost Rehearsal",
        "url": "https://github.com/kanzaler123/ghost-rehearsal",
        "badge": "LIVE APP",
        "is_live": True,
        "accent": "#db2777",
        "line1": "Browser discrete-event simulation workbench to compare",
        "line2": "event flows and trace one guest across two futures.",
        "fallback_lang": "TypeScript",
        "tags": ["Simulation", "Workbench"],
    },
    {
        "id": "04",
        "slug": "card-04",
        "repo": "QueueLab",
        "title": "QueueLab",
        "url": "https://github.com/kanzaler123/QueueLab",
        "badge": "FORGE APP",
        "is_live": False,
        "accent": "#0284c7",
        "line1": "Pre-flight JQL verification and SLA simulation for Jira",
        "line2": "Service Management before edits silently drop tickets.",
        "fallback_lang": "TypeScript",
        "tags": ["Atlassian Forge", "Verification"],
    },
    {
        "id": "05",
        "slug": "card-05",
        "repo": "False-Balance",
        "title": "False-Balance",
        "url": "https://github.com/kanzaler123/False-Balance",
        "badge": "LIVE APP",
        "is_live": True,
        "accent": "#d97706",
        "line1": "Offline CSV reconciliation for prize payouts — trace",
        "line2": "missing or duplicate awards and verify exports cleanly.",
        "fallback_lang": "HTML",
        "tags": ["Audit Tool", "v1.3"],
    },
    {
        "id": "06",
        "slug": "card-06",
        "repo": "ai-infra-study",
        "title": "ai-infra-study",
        "url": "https://github.com/kanzaler123/ai-infra-study",
        "badge": "26 SIMULATORS",
        "is_live": True,
        "accent": "#059669",
        "line1": "Open-source AI & Agent Infra guide spanning 8 stages,",
        "line2": "66 runnable labs, and 26 interactive web simulators.",
        "fallback_lang": "Python",
        "tags": ["AI Infra", "Interactive Labs"],
    },
]

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    repositories(first: 100, ownerAffiliations: OWNER, privacy: PUBLIC, orderBy: {field: PUSHED_AT, direction: DESC}) {
      totalCount
      nodes {
        name
        isFork
        stargazerCount
        pushedAt
        primaryLanguage {
          name
          color
        }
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
        "User-Agent": f"{USERNAME}-profile-visuals",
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


def format_short_date(iso_date: str) -> str:
    try:
        dt = datetime.strptime(iso_date[:10], "%Y-%m-%d")
        return dt.strftime("%b %d").replace(" 0", " ")
    except ValueError:
        return iso_date[:10]


def format_month_year(iso_date: str) -> str:
    try:
        dt = datetime.strptime(iso_date[:10], "%Y-%m-%d")
        return dt.strftime("%b %Y")
    except ValueError:
        return iso_date[:7]


def parse_event(event: dict) -> dict | None:
    event_type = event.get("type", "")
    repository = event.get("repo", {}).get("name", "")
    if not repository or repository.lower() == REPO_NAME.lower():
        return None

    repo_url = f"https://github.com/{repository}"
    repo_short = repository.removeprefix(f"{USERNAME}/")
    repo_md = escape_markdown(repo_short)
    payload = event.get("payload", {})
    iso_date = event.get("created_at", "")[:10]
    short_date = format_short_date(iso_date)

    if event_type == "PushEvent":
        count = (
            payload.get("size")
            or payload.get("distinct_size")
            or len(payload.get("commits") or [])
        )
        if count:
            noun = "commit" if count == 1 else "commits"
            summary = f"Pushed {count} {noun} to {repo_short}"
            md = f"- `{iso_date}` pushed {count} {noun} to [{repo_md}]({repo_url})"
        else:
            summary = f"Pushed updates to {repo_short}"
            md = f"- `{iso_date}` pushed updates to [{repo_md}]({repo_url})"
        return {"repo": repository, "tag": "PUSH", "summary": summary, "date": short_date, "md": md}

    if event_type == "ReleaseEvent":
        release = payload.get("release", {})
        name = release.get("name") or release.get("tag_name") or "a release"
        release_url = release.get("html_url", repo_url)
        summary = f"Released {name}"
        md = f"- `{iso_date}` published [{escape_markdown(truncate(name, 68))}]({release_url}) in [{repo_md}]({repo_url})"
        return {"repo": repository, "tag": "RELEASE", "summary": summary, "date": short_date, "md": md, "highlight": name}

    if event_type == "PullRequestEvent":
        pr = payload.get("pull_request", {})
        number = payload.get("number") or pr.get("number")
        raw_title = pr.get("title") or (f"PR #{number}" if number else "a pull request")
        pr_url = pr.get("html_url") or (f"{repo_url}/pull/{number}" if number else repo_url)
        action = payload.get("action", "updated")
        summary = f"{action.capitalize()} {raw_title} in {repo_short}"
        md = f"- `{iso_date}` {escape_markdown(action)} [{escape_markdown(truncate(raw_title, 68))}]({pr_url}) in [{repo_md}]({repo_url})"
        return {"repo": repository, "tag": "PR", "summary": summary, "date": short_date, "md": md}

    if event_type == "IssuesEvent":
        issue = payload.get("issue", {})
        number = issue.get("number") or payload.get("number")
        raw_title = issue.get("title") or (f"issue #{number}" if number else "an issue")
        issue_url = issue.get("html_url") or (f"{repo_url}/issues/{number}" if number else repo_url)
        action = payload.get("action", "updated")
        summary = f"{action.capitalize()} {raw_title} in {repo_short}"
        md = f"- `{iso_date}` {escape_markdown(action)} [{escape_markdown(truncate(raw_title, 68))}]({issue_url}) in [{repo_md}]({repo_url})"
        return {"repo": repository, "tag": "PR", "summary": summary, "date": short_date, "md": md}

    if event_type == "IssueCommentEvent":
        issue = payload.get("issue", {})
        raw_title = issue.get("title") or "an issue"
        issue_url = issue.get("html_url", repo_url)
        summary = f"{repo_short}: {raw_title}"
        md = f"- `{iso_date}` commented on [{escape_markdown(truncate(raw_title, 68))}]({issue_url}) in [{repo_md}]({repo_url})"
        return {"repo": repository, "tag": "COMMENT", "summary": summary, "date": short_date, "md": md}

    if event_type == "WatchEvent":
        summary = f"Starred {repo_short}"
        md = f"- `{iso_date}` starred [{repo_md}]({repo_url})"
        return {"repo": repository, "tag": "STAR", "summary": summary, "date": short_date, "md": md}

    if event_type == "CreateEvent":
        ref_type = payload.get("ref_type", "content")
        if ref_type == "repository":
            summary = f"Created repository {repo_short}"
            md = f"- `{iso_date}` created repository [{repo_md}]({repo_url})"
        else:
            summary = f"Created a {ref_type} in {repo_short}"
            md = f"- `{iso_date}` created a {escape_markdown(ref_type)} in [{repo_md}]({repo_url})"
        return {"repo": repository, "tag": "CREATE", "summary": summary, "date": short_date, "md": md}

    if event_type == "ForkEvent":
        summary = f"Forked {repo_short}"
        md = f"- `{iso_date}` forked [{repo_md}]({repo_url})"
        return {"repo": repository, "tag": "FORK", "summary": summary, "date": short_date, "md": md}

    if event_type == "PublicEvent":
        summary = f"Open-sourced {repo_short}"
        md = f"- `{iso_date}` open-sourced [{repo_md}]({repo_url})"
        return {"repo": repository, "tag": "OPEN", "summary": summary, "date": short_date, "md": md}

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

    chronological = parsed[: PRIMARY_LIMIT + EXTRA_LIMIT]
    return primary, chronological


def compute_normalized_languages(repo_nodes: list[dict]) -> list[tuple[str, float, str]]:
    """Normalize per-repository language shares so large generated files don't skew stack mix."""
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
            colors[lang] = LANG_COLORS.get(lang) or edge["node"].get("color") or "#4f46e5"

    total_weight = sum(weights.values()) or 1.0
    ranked = sorted(weights.items(), key=lambda kv: kv[1], reverse=True)
    top = ranked[:4]
    other_weight = sum(v for _, v in ranked[4:])
    result = [(name, (val / total_weight) * 100.0, colors[name]) for name, val in top]
    if other_weight > 0 and (other_weight / total_weight) * 100.0 >= 2.0:
        result.append(("Other", (other_weight / total_weight) * 100.0, "#64748b"))
    else:
        top_sum = sum(pct for _, pct, _ in result) or 100.0
        result = [(n, pct * 100.0 / top_sum, c) for n, pct, c in result]
    return result


def render_hero_svg(total_contribs: int, last30_contribs: int, latest_label: str) -> str:
    t = THEME
    status_text = f"LIVE  ·  {total_contribs} CONTRIBUTIONS (1Y)  ·  {last30_contribs} LAST 30D"
    status_w = max(320, int(len(status_text) * 6.9) + 38)
    latest_clean = truncate(latest_label, 34)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 264" width="1200" height="264" role="img" aria-labelledby="hero-title hero-desc">
  <title id="hero-title">Kanzaler — Make hard systems easier to see</title>
  <desc id="hero-desc">High-contrast light editorial hero banner for Kanzaler showing live contribution metrics and focus areas.</desc>
  <defs>
    <filter id="heroShadow" x="-2%" y="-4%" width="104%" height="114%">
      <feDropShadow dx="0" dy="4" stdDeviation="4.5" flood-color="{t['shadow_color']}" flood-opacity="0.10"/>
    </filter>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['hero_bg_0']}"/>
      <stop offset="56%" stop-color="{t['hero_bg_1']}"/>
      <stop offset="100%" stop-color="{t['hero_bg_2']}"/>
    </linearGradient>
    <radialGradient id="glowBlue" cx="86%" cy="18%" r="52%">
      <stop offset="0%" stop-color="{t['accent_blue']}" stop-opacity="0.24"/>
      <stop offset="100%" stop-color="{t['hero_bg_1']}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="glowViolet" cx="62%" cy="92%" r="48%">
      <stop offset="0%" stop-color="{t['accent_violet']}" stop-opacity="0.20"/>
      <stop offset="100%" stop-color="{t['hero_bg_0']}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="glowWarm" cx="96%" cy="84%" r="36%">
      <stop offset="0%" stop-color="{t['accent_warm']}" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="{t['hero_bg_2']}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="topBar" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['accent_blue']}"/>
      <stop offset="55%" stop-color="{t['accent_violet']}"/>
      <stop offset="100%" stop-color="{t['accent_warm']}"/>
    </linearGradient>
    <linearGradient id="headlineGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['grad_text_0']}"/>
      <stop offset="56%" stop-color="{t['grad_text_1']}"/>
      <stop offset="100%" stop-color="{t['grad_text_2']}"/>
    </linearGradient>
    <linearGradient id="traceGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['accent_blue']}" stop-opacity="0.06"/>
      <stop offset="45%" stop-color="{t['accent_violet']}" stop-opacity="0.72"/>
      <stop offset="85%" stop-color="{t['accent_warm']}" stop-opacity="0.65"/>
      <stop offset="100%" stop-color="{t['accent_warm']}" stop-opacity="0.1"/>
    </linearGradient>
    <pattern id="dotGrid" width="24" height="24" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="1.05" fill="{t['grid_dot']}" opacity="0.13"/>
    </pattern>
    <clipPath id="cardClip">
      <rect x="6" y="3" width="1188" height="250" rx="18"/>
    </clipPath>
    <style>
      .s1 {{ animation: twinkle 5.2s ease-in-out infinite alternate; }}
      .s2 {{ animation: twinkle 6.8s ease-in-out 1.4s infinite alternate; }}
      .s3 {{ animation: twinkle 8.4s ease-in-out 2.8s infinite alternate; }}
      .liveDot {{ animation: livePulse 2.4s ease-in-out infinite; }}
      .signalPulse {{
        stroke-dasharray: 115 1350;
        stroke-dashoffset: 1465;
        animation: orbitDrift 7.0s linear infinite;
      }}
      @keyframes twinkle {{
        0% {{ opacity: 0.28; }}
        100% {{ opacity: 0.92; }}
      }}
      @keyframes livePulse {{
        0%, 100% {{ opacity: 1; }}
        50% {{ opacity: 0.35; }}
      }}
      @keyframes orbitDrift {{
        0% {{ stroke-dashoffset: 1465; }}
        100% {{ stroke-dashoffset: 0; }}
      }}
      @media (prefers-reduced-motion: reduce) {{
        .s1, .s2, .s3, .liveDot, .signalPulse {{ animation: none; }}
        .signalPulse {{ opacity: 0; }}
      }}
    </style>
  </defs>

  <rect x="6" y="3" width="1188" height="250" rx="18" fill="{t['hero_bg_0']}" filter="url(#heroShadow)"/>
  <g clip-path="url(#cardClip)">
    <rect x="6" y="3" width="1188" height="250" rx="18" fill="url(#bg)"/>
    <rect x="6" y="3" width="1188" height="250" rx="18" fill="url(#dotGrid)"/>
    <rect x="6" y="3" width="1188" height="250" rx="18" fill="url(#glowBlue)"/>
    <rect x="6" y="3" width="1188" height="250" rx="18" fill="url(#glowViolet)"/>
    <rect x="6" y="3" width="1188" height="250" rx="18" fill="url(#glowWarm)"/>
    <rect x="6" y="3" width="1188" height="3.5" fill="url(#topBar)"/>

    <!-- Subtle Constellation Nodes -->
    <g fill="{t['star_fill']}">
      <g class="s1">
        <circle cx="716" cy="54" r="1.8"/><circle cx="838" cy="148" r="2.0"/>
        <circle cx="946" cy="86" r="1.8"/><circle cx="1062" cy="138" r="2.1"/>
        <circle cx="1138" cy="72" r="1.7"/><circle cx="640" cy="190" r="1.7"/>
      </g>
      <g class="s2">
        <circle cx="768" cy="100" r="1.5"/><circle cx="892" cy="52" r="1.4"/>
        <circle cx="988" cy="168" r="1.9"/><circle cx="1096" cy="100" r="1.6"/>
        <circle cx="1158" cy="176" r="1.6"/><circle cx="682" cy="130" r="1.5"/>
      </g>
      <g class="s3">
        <circle cx="806" cy="200" r="1.5"/><circle cx="918" cy="122" r="1.4"/>
        <circle cx="1026" cy="60" r="1.5"/><circle cx="1122" cy="154" r="1.5"/>
      </g>
    </g>

    <!-- Sweeping Signal Trajectories -->
    <g fill="none" stroke="url(#traceGrad)" stroke-width="1.5">
      <path d="M 480 262 C 660 156, 820 232, 980 138 S 1140 72, 1226 86" opacity="0.82"/>
      <path d="M 520 280 C 700 184, 855 250, 1010 160 S 1160 98, 1236 112" opacity="0.40"/>
      <path d="M 440 244 C 630 136, 790 212, 955 118 S 1120 54, 1216 68" opacity="0.32"/>
    </g>
    <path class="signalPulse" fill="none" stroke="{t['accent_blue']}" stroke-width="2.4" stroke-linecap="round"
          d="M 480 262 C 660 156, 820 232, 980 138 S 1140 72, 1226 86"/>

    <!-- High-Contrast Midnight Ink Live Status Pill -->
    <rect x="48" y="30" width="{status_w}" height="28" rx="14" fill="{t['hero_pill_bg']}" stroke="{t['hero_pill_border']}" stroke-width="1"/>
    <circle class="liveDot" cx="65" cy="44" r="4" fill="{t['hero_live_dot']}"/>
    <text x="78" y="48" fill="{t['hero_pill_text']}" font-family="{MONO_FONT}" font-size="11" font-weight="600" letter-spacing="0.6">{xml_escape(status_text)}</text>

    <!-- Top Right Monogram -->
    <text x="1152" y="48" text-anchor="end" fill="{t['ink_muted']}" font-family="{MONO_FONT}" font-size="11.5" font-weight="700" letter-spacing="2.3">KANZALER  ·  SYSTEMS &amp; SIMULATION</text>

    <!-- Editorial Display Headline -->
    <text x="48" y="124" fill="{t['ink']}" font-family="{SERIF_FONT}" font-size="46" font-weight="700" letter-spacing="-0.6">Make hard systems</text>
    <text x="48" y="174" fill="url(#headlineGrad)" font-family="{SERIF_FONT}" font-size="46" font-weight="700" letter-spacing="-0.6">easier to see.</text>

    <!-- Bottom Metadata Band -->
    <rect x="6" y="201" width="1188" height="52" fill="#e5eafc" fill-opacity="0.58"/>
    <line x1="6" y1="201" x2="1194" y2="201" stroke="{t['divider']}" stroke-width="1.1"/>
    <text x="48" y="232" fill="{t['ink_soft']}" font-family="{MONO_FONT}" font-size="11.5" font-weight="700" letter-spacing="1.7">AI SYSTEMS  ·  OPERATOR PERFORMANCE  ·  SIMULATION  ·  TOOLS</text>
    <text x="1152" y="232" text-anchor="end" fill="{t['ink_muted']}" font-family="{SANS_FONT}" font-size="12.5" font-weight="600">Latest: <tspan fill="{t['ink']}" font-weight="700">{xml_escape(latest_clean)}</tspan></text>
  </g>
  <rect x="6" y="3" width="1188" height="250" rx="18" fill="none" stroke="{t['border']}" stroke-width="1.35"/>
</svg>
"""


def render_button_svg(label: str, width: int, primary: bool = False, live_dot: bool = False) -> str:
    t = THEME
    if primary:
        fill = "url(#btnGrad)"
        stroke = "#1d3bb0"
        text_color = "#ffffff"
    else:
        fill = "url(#pillBg)"
        stroke = t["pill_border"]
        text_color = t["pill_text"]

    dot_markup = ""
    text_x = width / 2
    if live_dot:
        dot_markup = f'<circle cx="19" cy="19" r="3.8" fill="{t["live_dot"]}"/>'
        text_x = (width + 12) / 2

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} 40" width="{width}" height="40" role="img" aria-label="{xml_escape(label)}">
  <defs>
    <filter id="bsh" x="-4%" y="-10%" width="108%" height="132%">
      <feDropShadow dx="0" dy="1.5" stdDeviation="1.5" flood-color="{t['shadow_color']}" flood-opacity="0.11"/>
    </filter>
    <linearGradient id="btnGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#1f42c4"/>
      <stop offset="55%" stop-color="#3c5ee8"/>
      <stop offset="100%" stop-color="#694cf0"/>
    </linearGradient>
    <linearGradient id="pillBg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t['pill_bg_0']}"/>
      <stop offset="100%" stop-color="{t['pill_bg_1']}"/>
    </linearGradient>
  </defs>
  <rect x="2" y="2" width="{width - 4}" height="34" rx="17" fill="{fill}" stroke="{stroke}" stroke-width="1.25" filter="url(#bsh)"/>
  {dot_markup}
  <text x="{text_x:.1f}" y="23.5" text-anchor="middle" fill="{text_color}" font-family="{SANS_FONT}" font-size="13" font-weight="700" letter-spacing="0.2">{xml_escape(label)}</text>
</svg>
"""


def render_project_card_svg(project: dict, repo_meta: dict | None) -> str:
    t = THEME
    accent = project["accent"]

    lang = (repo_meta or {}).get("lang") or project["fallback_lang"]
    lang_color = LANG_COLORS.get(lang) or (repo_meta or {}).get("lang_color") or accent
    stars = (repo_meta or {}).get("stars", 0)
    pushed = (repo_meta or {}).get("pushed", "")
    updated_str = f"Updated {format_month_year(pushed)}  ↗" if pushed else "Explore repo  ↗"

    badge_text = project["badge"]
    if project["is_live"]:
        badge_w = int(len(badge_text) * 6.9) + 32
        badge_x = 550 - badge_w
        badge_svg = (
            f'<rect x="{badge_x}" y="22" width="{badge_w}" height="24" rx="12" fill="{t["live_bg"]}" stroke="{t["live_border"]}" stroke-width="1.1"/>'
            f'<circle cx="{badge_x + 13}" cy="34" r="3.4" fill="{t["live_dot"]}"/>'
            f'<text x="{badge_x + 23}" y="38" fill="{t["live_text"]}" font-family="{MONO_FONT}" font-size="10.5" font-weight="700" letter-spacing="0.6">{xml_escape(badge_text)}</text>'
        )
    else:
        badge_w = int(len(badge_text) * 6.9) + 22
        badge_x = 550 - badge_w
        badge_svg = (
            f'<rect x="{badge_x}" y="22" width="{badge_w}" height="24" rx="12" fill="{t["chip_bg"]}" stroke="{t["chip_border"]}" stroke-width="1.1"/>'
            f'<text x="{badge_x + badge_w / 2:.1f}" y="38" text-anchor="middle" fill="{t["chip_text"]}" font-family="{MONO_FONT}" font-size="10.5" font-weight="700" letter-spacing="0.6">{xml_escape(badge_text)}</text>'
        )

    cursor_x = 30
    bottom_parts = [
        f'<circle cx="{cursor_x + 4}" cy="138" r="4.8" fill="{lang_color}"/>',
        f'<text x="{cursor_x + 15}" y="142.5" fill="{t["ink"]}" font-family="{SANS_FONT}" font-size="12.5" font-weight="700">{xml_escape(lang)}</text>',
    ]
    cursor_x += 26 + int(len(lang) * 7.0)
    if stars > 0:
        star_label = f"★ {stars}"
        bottom_parts.append(
            f'<text x="{cursor_x + 4}" y="142.5" fill="{t["ink_muted"]}" font-family="{SANS_FONT}" font-size="12.5" font-weight="700">{star_label}</text>'
        )
        cursor_x += 14 + int(len(star_label) * 7.4)

    for tag in project["tags"]:
        tw = int(len(tag) * 6.5) + 18
        if cursor_x + tw > 406:
            break
        bottom_parts.append(
            f'<rect x="{cursor_x + 6}" y="127" width="{tw}" height="22" rx="11" fill="{t["chip_bg"]}" stroke="{t["chip_border"]}" stroke-width="1"/>'
            f'<text x="{cursor_x + 6 + tw / 2:.1f}" y="141.5" text-anchor="middle" fill="{t["chip_text"]}" font-family="{SANS_FONT}" font-size="11" font-weight="600">{xml_escape(tag)}</text>'
        )
        cursor_x += tw + 12

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 584 174" width="584" height="174" role="img" aria-label="{xml_escape(project['title'])}">
  <defs>
    <filter id="csh" x="-3%" y="-5%" width="106%" height="118%">
      <feDropShadow dx="0" dy="3.5" stdDeviation="3.5" flood-color="{t['shadow_color']}" flood-opacity="0.09"/>
    </filter>
    <linearGradient id="cbg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['card_bg_0']}"/>
      <stop offset="100%" stop-color="{t['card_bg_1']}"/>
    </linearGradient>
    <radialGradient id="cglow" cx="94%" cy="8%" r="58%">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="{t['card_bg_1']}" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="cclip">
      <rect x="4" y="2" width="576" height="162" rx="16"/>
    </clipPath>
  </defs>
  <rect x="4" y="2" width="576" height="162" rx="16" fill="{t['card_bg_0']}" filter="url(#csh)"/>
  <g clip-path="url(#cclip)">
    <rect x="4" y="2" width="576" height="162" rx="16" fill="url(#cbg)"/>
    <rect x="4" y="2" width="576" height="162" rx="16" fill="url(#cglow)"/>
    <rect x="4" y="2" width="5.5" height="162" fill="{accent}"/>

    <text x="30" y="42" fill="{t['ink_muted']}" font-family="{MONO_FONT}" font-size="13.5" font-weight="700">{project['id']}</text>
    <text x="60" y="43" fill="{t['ink']}" font-family="{SANS_FONT}" font-size="21" font-weight="700" letter-spacing="-0.25">{xml_escape(project['title'])}</text>
    {badge_svg}

    <text x="30" y="78" fill="{t['ink_soft']}" font-family="{SANS_FONT}" font-size="14.5" font-weight="500">{xml_escape(project['line1'])}</text>
    <text x="30" y="100" fill="{t['ink_soft']}" font-family="{SANS_FONT}" font-size="14.5" font-weight="500">{xml_escape(project['line2'])}</text>

    <rect x="9.5" y="116" width="570.5" height="48" fill="#eaeeff" fill-opacity="0.48"/>
    <line x1="9.5" y1="116" x2="580" y2="116" stroke="{t['divider']}" stroke-width="1"/>
    {''.join(bottom_parts)}
    <text x="554" y="142.5" text-anchor="end" fill="{t['ink_muted']}" font-family="{SANS_FONT}" font-size="12" font-weight="600">{xml_escape(updated_str)}</text>
  </g>
  <rect x="4" y="2" width="576" height="162" rx="16" fill="none" stroke="{t['border']}" stroke-width="1.3"/>
</svg>
"""


def build_sparkline_paths(counts: list[int], x0: float, y0: float, w: float, h: float) -> tuple[str, str, float, float]:
    if not counts:
        counts = [0] * 30
    peak = max(counts) or 1
    n = len(counts)
    step = w / max(1, n - 1)
    pts: list[tuple[float, float]] = []
    for i, val in enumerate(counts):
        px = x0 + i * step
        py = y0 + h - (val / peak) * (h - 6) - 2
        pts.append((px, py))

    line_cmd = [f"M {pts[0][0]:.1f} {pts[0][1]:.1f}"]
    for i in range(1, n):
        p0 = pts[i - 1]
        p1 = pts[i]
        mx = (p0[0] + p1[0]) / 2
        line_cmd.append(f"C {mx:.1f} {p0[1]:.1f}, {mx:.1f} {p1[1]:.1f}, {p1[0]:.1f} {p1[1]:.1f}")
    line_d = " ".join(line_cmd)
    area_d = f"{line_d} L {pts[-1][0]:.1f} {y0 + h:.1f} L {pts[0][0]:.1f} {y0 + h:.1f} Z"
    return line_d, area_d, pts[-1][0], pts[-1][1]


def render_dashboard_svg(
    primary_events: list[dict],
    total_contribs: int,
    last30_counts: list[int],
    active_days: int,
    languages: list[tuple[str, float, str]],
) -> str:
    t = THEME

    row_ys = [88, 134, 180, 226, 272]
    rows_svg: list[str] = []
    if primary_events:
        first_y = row_ys[0]
        last_y = row_ys[min(len(primary_events), 5) - 1]
        rows_svg.append(
            f'<line x1="48" y1="{first_y}" x2="48" y2="{last_y}" stroke="{t["border"]}" stroke-width="1.6"/>'
        )
    for idx, item in enumerate(primary_events[:5]):
        ry = row_ys[idx]
        tag = item["tag"]
        bg, bd, fg = t["badge_colors"].get(tag, t["badge_colors"]["PUSH"])
        summary = truncate(item["summary"], 54)
        rows_svg.append(
            f"""
    <circle cx="48" cy="{ry}" r="4.8" fill="{fg}"/>
    <rect x="64" y="{ry - 11.5}" width="68" height="23" rx="11.5" fill="{bg}" stroke="{bd}" stroke-width="1.1"/>
    <text x="98" y="{ry + 3.5}" text-anchor="middle" fill="{fg}" font-family="{MONO_FONT}" font-size="10" font-weight="700" letter-spacing="0.5">{xml_escape(tag)}</text>
    <text x="145" y="{ry + 4.5}" fill="{t['ink']}" font-family="{SANS_FONT}" font-size="13.8" font-weight="600">{xml_escape(summary)}</text>
    <text x="706" y="{ry + 4.5}" text-anchor="end" fill="{t['ink_muted']}" font-family="{MONO_FONT}" font-size="11.8" font-weight="600">{xml_escape(item['date'])}</text>"""
        )

    last30_total = sum(last30_counts)
    peak_day = max(last30_counts) if last30_counts else 0
    kpis = [
        (str(total_contribs), "1Y CONTRIBS", t["accent_blue"]),
        (str(last30_total), "LAST 30 DAYS", t["accent_violet"]),
        (f"{active_days}d", "ACTIVE DAYS", t["accent_warm"]),
    ]
    kpi_svg: list[str] = []
    for i, (val, lbl, col) in enumerate(kpis):
        kx = 762 + i * 135
        kpi_svg.append(
            f"""
    <rect x="{kx}" y="60" width="125" height="65" rx="12" fill="{t['sub_bg']}" stroke="{t['sub_border']}" stroke-width="1.15"/>
    <rect x="{kx}" y="60" width="125" height="3" rx="1.5" fill="{col}"/>
    <text x="{kx + 14}" y="94" fill="{t['ink']}" font-family="{SANS_FONT}" font-size="22.5" font-weight="800">{xml_escape(val)}</text>
    <text x="{kx + 14}" y="114" fill="{t['ink_muted']}" font-family="{MONO_FONT}" font-size="9.5" font-weight="700" letter-spacing="0.8">{lbl}</text>"""
        )

    line_d, area_d, end_x, end_y = build_sparkline_paths(last30_counts, 774, 166, 370, 44)

    bar_x = 762.0
    bar_w = 395.0
    bar_segments: list[str] = []
    legend_items: list[str] = []
    cx = bar_x
    for idx, (lang_name, pct, color) in enumerate(languages):
        seg_w = max(5.0, (pct / 100.0) * bar_w)
        if idx == len(languages) - 1:
            seg_w = max(5.0, bar_x + bar_w - cx)
        bar_segments.append(f'<rect x="{cx:.1f}" y="253" width="{seg_w:.1f}" height="11" fill="{color}"/>')
        cx += seg_w

    lx = 762
    for lang_name, pct, color in languages[:4]:
        lbl = f"{lang_name} {pct:.0f}%"
        legend_items.append(
            f'<circle cx="{lx + 4}" cy="283" r="4" fill="{color}"/>'
            f'<text x="{lx + 13}" y="287" fill="{t["ink_soft"]}" font-family="{SANS_FONT}" font-size="11.5" font-weight="600">{xml_escape(lbl)}</text>'
        )
        lx += int(len(lbl) * 6.7) + 21

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 318" width="1200" height="318" role="img" aria-labelledby="dash-title dash-desc">
  <title id="dash-title">Kanzaler — Live Activity &amp; Realtime Telemetry</title>
  <desc id="dash-desc">Recent GitHub public activity timeline alongside 30-day contribution wave and repository stack distribution.</desc>
  <defs>
    <filter id="dsh" x="-2%" y="-3%" width="104%" height="112%">
      <feDropShadow dx="0" dy="4" stdDeviation="4" flood-color="{t['shadow_color']}" flood-opacity="0.09"/>
    </filter>
    <linearGradient id="dbg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['card_bg_0']}"/>
      <stop offset="100%" stop-color="{t['card_bg_1']}"/>
    </linearGradient>
    <linearGradient id="sparkStroke" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['accent_blue']}"/>
      <stop offset="62%" stop-color="{t['accent_violet']}"/>
      <stop offset="100%" stop-color="{t['accent_warm']}"/>
    </linearGradient>
    <linearGradient id="sparkFill" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t['accent_violet']}" stop-opacity="0.32"/>
      <stop offset="100%" stop-color="{t['accent_blue']}" stop-opacity="0.03"/>
    </linearGradient>
    <clipPath id="dclip">
      <rect x="6" y="3" width="1188" height="304" rx="18"/>
    </clipPath>
    <clipPath id="barClip">
      <rect x="762" y="253" width="395" height="11" rx="5.5"/>
    </clipPath>
    <style>
      .pulseDot {{ animation: dPulse 2.4s ease-in-out infinite; }}
      @keyframes dPulse {{
        0%, 100% {{ opacity: 1; }}
        50% {{ opacity: 0.35; }}
      }}
      @media (prefers-reduced-motion: reduce) {{
        .pulseDot {{ animation: none; }}
      }}
    </style>
  </defs>

  <rect x="6" y="3" width="1188" height="304" rx="18" fill="{t['card_bg_0']}" filter="url(#dsh)"/>
  <g clip-path="url(#dclip)">
    <rect x="6" y="3" width="1188" height="304" rx="18" fill="url(#dbg)"/>
    <rect x="734" y="3" width="460" height="304" fill="#edf0fd" fill-opacity="0.52"/>
    <line x1="734" y1="3" x2="734" y2="307" stroke="{t['divider']}" stroke-width="1.2"/>

    <!-- Left Header -->
    <circle class="pulseDot" cx="48" cy="38" r="4.4" fill="{t['live_dot']}"/>
    <text x="62" y="42" fill="{t['ink']}" font-family="{MONO_FONT}" font-size="12.5" font-weight="800" letter-spacing="1.8">LIVE ACTIVITY STREAM</text>
    <text x="706" y="42" text-anchor="end" fill="{t['ink_muted']}" font-family="{MONO_FONT}" font-size="10.5" font-weight="700" letter-spacing="0.8">AUTO-SYNCED DAILY</text>
    <line x1="36" y1="57" x2="708" y2="57" stroke="{t['divider']}" stroke-width="1.1"/>

    {''.join(rows_svg)}

    <!-- Right Header -->
    <text x="762" y="42" fill="{t['ink']}" font-family="{MONO_FONT}" font-size="12.5" font-weight="800" letter-spacing="1.8">REALTIME TELEMETRY</text>
    <text x="1157" y="42" text-anchor="end" fill="{t['ink_muted']}" font-family="{MONO_FONT}" font-size="10.5" font-weight="700" letter-spacing="0.8">30D PULSE</text>

    {''.join(kpi_svg)}

    <!-- 30-day Sparkline Card -->
    <rect x="762" y="139" width="395" height="84" rx="12" fill="#ffffff" stroke="{t['sub_border']}" stroke-width="1.15"/>
    <text x="776" y="157" fill="{t['ink_muted']}" font-family="{MONO_FONT}" font-size="9.5" font-weight="700" letter-spacing="0.9">30-DAY ACTIVITY WAVE</text>
    <text x="1144" y="157" text-anchor="end" fill="{t['ink_soft']}" font-family="{MONO_FONT}" font-size="10" font-weight="700">Peak {peak_day}/day</text>
    <line x1="774" y1="210" x2="1144" y2="210" stroke="{t['divider']}" stroke-width="1" stroke-dasharray="3 3"/>
    <path d="{area_d}" fill="url(#sparkFill)"/>
    <path d="{line_d}" fill="none" stroke="url(#sparkStroke)" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
    <circle cx="{end_x:.1f}" cy="{end_y:.1f}" r="4" fill="{t['accent_warm']}" stroke="#ffffff" stroke-width="1.6"/>

    <!-- Primary Stack Distribution -->
    <text x="762" y="244" fill="{t['ink_muted']}" font-family="{MONO_FONT}" font-size="9.5" font-weight="700" letter-spacing="0.9">PRIMARY STACK · OWN REPOS</text>
    <rect x="762" y="253" width="395" height="11" rx="5.5" fill="{t['bar_track']}"/>
    <g clip-path="url(#barClip)">{''.join(bar_segments)}</g>
    {''.join(legend_items)}
  </g>
  <rect x="6" y="3" width="1188" height="304" rx="18" fill="none" stroke="{t['border']}" stroke-width="1.35"/>
</svg>
"""


def render_footer_svg() -> str:
    t = THEME
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 86" width="1200" height="86" role="img" aria-label="Principles and colophon">
  <defs>
    <filter id="fsh" x="-2%" y="-8%" width="104%" height="130%">
      <feDropShadow dx="0" dy="3" stdDeviation="3.5" flood-color="{t['shadow_color']}" flood-opacity="0.08"/>
    </filter>
    <linearGradient id="fbg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#f5f7ff"/>
      <stop offset="100%" stop-color="#eaeffd"/>
    </linearGradient>
    <linearGradient id="fline" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['accent_blue']}"/>
      <stop offset="52%" stop-color="{t['accent_violet']}"/>
      <stop offset="100%" stop-color="{t['accent_warm']}"/>
    </linearGradient>
    <clipPath id="fclip">
      <rect x="6" y="3" width="1188" height="74" rx="14"/>
    </clipPath>
  </defs>
  <rect x="6" y="3" width="1188" height="74" rx="14" fill="#f5f7ff" filter="url(#fsh)"/>
  <g clip-path="url(#fclip)">
    <rect x="6" y="3" width="1188" height="74" rx="14" fill="url(#fbg)"/>
    <rect x="6" y="3" width="1188" height="3" fill="url(#fline)"/>
    <text x="38" y="36" fill="{t['ink']}" font-family="{SANS_FONT}" font-size="13.5" font-weight="700">Evidence beats hype.   ·   Reproducibility beats a screenshot.   ·   A useful interface beats a demo.</text>
    <text x="38" y="59" fill="{t['ink_muted']}" font-family="{MONO_FONT}" font-size="11.2" font-weight="600" letter-spacing="0.4">Make the kernel faster. Make the market harder to fool. Make the workflow safer to change.</text>
    <text x="1162" y="48" text-anchor="end" fill="{t['ink_soft']}" font-family="{MONO_FONT}" font-size="11" font-weight="700" letter-spacing="1.6">BETWEEN KERNEL TRACE &amp; MARKET SIM</text>
  </g>
  <rect x="6" y="3" width="1188" height="74" rx="14" fill="none" stroke="{t['border']}" stroke-width="1.3"/>
</svg>
"""


def write_svg(filename: str, content: str) -> str:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    path = ASSETS_DIR / filename
    path.write_text(content, encoding="utf-8", newline="\n")
    return hashlib.sha256(content.encode("utf-8")).hexdigest()[:8]


def img_tag(filename: str, hashes: dict[str, str], alt: str, width: str | None = None, height: str | None = None) -> str:
    url = f"{CDN_BASE}/{filename}?v={hashes[filename]}"
    attrs = ""
    if width:
        attrs += f' width="{width}"'
    if height:
        attrs += f' height="{height}"'
    return f'<img alt="{xml_escape(alt)}" src="{url}"{attrs}>'


def build_readme(hashes: dict[str, str], chronological_events: list[dict]) -> str:
    if chronological_events:
        links_md = "\n".join(item["md"] for item in chronological_events)
    else:
        links_md = "- No public activity in the latest window."

    hero = img_tag("hero.svg", hashes, "Kanzaler — Make hard systems easier to see", width="100%")
    btn_portfolio = img_tag("btn-portfolio.svg", hashes, "Portfolio", height="28")
    btn_repos = img_tag("btn-repos.svg", hashes, "Repositories", height="28")
    btn_policy = img_tag("btn-policy.svg", hashes, "Live Policy Desk", height="28")
    btn_simulators = img_tag("btn-simulators.svg", hashes, "26 AI Simulators", height="28")

    card_rows: list[str] = []
    for i in range(0, len(FEATURED_PROJECTS), 2):
        pair = FEATURED_PROJECTS[i : i + 2]
        items = [
            f'<a href="{p["url"]}">{img_tag(p["slug"] + ".svg", hashes, p["title"], width="48.8%")}</a>'
            for p in pair
        ]
        card_rows.append('<p align="center">\n  ' + "&nbsp;&nbsp;".join(items) + "\n</p>")

    dashboard = img_tag("dashboard.svg", hashes, "Live Activity & Realtime Telemetry", width="100%")
    footer = img_tag("footer.svg", hashes, "Principles & focus", width="100%")

    return f"""<p align="center">
  <a href="https://kanzaler123.github.io" title="Open personal portfolio">{hero}</a>
</p>

<p align="center">
  <a href="https://kanzaler123.github.io">{btn_portfolio}</a>&nbsp;&nbsp;<a href="https://github.com/kanzaler123?tab=repositories">{btn_repos}</a>&nbsp;&nbsp;<a href="https://kanzaler123.github.io/financial-ABM/">{btn_policy}</a>&nbsp;&nbsp;<a href="https://kanzaler123.github.io/ai-infra-study/">{btn_simulators}</a>
</p>

{chr(10).join(card_rows)}

<details>
<summary>Direct live demos &amp; more repositories</summary>

- **Live interactive web apps** — [financial-ABM Policy Desk ↗](https://kanzaler123.github.io/financial-ABM/) · [Ghost Rehearsal Workbench ↗](https://kanzaler123.github.io/ghost-rehearsal/) · [False-Balance Auditor ↗](https://kanzaler123.github.io/False-Balance/) · [AI Infra 26 Simulators ↗](https://kanzaler123.github.io/ai-infra-study/)
- **[AI-fundamentals](https://github.com/kanzaler123/AI-fundamentals)** — Working notebook for GPU architecture, CUDA, LLM systems, and distributed optimization.
- **[MathModel Paper Skill](https://github.com/kanzaler123/mathmodel-paper-skill)** — Turn mathematical-modeling results into complete competition papers with figures and delivery QA.
- **[FDU Course Resources](https://github.com/kanzaler123/fdu-course-resources)** · [Browse index ↗](https://kanzaler123.github.io/#course-resources) — Organized notes, slides, problem sets, and references.

</details>

<p align="center">
  {dashboard}
</p>

<details>
<summary>Open clickable activity links ({len(chronological_events)} recent events)</summary>

<!--START_SECTION:activity-->
{links_md}
<!--END_SECTION:activity-->

</details>

<p align="center">
  {footer}
</p>
"""


def main() -> None:
    events = fetch_events()
    profile = fetch_profile_graphql()

    repo_nodes = (profile.get("repositories") or {}).get("nodes") or []
    total_repos = (profile.get("repositories") or {}).get("totalCount") or len(repo_nodes)
    repo_lookup: dict[str, dict] = {}
    for node in repo_nodes:
        primary_lang = node.get("primaryLanguage") or {}
        repo_lookup[node["name"]] = {
            "stars": node.get("stargazerCount", 0),
            "pushed": node.get("pushedAt", ""),
            "lang": primary_lang.get("name"),
            "lang_color": primary_lang.get("color"),
        }

    calendar = (profile.get("contributionsCollection") or {}).get("contributionCalendar") or {}
    total_contribs = calendar.get("totalContributions", 0)
    days = [
        day
        for week in (calendar.get("weeks") or [])
        for day in (week.get("contributionDays") or [])
    ]
    active_days = sum(1 for d in days if d.get("contributionCount", 0) > 0)
    last30_counts = [d.get("contributionCount", 0) for d in days[-30:]]
    last30_total = sum(last30_counts)

    primary_events, chronological_events = select_activities(events)
    languages = compute_normalized_languages(repo_nodes)

    latest_label = "Building & shipping"
    for item in primary_events:
        if item["tag"] == "RELEASE" and item.get("highlight"):
            latest_label = item["highlight"].split("·")[0].strip()
            break
    else:
        if primary_events:
            latest_label = primary_events[0]["summary"]

    hashes: dict[str, str] = {}
    hashes["hero.svg"] = write_svg("hero.svg", render_hero_svg(total_contribs, last30_total, latest_label))
    hashes["btn-portfolio.svg"] = write_svg("btn-portfolio.svg", render_button_svg("✦  Portfolio  ↗", 160, primary=True))
    hashes["btn-repos.svg"] = write_svg("btn-repos.svg", render_button_svg(f"Repositories · {total_repos}  ↗", 188))
    hashes["btn-policy.svg"] = write_svg("btn-policy.svg", render_button_svg("Policy Desk  ↗", 166, live_dot=True))
    hashes["btn-simulators.svg"] = write_svg("btn-simulators.svg", render_button_svg("26 AI Simulators  ↗", 192, live_dot=True))

    for project in FEATURED_PROJECTS:
        fname = f"{project['slug']}.svg"
        hashes[fname] = write_svg(fname, render_project_card_svg(project, repo_lookup.get(project["repo"])))

    hashes["dashboard.svg"] = write_svg(
        "dashboard.svg",
        render_dashboard_svg(primary_events, total_contribs, last30_counts, active_days, languages),
    )
    hashes["footer.svg"] = write_svg("footer.svg", render_footer_svg())

    README_PATH.write_text(build_readme(hashes, chronological_events), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
