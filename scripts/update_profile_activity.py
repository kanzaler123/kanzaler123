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
RAW_BASE = f"https://cdn.jsdelivr.net/gh/{REPO_NAME}@main/assets"
ASSETS_DIR = Path("assets")
README_PATH = Path("README.md")

PRIMARY_LIMIT = 5
EXTRA_LIMIT = 7

SERIF_FONT = "Georgia, 'Times New Roman', serif"
SANS_FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO_FONT = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, monospace"

THEMES = {
    "dark": {
        "hero_bg_0": "#02031c",
        "hero_bg_1": "#070c3b",
        "hero_bg_2": "#141b66",
        "card_bg_0": "#070b26",
        "card_bg_1": "#0c123c",
        "sub_bg": "#0e1545",
        "border": "#242e6e",
        "divider": "#1d265e",
        "ink": "#f4f4ff",
        "ink_soft": "#b8bfe9",
        "ink_muted": "#7d87c2",
        "accent_blue": "#5c82ff",
        "accent_violet": "#927dff",
        "accent_lavender": "#c9c5ff",
        "accent_warm": "#ffd1bd",
        "chip_bg": "#131b52",
        "chip_border": "#2a3682",
        "chip_text": "#c9c5ff",
        "live_bg": "#0b2a2b",
        "live_border": "#155e59",
        "live_dot": "#34d399",
        "live_text": "#6ee7b7",
        "pill_bg": "#0e143e",
        "pill_border": "#28337a",
        "pill_text": "#e4e7ff",
        "star_fill": "#ffffff",
        "grid_dot": "#927dff",
        "grid_opacity": "0.10",
        "grad_text_0": "#9bb4ff",
        "grad_text_1": "#c9c5ff",
        "grad_text_2": "#ffd1bd",
        "badge_colors": {
            "RELEASE": ("#27174d", "#5b3bc4", "#d8c8ff"),
            "STAR": ("#2f2112", "#784c1b", "#ffd7a8"),
            "PUSH": ("#10264a", "#2659ad", "#93c5fd"),
            "PR": ("#0e2d2c", "#186b61", "#6ee7b7"),
            "COMMENT": ("#2d1633", "#782b88", "#f0abfc"),
            "CREATE": ("#15283d", "#2c5f8a", "#7dd3fc"),
            "FORK": ("#261e3f", "#52429c", "#c4b5fd"),
            "OPEN": ("#0e2d2c", "#186b61", "#6ee7b7"),
        },
        "bar_track": "#151d52",
    },
    "light": {
        "hero_bg_0": "#f8f9ff",
        "hero_bg_1": "#eef1ff",
        "hero_bg_2": "#f7f1ff",
        "card_bg_0": "#ffffff",
        "card_bg_1": "#f7f8ff",
        "sub_bg": "#f1f3ff",
        "border": "#d7dcf7",
        "divider": "#e2e6fa",
        "ink": "#11164f",
        "ink_soft": "#434b80",
        "ink_muted": "#6e77a8",
        "accent_blue": "#4269e8",
        "accent_violet": "#735cf0",
        "accent_lavender": "#8d79ff",
        "accent_warm": "#d96c4f",
        "chip_bg": "#eef1ff",
        "chip_border": "#d4daf9",
        "chip_text": "#2e3da8",
        "live_bg": "#ecfdf5",
        "live_border": "#a7f3d0",
        "live_dot": "#059669",
        "live_text": "#047857",
        "pill_bg": "#ffffff",
        "pill_border": "#cdd4f6",
        "pill_text": "#192063",
        "star_fill": "#4269e8",
        "grid_dot": "#4269e8",
        "grid_opacity": "0.09",
        "grad_text_0": "#2f54d6",
        "grad_text_1": "#735cf0",
        "grad_text_2": "#d96c4f",
        "badge_colors": {
            "RELEASE": ("#f1ecff", "#d4c4ff", "#5b3bc4"),
            "STAR": ("#fff6eb", "#fcd8ad", "#b45309"),
            "PUSH": ("#ecf3ff", "#bfd8ff", "#1d4ed8"),
            "PR": ("#ecfdf5", "#a7f3d0", "#047857"),
            "COMMENT": ("#fdf2f8", "#fbcfe8", "#be185d"),
            "CREATE": ("#f0f9ff", "#bae6fd", "#0369a1"),
            "FORK": ("#f5f3ff", "#ddd6fe", "#6d28d9"),
            "OPEN": ("#ecfdf5", "#a7f3d0", "#047857"),
        },
        "bar_track": "#e6eafc",
    },
}

