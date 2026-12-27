"""Generate a self-hosted dark-theme GitHub Stats & Top Languages SVG card.

Uses only the Python standard library so no pip dependencies are needed in CI.
"""
from __future__ import annotations

import json
import os
import pathlib
import urllib.request
from collections import Counter

USERNAME = os.environ.get("GITHUB_USERNAME", "kunwaradityasingh-boy")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUTPUT = pathlib.Path("assets/stats-card.svg")

LANG_COLORS = {
    "Python": "#3572A5",
    "JavaScript": "#F1E05A",
    "TypeScript": "#3178C6",
    "HTML": "#E34C26",
    "CSS": "#663399",
    "C++": "#F34B7D",
    "Java": "#B07219",
    "Dockerfile": "#384D54",
    "Shell": "#89E051",
}


def fetch_json(url: str):
    headers = {
        "User-Agent": "profile-stats-generator",
        "Accept": "application/vnd.github+json",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> None:
    user = fetch_json(f"https://api.github.com/users/{USERNAME}")
    repos = fetch_json(
        f"https://api.github.com/users/{USERNAME}/repos?per_page=100&type=owner"
    )

    own_repos = [r for r in repos if not r.get("fork")]
    total_stars = sum(r.get("stargazers_count", 0) for r in own_repos)
    total_forks = sum(r.get("forks_count", 0) for r in own_repos)
    public_repos = user.get("public_repos", len(own_repos))
    followers = user.get("followers", 0)

    lang_counts = Counter(
        r["language"] for r in own_repos if r.get("language")
    )
    top_langs = lang_counts.most_common(5)
    total_lang_repos = sum(count for _, count in top_langs) or 1

    # Build stacked bar segments & legend
    bar_x, bar_w, bar_y, bar_h = 460, 340, 88, 12
    cursor = float(bar_x)
    segments = []
    legend = []
    for idx, (lang, count) in enumerate(top_langs):
        pct = count * 100.0 / total_lang_repos
        seg_w = bar_w * (count / total_lang_repos)
        color = LANG_COLORS.get(lang, "#35D6F2")
        segments.append(
            f'<rect x="{cursor:.1f}" y="{bar_y}" width="{seg_w:.1f}" '
            f'height="{bar_h}" fill="{color}"/>'
        )
        cursor += seg_w

        row_y = 124 + idx * 21
        legend.append(
            f'<circle cx="466" cy="{row_y - 4}" r="4.5" fill="{color}"/>'
            f'<text x="480" y="{row_y}" fill="#E6EDF5" font-size="13" '
            f'font-family="Segoe UI, Arial, sans-serif">{lang}</text>'
            f'<text x="800" y="{row_y}" text-anchor="end" fill="#8FA3B8" '
            f'font-size="12" font-family="Segoe UI, Arial, sans-serif">'
            f'{pct:.0f}% ({count})</text>'
        )

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="840" height="240" viewBox="0 0 840 240">
  <defs>
    <linearGradient id="cardBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#080B12"/>
      <stop offset="100%" stop-color="#101829"/>
    </linearGradient>
    <clipPath id="barClip">
      <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="6"/>
    </clipPath>
  </defs>

  <rect width="840" height="240" rx="14" fill="url(#cardBg)" stroke="#35D6F2" stroke-opacity="0.24" stroke-width="1"/>

  <!-- Left panel: GitHub Stats -->
  <text x="36" y="46" fill="#35D6F2" font-size="18" font-weight="700" font-family="Segoe UI, Arial, sans-serif">
    {USERNAME} — GitHub Snapshot
  </text>
  <line x1="36" y1="60" x2="400" y2="60" stroke="#35D6F2" stroke-opacity="0.22" stroke-width="1"/>

  <g font-family="Segoe UI, Arial, sans-serif">
    <text x="36" y="98" fill="#8FA3B8" font-size="14">Public Repositories</text>
    <text x="392" y="98" text-anchor="end" fill="#F4F7FC" font-size="16" font-weight="700">{public_repos}</text>

    <text x="36" y="132" fill="#8FA3B8" font-size="14">Total Stars</text>
    <text x="392" y="132" text-anchor="end" fill="#F4F7FC" font-size="16" font-weight="700">{total_stars}</text>

    <text x="36" y="166" fill="#8FA3B8" font-size="14">Total Forks</text>
    <text x="392" y="166" text-anchor="end" fill="#F4F7FC" font-size="16" font-weight="700">{total_forks}</text>

    <text x="36" y="200" fill="#8FA3B8" font-size="14">Followers</text>
    <text x="392" y="200" text-anchor="end" fill="#F4F7FC" font-size="16" font-weight="700">{followers}</text>
  </g>

  <!-- Divider -->
  <line x1="430" y1="32" x2="430" y2="210" stroke="#35D6F2" stroke-opacity="0.18" stroke-width="1"/>

  <!-- Right panel: Top Languages -->
  <text x="460" y="46" fill="#8275FF" font-size="18" font-weight="700" font-family="Segoe UI, Arial, sans-serif">
    Top Languages (by repos)
  </text>
  <line x1="460" y1="60" x2="800" y2="60" stroke="#8275FF" stroke-opacity="0.22" stroke-width="1"/>

  <g clip-path="url(#barClip)">
    {"".join(segments)}
  </g>

  {"".join(legend)}
</svg>
'''
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(svg, encoding="utf-8")
    print(f"Wrote {OUTPUT} ({len(svg)} bytes)")


if __name__ == "__main__":
    main()
