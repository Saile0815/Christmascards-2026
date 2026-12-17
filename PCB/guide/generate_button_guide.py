"""Generate clean, minimalist editable SVG and 300 DPI PNG button guides (DE & EN).

Outputs (in TreePuzzle_V1/guide/):
    - button_guide_de.svg / button_guide_de.png  (German)
    - button_guide_en.svg / button_guide_en.png  (English)

Edit the TEXTS dict below and re-run this script, OR open the generated .svg
files directly in Inkscape (all layers and <text> nodes remain fully editable).
"""

from __future__ import annotations

import base64
from html import escape
import io
from pathlib import Path
import shutil
import subprocess
import sys

import numpy as np
from PIL import Image

GUIDE_DIR = Path(__file__).resolve().parent
PCB_RENDER_PATH = GUIDE_DIR.parent / "renders" / "pcb_front.png"

# A5 landscape canvas in mm (matches an opened A6 Christmas card spread: 210 x 148 mm)
PAGE_W = 210.0
PAGE_H = 148.0

# PCB placement on the right side (984 x 1376 px aspect ratio)
PCB_H = 130.0
PCB_W = PCB_H * (984.0 / 1376.0)  # 92.97 mm
PCB_X = 113.0
PCB_Y = 12.0

# Measured tactile-switch row centers and left PCB contour edge (fraction of pcb_front.png)
ROW_ANCHORS = (
    (0.1725, 0.314),  # Row 0: MODE            -> y = 34.4 mm
    (0.3572, 0.237),  # Row 1: BRI - / BRI +   -> y = 58.4 mm
    (0.5447, 0.192),  # Row 2: LVL 1..3        -> y = 82.8 mm
    (0.7294, 0.091),  # Row 3: Animations      -> y = 106.8 mm
)

COLORS = {
    "bg": "#FFFFFF",
    "ink": "#1A1A1A",
    "secondary": "#555555",
    "muted": "#767676",
    "rule": "#DCDCDC",
    "header_rule": "#222222",
    "leader": "#B0B0B0",
    "key_bg": "#F6F6F6",
    "key_border": "#333333",
}

FONT_SANS = "'Segoe UI', Calibri, Arial, sans-serif"
FONT_MONO = "Consolas, 'Courier New', monospace"