LANG_COLORS = {
    "Python": "#3b82f6",
    "TypeScript": "#6366f1",
    "JavaScript": "#eab308",
    "HTML": "#f97316",
    "CSS": "#a855f7",
    "Rust": "#ef4444",
    "Astro": "#ec4899",
    "Shell": "#10b981",
    "C++": "#06b6d4",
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
        "accent": "#4269e8",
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
        "accent": "#8b5cf6",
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
        "accent": "#ec4899",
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
        "accent": "#06b6d4",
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
        "accent": "#f59e0b",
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
        "accent": "#10b981",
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

    extra = [item for i, item in enumerate(parsed) if i not in primary_idx][:EXTRA_LIMIT]
    chronological = parsed[: PRIMARY_LIMIT + EXTRA_LIMIT]
    return primary, chronological


def compute_normalized_languages(repo_nodes: list[dict]) -> list[tuple[str, float, str]]:
    """Normalize per-repository language shares so huge generated files don't skew stack mix."""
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
            colors[lang] = LANG_COLORS.get(lang) or edge["node"].get("color") or "#6366f1"

    total_weight = sum(weights.values()) or 1.0
    ranked = sorted(weights.items(), key=lambda kv: kv[1], reverse=True)
    top = ranked[:4]
    other_weight = sum(v for _, v in ranked[4:])
    result = [(name, (val / total_weight) * 100.0, colors[name]) for name, val in top]
    if other_weight > 0 and (other_weight / total_weight) * 100.0 >= 2.0:
        result.append(("Other", (other_weight / total_weight) * 100.0, "#94a3b8"))
    else:
        top_sum = sum(pct for _, pct, _ in result) or 100.0
        result = [(n, pct * 100.0 / top_sum, c) for n, pct, c in result]
    return result


def render_hero_svg(mode: str, total_contribs: int, last30_contribs: int, latest_label: str) -> str:
    t = THEMES[mode]
    is_dark = mode == "dark"
    status_text = f"LIVE  ·  {total_contribs} CONTRIBUTIONS (1Y)  ·  {last30_contribs} LAST 30D"
    status_w = max(315, int(len(status_text) * 6.9) + 38)
    latest_clean = truncate(latest_label, 34)

    star_groups = (
        f"""
  <g fill="{t['star_fill']}">
    <g class="s1">
      <circle cx="712" cy="48" r="1.5"/><circle cx="834" cy="144" r="1.6"/>
      <circle cx="942" cy="76" r="1.4"/><circle cx="1064" cy="134" r="1.7"/>
      <circle cx="1142" cy="64" r="1.3"/><circle cx="634" cy="188" r="1.3"/>
    </g>
    <g class="s2">
      <circle cx="764" cy="96" r="1.2"/><circle cx="888" cy="44" r="1.1"/>
      <circle cx="988" cy="166" r="1.5"/><circle cx="1098" cy="94" r="1.2"/>
      <circle cx="1162" cy="176" r="1.2"/><circle cx="678" cy="126" r="1.1"/>
    </g>
    <g class="s3">
      <circle cx="802" cy="202" r="1.1"/><circle cx="916" cy="118" r="1.0"/>
      <circle cx="1028" cy="52" r="1.1"/><circle cx="1124" cy="152" r="1.1"/>
    </g>
  </g>"""
    )

    orb_opacity_1 = "0.55" if is_dark else "0.28"
    orb_opacity_2 = "0.35" if is_dark else "0.20"
    orb_opacity_3 = "0.22" if is_dark else "0.14"
    trace_opacity = "0.68" if is_dark else "0.48"
    pulse_stroke = "#ffe4e6" if is_dark else "#4269e8"

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 256" width="1200" height="256" role="img" aria-labelledby="hero-title hero-desc">
  <title id="hero-title">Kanzaler — Make hard systems easier to see</title>
  <desc id="hero-desc">Dynamic hero banner for Kanzaler showing live contribution metrics and focus areas.</desc>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['hero_bg_0']}"/>
      <stop offset="55%" stop-color="{t['hero_bg_1']}"/>
      <stop offset="100%" stop-color="{t['hero_bg_2']}"/>
    </linearGradient>
    <radialGradient id="glowBlue" cx="84%" cy="18%" r="54%">
      <stop offset="0%" stop-color="{t['accent_blue']}" stop-opacity="{orb_opacity_1}"/>
      <stop offset="100%" stop-color="{t['hero_bg_1']}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="glowViolet" cx="62%" cy="88%" r="48%">
      <stop offset="0%" stop-color="{t['accent_violet']}" stop-opacity="{orb_opacity_2}"/>
      <stop offset="100%" stop-color="{t['hero_bg_0']}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="glowWarm" cx="96%" cy="86%" r="36%">
      <stop offset="0%" stop-color="{t['accent_warm']}" stop-opacity="{orb_opacity_3}"/>
      <stop offset="100%" stop-color="{t['hero_bg_2']}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="headlineGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['grad_text_0']}"/>
      <stop offset="56%" stop-color="{t['grad_text_1']}"/>
      <stop offset="100%" stop-color="{t['grad_text_2']}"/>
    </linearGradient>
    <linearGradient id="traceGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['accent_blue']}" stop-opacity="0"/>
      <stop offset="45%" stop-color="{t['accent_violet']}" stop-opacity="0.85"/>
      <stop offset="85%" stop-color="{t['accent_warm']}" stop-opacity="0.72"/>
      <stop offset="100%" stop-color="{t['accent_warm']}" stop-opacity="0"/>
    </linearGradient>
    <pattern id="dotGrid" width="28" height="28" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="1" fill="{t['grid_dot']}" opacity="{t['grid_opacity']}"/>
    </pattern>
    <clipPath id="cardClip">
      <rect x="1" y="1" width="1198" height="254" rx="18"/>
    </clipPath>
    <style>
      .s1 {{ animation: twinkle 5.2s ease-in-out infinite alternate; }}
      .s2 {{ animation: twinkle 6.8s ease-in-out 1.4s infinite alternate; }}
      .s3 {{ animation: twinkle 8.4s ease-in-out 2.8s infinite alternate; }}
      .liveDot {{ animation: livePulse 2.4s ease-in-out infinite; }}
      .signalPulse {{
        stroke-dasharray: 110 1350;
        stroke-dashoffset: 1460;
        animation: orbitDrift 7.2s linear infinite;
      }}
      @keyframes twinkle {{
        0% {{ opacity: 0.25; }}
        100% {{ opacity: 0.90; }}
      }}
      @keyframes livePulse {{
        0%, 100% {{ opacity: 1; }}
        50% {{ opacity: 0.38; }}
      }}
      @keyframes orbitDrift {{
        0% {{ stroke-dashoffset: 1460; }}
        100% {{ stroke-dashoffset: 0; }}
      }}
      @media (prefers-reduced-motion: reduce) {{
        .s1, .s2, .s3, .liveDot, .signalPulse {{ animation: none; }}
        .signalPulse {{ opacity: 0; }}
      }}
    </style>
  </defs>

  <g clip-path="url(#cardClip)">
    <rect x="1" y="1" width="1198" height="254" rx="18" fill="url(#bg)"/>
    <rect x="1" y="1" width="1198" height="254" rx="18" fill="url(#dotGrid)"/>
    <rect x="1" y="1" width="1198" height="254" rx="18" fill="url(#glowBlue)"/>
    <rect x="1" y="1" width="1198" height="254" rx="18" fill="url(#glowViolet)"/>
    <rect x="1" y="1" width="1198" height="254" rx="18" fill="url(#glowWarm)"/>
    {star_groups}
    <g fill="none" stroke="url(#traceGrad)" stroke-width="1.2">
      <path d="M 480 264 C 660 154, 820 232, 980 136 S 1140 68, 1230 82" opacity="{trace_opacity}"/>
      <path d="M 520 282 C 700 182, 855 250, 1010 158 S 1160 94, 1240 108" opacity="0.28"/>
      <path d="M 440 246 C 630 134, 790 212, 955 116 S 1120 50, 1220 64" opacity="0.22"/>
    </g>
    <path class="signalPulse" fill="none" stroke="{pulse_stroke}" stroke-width="2" stroke-linecap="round"
          d="M 480 264 C 660 154, 820 232, 980 136 S 1140 68, 1230 82"/>

    <!-- Top Live Status Pill -->
    <rect x="46" y="28" width="{status_w}" height="28" rx="14" fill="{t['live_bg']}" stroke="{t['live_border']}" stroke-width="1"/>
    <circle class="liveDot" cx="63" cy="42" r="4" fill="{t['live_dot']}"/>
    <text x="76" y="46" fill="{t['live_text']}" font-family="{MONO_FONT}" font-size="11" font-weight="600" letter-spacing="0.6">{xml_escape(status_text)}</text>

    <!-- Top Right Monogram -->
    <text x="1154" y="46" text-anchor="end" fill="{t['ink_muted']}" font-family="{MONO_FONT}" font-size="11.5" font-weight="600" letter-spacing="2.4">KANZALER  ·  SYSTEMS &amp; SIMULATION</text>

    <!-- Editorial Headline -->
    <text x="46" y="124" fill="{t['ink']}" font-family="{SERIF_FONT}" font-size="46" font-weight="700" letter-spacing="-0.6">Make hard systems</text>
    <text x="46" y="174" fill="url(#headlineGrad)" font-family="{SERIF_FONT}" font-size="46" font-weight="700" letter-spacing="-0.6">easier to see.</text>

    <!-- Bottom Strip -->
    <line x1="46" y1="202" x2="1154" y2="202" stroke="{t['divider']}" stroke-width="1"/>
    <text x="46" y="230" fill="{t['ink_soft']}" font-family="{MONO_FONT}" font-size="11.5" font-weight="600" letter-spacing="1.8">AI SYSTEMS  ·  OPERATOR PERFORMANCE  ·  SIMULATION  ·  TOOLS</text>
    <text x="1154" y="230" text-anchor="end" fill="{t['ink_muted']}" font-family="{SANS_FONT}" font-size="12" font-weight="500">Latest: <tspan fill="{t['ink']}" font-weight="600">{xml_escape(latest_clean)}</tspan></text>
  </g>
  <rect x="1" y="1" width="1198" height="254" rx="18" fill="none" stroke="{t['border']}" stroke-width="1.2"/>
