#!/usr/bin/env python3
"""Generate a Kali-themed GitHub profile repo-radar SVG from public repositories."""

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


def generate_svg(repos: list[dict]) -> str:
    original = [r for r in repos if not r.get("fork")]
    forks = [r for r in repos if r.get("fork")]
    stars = sum(int(r.get("stargazers_count") or 0) for r in repos)
    languages = Counter(r.get("language") for r in original if r.get("language"))
    top_langs = languages.most_common(6)
    max_lang = top_langs[0][1] if top_langs else 1

    featured_repos = []
    by_name = {r["name"]: r for r in repos}
    for name in FEATURED:
        if name in by_name:
            featured_repos.append(by_name[name])
        if len(featured_repos) == 5:
            break

    generated = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lang_colors = ["#2777ff", "#6ea8ff", "#3dd68c", "#f5c542", "#c084fc", "#fb7185"]

    lang_rows = []
    for i, (lang, count) in enumerate(top_langs):
        y = 268 + i * 28
        width = int(168 * (count / max_lang))
        color = lang_colors[i % len(lang_colors)]
        label = "Jupyter" if lang == "Jupyter Notebook" else lang
        lang_rows.append(
            f'<text x="196" y="{y + 12}" fill="#d7deea" font-size="13" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">{escape(label)}</text>'
            f'<rect x="300" y="{y}" width="168" height="14" rx="4" fill="#1a2230"/>'
            f'<rect x="300" y="{y}" width="{max(width, 8)}" height="14" rx="4" fill="{color}">'
            f'<animate attributeName="width" from="0" to="{max(width, 8)}" dur="1.1s" begin="{0.15 * i:.2f}s" fill="freeze"/>'
            f"</rect>"
            f'<text x="{308 + max(width, 8)}" y="{y + 12}" fill="#8b95a8" font-size="12" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">{count}</text>'
        )

    featured_rows = []
    for i, repo in enumerate(featured_repos):
        y = 268 + i * 28
        lang = repo.get("language") or "Lab"
        updated = (repo.get("updated_at") or "")[:10]
        label = DISPLAY_NAMES.get(repo["name"], repo["name"])
        featured_rows.append(
            f'<text x="500" y="{y + 12}" fill="#e8eefc" font-size="13" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">{escape(label[:20])}</text>'
            f'<text x="660" y="{y + 12}" fill="#6ea8ff" font-size="12" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">{escape(str(lang)[:12])}</text>'
            f'<text x="748" y="{y + 12}" fill="#8b95a8" font-size="12" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">{escape(updated)}</text>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="840" height="480" viewBox="0 0 840 480" role="img" aria-label="Kali-themed public repository radar for {escape(USER)}">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0a0c10"/>
      <stop offset="100%" stop-color="#121a2b"/>
    </linearGradient>
    <linearGradient id="accent" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#2777ff"/>
      <stop offset="100%" stop-color="#6ea8ff"/>
    </linearGradient>
    <radialGradient id="radar" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#121a2b"/>
      <stop offset="100%" stop-color="#0a0c10"/>
    </radialGradient>
    <clipPath id="frame"><rect width="840" height="480" rx="16"/></clipPath>
  </defs>
  <style>
    .scan {{ animation: sweep 3.6s linear infinite; }}
    .pulse {{ animation: pulse 1.8s ease-in-out infinite; }}
    .spin {{ transform-origin: 92px 168px; animation: spin 3.4s linear infinite; }}
    @keyframes sweep {{ from {{ transform: translateY(-30px); }} to {{ transform: translateY(490px); }} }}
    @keyframes pulse {{ 50% {{ opacity: .4; }} }}
    @keyframes spin {{ to {{ transform: rotate(360deg); }} }}
  </style>
  <g clip-path="url(#frame)">
  <rect width="840" height="480" rx="16" fill="url(#bg)" stroke="#243044"/>
  <rect class="scan" x="0" y="0" width="840" height="26" fill="#2777ff" opacity=".08"/>
  <rect x="0" y="0" width="840" height="5" fill="url(#accent)"/>
  <circle class="pulse" cx="812" cy="28" r="5" fill="#2777ff"/>
  <text x="28" y="42" fill="#6ea8ff" font-size="12" letter-spacing="2" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">REPO RADAR  ·  KALI VIEW</text>
  <text x="28" y="74" fill="#f8fafc" font-size="24" font-family="ui-sans-serif, system-ui, sans-serif">Live signal from github.com/{escape(USER)}</text>
  <text x="28" y="98" fill="#8b95a8" font-size="12" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">Auto-refreshed from the GitHub API · {escape(generated)}</text>

  <circle cx="92" cy="168" r="52" fill="url(#radar)" stroke="#2777ff"/>
  <circle cx="92" cy="168" r="34" fill="none" stroke="#243044"/>
  <circle cx="92" cy="168" r="16" fill="none" stroke="#243044"/>
  <g class="spin">
    <path d="M92 168 L92 118 A50 50 0 0 1 136 190 Z" fill="#2777ff" opacity=".2"/>
    <line x1="92" y1="168" x2="92" y2="118" stroke="#6ea8ff" stroke-width="2"/>
  </g>
  <circle class="pulse" cx="110" cy="150" r="3" fill="#f5c542"/>

  <g>
    <rect x="168" y="124" width="150" height="88" rx="12" fill="#0d1118" stroke="#243044"/>
    <text x="184" y="152" fill="#8b95a8" font-size="11" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">PUBLIC REPOS</text>
    <text x="184" y="186" fill="#f8fafc" font-size="28" font-family="ui-sans-serif, system-ui, sans-serif">{len(repos)}</text>

    <rect x="330" y="124" width="150" height="88" rx="12" fill="#0d1118" stroke="#243044"/>
    <text x="346" y="152" fill="#8b95a8" font-size="11" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">ORIGINAL WORK</text>
    <text x="346" y="186" fill="#f8fafc" font-size="28" font-family="ui-sans-serif, system-ui, sans-serif">{len(original)}</text>

    <rect x="492" y="124" width="150" height="88" rx="12" fill="#0d1118" stroke="#243044"/>
    <text x="508" y="152" fill="#8b95a8" font-size="11" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">FORKS / LABS</text>
    <text x="508" y="186" fill="#f8fafc" font-size="28" font-family="ui-sans-serif, system-ui, sans-serif">{len(forks)}</text>

    <rect x="654" y="124" width="162" height="88" rx="12" fill="#0d1118" stroke="#243044"/>
    <text x="670" y="152" fill="#8b95a8" font-size="11" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">STARS EARNED</text>
    <text x="670" y="186" fill="#f8fafc" font-size="28" font-family="ui-sans-serif, system-ui, sans-serif">{stars}</text>
  </g>

  <text x="196" y="248" fill="#6ea8ff" font-size="12" letter-spacing="2" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">LANGUAGE MIX</text>
  <text x="500" y="248" fill="#6ea8ff" font-size="12" letter-spacing="2" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">SELECTED SYSTEMS</text>
  {''.join(lang_rows)}
  {''.join(featured_rows)}

  <text x="28" y="456" fill="#8b95a8" font-size="12" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">┌──(tinotenda㉿kali)-[~/repos]  ·  watch mode</text>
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
