#!/usr/bin/env python3
"""Render the 3 December 2026 world-news front page (1024x1024 PNG).

Written fresh for news-image-20261203. Deterministic: no randomness,
no timestamps, no network. Run: python3 render.py  ->  entry.png
"""
import hashlib
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (253, 251, 245)
INK = (17, 17, 17)
MUTED = (85, 85, 85)
ACCENT = (139, 26, 26)
NAVY = (24, 38, 66)
GOLD = (212, 175, 55)
LIGHT = (238, 236, 228)
RULE = (120, 118, 110)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def text_w(f, s):
    b = f.getbbox(s)
    return b[2] - b[0]


def wrap_lines(f, text, width):
    """Greedy word wrap by measured width; returns list of lines."""
    lines, cur = [], ""
    for word in text.split():
        trial = word if not cur else cur + " " + word
        if text_w(f, trial) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_headline(text, box_w, max_lines, start, floor):
    """Largest serif-bold size in [floor, start] whose greedy wrap fits
    in max_lines; returns (font, lines). Raises if it cannot fit."""
    size = start
    while size >= floor:
        f = font(SERIF_B, size)
        lines = wrap_lines(f, text, box_w)
        if len(lines) <= max_lines:
            return f, lines
        size -= 2
    raise AssertionError(f"headline cannot fit: {text!r}")


def fit_single(text, box_w, start, floor, path=SANS_B):
    size = start
    while size >= floor:
        f = font(path, size)
        if text_w(f, text) <= box_w:
            return f
        size -= 1
    raise AssertionError(f"single line cannot fit: {text!r}")


def draw_lines(d, lines, f, x, y, fill, leading):
    for line in lines:
        d.text((x, y), line, font=f, fill=fill)
        y += leading
    return y


def draw_panel_lead(d, box):
    """Navy panel: stylised globe, radar arcs, interceptor streaks."""
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=NAVY)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2 - 10
    r = 118
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(150, 170, 205), width=3)
    d.ellipse([cx - r, cy - 42, cx + r, cy + 42], outline=(150, 170, 205), width=2)
    d.ellipse([cx - 52, cy - r, cx + 52, cy + r], outline=(150, 170, 205), width=2)
    d.line([cx - r, cy, cx + r, cy], fill=(150, 170, 205), width=2)
    for rr in (110, 130):
        d.arc([cx - rr, cy - rr, cx + rr, cy + rr], start=200, end=340,
              fill=GOLD, width=3)
    d.line([x0 + 30, y1 - 60, cx - 40, cy + 30], fill=GOLD, width=3)
    d.line([x1 - 30, y1 - 40, cx + 60, cy - 20], fill=(255, 255, 255), width=3)
    d.ellipse([cx - 46, cy + 24, cx - 34, cy + 36], fill=GOLD)
    d.ellipse([cx + 54, cy - 26, cx + 66, cy - 14], fill=(255, 255, 255))
    d.ellipse([x0 + 24, y1 - 66, x0 + 36, y1 - 54], fill=GOLD)
    d.ellipse([x1 - 36, y1 - 46, x1 - 24, y1 - 34], fill=(255, 255, 255))


