#!/usr/bin/env python3
"""Render bespoke dual-mode (dark / light) SVGs for github.com/jetda-tech/.github."""

from __future__ import annotations

import re
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
EMBLEM_SVG = ASSETS / "emblem.svg"

FONT_SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', sans-serif"
FONT_MONO = "'JetBrains Mono', 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace"

THEMES = {
    "dark": {
        "bg_a": "#0B1222",
        "bg_b": "#111D36",
        "card_bg": "#0F192E",
        "card_bg_2": "#13203B",
        "tile_bg": "#172748",
        "well_bg": "#0A1120",
        "border": "#243A66",
        "border_soft": "#1D3056",
        "grid": "#4E74B8",
        "text": "#F3F7FF",
        "text_sub": "#C4D4EE",
        "text_muted": "#90A7CE",
        "brand": "#4E9BFF",
        "brand_2": "#7CAEFF",
        "accent": "#F29B4B",
        "pill_bg": "#18284A",
        "pill_border": "#2E4A80",
        "pill_text": "#D6E5FF",
        "badge_bg": "#2B2118",
        "badge_border": "#B87333",
        "badge_text": "#FFD2A3",
        "spec_op": "0.18",
        "shadow_col": "#000000",
        "shadow_op": "0.28",
        "orbit": "#5F83C4",
    },
    "light": {
        "bg_a": "#FAFBFD",
        "bg_b": "#F1F5FB",
        "card_bg": "#FAFBFD",
        "card_bg_2": "#F3F7FC",
        "tile_bg": "#EAF0F9",
        "well_bg": "#E9EFF8",
        "border": "#CFDCEB",
        "border_soft": "#DDE6F2",
        "grid": "#7E94B8",
        "text": "#10203E",
        "text_sub": "#31466B",
        "text_muted": "#516588",
        "brand": "#085EC4",
        "brand_2": "#2574D4",
        "accent": "#C8621A",
        "pill_bg": "#ECF2FA",
        "pill_border": "#CAD8EB",
        "pill_text": "#16305E",
        "badge_bg": "#FDF0E6",
        "badge_border": "#DF9B68",
        "badge_text": "#A64E10",
        "spec_op": "0.78",
        "shadow_col": "#0B2447",
        "shadow_op": "0.06",
        "orbit": "#6A86B5",
    },
}


def surface_defs(mode: str, t: dict[str, str]) -> str:
    grain = (
        '    <filter id="porcelainGrain" x="0%" y="0%" width="100%" height="100%">\n'
        '      <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" stitchTiles="stitch" result="n"/>\n'
        '      <feColorMatrix type="saturate" values="0" in="n" result="g"/>\n'
        '      <feComponentTransfer in="g"><feFuncA type="linear" slope="0.016"/></feComponentTransfer>\n'
        "    </filter>\n"
        if mode == "light"
        else ""
    )
    return (
        f'    <linearGradient id="topSpec" x1="0" y1="0" x2="1" y2="0">\n'
        f'      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>\n'
        f'      <stop offset="20%" stop-color="#FFFFFF" stop-opacity="{t["spec_op"]}"/>\n'
        f'      <stop offset="80%" stop-color="#FFFFFF" stop-opacity="{t["spec_op"]}"/>\n'
        f'      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>\n'
        f"    </linearGradient>\n"
        f'    <filter id="cardShadow" x="-2%" y="-4%" width="104%" height="114%">\n'
        f'      <feDropShadow dx="0" dy="2" stdDeviation="2.5" flood-color="{t["shadow_col"]}" flood-opacity="{t["shadow_op"]}"/>\n'
        f"    </filter>\n"
        f"{grain}"
    )


def estimate_mono_width(text: str, font_size: float) -> float:
    return sum((font_size * 1.05) if ord(ch) > 127 else (font_size * 0.605) for ch in text)


def pill_row(
    items: list[str],
    x0: float,
    y: float,
    t: dict[str, str],
    gap: float = 6.0,
    font_size: float = 9.6,
    pad: float = 14.0,
    max_right: float | None = None,
) -> str:
    out = []
    cx = x0
    for label in items:
        pw = round(estimate_mono_width(label, font_size) + pad, 1)
        out.append(
            f'<rect x="{cx}" y="{y}" width="{pw}" height="22" rx="6" '
            f'fill="{t["pill_bg"]}" stroke="{t["pill_border"]}" stroke-width="1"/>'
            f'<text x="{cx + pw / 2:.1f}" y="{y + 14.5}" text-anchor="middle" '
            f'font-family="{FONT_MONO}" font-size="{font_size}" font-weight="500" fill="{t["pill_text"]}">'
            f"{escape(label)}</text>"
        )
        cx = round(cx + pw + gap, 1)
    if max_right is not None and (cx - gap) > max_right:
        raise ValueError(f"pill_row overflow: right={cx - gap:.1f} > max_right={max_right}")
    return "\n    ".join(out)