</svg>
"""


def render_button_svg(mode: str, label: str, width: int, primary: bool = False, live_dot: bool = False) -> str:
    t = THEMES[mode]
    if primary:
        fill = "url(#btnGrad)"
        stroke = "none"
        text_color = "#ffffff"
    else:
        fill = t["pill_bg"]
        stroke = t["pill_border"]
        text_color = t["pill_text"]

    dot_markup = ""
    text_x = width / 2
    if live_dot:
        dot_x = 18
        dot_markup = f'<circle cx="{dot_x}" cy="18" r="3.6" fill="{t["live_dot"]}"/>'
        text_x = (width + 12) / 2

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} 36" width="{width}" height="36" role="img" aria-label="{xml_escape(label)}">
  <defs>
    <linearGradient id="btnGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#4269e8"/>
      <stop offset="100%" stop-color="#7c5ef2"/>
    </linearGradient>
  </defs>
  <rect x="0.75" y="0.75" width="{width - 1.5}" height="34.5" rx="17.25" fill="{fill}" stroke="{stroke}" stroke-width="1.1"/>
  {dot_markup}
  <text x="{text_x:.1f}" y="22.3" text-anchor="middle" fill="{text_color}" font-family="{SANS_FONT}" font-size="12.5" font-weight="600" letter-spacing="0.2">{xml_escape(label)}</text>
</svg>
"""


