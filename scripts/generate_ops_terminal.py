#!/usr/bin/env python3
"""Generate a Kali-style terminal SVG that types each command character by character."""

from __future__ import annotations

from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parents[1] / "assets" / "ops-terminal.svg"

WIDTH = 900
CHAR_W = 9.7
TYPE_SPEED = 0.038
PROMPT_COLOR = "#2777ff"
CMD_COLOR = "#e8eefc"
OUT_COLOR = "#9aa6bd"
OK_COLOR = "#3dd68c"
AMBER = "#f5c542"
PROMPT_TOP = "┌──(tinotenda㉿kali)-[~]"

SESSION = [
    {"cmd": "whoami", "out": [("tinotenda", OUT_COLOR)]},
    {
        "cmd": "cat ./profile.yml",
        "out": [
            ("role: Senior Software Engineer", OUT_COLOR),
            ("focus: cloud  security  data systems", OUT_COLOR),
            ("host: azure  nginx  github-actions", OUT_COLOR),
        ],
    },
    {"cmd": "uname -srm", "out": [("Linux 6.8.0 x86_64", OUT_COLOR)]},
    {"cmd": "systemctl is-active nginx", "out": [("active", OK_COLOR)]},
    {
        "cmd": "curl -sI https://localhost/health | head -n 1",
        "out": [("HTTP/2 200", OK_COLOR)],
    },
    {
        "cmd": "tail -n 2 /var/log/secure-delivery.log",
        "out": [
            ("auth=ok  deploy=green  anomaly=none", OUT_COLOR),
            ("watch mode enabled", AMBER),
        ],
    },
]


def typed_width(text: str) -> float:
    return max(len(text) * CHAR_W, 8)


def main() -> None:
    clips: list[str] = []
    body: list[str] = []
    y = 64
    t = 0.25
    line_id = 0

    def type_line(text: str, color: str) -> None:
        nonlocal y, t, line_id
        width = typed_width(text)
        dur = max(len(text) * TYPE_SPEED, 0.28)
        clip_id = f"type{line_id}"
        clips.append(
            f'<clipPath id="{clip_id}">'
            f'<rect x="24" y="{y - 13}" width="0" height="18">'
            f'<animate attributeName="width" from="0" to="{width:.1f}" '
            f'begin="{t:.2f}s" dur="{dur:.2f}s" fill="freeze"/>'
            f"</rect></clipPath>"
        )
        body.append(
            f'<text clip-path="url(#{clip_id})" x="24" y="{y}" fill="{color}" '
            f'font-size="14" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">'
            f"{escape(text)}</text>"
        )
        t += dur + 0.08
        y += 20
        line_id += 1

    for step in SESSION:
        type_line(PROMPT_TOP, PROMPT_COLOR)
        type_line(f"└─$ {step['cmd']}", CMD_COLOR)
        t += 0.12
        for text, color in step["out"]:
            body.append(
                f'<text x="24" y="{y}" fill="{color}" font-size="14" opacity="0" '
                f'font-family="ui-monospace, SFMono-Regular, Menlo, monospace">{escape(text)}'
                f'<animate attributeName="opacity" from="0" to="1" begin="{t:.2f}s" '
                f'dur="0.1s" fill="freeze"/></text>'
            )
            y += 18
            t += 0.14
        y += 8
        t += 0.18

    type_line(PROMPT_TOP, PROMPT_COLOR)
    idle = "└─$ "
    body.append(
        f'<text x="24" y="{y}" fill="{CMD_COLOR}" font-size="14" opacity="0" '
        f'font-family="ui-monospace, SFMono-Regular, Menlo, monospace">{escape(idle)}'
        f'<animate attributeName="opacity" from="0" to="1" begin="{t:.2f}s" '
        f'dur="0.08s" fill="freeze"/></text>'
    )
    cursor_x = 24 + typed_width(idle)
    cursor_y = y - 12
    height = y + 28

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" viewBox="0 0 {WIDTH} {height}" role="img" aria-label="Kali-style terminal typing a live operations session">
  <defs>
    <linearGradient id="term" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#12151c"/>
      <stop offset="100%" stop-color="#0a0c10"/>
    </linearGradient>
    <clipPath id="frame"><rect width="{WIDTH}" height="{height}" rx="14"/></clipPath>
    {''.join(clips)}
  </defs>
  <style>
    .blink {{ animation: blink 1s steps(1) infinite; }}
    .led {{ animation: pulse 1.4s ease-in-out infinite; }}
    @keyframes blink {{ 50% {{ opacity: 0; }} }}
    @keyframes pulse {{ 50% {{ opacity: .35; }} }}
  </style>
  <g clip-path="url(#frame)">
    <rect width="{WIDTH}" height="{height}" fill="url(#term)" stroke="#243044" rx="14"/>
    <rect width="{WIDTH}" height="34" fill="#0d1016"/>
    <circle cx="22" cy="17" r="6" fill="#ff5f57"/>
    <circle cx="42" cy="17" r="6" fill="#febc2e"/>
    <circle cx="62" cy="17" r="6" fill="#28c840"/>
    <text x="86" y="22" fill="#8b95a8" font-size="13" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">tinotenda@kali: ~ — live session</text>
    <circle class="led" cx="868" cy="17" r="5" fill="#2777ff"/>
    {''.join(body)}
    <rect x="{cursor_x:.1f}" y="{cursor_y}" width="8" height="15" fill="#2777ff" opacity="0">
      <animate attributeName="opacity" values="0;0;1;0;1" keyTimes="0;0.97;0.975;0.988;1" dur="{t + 2:.2f}s" repeatCount="indefinite"/>
    </rect>
  </g>
</svg>
'''
    OUT.write_text(svg, encoding="utf-8")
    print(f"Wrote {OUT} height={height} session={t:.1f}s")


if __name__ == "__main__":
    main()