def draw_panel_flags(d, box):
    """Two overlapping circles: China red, North Korea blue, small stars.
    Scaled to fit the box height."""
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(232, 230, 222))
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    r = max(10, (y1 - y0) // 2 - 4)
    dx = r + r // 2
    d.ellipse([cx - dx - r, cy - r, cx - dx + r, cy + r], fill=(178, 34, 34))
    d.ellipse([cx + dx - r, cy - r, cx + dx + r, cy + r], fill=(36, 68, 140))
    star = max(10, r // 2)
    sf = font(SANS_B, star)
    d.text((cx - dx - star // 2, cy - star // 2 - 4), "*",
           font=sf, fill=(255, 215, 0))
    d.text((cx + dx - star // 2, cy - star // 2 - 4), "*",
           font=sf, fill=(255, 255, 255))


def draw_panel_dome(d, box):
    """Low wide capitol dome, drawn to fit inside the box (no flag: the
    short panel has no room for one)."""
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(226, 232, 238))
    cx = (x0 + x1) // 2
    h = y1 - y0
    base = y1 - 3
    col_h = max(8, int(h * 0.30))
    arch_h = max(12, int(h * 0.55))
    half = 110
    d.rectangle([cx - half, base - 3, cx + half, base], fill=(90, 100, 115))
    for i in range(7):
        px = cx - 96 + i * 32
        d.rectangle([px, base - 3 - col_h, px + 12, base - 3],
                    fill=(90, 100, 115))
    d.rectangle([cx - half, base - 3 - col_h - 5, cx + half,
                 base - 3 - col_h], fill=(90, 100, 115))
    top = base - 3 - col_h - 5
    d.pieslice([cx - 62, top - arch_h, cx + 62, top], start=180,
               end=360, fill=(120, 130, 148))


def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 36
    cw = W - 2 * mx  # 952

    # ---- masthead ----
    d.line([mx, 20, W - mx, 20], fill=INK, width=3)
    title = "THE WORLD TODAY"
    tf = fit_single(title, cw, 64, 56, SERIF_B)
    d.text(((W - text_w(tf, title)) // 2, 28), title, font=tf, fill=INK)
    d.line([mx, 104, W - mx, 104], fill=INK, width=3)
    d.line([mx, 110, W - mx, 110], fill=RULE, width=1)
    date = "THURSDAY, 3 DECEMBER 2026  •  WORLD NEWS IN ONE PAGE"
    df = fit_single(date, cw, 19, 16, SANS_B)
    d.text(((W - text_w(df, date)) // 2, 120), date, font=df, fill=MUTED)

    # ---- lead story (left text, right illustration panel) ----
    ly = 152
    lead_w = 600
    px0, px1 = 660, 988
    py0, py1 = ly, ly + 292
    d.text((mx, ly), "UKRAINE  •  NATO", font=font(SANS_B, 18), fill=ACCENT)
    hf, hlines = fit_headline(
        "Rubio warns against widening the Ukraine war",
        lead_w, 3, 56, 44)
    y = draw_lines(d, hlines, hf, mx, ly + 30, INK, 60)
    deck = ("Poland presses NATO allies to shoot down Russian missiles "
            "over its skies; Washington urges restraint.")
    deck_f = font(SERIF, 21)
    dlines = wrap_lines(deck_f, deck, lead_w)
    assert len(dlines) <= 2, f"deck wraps to {len(dlines)} lines"
    y = draw_lines(d, dlines, deck_f, mx, y + 8, MUTED, 27)
    body = ("The US secretary of state cautioned allies against steps "
            "that could draw NATO deeper into the war, as Warsaw pushed "
            "for allied jets to intercept missiles crossing into its "
            "airspace.")
    bf = font(SANS, 18)
    blines = wrap_lines(bf, body, lead_w)
    assert len(blines) <= 4, f"lead body wraps to {len(blines)} lines"
    y = draw_lines(d, blines, bf, mx, y + 10, INK, 24)
    lead_end = y

    draw_panel_lead(d, (px0, py0, px1, py1))
    cap = "NATO jets on alert over Poland's skies."
    cf = font(SERIF, 16)
    d.text((px0, py1 + 10), cap, font=cf, fill=MUTED)

    # ---- secondaries (positions flow from the lead's real end) ----
    sy = max(lead_end, py1 + 34) + 16
    d.line([mx, sy, W - mx, sy], fill=RULE, width=1)
    sy += 16
    col_w = 460
    secondaries = [
        ("CHINA  •  NORTH KOREA", "Xi and Kim agree to deepen ties",
         "China's leader and Kim Jong Un pledged closer cooperation as "
         "Kim made his first state visit to Beijing.",
         draw_panel_flags),
        ("UNITED STATES", "Senate passes Epstein files bill",
         "The Senate voted to let states and victims sue for the release "
         "of the Epstein files, sending the bill to President Trump.",
         draw_panel_dome),
    ]
    body_end = sy
    for i, (kicker, head, text, panel) in enumerate(secondaries):
        x = mx + i * (col_w + 32)
        d.text((x, sy), kicker, font=font(SANS_B, 15), fill=ACCENT)
        hf2, hl2 = fit_headline(head, col_w, 2, 30, 26)
        y2 = draw_lines(d, hl2, hf2, x, sy + 26, INK, 36)
        bf2 = font(SANS, 16)
        bl2 = wrap_lines(bf2, text, col_w)
        assert len(bl2) <= 3, f"secondary body wraps to {len(bl2)} lines"
        y2 = draw_lines(d, bl2, bf2, x, y2 + 6, INK, 21)
        body_end = max(body_end, y2)
    panel_y = body_end + 10
    for i, (_, _, _, panel) in enumerate(secondaries):
        x = mx + i * (col_w + 32)
        panel(d, (x, panel_y, x + col_w, panel_y + 64))
    panel_end = panel_y + 64

    # ---- briefs (positions flow from the panels' real end) ----
    by = panel_end + 16
    d.line([mx, by, W - mx, by], fill=RULE, width=1)
    d.text((mx, by + 10), "IN BRIEF", font=font(SANS_B, 18), fill=INK)
    briefs = [
        ("FORD RECALL", "Ford recalls 704,000+ vehicles in the US over a carbon monoxide leak risk."),
        ("SPACE", "The Pentagon says China recently tested a space weapon, raising orbital-security worries."),
        ("MIDDLE EAST", "The UN General Assembly urges an end to Israel's presence in Palestine."),
        ("WEATHER", "Extreme rain floods Southern California, triggering mudslides."),
        ("SPORT", "Australia beat England by 33 runs in the T20 as Mitchell Marsh hit 105."),
        ("SCIENCE", "Gaia's latest map charts billions of Milky Way stars."),
    ]
    bf3 = font(SANS, 16)
    bkf = font(SANS_B, 16)
    row_h = 46
    for i, (kick, text) in enumerate(briefs):
        col = i % 2
        row = i // 2
        x = mx + col * (col_w + 32)
        y = by + 38 + row * row_h
        lead_in = kick + " — "
        lead_w = text_w(bkf, lead_in)
        first = wrap_lines(bf3, text, x + col_w - (x + lead_w))
        # First line shares the row with the kicker; later lines use the
        # full column width, starting at the column edge.
        d.text((x, y), lead_in, font=bkf, fill=ACCENT)
        rest = text
        if first:
            d.text((x + lead_w, y), first[0], font=bf3, fill=INK)
            rest = text[len(first[0]):].strip()
        if rest:
            rl = wrap_lines(bf3, rest, col_w)
            assert len(rl) <= 1, f"brief wraps to {len(rl) + 1} lines: {text!r}"
            draw_lines(d, rl, bf3, x, y + 21, INK, 21)
    briefs_end = by + 38 + 2 * row_h + 21

    # ---- footer ----
    foot = "Compiled from wire reports  •  Thursday, 3 December 2026"
    ff = font(SANS, 14)
    assert briefs_end <= 992, f"briefs end at {briefs_end}, no room for footer"
    d.text(((W - text_w(ff, foot)) // 2, 998), foot, font=ff, fill=MUTED)
    return img


if __name__ == "__main__":
    page = render()
    page.save("entry.png", format="PNG")
    with open("entry.png", "rb") as fh:
        print("entry.png sha256", hashlib.sha256(fh.read()).hexdigest())
    print("size", page.size)