def load_emblem_inner() -> str:
    raw = EMBLEM_SVG.read_text(encoding="utf-8")
    # Strip outer <svg ...> and </svg> and <title>...</title> so it nests cleanly as pure vector
    raw = re.sub(r"<title>.*?</title>", "", raw, flags=re.S)
    m = re.search(r"<svg[^>]*>(.*)</svg>", raw, flags=re.S)
    if not m:
        raise ValueError("Invalid emblem.svg")
    return m.group(1).strip()


def render_org_hero(mode: str, emblem_inner: str) -> str:
    t = THEMES[mode]
    grid_op = "0.07" if mode == "dark" else "0.06"
    aura_op = "0.22" if mode == "dark" else "0.09"

    grid_lines = []
    for gx in range(44, 880, 44):
        grid_lines.append(f'<line x1="{gx}" y1="0" x2="{gx}" y2="256" stroke="{t["grid"]}" stroke-opacity="{grid_op}" stroke-width="1"/>')
    for gy in range(36, 256, 44):
        grid_lines.append(f'<line x1="0" y1="{gy}" x2="880" y2="{gy}" stroke="{t["grid"]}" stroke-opacity="{grid_op}" stroke-width="1"/>')

    pills = pill_row(
        ["Guangzhou Jetda · Since 2003", "Alkaid / 摇光 Open Source", "www.gzjet.com"],
        36,
        208,
        t,
        gap=8.0,
        font_size=9.8,
        pad=15.0,
        max_right=610,
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="880" height="256" viewBox="0 0 880 256" role="img" aria-label="Jetda Tech — Open Engineering Foundations">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t["bg_a"]}"/>
      <stop offset="100%" stop-color="{t["bg_b"]}"/>
    </linearGradient>
    <radialGradient id="aura" cx="84%" cy="50%" r="45%">
      <stop offset="0%" stop-color="{t["brand"]}" stop-opacity="{aura_op}"/>
      <stop offset="58%" stop-color="{t["accent"]}" stop-opacity="0.04"/>
      <stop offset="100%" stop-color="{t["bg_b"]}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="ringGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t["brand"]}"/>
      <stop offset="68%" stop-color="{t["brand_2"]}"/>
      <stop offset="100%" stop-color="{t["accent"]}"/>
    </linearGradient>
    <clipPath id="cardClip"><rect x="2" y="2" width="876" height="248" rx="18"/></clipPath>
    <clipPath id="emblemClip"><circle cx="744" cy="126" r="74"/></clipPath>
{surface_defs(mode, t)}
  </defs>

  <style>
    @media (prefers-reduced-motion: no-preference) {{
      @keyframes spin {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}
      @keyframes pulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.38; }} }}
      .orbit {{ transform-origin: 744px 126px; animation: spin 72s linear infinite; }}
      .beacon {{ animation: pulse 2.8s ease-in-out infinite; }}
    }}
  </style>

  <g filter="url(#cardShadow)">
    <g clip-path="url(#cardClip)">
      <rect x="2" y="2" width="876" height="248" fill="url(#bg)"/>
      <rect x="2" y="2" width="876" height="248" fill="url(#aura)"/>
      {('<rect x="2" y="2" width="876" height="248" filter="url(#porcelainGrain)"/>' if mode == 'light' else '')}
      {"".join(grid_lines)}

      <!-- Eyebrow -->
      <circle cx="42" cy="39" r="3.8" fill="{t["brand"]}" class="beacon"/>
      <circle cx="42" cy="39" r="7.5" fill="{t["brand"]}" opacity="0.18"/>
      <text x="56" y="43" font-family="{FONT_MONO}" font-size="10.6" font-weight="600" letter-spacing="1.5" fill="{t["text_muted"]}">JETDA TECH · GUANGZHOU, CHINA · EST. 2003</text>

      <!-- Display Header -->
      <text x="36" y="96" font-family="{FONT_SANS}" font-size="38" font-weight="800" letter-spacing="-0.8" fill="{t["text"]}">Jetda Tech</text>
      <text x="242" y="94" font-family="{FONT_SANS}" font-size="18" font-weight="600" fill="{t["brand"]}">· 济达技术</text>

      <!-- Tagline + Description -->
      <text x="36" y="130" font-family="{FONT_SANS}" font-size="14.5" font-weight="600" fill="{t["text"]}">达己，亦达人。<tspan font-weight="400" fill="{t["text_sub"]}"> Open Engineering Foundations &amp; AI-Native Infrastructure.</tspan></text>
      <text x="36" y="158" font-family="{FONT_SANS}" font-size="13.2" fill="{t["text_sub"]}">Building business-agnostic L1 PaaS kernels and white-label design systems.</text>
      <text x="36" y="180" font-family="{FONT_SANS}" font-size="13.2" fill="{t["text_sub"]}">Preparing <tspan font-weight="700" fill="{t["text"]}">Alkaid (摇光底座)</tspan> &amp; <tspan font-weight="700" fill="{t["text"]}">Alkaid UI (摇光 UI)</tspan> for public release.</text>

      {pills}

      <!-- Official Round Emblem Medallion -->
      <g class="orbit">
        <circle cx="744" cy="126" r="94" fill="none" stroke="{t["orbit"]}" stroke-opacity="0.34" stroke-width="1.1" stroke-dasharray="6 8"/>
        <circle cx="744" cy="32" r="3" fill="{t["accent"]}"/>
        <circle cx="826" cy="173" r="2.5" fill="{t["brand"]}"/>
      </g>
      <circle cx="744" cy="126" r="82" fill="none" stroke="url(#ringGrad)" stroke-opacity="0.5" stroke-width="1.2" stroke-dasharray="24 12"/>
      <circle cx="744" cy="126" r="76" fill="#FFFFFF" stroke="url(#ringGrad)" stroke-width="2.2"/>
      <svg x="676" y="58" width="136" height="136" viewBox="124.5 64.0 2661.0 2661.0" fill="#0c55af">
        {emblem_inner}
      </svg>
    </g>

    <rect x="2" y="2" width="876" height="248" rx="18" fill="none" stroke="{t["border"]}" stroke-width="1.2"/>
    <line x1="20" y1="3" x2="860" y2="3" stroke="url(#topSpec)" stroke-width="1"/>
  </g>
