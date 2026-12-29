#!/usr/bin/env python3
"""Generate a GitHub profile repo-radar SVG from public repositories."""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from xml.sax.saxutils import escape

USER = os.environ.get("GITHUB_USER", "HappyBiningu")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUT = Path(__file__).resolve().parents[1] / "assets" / "repo-radar.svg"

FEATURED = [
    "Real_Estate_Module-in-Odoo",
    "Virtual-Ecosystem-Simulator",
    "Rand-College-System",
    "PM",
    "protocol-explorer",
    "DecentralizedTradeFinance",
    "AfriRides",
    "Diabetes",
    "finserv",
    "OmadaConnectPro",
]

DISPLAY_NAMES = {
    "Real_Estate_Module-in-Odoo": "Odoo Real Estate",
    "Virtual-Ecosystem-Simulator": "Ecosystem Simulator",
    "Rand-College-System": "Rand College System",
    "protocol-explorer": "Protocol Explorer",
    "DecentralizedTradeFinance": "Trade Finance",
}


def api_get(url: str) -> object:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "HappyBiningu-repo-radar",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_repos() -> list[dict]:
    repos: list[dict] = []
    page = 1
    while True:
        chunk = api_get(
            f"https://api.github.com/users/{USER}/repos?per_page=100&page={page}&sort=updated"
        )
        if not isinstance(chunk, list) or not chunk:
            break
        repos.extend(chunk)
        if len(chunk) < 100:
            break
        page += 1
    return repos


def bar(x: int, y: int, width: int, height: int, fill: str) -> str:
    return f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="4" fill="{fill}"/>'