# Editable localized content (DE and EN)
TEXTS = {
    "de": {
        "title": "TreePuzzle",
        "subtitle": "Tastenübersicht",
        "goal_title": "Spielziel:",
        "goal_line1": "Alle 10 LEDs grün leuchten lassen. Jede Taste schaltet sich selbst",
        "goal_line2": "und alle durch weiße Linien verbundenen LEDs um.",
        "hold_lbl": "Halten:",
        "tap_anim_lbl": "Kurz (Animation):",
        "row0": {
            "keys": ["MODE"],
            "hold": "Durch alle Animationen rotieren",
            "tap": "Nächster Effekt",
        },
        "row1": {
            "keys": ["BRI −", "BRI +"],
            "hold_items": [
                ("BRI −", "Dunkler"),
                ("BRI +", "Heller"),
            ],
        },
        "row2": {
            "keys": ["LVL 1", "LVL 2", "LVL 3"],
            "hold_items": [
                ("LVL 1", "Leicht"),
                ("LVL 2", "Schwer"),
                ("LVL 3", "Profi (max. 7 Züge)"),
            ],
            "tap_items": [
                ("LVL 1", "Langsamer"),
                ("LVL 2", "Farbe"),
                ("LVL 3", "Schneller"),
            ],
        },
        "row3": {
            "keys": ["PULSE", "CASCADE", "SPARKLE", "RADAR"],
            "hold_head": "Animationen (zufällig):",
            "groups": [
                ("PULSE", "Pulse · Rainbow · Ripple"),
                ("CASCADE", "Cascade · Fill · Gravity"),
                ("SPARKLE", "Sparkle · Twinkle"),
                ("RADAR", "Ring · Sweep · Windmill"),
            ],
        },
        "footer_hold": "Halten ≈ 1,2 s",
        "footer_power": "USB-C 5 V",
    },
    "en": {
        "title": "TreePuzzle",
        "subtitle": "Button Guide",
        "goal_title": "Game Goal:",
        "goal_line1": "Turn all 10 LEDs green. Pressing any button toggles itself",
        "goal_line2": "and every LED connected by white lines.",
        "hold_lbl": "Hold:",
        "tap_anim_lbl": "Tap (Animation):",
        "row0": {
            "keys": ["MODE"],
            "hold": "Cycle through all animations",
            "tap": "Next effect",
        },
        "row1": {
            "keys": ["BRI −", "BRI +"],
            "hold_items": [
                ("BRI −", "Dimmer"),
                ("BRI +", "Brighter"),
            ],
        },
        "row2": {
            "keys": ["LVL 1", "LVL 2", "LVL 3"],
            "hold_items": [
                ("LVL 1", "Easy"),
                ("LVL 2", "Hard"),
                ("LVL 3", "Expert (7-move limit)"),
            ],
            "tap_items": [
                ("LVL 1", "Slower"),
                ("LVL 2", "Color"),
                ("LVL 3", "Faster"),
            ],
        },
        "row3": {
            "keys": ["PULSE", "CASCADE", "SPARKLE", "RADAR"],
            "hold_head": "Animations (random):",
            "groups": [
                ("PULSE", "Pulse · Rainbow · Ripple"),
                ("CASCADE", "Cascade · Fill · Gravity"),
                ("SPARKLE", "Sparkle · Twinkle"),
                ("RADAR", "Ring · Sweep · Windmill"),
            ],
        },
        "footer_hold": "Hold ≈ 1.2 s",
        "footer_power": "USB-C 5 V",
    },
}


def load_pcb_no_shadow_data_uri(path: Path) -> str:
    """Strip the semi-transparent gray drop shadow from pcb_front.png and encode as data URI."""
    im = Image.open(path).convert("RGBA")
    arr = np.array(im, dtype=np.float32)
    alpha = arr[:, :, 3]
    clean_alpha = np.clip((alpha - 155.0) * (255.0 / (250.0 - 155.0)), 0.0, 255.0)
    arr[clean_alpha <= 0.5, :3] = 255.0
    arr[:, :, 3] = clean_alpha
    out = Image.fromarray(arr.astype(np.uint8), mode="RGBA")
    buf = io.BytesIO()
    out.save(buf, format="PNG", optimize=True)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/png;base64,{b64}"


def _svg_key(x: float, cy: float, label: str, *, h: float = 4.5, font_size: float = 2.5) -> tuple[str, float]:
    """Minimal PCB-silkscreen-style outlined key box centered vertically at cy."""
    w = max(9.4, len(label) * (font_size * 0.64) + 3.4)
    y = cy - h / 2.0
    svg = (
        f'<g class="keycap">'
        f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="0.7" '
        f'fill="{COLORS["key_bg"]}" stroke="{COLORS["key_border"]}" stroke-width="0.32"/>'
        f'<text x="{x + w / 2:.2f}" y="{y + h * 0.72:.2f}" text-anchor="middle" '
        f'font-family="{FONT_MONO}" font-size="{font_size:.2f}" '
        f'font-weight="700" fill="{COLORS["ink"]}">{escape(label)}</text>'
        f'</g>'
    )
    return svg, w


