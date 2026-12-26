from __future__ import annotations

import json
import os
import urllib.request
from pathlib import Path


USERNAME = "kanzaler123"
START = "<!--START_SECTION:activity-->"
END = "<!--END_SECTION:activity-->"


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


def format_event(event: dict) -> str | None:
    event_type = event.get("type", "")
    repository = event.get("repo", {}).get("name", "")
    if not repository or repository.lower() == f"{USERNAME}/{USERNAME}".lower():
        return None

    repository_url = f"https://github.com/{repository}"
    repository_label = escape_markdown(repository.removeprefix(f"{USERNAME}/"))
    payload = event.get("payload", {})
    date = event.get("created_at", "")[:10]
    prefix = f"- **{date}** "

    if event_type == "PushEvent":
        count = (
            payload.get("size")
            or payload.get("distinct_size")
            or len(payload.get("commits") or [])
        )
        if count:
            noun = "commit" if count == 1 else "commits"
            return f"{prefix}pushed {count} {noun} to [{repository_label}]({repository_url})"
        return f"{prefix}pushed updates to [{repository_label}]({repository_url})"

    if event_type == "CreateEvent":
        ref_type = payload.get("ref_type", "content")
        if ref_type == "repository":
            return f"{prefix}created repository [{repository_label}]({repository_url})"
        return f"{prefix}created a {escape_markdown(ref_type)} in [{repository_label}]({repository_url})"

    if event_type == "PullRequestEvent":
        pull_request = payload.get("pull_request", {})
        title = escape_markdown(pull_request.get("title", "a pull request"))
        pull_request_url = pull_request.get("html_url", repository_url)
        action = escape_markdown(payload.get("action", "updated"))
        return f"{prefix}{action} [{title}]({pull_request_url}) in [{repository_label}]({repository_url})"

    if event_type == "IssuesEvent":
        issue = payload.get("issue", {})
        title = escape_markdown(issue.get("title", "an issue"))
        issue_url = issue.get("html_url", repository_url)
        action = escape_markdown(payload.get("action", "updated"))
        return f"{prefix}{action} [{title}]({issue_url}) in [{repository_label}]({repository_url})"

    if event_type == "IssueCommentEvent":
        issue = payload.get("issue", {})
        title = escape_markdown(issue.get("title", "an issue"))
        issue_url = issue.get("html_url", repository_url)
        return f"{prefix}commented on [{title}]({issue_url}) in [{repository_label}]({repository_url})"

    if event_type == "ReleaseEvent":
        release = payload.get("release", {})
        name = escape_markdown(release.get("name") or release.get("tag_name") or "a release")
        release_url = release.get("html_url", repository_url)
        return f"{prefix}published [{name}]({release_url}) for [{repository_label}]({repository_url})"

    if event_type == "WatchEvent":
        return f"{prefix}starred [{repository_label}]({repository_url})"

    if event_type == "ForkEvent":
        return f"{prefix}forked [{repository_label}]({repository_url})"

    if event_type == "PublicEvent":
        return f"{prefix}open-sourced [{repository_label}]({repository_url})"

    return None


def main() -> None:
    readme_path = Path("README.md")
    readme = readme_path.read_text(encoding="utf-8")
    events = sorted(
        fetch_events(),
        key=lambda event: event.get("created_at", ""),
        reverse=True,
    )
    lines = []
    for event in events:
        line = format_event(event)
        if line and line not in lines:
            lines.append(line)
        if len(lines) == 5:
            break

    if not lines:
        lines = ["- No public activity in the latest window."]

    activity = "\n".join(lines)
    before, marker, after = readme.partition(START)
    if not marker:
        raise SystemExit("Activity start marker not found")
    current, marker, after_marker = after.partition(END)
    if not marker:
        raise SystemExit("Activity end marker not found")

    updated = before + START + "\n" + activity + "\n" + END + after_marker
    readme_path.write_text(updated, encoding="utf-8")


if __name__ == "__main__":
    main()