def render_project_card_svg(mode: str, project: dict, repo_meta: dict | None) -> str:
    t = THEMES[mode]
    is_dark = mode == "dark"
    accent = project["accent"]

    lang = (repo_meta or {}).get("lang") or project["fallback_lang"]
    lang_color = (repo_meta or {}).get("lang_color") or LANG_COLORS.get(lang, accent)
    stars = (repo_meta or {}).get("stars", 0)
    pushed = (repo_meta or {}).get("pushed", "")
    updated_str = f"Updated {format_month_year(pushed)}  ↗" if pushed else "Explore repo  ↗"

    badge_text = project["badge"]
    if project["is_live"]:
        badge_bg = t["live_bg"]
        badge_border = t["live_border"]
        badge_fg = t["live_text"]
        badge_w = int(len(badge_text) * 6.8) + 32
        badge_x = 552 - badge_w
        badge_svg = (
            f'<rect x="{badge_x}" y="22" width="{badge_w}" height="24" rx="12" fill="{badge_bg}" stroke="{badge_border}" stroke-width="1"/>'
            f'<circle cx="{badge_x + 13}" cy="34" r="3.2" fill="{t["live_dot"]}"/>'
            f'<text x="{badge_x + 23}" y="38" fill="{badge_fg}" font-family="{MONO_FONT}" font-size="10.5" font-weight="700" letter-spacing="0.6">{xml_escape(badge_text)}</text>'
        )
    else:
        badge_w = int(len(badge_text) * 6.8) + 22
        badge_x = 552 - badge_w
        badge_svg = (
            f'<rect x="{badge_x}" y="22" width="{badge_w}" height="24" rx="12" fill="{t["chip_bg"]}" stroke="{t["chip_border"]}" stroke-width="1"/>'
            f'<text x="{badge_x + badge_w / 2:.1f}" y="38" text-anchor="middle" fill="{t["chip_text"]}" font-family="{MONO_FONT}" font-size="10.5" font-weight="600" letter-spacing="0.6">{xml_escape(badge_text)}</text>'
        )

    # Bottom metadata row: language dot + name + optional stars + topic chips
    cursor_x = 28
    bottom_parts = [
        f'<circle cx="{cursor_x + 4}" cy="136" r="4.5" fill="{lang_color}"/>',
        f'<text x="{cursor_x + 15}" y="140.5" fill="{t["ink_soft"]}" font-family="{SANS_FONT}" font-size="12" font-weight="600">{xml_escape(lang)}</text>',
    ]
    cursor_x += 24 + int(len(lang) * 6.8)
    if stars > 0:
        star_label = f"★ {stars}"
        bottom_parts.append(
            f'<text x="{cursor_x + 4}" y="140.5" fill="{t["ink_muted"]}" font-family="{SANS_FONT}" font-size="12" font-weight="600">{star_label}</text>'
        )
        cursor_x += 14 + int(len(star_label) * 7.2)

    for tag in project["tags"]:
        tw = int(len(tag) * 6.4) + 18
        if cursor_x + tw > 405:
            break
        bottom_parts.append(
            f'<rect x="{cursor_x + 6}" y="125" width="{tw}" height="22" rx="11" fill="{t["chip_bg"]}" stroke="{t["chip_border"]}" stroke-width="0.9"/>'
            f'<text x="{cursor_x + 6 + tw / 2:.1f}" y="139.5" text-anchor="middle" fill="{t["chip_text"]}" font-family="{SANS_FONT}" font-size="11" font-weight="500">{xml_escape(tag)}</text>'
        )
        cursor_x += tw + 12

    glow_opacity = "0.22" if is_dark else "0.10"

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 580 166" width="580" height="166" role="img" aria-label="{xml_escape(project['title'])}">
  <defs>
    <linearGradient id="cbg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['card_bg_0']}"/>
      <stop offset="100%" stop-color="{t['card_bg_1']}"/>
    </linearGradient>
    <radialGradient id="cglow" cx="92%" cy="10%" r="55%">
      <stop offset="0%" stop-color="{accent}" stop-opacity="{glow_opacity}"/>
      <stop offset="100%" stop-color="{t['card_bg_1']}" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="cclip">
      <rect x="1" y="1" width="578" height="164" rx="16"/>
    </clipPath>
  </defs>
  <g clip-path="url(#cclip)">
    <rect x="1" y="1" width="578" height="164" rx="16" fill="url(#cbg)"/>
    <rect x="1" y="1" width="578" height="164" rx="16" fill="url(#cglow)"/>
    <rect x="1" y="20" width="3.5" height="126" rx="1.75" fill="{accent}"/>

    <text x="28" y="41" fill="{t['ink_muted']}" font-family="{MONO_FONT}" font-size="13.5" font-weight="700">{project['id']}</text>
    <text x="58" y="42" fill="{t['ink']}" font-family="{SANS_FONT}" font-size="21" font-weight="700" letter-spacing="-0.2">{xml_escape(project['title'])}</text>
    {badge_svg}

    <text x="28" y="77" fill="{t['ink_soft']}" font-family="{SANS_FONT}" font-size="14.5" font-weight="400">{xml_escape(project['line1'])}</text>
    <text x="28" y="99" fill="{t['ink_soft']}" font-family="{SANS_FONT}" font-size="14.5" font-weight="400">{xml_escape(project['line2'])}</text>

    <line x1="28" y1="115" x2="552" y2="115" stroke="{t['divider']}" stroke-width="1"/>
    {''.join(bottom_parts)}
    <text x="552" y="140.5" text-anchor="end" fill="{t['ink_muted']}" font-family="{SANS_FONT}" font-size="11.5" font-weight="500">{xml_escape(updated_str)}</text>
  </g>
  <rect x="1" y="1" width="578" height="164" rx="16" fill="none" stroke="{t['border']}" stroke-width="1.15"/>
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

    # Smooth Catmull-like cubic path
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
    mode: str,
    primary_events: list[dict],
    total_contribs: int,
    last30_counts: list[int],
    active_days: int,
    languages: list[tuple[str, float, str]],
) -> str:
    t = THEMES[mode]
    is_dark = mode == "dark"

    # Left panel: 5 timeline rows
    row_ys = [84, 130, 176, 222, 268]
    rows_svg: list[str] = []
    if primary_events:
        first_y = row_ys[0]
        last_y = row_ys[min(len(primary_events), 5) - 1]
        rows_svg.append(
            f'<line x1="44" y1="{first_y}" x2="44" y2="{last_y}" stroke="{t["divider"]}" stroke-width="1.5"/>'
        )
    for idx, item in enumerate(primary_events[:5]):
        ry = row_ys[idx]
        tag = item["tag"]
        bg, bd, fg = t["badge_colors"].get(tag, t["badge_colors"]["PUSH"])
        summary = truncate(item["summary"], 54)
        rows_svg.append(
            f"""
    <circle cx="44" cy="{ry}" r="4.5" fill="{fg}"/>
    <rect x="60" y="{ry - 11}" width="66" height="22" rx="11" fill="{bg}" stroke="{bd}" stroke-width="0.9"/>
    <text x="93" y="{ry + 3.5}" text-anchor="middle" fill="{fg}" font-family="{MONO_FONT}" font-size="10" font-weight="700" letter-spacing="0.5">{xml_escape(tag)}</text>
    <text x="140" y="{ry + 4}" fill="{t['ink']}" font-family="{SANS_FONT}" font-size="13.5" font-weight="500">{xml_escape(summary)}</text>
    <text x="704" y="{ry + 4}" text-anchor="end" fill="{t['ink_muted']}" font-family="{MONO_FONT}" font-size="11.5" font-weight="500">{xml_escape(item['date'])}</text>"""
        )

    # Right panel: 3 KPI tiles
    last30_total = sum(last30_counts)
    peak_day = max(last30_counts) if last30_counts else 0
    kpis = [
        (str(total_contribs), "1Y CONTRIBS", t["accent_blue"]),
        (str(last30_total), "LAST 30 DAYS", t["accent_violet"]),
        (f"{active_days}d", "ACTIVE DAYS", t["accent_warm"]),
    ]
    kpi_svg: list[str] = []
    for i, (val, lbl, col) in enumerate(kpis):
        kx = 762 + i * 136
        kpi_svg.append(
            f"""
    <rect x="{kx}" y="58" width="126" height="64" rx="12" fill="{t['sub_bg']}" stroke="{t['divider']}" stroke-width="1"/>
    <text x="{kx + 14}" y="90" fill="{t['ink']}" font-family="{SANS_FONT}" font-size="22" font-weight="700">{xml_escape(val)}</text>
    <circle cx="{kx + 108}" cy="76" r="3.5" fill="{col}"/>
    <text x="{kx + 14}" y="110" fill="{t['ink_muted']}" font-family="{MONO_FONT}" font-size="9.5" font-weight="600" letter-spacing="0.8">{lbl}</text>"""
        )

    # Sparkline box
    line_d, area_d, end_x, end_y = build_sparkline_paths(last30_counts, 774, 162, 374, 44)

    # Language stacked bar
    bar_x = 762.0
    bar_w = 398.0
    bar_segments: list[str] = []
    legend_items: list[str] = []
    cx = bar_x
    for idx, (lang_name, pct, color) in enumerate(languages):
        seg_w = max(4.0, (pct / 100.0) * bar_w)
        if idx == len(languages) - 1:
            seg_w = max(4.0, bar_x + bar_w - cx)
        bar_segments.append(f'<rect x="{cx:.1f}" y="250" width="{seg_w:.1f}" height="10" fill="{color}"/>')
        cx += seg_w

    lx = 762
    for lang_name, pct, color in languages[:4]:
        lbl = f"{lang_name} {pct:.0f}%"
        legend_items.append(
            f'<circle cx="{lx + 4}" cy="279" r="3.8" fill="{color}"/>'
            f'<text x="{lx + 13}" y="283" fill="{t["ink_soft"]}" font-family="{SANS_FONT}" font-size="11" font-weight="500">{xml_escape(lbl)}</text>'
        )
        lx += int(len(lbl) * 6.5) + 22

    area_top_op = "0.35" if is_dark else "0.24"

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 308" width="1200" height="308" role="img" aria-labelledby="dash-title dash-desc">
  <title id="dash-title">Kanzaler — Live Activity &amp; Realtime Telemetry</title>
  <desc id="dash-desc">Recent GitHub public activity timeline alongside 30-day contribution wave and repository stack distribution.</desc>
  <defs>
    <linearGradient id="dbg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['card_bg_0']}"/>
      <stop offset="100%" stop-color="{t['card_bg_1']}"/>
    </linearGradient>
    <linearGradient id="sparkStroke" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['accent_blue']}"/>
      <stop offset="65%" stop-color="{t['accent_violet']}"/>
      <stop offset="100%" stop-color="{t['accent_warm']}"/>
    </linearGradient>
    <linearGradient id="sparkFill" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t['accent_violet']}" stop-opacity="{area_top_op}"/>
      <stop offset="100%" stop-color="{t['accent_blue']}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="dclip">
      <rect x="1" y="1" width="1198" height="306" rx="18"/>
    </clipPath>
    <clipPath id="barClip">
      <rect x="762" y="250" width="398" height="10" rx="5"/>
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

  <g clip-path="url(#dclip)">
    <rect x="1" y="1" width="1198" height="306" rx="18" fill="url(#dbg)"/>
    <line x1="734" y1="24" x2="734" y2="284" stroke="{t['divider']}" stroke-width="1"/>

    <!-- Left Header -->
    <circle class="pulseDot" cx="44" cy="36" r="4.2" fill="{t['live_dot']}"/>
    <text x="58" y="40" fill="{t['ink']}" font-family="{MONO_FONT}" font-size="12" font-weight="700" letter-spacing="1.8">LIVE ACTIVITY STREAM</text>
    <text x="704" y="40" text-anchor="end" fill="{t['ink_muted']}" font-family="{MONO_FONT}" font-size="10.5" font-weight="600" letter-spacing="0.8">AUTO-SYNCED DAILY</text>
    <line x1="36" y1="54" x2="706" y2="54" stroke="{t['divider']}" stroke-width="1"/>

    {''.join(rows_svg)}

    <!-- Right Header -->
    <text x="762" y="40" fill="{t['ink']}" font-family="{MONO_FONT}" font-size="12" font-weight="700" letter-spacing="1.8">REALTIME TELEMETRY</text>
    <text x="1160" y="40" text-anchor="end" fill="{t['ink_muted']}" font-family="{MONO_FONT}" font-size="10.5" font-weight="600" letter-spacing="0.8">30D PULSE</text>

    {''.join(kpi_svg)}

    <!-- 30-day Sparkline Card -->
    <rect x="762" y="136" width="398" height="84" rx="12" fill="{t['sub_bg']}" stroke="{t['divider']}" stroke-width="1"/>
    <text x="776" y="154" fill="{t['ink_muted']}" font-family="{MONO_FONT}" font-size="9.5" font-weight="600" letter-spacing="0.9">30-DAY ACTIVITY WAVE</text>
    <text x="1146" y="154" text-anchor="end" fill="{t['ink_soft']}" font-family="{MONO_FONT}" font-size="9.5" font-weight="600">Peak {peak_day}/day</text>
    <path d="{area_d}" fill="url(#sparkFill)"/>
    <path d="{line_d}" fill="none" stroke="url(#sparkStroke)" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>
    <circle cx="{end_x:.1f}" cy="{end_y:.1f}" r="3.6" fill="{t['accent_warm']}" stroke="{t['sub_bg']}" stroke-width="1.5"/>

    <!-- Primary Stack Distribution -->
    <text x="762" y="241" fill="{t['ink_muted']}" font-family="{MONO_FONT}" font-size="9.5" font-weight="600" letter-spacing="0.9">PRIMARY STACK · OWN REPOS</text>
    <rect x="762" y="250" width="398" height="10" rx="5" fill="{t['bar_track']}"/>
    <g clip-path="url(#barClip)">{''.join(bar_segments)}</g>
    {''.join(legend_items)}
  </g>
  <rect x="1" y="1" width="1198" height="306" rx="18" fill="none" stroke="{t['border']}" stroke-width="1.15"/>
