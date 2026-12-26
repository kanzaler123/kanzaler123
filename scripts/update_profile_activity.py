from __future__ import annotations

import json
import os
import urllib.request
from pathlib import Path


USERNAME = "kanzaler123"
START = "<!--START_SECTION:activity-->"
END = "<!--END_SECTION:activity-->"
PRIMARY_LIMIT = 5
EXTRA_LIMIT = 7
MAX_TITLE_LEN = 68


def truncate(value: str, limit: int = MAX_TITLE_LEN) -> str:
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


def fetch_events() -> list[dict]:
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": f"{USERNAME}-profile-activity",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"

    request = urllib.request.Request(
        f"https://api.github.com/users/{USERNAME}/events/public?per_page=30",
        headers=headers,
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.load(response)


def format_event(event: dict) -> tuple[str, str] | None:
    event_type = event.get("type", "")
    repository = event.get("repo", {}).get("name", "")
    if not repository or repository.lower() == f"{USERNAME}/{USERNAME}".lower():
        return None

    repository_url = f"https://github.com/{repository}"
    repository_label = escape_markdown(repository.removeprefix(f"{USERNAME}/"))
    payload = event.get("payload", {})
    date = event.get("created_at", "")[:10]
    prefix = f"- `{date}` "

    if event_type == "PushEvent":
        count = (
            payload.get("size")
            or payload.get("distinct_size")
            or len(payload.get("commits") or [])
        )
        if count:
            noun = "commit" if count == 1 else "commits"
            return repository, f"{prefix}pushed {count} {noun} to [{repository_label}]({repository_url})"
        return repository, f"{prefix}pushed updates to [{repository_label}]({repository_url})"

    if event_type == "CreateEvent":
        ref_type = payload.get("ref_type", "content")
        if ref_type == "repository":
            return repository, f"{prefix}created repository [{repository_label}]({repository_url})"
        return repository, f"{prefix}created a {escape_markdown(ref_type)} in [{repository_label}]({repository_url})"

    if event_type == "PullRequestEvent":
        pull_request = payload.get("pull_request", {})
        number = payload.get("number") or pull_request.get("number")
        raw_title = pull_request.get("title") or (f"PR #{number}" if number else "a pull request")
        title = escape_markdown(truncate(raw_title))
        pull_request_url = pull_request.get("html_url") or (
            f"{repository_url}/pull/{number}" if number else repository_url
        )
        action = escape_markdown(payload.get("action", "updated"))
        return repository, f"{prefix}{action} [{title}]({pull_request_url}) in [{repository_label}]({repository_url})"

    if event_type == "IssuesEvent":
        issue = payload.get("issue", {})
        number = issue.get("number") or payload.get("number")
        raw_title = issue.get("title") or (f"issue #{number}" if number else "an issue")
        title = escape_markdown(truncate(raw_title))
        issue_url = issue.get("html_url") or (
            f"{repository_url}/issues/{number}" if number else repository_url
        )
        action = escape_markdown(payload.get("action", "updated"))
        return repository, f"{prefix}{action} [{title}]({issue_url}) in [{repository_label}]({repository_url})"

    if event_type == "IssueCommentEvent":
        issue = payload.get("issue", {})
        title = escape_markdown(truncate(issue.get("title", "an issue")))
        issue_url = issue.get("html_url", repository_url)
        return repository, f"{prefix}commented on [{title}]({issue_url}) in [{repository_label}]({repository_url})"

    if event_type == "ReleaseEvent":
        release = payload.get("release", {})
        name = escape_markdown(truncate(release.get("name") or release.get("tag_name") or "a release"))
        release_url = release.get("html_url", repository_url)
        return repository, f"{prefix}published [{name}]({release_url}) in [{repository_label}]({repository_url})"

    if event_type == "WatchEvent":
        return repository, f"{prefix}starred [{repository_label}]({repository_url})"

    if event_type == "ForkEvent":
        return repository, f"{prefix}forked [{repository_label}]({repository_url})"

    if event_type == "PublicEvent":
        return repository, f"{prefix}open-sourced [{repository_label}]({repository_url})"

    return None


def build_activity_markdown(events: list[dict]) -> str:
    ordered = sorted(
        events,
        key=lambda event: event.get("created_at", ""),
        reverse=True,
    )

    entries: list[tuple[str, str]] = []
    seen_lines: set[str] = set()
    for event in ordered:
        formatted = format_event(event)
        if not formatted:
            continue
        repo, line = formatted
        if line in seen_lines:
            continue
        seen_lines.add(line)
        entries.append((repo, line))

    if not entries:
        return "- No public activity in the latest window."

    primary: list[str] = []
    primary_indices: set[int] = set()
    seen_repos: set[str] = set()

    for idx, (repo, line) in enumerate(entries):
        if repo not in seen_repos:
            seen_repos.add(repo)
            primary.append(line)
            primary_indices.add(idx)
            if len(primary) == PRIMARY_LIMIT:
                break

    if len(primary) < PRIMARY_LIMIT:
        for idx, (_, line) in enumerate(entries):
            if idx not in primary_indices:
                primary.append(line)
                primary_indices.add(idx)
                if len(primary) == PRIMARY_LIMIT:
                    break

    extra = [
        line
        for idx, (_, line) in enumerate(entries)
        if idx not in primary_indices
    ][:EXTRA_LIMIT]

    sections = ["\n".join(primary)]
    if extra:
        noun = "event" if len(extra) == 1 else "events"
        drawer = "\n".join(
            [
                "<details>",
                f"<summary>More recent activity ({len(extra)} more {noun})</summary>",
                "",
                *extra,
                "",
                "</details>",
            ]
        )
        sections.append(drawer)

    return "\n\n".join(sections)


def main() -> None:
    readme_path = Path("README.md")
    readme = readme_path.read_text(encoding="utf-8")
    activity = build_activity_markdown(fetch_events())

    before, marker, after = readme.partition(START)
    if not marker:
        raise SystemExit("Activity start marker not found")
    _, marker, after_marker = after.partition(END)
    if not marker:
        raise SystemExit("Activity end marker not found")

    updated = before + START + "\n" + activity + "\n" + END + after_marker
    readme_path.write_text(updated, encoding="utf-8")


if __name__ == "__main__":
    main()