def _render_key_row_and_leader(
    idx: int,
    left_x: float,
    keys: list[str],
    y_frac: float,
    left_frac: float,
) -> tuple[float, list[str], str]:
    """Place a row's keycaps centered at the exact PCB button-row Y and draw one continuous line to the tree."""
    row_y = PCB_Y + PCB_H * y_frac
    anchor_x = PCB_X + PCB_W * left_frac - 1.8

    kx = left_x
    key_svgs = []
    for label in keys:
        k_svg, kw = _svg_key(kx, row_y, label)
        key_svgs.append(k_svg)
        kx += kw + 1.8

    line_start_x = kx + 1.0
    leader_svg = (
        f'<g id="leader-row-{idx}">'
        f'<line x1="{line_start_x:.2f}" y1="{row_y:.2f}" x2="{anchor_x:.2f}" y2="{row_y:.2f}" '
        f'stroke="{COLORS["leader"]}" stroke-width="0.32"/>'
        f'<circle cx="{anchor_x:.2f}" cy="{row_y:.2f}" r="0.8" fill="{COLORS["leader"]}"/>'
        f'</g>'
    )
    return row_y, key_svgs, leader_svg


def build_svg(lang: str, pcb_data_uri: str) -> str:
    t = TEXTS[lang]

    left_x = 9.0
    right_x = 109.5
    val_x = left_x + 12.6

    bg_parts = [
        f'<rect x="0" y="0" width="{PAGE_W}" height="{PAGE_H}" fill="{COLORS["bg"]}"/>',
    ]

    pcb_parts = [
        f'<image x="{PCB_X:.2f}" y="{PCB_Y:.2f}" width="{PCB_W:.2f}" height="{PCB_H:.2f}" '
        f'preserveAspectRatio="xMidYMid meet" href="{pcb_data_uri}"/>',
    ]

    graphic_parts = []
    leader_parts = []
    text_parts = []

    # ---- Header + Game Goal (top) ----
    text_parts.append(
        f'<g id="header-text" font-family="{FONT_SANS}">'
        f'<text x="{left_x:.2f}" y="11.5" font-size="6.0" font-weight="700" fill="{COLORS["ink"]}">'
        f'{escape(t["title"])}</text>'
        f'<text x="{left_x + 33.5:.2f}" y="11.5" font-size="3.2" fill="{COLORS["muted"]}">'
        f'{escape(t["subtitle"])}</text>'
        f'</g>'
    )
    graphic_parts.append(
        f'<line x1="{left_x:.2f}" y1="14.5" x2="{right_x:.2f}" y2="14.5" '
        f'stroke="{COLORS["header_rule"]}" stroke-width="0.45"/>'
    )
    text_parts.append(
        f'<g id="goal-text" font-family="{FONT_SANS}" font-size="2.78">'
        f'<text x="{left_x:.2f}" y="19.6" fill="{COLORS["ink"]}">'
        f'<tspan font-weight="700">{escape(t["goal_title"])}</tspan> {escape(t["goal_line1"])}</text>'
        f'<text x="{left_x:.2f}" y="23.6" fill="{COLORS["secondary"]}">{escape(t["goal_line2"])}</text>'
        f'</g>'
    )
    graphic_parts.append(
        f'<line x1="{left_x:.2f}" y1="27.2" x2="{right_x:.2f}" y2="27.2" '
        f'stroke="{COLORS["rule"]}" stroke-width="0.30"/>'
    )

    # ---- Row 0: MODE ----
    y0, k0, l0 = _render_key_row_and_leader(0, left_x, t["row0"]["keys"], *ROW_ANCHORS[0])
    graphic_parts.extend(k0)
    leader_parts.append(l0)
    text_parts.append(
        f'<g id="row0-text" font-family="{FONT_SANS}" font-size="2.8">'
        f'<text x="{left_x:.2f}" y="{y0 + 7.5:.2f}" font-weight="700" fill="{COLORS["ink"]}">{escape(t["hold_lbl"])}</text>'
        f'<text x="{val_x:.2f}" y="{y0 + 7.5:.2f}" fill="{COLORS["ink"]}">{escape(t["row0"]["hold"])}</text>'
        f'<text x="{left_x:.2f}" y="{y0 + 12.6:.2f}" font-weight="600" fill="{COLORS["secondary"]}">{escape(t["tap_anim_lbl"])}</text>'
        f'<text x="{left_x + 25.5:.2f}" y="{y0 + 12.6:.2f}" fill="{COLORS["secondary"]}">{escape(t["row0"]["tap"])}</text>'
        f'</g>'
    )

    # ---- Row 1: BRI - / BRI + ----
    y1, k1, l1 = _render_key_row_and_leader(1, left_x, t["row1"]["keys"], *ROW_ANCHORS[1])
    graphic_parts.extend(k1)
    leader_parts.append(l1)
    bri_spans = "   ·   ".join(
        f'<tspan font-family="{FONT_MONO}" font-weight="700">{escape(kl)}</tspan> {escape(desc)}'
        for kl, desc in t["row1"]["hold_items"]
    )
    text_parts.append(
        f'<g id="row1-text" font-family="{FONT_SANS}" font-size="2.8">'
        f'<text x="{left_x:.2f}" y="{y1 + 7.8:.2f}" font-weight="700" fill="{COLORS["ink"]}">{escape(t["hold_lbl"])}</text>'
        f'<text x="{val_x:.2f}" y="{y1 + 7.8:.2f}" fill="{COLORS["ink"]}">{bri_spans}</text>'
        f'</g>'
    )

    # ---- Row 2: LVL 1 / LVL 2 / LVL 3 ----
    y2, k2, l2 = _render_key_row_and_leader(2, left_x, t["row2"]["keys"], *ROW_ANCHORS[2])
    graphic_parts.extend(k2)
    leader_parts.append(l2)

    hold_spans = "   ·   ".join(
        f'<tspan font-family="{FONT_MONO}" font-weight="700">{escape(kl)}</tspan> {escape(desc)}'
        for kl, desc in t["row2"]["hold_items"]
    )
    tap_spans = "   ·   ".join(
        f'<tspan font-family="{FONT_MONO}" font-weight="700" fill="{COLORS["ink"]}">{escape(kl)}</tspan> {escape(desc)}'
        for kl, desc in t["row2"]["tap_items"]
    )
    text_parts.append(
        f'<g id="row2-text" font-family="{FONT_SANS}" font-size="2.78">'
        f'<text x="{left_x:.2f}" y="{y2 + 7.5:.2f}" font-weight="700" fill="{COLORS["ink"]}">{escape(t["hold_lbl"])}</text>'
        f'<text x="{val_x:.2f}" y="{y2 + 7.5:.2f}" fill="{COLORS["ink"]}">{hold_spans}</text>'
        f'<text x="{left_x:.2f}" y="{y2 + 12.6:.2f}" font-weight="600" fill="{COLORS["secondary"]}">{escape(t["tap_anim_lbl"])}</text>'
        f'<text x="{left_x + 25.5:.2f}" y="{y2 + 12.6:.2f}" fill="{COLORS["secondary"]}">{tap_spans}</text>'
        f'</g>'
    )

    # ---- Row 3: PULSE / CASCADE / SPARKLE / RADAR ----
    y3, k3, l3 = _render_key_row_and_leader(3, left_x, t["row3"]["keys"], *ROW_ANCHORS[3])
    graphic_parts.extend(k3)
    leader_parts.append(l3)

    grid_pos = (
        (left_x, y3 + 12.2),
        (left_x + 49.5, y3 + 12.2),
        (left_x, y3 + 17.0),
        (left_x + 49.5, y3 + 17.0),
    )
    r3_lines = [
        f'<text x="{left_x:.2f}" y="{y3 + 7.3:.2f}" font-weight="700" fill="{COLORS["ink"]}">'
        f'{escape(t["hold_lbl"])} {escape(t["row3"]["hold_head"])}</text>',
    ]
    for (gx, gy), (grp, effects) in zip(grid_pos, t["row3"]["groups"]):
        r3_lines.append(
            f'<text x="{gx:.2f}" y="{gy:.2f}" font-size="2.68" fill="{COLORS["secondary"]}">'
            f'<tspan font-family="{FONT_MONO}" font-weight="700" fill="{COLORS["ink"]}">{escape(grp)}:</tspan>'
            f' {escape(effects)}</text>'
        )
    text_parts.append(
        f'<g id="row3-text" font-family="{FONT_SANS}" font-size="2.78">' + "".join(r3_lines) + '</g>'
    )

    # ---- Footer: Hold duration & Power (bottom) ----
    footer_rule_y = 132.5
    fy = 138.0
    graphic_parts.append(
        f'<line x1="{left_x:.2f}" y1="{footer_rule_y:.2f}" x2="{right_x:.2f}" y2="{footer_rule_y:.2f}" '
        f'stroke="{COLORS["rule"]}" stroke-width="0.30"/>'
    )
    text_parts.append(
        f'<g id="footer-text" font-family="{FONT_SANS}">'
        f'<text x="{left_x:.2f}" y="{fy:.2f}" font-size="2.8" font-weight="600" fill="{COLORS["secondary"]}">'
        f'{escape(t["footer_hold"])}</text>'
        f'<text x="{right_x:.2f}" y="{fy:.2f}" text-anchor="end" font-family="{FONT_MONO}" '
        f'font-size="2.65" font-weight="700" fill="{COLORS["secondary"]}">{escape(t["footer_power"])}</text>'
        f'</g>'
    )

    return "\n".join([
        '<?xml version="1.0" encoding="UTF-8" standalone="no"?>',
        '<svg xmlns="http://www.w3.org/2000/svg"',
        '     xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape"',
        '     xmlns:sodipodi="http://sodipodi.sourceforge.net/DTD/sodipodi-0.dtd"',
        f'     width="{PAGE_W}mm" height="{PAGE_H}mm" viewBox="0 0 {PAGE_W} {PAGE_H}">',
        '  <sodipodi:namedview inkscape:document-units="mm" pagecolor="#FFFFFF" bordercolor="#666666"/>',
        '  <g id="layer-background" inkscape:groupmode="layer" inkscape:label="Background">',
        *[f"    {p}" for p in bg_parts],
        '  </g>',
        '  <g id="layer-pcb" inkscape:groupmode="layer" inkscape:label="PCB Render">',
        *[f"    {p}" for p in pcb_parts],
        '  </g>',
        '  <g id="layer-leaders" inkscape:groupmode="layer" inkscape:label="Leader Lines">',
        *[f"    {p}" for p in leader_parts],
        '  </g>',
        '  <g id="layer-graphics" inkscape:groupmode="layer" inkscape:label="Lines &amp; Keys">',
        *[f"    {p}" for p in graphic_parts],
        '  </g>',
        '  <g id="layer-text" inkscape:groupmode="layer" inkscape:label="Text (Editable)">',
        *[f"    {p}" for p in text_parts],
        '  </g>',
        '</svg>',
        "",
    ])


def find_inkscape() -> str | None:
    found = shutil.which("inkscape")
    if found:
        return found
    candidate = Path(r"C:\Program Files\Inkscape\bin\inkscape.exe")
    return str(candidate) if candidate.is_file() else None


def main() -> int:
    if not PCB_RENDER_PATH.is_file():
        print(f"ERROR: PCB render not found at {PCB_RENDER_PATH}", file=sys.stderr)
        return 1

    pcb_uri = load_pcb_no_shadow_data_uri(PCB_RENDER_PATH)

    inkscape = find_inkscape()
    for lang in ("de", "en"):
        svg_path = GUIDE_DIR / f"button_guide_{lang}.svg"
        png_path = GUIDE_DIR / f"button_guide_{lang}.png"
        svg_path.write_text(build_svg(lang, pcb_uri), encoding="utf-8")
        print(f"Wrote {svg_path}")
        if inkscape:
            subprocess.run(
                [inkscape, str(svg_path), "--export-type=png", "--export-dpi=300", f"--export-filename={png_path}"],
                check=True,
            )
            print(f"Rendered {png_path}")
        else:
            print("WARNING: Inkscape not found; skipped PNG export.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