</svg>
"""


def render_footer_svg(mode: str) -> str:
    t = THEMES[mode]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 78" width="1200" height="78" role="img" aria-label="Principles and colophon">
  <defs>
    <linearGradient id="fbg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['card_bg_0']}"/>
      <stop offset="100%" stop-color="{t['card_bg_1']}"/>
    </linearGradient>
    <linearGradient id="fline" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['accent_blue']}" stop-opacity="0.75"/>
      <stop offset="50%" stop-color="{t['accent_violet']}" stop-opacity="0.75"/>
      <stop offset="100%" stop-color="{t['accent_warm']}" stop-opacity="0.75"/>
    </linearGradient>
    <clipPath id="fclip">
      <rect x="1" y="1" width="1198" height="76" rx="14"/>
    </clipPath>
  </defs>
  <g clip-path="url(#fclip)">
    <rect x="1" y="1" width="1198" height="76" rx="14" fill="url(#fbg)"/>
    <rect x="1" y="1" width="1198" height="2.5" fill="url(#fline)"/>
    <text x="36" y="34" fill="{t['ink']}" font-family="{SANS_FONT}" font-size="13" font-weight="600">Evidence beats hype.   ·   Reproducibility beats a screenshot.   ·   A useful interface beats a demo.</text>
    <text x="36" y="57" fill="{t['ink_muted']}" font-family="{MONO_FONT}" font-size="11" font-weight="500" letter-spacing="0.4">Make the kernel faster. Make the market harder to fool. Make the workflow safer to change.</text>
    <text x="1164" y="46" text-anchor="end" fill="{t['ink_muted']}" font-family="{MONO_FONT}" font-size="11" font-weight="600" letter-spacing="1.6">BETWEEN KERNEL TRACE &amp; MARKET SIM</text>
  </g>
  <rect x="1" y="1" width="1198" height="76" rx="14" fill="none" stroke="{t['border']}" stroke-width="1.1"/>
</svg>
"""