def generate_svg(repos: list[dict]) -> str:
    original = [r for r in repos if not r.get("fork")]
    forks = [r for r in repos if r.get("fork")]
    stars = sum(int(r.get("stargazers_count") or 0) for r in repos)
    languages = Counter(
        r.get("language") for r in original if r.get("language")
    )
    top_langs = languages.most_common(6)
    max_lang = top_langs[0][1] if top_langs else 1

    featured_repos = []
    by_name = {r["name"]: r for r in repos}
    for name in FEATURED:
        if name in by_name:
            featured_repos.append(by_name[name])
        if len(featured_repos) == 5:
            break

    featured_found = [name for name in FEATURED if name in by_name]
    generated = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    lang_colors = ["#22d3ee", "#38bdf8", "#818cf8", "#34d399", "#fbbf24", "#fb7185"]
    lang_rows = []
    for i, (lang, count) in enumerate(top_langs):
        y = 248 + i * 28
        width = int(180 * (count / max_lang))
        color = lang_colors[i % len(lang_colors)]
        label = "Jupyter" if lang == "Jupyter Notebook" else lang
        lang_rows.append(
            f'<text x="40" y="{y + 12}" fill="#cbd5e1" font-size="13" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">{escape(label)}</text>'
            f'{bar(190, y, max(width, 8), 16, color)}'
            f'<text x="{198 + max(width, 8)}" y="{y + 12}" fill="#94a3b8" font-size="12" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">{count}</text>'
        )

    featured_rows = []
    for i, repo in enumerate(featured_repos):
        y = 248 + i * 28
        lang = repo.get("language") or "Lab"
        updated = (repo.get("updated_at") or "")[:10]
        label = DISPLAY_NAMES.get(repo["name"], repo["name"])
        featured_rows.append(
            f'<text x="430" y="{y + 12}" fill="#e2e8f0" font-size="13" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">{escape(label[:22])}</text>'
            f'<text x="640" y="{y + 12}" fill="#67e8f9" font-size="12" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">{escape(str(lang)[:12])}</text>'
            f'<text x="748" y="{y + 12}" fill="#94a3b8" font-size="12" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">{escape(updated)}</text>'
        )

    featured_line = " · ".join(
        DISPLAY_NAMES.get(name, name) for name in featured_found[:4]
    ) if featured_found else "Public engineering work"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="840" height="460" viewBox="0 0 840 460" role="img" aria-label="Public repository radar for {escape(USER)}">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#020617"/>
      <stop offset="100%" stop-color="#0f172a"/>
    </linearGradient>
    <linearGradient id="accent" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#22d3ee"/>
      <stop offset="100%" stop-color="#818cf8"/>
    </linearGradient>
    <clipPath id="frame"><rect width="840" height="460" rx="18"/></clipPath>
  </defs>
  <style>
    .scan {{ animation: sweep 3.6s linear infinite; }}
    .pulse {{ animation: pulse 1.8s ease-in-out infinite; }}
    @keyframes sweep {{ from {{ transform: translateY(-30px); }} to {{ transform: translateY(470px); }} }}
    @keyframes pulse {{ 50% {{ opacity: .45; }} }}
  </style>
  <g clip-path="url(#frame)">
  <rect width="840" height="460" rx="18" fill="url(#bg)" stroke="#1e293b"/>
  <rect class="scan" x="0" y="0" width="840" height="26" fill="#22d3ee" opacity=".08"/>
  <rect x="0" y="0" width="840" height="6" rx="3" fill="url(#accent)"/>
  <circle class="pulse" cx="812" cy="28" r="5" fill="#4ade80"/>
  <text x="28" y="48" fill="#67e8f9" font-size="13" letter-spacing="3" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">PUBLIC REPO RADAR</text>
  <text x="28" y="82" fill="#f8fafc" font-size="26" font-family="ui-sans-serif, system-ui, sans-serif">Live signal from github.com/{escape(USER)}</text>
  <text x="28" y="108" fill="#94a3b8" font-size="13" font-family="ui-sans-serif, system-ui, sans-serif">Auto-refreshed from the GitHub API · {escape(generated)}</text>

  <g>
    <rect x="24" y="128" width="186" height="78" rx="12" fill="#0b1220" stroke="#1e293b"/>
    <text x="40" y="156" fill="#94a3b8" font-size="12" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">PUBLIC REPOS</text>
    <text x="40" y="186" fill="#f8fafc" font-size="28" font-family="ui-sans-serif, system-ui, sans-serif">{len(repos)}</text>

    <rect x="222" y="128" width="186" height="78" rx="12" fill="#0b1220" stroke="#1e293b"/>
    <text x="238" y="156" fill="#94a3b8" font-size="12" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">ORIGINAL WORK</text>
    <text x="238" y="186" fill="#f8fafc" font-size="28" font-family="ui-sans-serif, system-ui, sans-serif">{len(original)}</text>

    <rect x="420" y="128" width="186" height="78" rx="12" fill="#0b1220" stroke="#1e293b"/>
    <text x="436" y="156" fill="#94a3b8" font-size="12" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">FORKS / LABS</text>
    <text x="436" y="186" fill="#f8fafc" font-size="28" font-family="ui-sans-serif, system-ui, sans-serif">{len(forks)}</text>

    <rect x="618" y="128" width="198" height="78" rx="12" fill="#0b1220" stroke="#1e293b"/>
    <text x="634" y="156" fill="#94a3b8" font-size="12" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">STARS EARNED</text>
    <text x="634" y="186" fill="#f8fafc" font-size="28" font-family="ui-sans-serif, system-ui, sans-serif">{stars}</text>
  </g>

  <text x="40" y="232" fill="#67e8f9" font-size="12" letter-spacing="2" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">LANGUAGE MIX · ORIGINAL REPOS</text>
  <text x="430" y="232" fill="#67e8f9" font-size="12" letter-spacing="2" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">SELECTED SYSTEMS</text>
  {''.join(lang_rows)}
  {''.join(featured_rows)}

  <text x="28" y="430" fill="#64748b" font-size="12" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">FEATURED THREAD  {escape(featured_line)}</text>
  </g>
</svg>
'''


def main() -> None:
    try:
        repos = fetch_repos()
    except urllib.error.URLError as exc:
        raise SystemExit(f"Failed to fetch GitHub repos: {exc}") from exc
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(generate_svg(repos), encoding="utf-8")
    print(f"Wrote {OUT} from {len(repos)} repositories")


if __name__ == "__main__":
    main()