</svg>
'''


def render_org_roadmap(mode: str) -> str:
    t = THEMES[mode]

    def stat_tiles(x0: float, y: float, items: list[tuple[str, str]]) -> str:
        out = []
        tw, gap = 126.0, 8.0
        for idx, (val, lbl) in enumerate(items):
            tx = round(x0 + idx * (tw + gap), 1)
            out.append(
                f'<rect x="{tx}" y="{y}" width="{tw}" height="46" rx="8" fill="{t["tile_bg"]}" stroke="{t["border_soft"]}" stroke-width="1"/>'
                f'<text x="{tx + tw / 2:.1f}" y="{y + 21}" text-anchor="middle" font-family="{FONT_MONO}" font-size="14.5" font-weight="700" style="font-variant-numeric:tabular-nums" fill="{t["text"]}">{escape(val)}</text>'
                f'<text x="{tx + tw / 2:.1f}" y="{y + 37}" text-anchor="middle" font-family="{FONT_SANS}" font-size="10" fill="{t["text_muted"]}">{escape(lbl)}</text>'
            )
        return "\n    ".join(out)

    left_stats = stat_tiles(22, 102, [("41 Modules", "Zero Cyclic Deps"), ("JDK 25", "Spring Boot 4.2"), ("SPI · Outbox", "ArchUnit Gated")])
    right_stats = stat_tiles(469, 102, [("377 + 59", "Desktop & Mobile"), ("4-Axis Core", "White-Label UI"), ("APCA / AA", "MCP & llms.txt")])

    left_pills = pill_row(["io.alkaid:* L1", "Modulith 2.2", "Flowable 8", "NATS", "PgVector"], 22, 162, t, gap=5.5, font_size=9.4, pad=13.0, max_right=414)
    right_pills = pill_row(["React 19", "Vite", "Brand Adapter", "Chrome 102", "60 Gates"], 469, 162, t, gap=5.5, font_size=9.4, pad=13.0, max_right=860)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="880" height="254" viewBox="0 0 880 254" role="img" aria-label="Jetda Tech Open-Source Infrastructure Roadmap">
  <defs>
    <linearGradient id="cbg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t["card_bg"]}"/>
      <stop offset="100%" stop-color="{t["card_bg_2"]}"/>
    </linearGradient>
    <linearGradient id="barL" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t["brand"]}"/>
      <stop offset="100%" stop-color="{t["brand_2"]}"/>
    </linearGradient>
    <linearGradient id="barR" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t["brand_2"]}"/>
      <stop offset="100%" stop-color="{t["accent"]}"/>
    </linearGradient>
    <clipPath id="clipL"><rect x="2" y="26" width="429" height="174" rx="16"/></clipPath>
    <clipPath id="clipR"><rect x="449" y="26" width="429" height="174" rx="16"/></clipPath>
{surface_defs(mode, t)}
  </defs>

  <text x="2" y="15" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" letter-spacing="1.6" fill="{t["text_muted"]}">OPEN-SOURCE INITIATIVES · CLEAN-ROOM PUBLIC RELEASE TRACK</text>

  <!-- LEFT CARD: ALKAID -->
  <g filter="url(#cardShadow)">
    <g clip-path="url(#clipL)">
      <rect x="2" y="26" width="429" height="174" fill="url(#cbg)"/>
      {('<rect x="2" y="26" width="429" height="174" filter="url(#porcelainGrain)"/>' if mode == 'light' else '')}
    </g>
    <rect x="2" y="26" width="429" height="174" rx="16" fill="none" stroke="{t["border"]}" stroke-width="1.2"/>
    <line x1="18" y1="27" x2="414" y2="27" stroke="url(#topSpec)" stroke-width="1"/>
    <rect x="22" y="26" width="88" height="3" rx="1.5" fill="url(#barL)"/>

    <text x="22" y="60" font-family="{FONT_SANS}" font-size="20" font-weight="800" fill="{t["text"]}">Alkaid</text>
    <text x="93" y="59" font-family="{FONT_SANS}" font-size="13.5" font-weight="600" fill="{t["text_muted"]}">· 摇光底座</text>
    <rect x="285" y="42" width="128" height="22" rx="11" fill="{t["badge_bg"]}" stroke="{t["badge_border"]}" stroke-width="1"/>
    <text x="349" y="56.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.8" font-weight="700" letter-spacing="0.4" fill="{t["badge_text"]}">PREPARING RELEASE</text>

    <text x="22" y="84" font-family="{FONT_SANS}" font-size="12.4" fill="{t["text_sub"]}">Business-agnostic L1 PaaS kernel &amp; AIOS execution control plane</text>
    {left_stats}
    {left_pills}
  </g>

  <!-- RIGHT CARD: ALKAID UI -->
  <g filter="url(#cardShadow)">
    <g clip-path="url(#clipR)">
      <rect x="449" y="26" width="429" height="174" fill="url(#cbg)"/>
      {('<rect x="449" y="26" width="429" height="174" filter="url(#porcelainGrain)"/>' if mode == 'light' else '')}
    </g>
    <rect x="449" y="26" width="429" height="174" rx="16" fill="none" stroke="{t["border"]}" stroke-width="1.2"/>
    <line x1="466" y1="27" x2="862" y2="27" stroke="url(#topSpec)" stroke-width="1"/>
    <rect x="469" y="26" width="88" height="3" rx="1.5" fill="url(#barR)"/>

    <text x="469" y="60" font-family="{FONT_SANS}" font-size="20" font-weight="800" fill="{t["text"]}">Alkaid UI</text>
    <text x="566" y="59" font-family="{FONT_SANS}" font-size="13.5" font-weight="600" fill="{t["text_muted"]}">· 摇光 UI</text>
    <rect x="732" y="42" width="128" height="22" rx="11" fill="{t["badge_bg"]}" stroke="{t["badge_border"]}" stroke-width="1"/>
    <text x="796" y="56.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.8" font-weight="700" letter-spacing="0.4" fill="{t["badge_text"]}">PREPARING RELEASE</text>

    <text x="469" y="84" font-family="{FONT_SANS}" font-size="12.4" fill="{t["text_sub"]}">Pure white-label design system &amp; 4-axis Brand Adapter architecture</text>
    {right_stats}
    {right_pills}
  </g>

  <!-- Bottom Governance Strip -->
  <rect x="2" y="212" width="876" height="36" rx="10" fill="{t["well_bg"]}" stroke="{t["border_soft"]}" stroke-width="1"/>
  <text x="440" y="234" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.2" fill="{t["text_sub"]}">
    <tspan fill="{t["brand"]}" font-weight="700">PRINCIPLES</tspan>
    <tspan fill="{t["text_muted"]}">  ·  </tspan>Zero Business Lock-In
    <tspan fill="{t["text_muted"]}">  ·  </tspan>Physical Boundary &amp; Compatibility Gates
    <tspan fill="{t["text_muted"]}">  ·  </tspan>Clean-Room Public Releases
  </text>
</svg>
'''


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    emblem_inner = load_emblem_inner()
    for mode in ("dark", "light"):
        (ASSETS / f"org-hero-{mode}.svg").write_text(render_org_hero(mode, emblem_inner), encoding="utf-8")
        (ASSETS / f"org-roadmap-{mode}.svg").write_text(render_org_roadmap(mode), encoding="utf-8")
    print("Rendered pure-vector jetda-tech org profile assets (dark & light).")


if __name__ == "__main__":
    main()