def write_svg(filename: str, content: str) -> str:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    path = ASSETS_DIR / filename
    path.write_text(content, encoding="utf-8", newline="\n")
    return hashlib.sha256(content.encode("utf-8")).hexdigest()[:8]


def picture_tag(
    base: str,
    hashes: dict[str, str],
    alt: str,
    width: str | None = None,
    height: str | None = None,
) -> str:
    dark_file = f"{base}-dark.svg"
    light_file = f"{base}-light.svg"
    dark_url = f"{RAW_BASE}/{dark_file}?v={hashes[dark_file]}"
    light_url = f"{RAW_BASE}/{light_file}?v={hashes[light_file]}"
    attrs = ""
    if width:
        attrs += f' width="{width}"'
    if height:
        attrs += f' height="{height}"'
    return (
        "<picture>"
        f'<source media="(prefers-color-scheme: dark)" srcset="{dark_url}">'
        f'<source media="(prefers-color-scheme: light)" srcset="{light_url}">'
        f'<img alt="{xml_escape(alt)}" src="{light_url}"{attrs}>'
        "</picture>"
    )


def build_readme(hashes: dict[str, str], chronological_events: list[dict]) -> str:
    if chronological_events:
        links_md = "\n".join(item["md"] for item in chronological_events)
    else:
        links_md = "- No public activity in the latest window."

    hero = picture_tag("hero", hashes, "Kanzaler — Make hard systems easier to see", width="100%")
    btn_portfolio = picture_tag("btn-portfolio", hashes, "Portfolio", height="26")
    btn_repos = picture_tag("btn-repos", hashes, "Repositories", height="26")
    btn_policy = picture_tag("btn-policy", hashes, "Live Policy Desk", height="26")
    btn_simulators = picture_tag("btn-simulators", hashes, "26 AI Simulators", height="26")

    card_rows: list[str] = []
    for i in range(0, len(FEATURED_PROJECTS), 2):
        pair = FEATURED_PROJECTS[i : i + 2]
        items = [
            f'<a href="{p["url"]}">{picture_tag(p["slug"], hashes, p["title"], width="48.5%")}</a>'
            for p in pair
        ]
        card_rows.append('<p align="center">\n  ' + "&nbsp;&nbsp;".join(items) + "\n</p>")

    dashboard = picture_tag("dashboard", hashes, "Live Activity & Realtime Telemetry", width="100%")
    footer = picture_tag("footer", hashes, "Principles & focus", width="100%")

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
    for mode in ("dark", "light"):
        hashes[f"hero-{mode}.svg"] = write_svg(
            f"hero-{mode}.svg",
            render_hero_svg(mode, total_contribs, last30_total, latest_label),
        )
        hashes[f"btn-portfolio-{mode}.svg"] = write_svg(
            f"btn-portfolio-{mode}.svg",
            render_button_svg(mode, "✦  Portfolio  ↗", 154, primary=True),
        )
        hashes[f"btn-repos-{mode}.svg"] = write_svg(
            f"btn-repos-{mode}.svg",
            render_button_svg(mode, f"Repositories · {total_repos}  ↗", 180),
        )
        hashes[f"btn-policy-{mode}.svg"] = write_svg(
            f"btn-policy-{mode}.svg",
            render_button_svg(mode, "Policy Desk  ↗", 160, live_dot=True),
        )
        hashes[f"btn-simulators-{mode}.svg"] = write_svg(
            f"btn-simulators-{mode}.svg",
            render_button_svg(mode, "26 AI Simulators  ↗", 184, live_dot=True),
        )
        for project in FEATURED_PROJECTS:
            fname = f"{project['slug']}-{mode}.svg"
            hashes[fname] = write_svg(
                fname,
                render_project_card_svg(mode, project, repo_lookup.get(project["repo"])),
            )
        hashes[f"dashboard-{mode}.svg"] = write_svg(
            f"dashboard-{mode}.svg",
            render_dashboard_svg(mode, primary_events, total_contribs, last30_counts, active_days, languages),
        )
        hashes[f"footer-{mode}.svg"] = write_svg(
            f"footer-{mode}.svg",
            render_footer_svg(mode),
        )

    README_PATH.write_text(build_readme(hashes, chronological_events), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
