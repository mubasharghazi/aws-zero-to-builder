import os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
from pptx.oxml import parse_xml
from PIL import Image

# ==============================================================================
# THEME — AWS Builder Center (builder.aws.com)
# Flat near-black, sharp 0px corners, no gradients/shadows/glow, 1px hairlines
# ==============================================================================
BG = RGBColor(0x0A, 0x0A, 0x0A)            # Near-black canvas
GRID_LINE = RGBColor(0x13, 0x13, 0x13)     # Very faint square grid
SURFACE = RGBColor(0x11, 0x11, 0x11)       # Flat dark card fill
SURFACE_ALT = RGBColor(0x15, 0x15, 0x15)   # Subtle contrast flat fill
HAIRLINE = RGBColor(0x2A, 0x2A, 0x2A)      # 1px dark/mid gray divider
BORDER_MID = RGBColor(0x3D, 0x3D, 0x3D)    # Slightly brighter hairline border
BORDER_LIGHT = RGBColor(0x66, 0x66, 0x66)  # Outlined label border

TEXT_WHITE = RGBColor(0xF5, 0xF5, 0xF5)    # Primary text
TEXT_LIGHT = RGBColor(0xD2, 0xD2, 0xD2)    # Subtitles / key lines
TEXT_GRAY = RGBColor(0xA6, 0xA6, 0xA6)     # Secondary body text
TEXT_MUTED = RGBColor(0x88, 0x88, 0x88)    # Hashtags / captions / footer
TEXT_DIM = RGBColor(0x68, 0x68, 0x68)      # Subtle footer metadata

PURPLE = RGBColor(0x8B, 0x00, 0xD6)        # Signature accent block
NAVY = RGBColor(0x00, 0x1A, 0x66)          # Closing/date banner ONLY
AWS_ORANGE = RGBColor(0xFF, 0x99, 0x00)    # Tiny smile/arrow accent ONLY
PURE_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
PURE_BLACK = RGBColor(0x0A, 0x0A, 0x0A)

FONT_SANS = "Segoe UI"
FONT_MONO = "Consolas"

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)
MARGIN_X = 0.75
CONTENT_W = 13.333 - 2 * MARGIN_X  # 11.833 in

# 5x5 Builder Center pixel mosaic (orange/rust, lime green, dark teal, purple, pink/magenta)
MOSAIC_COLORS = [
    ["#FF6B1A", "#B2FF1A", "#26C6DA", "#B347FF", "#FF4D94"],
    ["#E65100", "#7ED321", "#0097A7", "#8B00D6", "#E60067"],
    ["#BF360C", "#4CAF50", "#006978", "#6A00A8", "#B80052"],
    ["#8D2800", "#2E7D32", "#004D57", "#4A0078", "#8A003D"],
    ["#5C1A00", "#1B5E20", "#00333B", "#310052", "#5C0029"],
]

def hex_to_rgb(h):
    h = h.lstrip("#")
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))

def strip_shadow(shape):
    """Ensure zero drop shadow, glow, or theme effects on any shape."""
    shape.shadow.inherit = False
    spPr = shape._element.spPr
    for tag in ("a:effectLst", "a:effectDag"):
        existing = spPr.find(qn(tag))
        if existing is not None:
            spPr.remove(existing)
    spPr.append(parse_xml('<a:effectLst xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"/>'))
    # Remove any shape style effect reference
    style = shape._element.find(qn("p:style"))
    if style is not None:
        eff_ref = style.find(qn("a:effectRef"))
        if eff_ref is not None:
            eff_ref.set("idx", "0")

def set_slide_bg(slide, color=BG):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color

def add_rect(slide, x, y, w, h, fill_color=None, line_color=None, line_pt=0.75):
    sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill_color is None:
        sh.fill.background()
    else:
        sh.fill.solid()
        sh.fill.fore_color.rgb = fill_color
    if line_color is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line_color
        sh.line.width = Pt(line_pt)
    strip_shadow(sh)
    return sh

def add_line(slide, x1, y1, x2, y2, color=HAIRLINE, width_pt=0.75, arrow_end=False):
    conn = slide.shapes.add_connector(1, Inches(x1), Inches(y1), Inches(x2), Inches(y2))  # 1 = STRAIGHT
    conn.line.color.rgb = color
    conn.line.width = Pt(width_pt)
    strip_shadow(conn)
    if arrow_end:
        ln = conn._element.spPr.find(qn("a:ln"))
        if ln is not None:
            tail = parse_xml('<a:tailEnd xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" type="triangle" w="med" len="med"/>')
            ln.append(tail)
    return conn

def add_text(slide, x, y, w, h, text, font=FONT_SANS, size_pt=14, color=TEXT_WHITE,
             bold=False, italic=False, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP,
             line_spacing=1.18, char_spacing=0):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0)
    tf.margin_right = Inches(0)
    tf.margin_top = Inches(0)
    tf.margin_bottom = Inches(0)
    tf.vertical_anchor = valign
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line_spacing
    run = p.add_run()
    run.text = text
    run.font.name = font
    run.font.size = Pt(size_pt)
    run.font.color.rgb = color
    run.font.bold = bold
    run.font.italic = italic
    if char_spacing != 0:
        rPr = run._r.get_or_add_rPr()
        rPr.set("spc", str(int(char_spacing * 100)))
    strip_shadow(tb)
    return tb

def add_rich_text(slide, x, y, w, h, runs, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, line_spacing=1.18):
    """runs: list of (text, font, size_pt, color, bold)"""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0)
    tf.margin_right = Inches(0)
    tf.margin_top = Inches(0)
    tf.margin_bottom = Inches(0)
    tf.vertical_anchor = valign
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line_spacing
    for txt, font, size_pt, color, bold in runs:
        r = p.add_run()
        r.text = txt
        r.font.name = font
        r.font.size = Pt(size_pt)
        r.font.color.rgb = color
        r.font.bold = bold
    strip_shadow(tb)
    return tb

def add_subtle_grid(slide, step=0.55):
    """Very faint dark-gray square grid across the #0A0A0A background."""
    # Vertical lines
    x = step
    while x < 13.333:
        add_line(slide, x, 0, x, 7.5, color=GRID_LINE, width_pt=0.45)
        x += step
    # Horizontal lines
    y = step
    while y < 7.5:
        add_line(slide, 0, y, 13.333, y, color=GRID_LINE, width_pt=0.45)
        y += step

def add_pixel_mosaic(slide, x, y, sq=0.068, gap=0.012):
    """Compact 5x5 flat saturated pixel mosaic motif."""
    for r in range(5):
        for c in range(5):
            add_rect(
                slide,
                x + c * (sq + gap),
                y + r * (sq + gap),
                sq,
                sq,
                fill_color=hex_to_rgb(MOSAIC_COLORS[r][c]),
                line_color=None,
            )
    return 5 * sq + 4 * gap

def add_mosaic_wordmark(slide, x, y, sq=0.068, gap=0.012, text_pt=12.5, single_line=False):
    total = add_pixel_mosaic(slide, x, y, sq=sq, gap=gap)
    tx = x + total + (0.14 if sq >= 0.06 else 0.10)
    if single_line:
        add_text(slide, tx, y + (total - 0.22) / 2, 2.2, 0.24,
                 "Builder Center", font=FONT_MONO, size_pt=text_pt, color=TEXT_WHITE, bold=False)
    else:
        add_text(slide, tx, y + 0.02, 1.8, total,
                 "Builder\nCenter", font=FONT_MONO, size_pt=text_pt, color=TEXT_WHITE,
                 bold=False, valign=MSO_ANCHOR.MIDDLE, line_spacing=1.02)

def add_aws_smile(slide, x, y, w, h, color=AWS_ORANGE, stroke_pt=2.2):
    """Crisp flat curved AWS smile with subtle right arrowhead using native SVG-like custom geometry XML."""
    # Use PowerPoint freeform XML path via a custom geometry shape
    cx = Inches(x)
    cy = Inches(y)
    cw = Inches(w)
    ch = Inches(h)
    sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, cx, cy, cw, ch)
    sh.fill.background()
    sh.line.color.rgb = color
    sh.line.width = Pt(stroke_pt)
    strip_shadow(sh)
    # Replace prstGeom with custGeom for clean smile arc
    spPr = sh._element.spPr
    prst = spPr.find(qn("a:prstGeom"))
    if prst is not None:
        spPr.remove(prst)
    cust_xml = f'''
    <a:custGeom xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">
      <a:avLst/>
      <a:gdLst/>
      <a:ahLst/>
      <a:cxnLst/>
      <a:rect l="0" t="0" r="1000" b="1000"/>
      <a:pathLst>
        <a:path w="1000" h="400">
          <a:moveTo><a:pt x="40" y="70"/></a:moveTo>
          <a:cubicBezTo>
            <a:pt x="280" y="370"/>
            <a:pt x="680" y="370"/>
            <a:pt x="935" y="135"/>
          </a:cubicBezTo>
        </a:path>
        <a:path w="1000" h="400">
          <a:moveTo><a:pt x="845" y="105"/></a:moveTo>
          <a:lnTo><a:pt x="955" y="118"/></a:lnTo>
          <a:lnTo><a:pt x="920" y="290"/></a:lnTo>
        </a:path>
      </a:pathLst>
    </a:custGeom>
    '''
    spPr.insert(1, parse_xml(cust_xml))
    # Set round cap/join cleanly on the stroke
    ln = spPr.find(qn("a:ln"))
    if ln is not None:
        ln.set("cap", "rnd")
        ln.append(parse_xml('<a:round xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"/>'))
    return sh

def add_tag_block(slide, x, y, label, fill=PURPLE, text_color=TEXT_WHITE, border=None,
                  size_pt=9.5, pad_x=0.14, h=0.29):
    """Sharp rectangular monospace tag block (NO rounded corners)."""
    est_w = max(0.75, len(label) * (size_pt * 0.0112) + 2 * pad_x)
    rect = add_rect(slide, x, y, est_w, h, fill_color=fill, line_color=border, line_pt=0.9)
    add_text(slide, x, y, est_w, h, label, font=FONT_MONO, size_pt=size_pt,
             color=text_color, bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE,
             char_spacing=0.6)
    return est_w

def add_outline_icon(slide, kind, x, y, size=0.34, color=TEXT_WHITE, stroke_pt=1.35):
    """Thin white outline vector icons drawn strictly from flat primitives (no fill, no emoji)."""
    s = size
    # Helper for crisp line
    def ln(dx1, dy1, dx2, dy2):
        add_line(slide, x + dx1 * s, y + dy1 * s, x + dx2 * s, y + dy2 * s, color=color, width_pt=stroke_pt)
    def box(dx, dy, dw, dh):
        add_rect(slide, x + dx * s, y + dy * s, dw * s, dh * s, fill_color=None, line_color=color, line_pt=stroke_pt)

    if kind == "book":
        box(0.08, 0.14, 0.42, 0.72)
        box(0.50, 0.14, 0.42, 0.72)
        ln(0.20, 0.34, 0.38, 0.34)
        ln(0.20, 0.50, 0.38, 0.50)
        ln(0.62, 0.34, 0.80, 0.34)
        ln(0.62, 0.50, 0.80, 0.50)
    elif kind == "terminal":
        box(0.06, 0.12, 0.88, 0.76)
        ln(0.06, 0.30, 0.94, 0.30)
        ln(0.24, 0.48, 0.40, 0.60)
        ln(0.40, 0.60, 0.24, 0.72)
        ln(0.50, 0.72, 0.72, 0.72)
    elif kind == "layers":
        box(0.14, 0.14, 0.54, 0.54)
        box(0.32, 0.32, 0.54, 0.54)
    elif kind == "badge":
        box(0.16, 0.10, 0.68, 0.54)
        ln(0.34, 0.64, 0.26, 0.92)
        ln(0.66, 0.64, 0.74, 0.92)
        ln(0.26, 0.92, 0.50, 0.79)
        ln(0.74, 0.92, 0.50, 0.79)
        ln(0.34, 0.37, 0.46, 0.49)
        ln(0.46, 0.49, 0.67, 0.26)
    elif kind == "user":
        box(0.30, 0.10, 0.40, 0.36)
        box(0.14, 0.56, 0.72, 0.34)
    elif kind == "community":
        box(0.10, 0.16, 0.32, 0.28)
        box(0.02, 0.54, 0.48, 0.30)
        box(0.58, 0.16, 0.32, 0.28)
        box(0.50, 0.54, 0.48, 0.30)
    elif kind == "calendar":
        box(0.10, 0.20, 0.80, 0.68)
        ln(0.10, 0.40, 0.90, 0.40)
        ln(0.30, 0.10, 0.30, 0.26)
        ln(0.70, 0.10, 0.70, 0.26)
        ln(0.28, 0.58, 0.42, 0.58)
        ln(0.58, 0.58, 0.72, 0.58)
    elif kind == "play":
        box(0.08, 0.14, 0.84, 0.72)
        ln(0.40, 0.32, 0.68, 0.50)
        ln(0.68, 0.50, 0.40, 0.68)
        ln(0.40, 0.68, 0.40, 0.32)
    elif kind == "shield":
        ln(0.50, 0.08, 0.86, 0.22)
        ln(0.86, 0.22, 0.82, 0.62)
        ln(0.82, 0.62, 0.50, 0.90)
        ln(0.50, 0.90, 0.18, 0.62)
        ln(0.18, 0.62, 0.14, 0.22)
        ln(0.14, 0.22, 0.50, 0.08)
        ln(0.34, 0.48, 0.46, 0.60)
        ln(0.46, 0.60, 0.68, 0.36)
    elif kind == "credit":
        box(0.06, 0.20, 0.88, 0.60)
        ln(0.06, 0.38, 0.94, 0.38)
        ln(0.20, 0.60, 0.44, 0.60)
    elif kind == "alert":
        ln(0.50, 0.10, 0.90, 0.84)
        ln(0.90, 0.84, 0.10, 0.84)
        ln(0.10, 0.84, 0.50, 0.10)
        ln(0.50, 0.36, 0.50, 0.58)
        ln(0.50, 0.68, 0.50, 0.72)
    elif kind == "wallet":
        box(0.08, 0.20, 0.84, 0.62)
        box(0.58, 0.42, 0.34, 0.22)
        ln(0.20, 0.20, 0.72, 0.08)
    elif kind == "monitor":
        box(0.08, 0.12, 0.84, 0.58)
        ln(0.50, 0.70, 0.50, 0.88)
        ln(0.30, 0.88, 0.70, 0.88)
    elif kind == "globe":
        box(0.12, 0.12, 0.76, 0.76)
        ln(0.12, 0.50, 0.88, 0.50)
        ln(0.50, 0.12, 0.50, 0.88)
        ln(0.12, 0.31, 0.88, 0.31)
        ln(0.12, 0.69, 0.88, 0.69)
    elif kind == "search":
        box(0.14, 0.14, 0.52, 0.52)
        ln(0.66, 0.66, 0.88, 0.88)
    elif kind == "trash":
        ln(0.16, 0.24, 0.84, 0.24)
        ln(0.36, 0.12, 0.64, 0.12)
        box(0.22, 0.24, 0.56, 0.64)
        ln(0.40, 0.40, 0.40, 0.72)
        ln(0.60, 0.40, 0.60, 0.72)
    elif kind == "lock":
        box(0.18, 0.44, 0.64, 0.46)
        ln(0.30, 0.44, 0.30, 0.22)
        ln(0.70, 0.44, 0.70, 0.22)
        ln(0.30, 0.22, 0.70, 0.22)
        ln(0.50, 0.60, 0.50, 0.74)
    elif kind == "doc":
        box(0.18, 0.10, 0.64, 0.80)
        ln(0.32, 0.32, 0.68, 0.32)
        ln(0.32, 0.50, 0.68, 0.50)
        ln(0.32, 0.68, 0.56, 0.68)
    elif kind == "mic":
        box(0.34, 0.10, 0.32, 0.46)
        ln(0.20, 0.44, 0.20, 0.64)
        ln(0.80, 0.44, 0.80, 0.64)
        ln(0.20, 0.64, 0.80, 0.64)
        ln(0.50, 0.64, 0.50, 0.86)
        ln(0.32, 0.86, 0.68, 0.86)

def setup_content_slide(prs, slide_num, total_slides, kicker, heading, sublead=None, right_meta=None):
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # blank
    set_slide_bg(slide, BG)
    add_subtle_grid(slide)

    # Top kicker purple block
    add_tag_block(slide, MARGIN_X, 0.44, kicker, fill=PURPLE, text_color=TEXT_WHITE, size_pt=9.5, pad_x=0.14, h=0.28)
    if right_meta:
        add_text(slide, 9.2, 0.46, 3.383, 0.24, right_meta, font=FONT_MONO, size_pt=9,
                 color=TEXT_DIM, align=PP_ALIGN.RIGHT, valign=MSO_ANCHOR.MIDDLE)

    # Heading
    add_text(slide, MARGIN_X, 0.84, CONTENT_W, 0.62, heading,
             font=FONT_SANS, size_pt=36, color=TEXT_WHITE, bold=True, line_spacing=1.05)

    # Hairline under heading
    if sublead:
        add_text(slide, MARGIN_X, 1.46, CONTENT_W, 0.34, sublead,
                 font=FONT_SANS, size_pt=13.5, color=TEXT_GRAY, bold=False)
        add_line(slide, MARGIN_X, 1.88, 13.333 - MARGIN_X, 1.88, color=HAIRLINE, width_pt=0.75)
    else:
        add_line(slide, MARGIN_X, 1.62, 13.333 - MARGIN_X, 1.62, color=HAIRLINE, width_pt=0.75)

    # Footer hairline
    add_line(slide, MARGIN_X, 6.72, 13.333 - MARGIN_X, 6.72, color=HAIRLINE, width_pt=0.75)

    # Smaller 5x5 pixel mosaic + Builder Center wordmark in footer
    add_mosaic_wordmark(slide, MARGIN_X, 6.86, sq=0.044, gap=0.008, text_pt=9.5, single_line=True)

    # Subtle speaker/title reference in footer center
    add_text(slide, 4.1, 6.88, 5.2, 0.24, "AWS Zero to Builder  |  Mubashar Ghazi",
             font=FONT_MONO, size_pt=8.5, color=TEXT_DIM, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    # Monospace slide number bottom-right: "02 / 09"
    add_text(slide, 11.4, 6.86, 1.183, 0.28, f"{slide_num:02d} / {total_slides:02d}",
             font=FONT_MONO, size_pt=10, color=TEXT_LIGHT, align=PP_ALIGN.RIGHT, valign=MSO_ANCHOR.MIDDLE)

    return slide

def add_notes(slide, text):
    ns = slide.notes_slide
    tf = ns.notes_text_frame
    tf.text = text.strip()

def build_deck(output_path):
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H
    TOTAL = 10

    # ==========================================================================
    # SLIDE 1 — TITLE
    # ==========================================================================
    s1 = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(s1, BG)
    add_subtle_grid(s1)

    # Top-left: 5x5 pixel mosaic + monospace "Builder Center"
    add_mosaic_wordmark(s1, MARGIN_X, 0.44, sq=0.072, gap=0.014, text_pt=12.5, single_line=False)

    # Top-right: small "aws" wordmark with orange smile
    add_text(s1, 11.55, 0.42, 1.05, 0.42, "aws", font=FONT_SANS, size_pt=24,
             color=TEXT_WHITE, bold=True, align=PP_ALIGN.CENTER)
    add_aws_smile(s1, 11.67, 0.81, 0.82, 0.20, color=AWS_ORANGE, stroke_pt=2.1)

    # Hairline below top bar
    add_line(s1, MARGIN_X, 1.16, 13.333 - MARGIN_X, 1.16, color=HAIRLINE, width_pt=0.75)

    # Labels row: purple rectangular "ONLINE SESSION" + outlined square "STUDENTS"
    w1 = add_tag_block(s1, MARGIN_X, 1.62, "ONLINE SESSION", fill=PURPLE, text_color=TEXT_WHITE, size_pt=9.5, pad_x=0.16, h=0.31)
    add_tag_block(s1, MARGIN_X + w1 + 0.14, 1.62, "STUDENTS", fill=None, border=BORDER_LIGHT, text_color=TEXT_LIGHT, size_pt=9.5, pad_x=0.16, h=0.31)

    # Huge title: "AWS" (with small orange smile under it) then "Zero to Builder"
    add_text(s1, MARGIN_X, 2.18, 5.0, 1.02, "AWS", font=FONT_SANS, size_pt=66,
             color=TEXT_WHITE, bold=True, line_spacing=0.95)
    add_aws_smile(s1, MARGIN_X + 0.04, 3.16, 2.02, 0.30, color=AWS_ORANGE, stroke_pt=3.2)

    add_text(s1, MARGIN_X, 3.44, 7.8, 0.96, "Zero to Builder", font=FONT_SANS, size_pt=58,
             color=TEXT_WHITE, bold=True, line_spacing=0.98)

    # Subtitle
    add_text(s1, MARGIN_X, 4.52, 7.6, 0.44,
             "Builder Center, Skill Builder, Credits, Labs & Hackathons",
             font=FONT_SANS, size_pt=19, color=TEXT_LIGHT, bold=False)

    # One line
    add_text(s1, MARGIN_X, 5.04, 7.5, 0.38,
             "A complete beginner roadmap to start AWS with free resources.",
             font=FONT_SANS, size_pt=14, color=TEXT_GRAY)

    # Speaker real portrait cutout (transparent background generated from uploaded photo)
    pic_path = "_speaker_cutout.png" if os.path.exists("_speaker_cutout.png") else "mubasharghazi-pic-sessionize.png"
    if os.path.exists(pic_path):
        fx, fy, fw, fh = 9.02, 1.62, 3.56, 3.84
        add_rect(s1, fx, fy, fw, fh, fill_color=SURFACE, line_color=HAIRLINE, line_pt=0.9)
        # Subtle purple bottom bar accent (sharp 0px)
        add_rect(s1, fx, fy + fh - 0.06, fw, 0.06, fill_color=PURPLE, line_color=None)
        # Fit square image flush with bottom bar inside frame
        pic_sz = 3.44
        px = fx + (fw - pic_sz) / 2
        py = fy + fh - 0.06 - pic_sz
        s1.shapes.add_picture(pic_path, Inches(px), Inches(py), width=Inches(pic_sz), height=Inches(pic_sz))
        add_text(s1, fx + 0.18, fy + 0.14, 1.4, 0.24, "SPEAKER",
                 font=FONT_MONO, size_pt=8.5, color=TEXT_MUTED, char_spacing=0.8)

    # Bottom hairline
    add_line(s1, MARGIN_X, 5.96, 13.333 - MARGIN_X, 5.96, color=HAIRLINE, width_pt=0.75)

    # Speaker name and line
    add_text(s1, MARGIN_X, 6.14, 9.6, 0.38, "Mubashar Ghazi",
             font=FONT_SANS, size_pt=18, color=TEXT_WHITE, bold=True)
    add_text(s1, MARGIN_X, 6.53, 9.8, 0.30,
             "Software Engineer | Cloud & AI | AWS Certified | Community Builder",
             font=FONT_SANS, size_pt=12, color=TEXT_GRAY)

    # Slide number bottom-right
    add_text(s1, 11.4, 6.46, 1.183, 0.28, f"01 / {TOTAL:02d}",
             font=FONT_MONO, size_pt=10, color=TEXT_LIGHT, align=PP_ALIGN.RIGHT, valign=MSO_ANCHOR.MIDDLE)

    add_notes(s1, """[SLIDE 1 — INTRO | ~30 seconds]

Kya bolna hai:
"Assalam-o-Alaikum everyone! Main Mubashar Ghazi hoon — Software Engineer, Cloud & AI field mein kaam karta hoon, AWS Certified hoon, aur Community Builder hoon. Is se pehle main AWS Student Builder Groups ka former Regional Captain reh chuka hoon, aur Pakistan mein OmniCrew tech community ka founder hoon. Pichlay saal AWS Community Day Lahore 2026 mein 'Building and Deploying AI-Powered Web Apps with AWS Amplify and Amazon Bedrock' par talk bhi di thi.

Aaj ka session bohot practical hai: sirf 9 short slides hain, aur taqreeban 20 minutes slides ke baad hum 30 minutes seedha LIVE DEMO dekhenge — Builder Center, Skill Builder, workshops, hackathons, AWS credits aur ek real AWS service! Aakhir mein 5 minutes Q&A hoga. Agar aap zero AWS knowledge ke saath aaye hain, toh bilkul sahi jagah par hain."

Demo cue:
Abhi koi screen switch nahi karni. Sirf students ka excitement build karein aur chat mein puchhein: "Kitne logon ne pehle AWS use kiya hai? Zero ya thoda?"

Practical tip (zor se bolne ke liye):
"Aaj aap sirf notes na banayein — mere saath browser mein builder.aws.com khol kar rakhein taa ke session ke aakhir tak aapka pehla step ho chuka ho." """)

    # ==========================================================================
    # SLIDE 2 — ROADMAP
    # ==========================================================================
    s2 = setup_content_slide(
        prs, 2, TOTAL,
        kicker="ROADMAP",
        heading="Seekho. Practice. Build. Proof.",
        sublead="Every part of this session maps to one of these four steps.",
        right_meta="04 STEPS"
    )

    steps = [
        ("01", "Learn", "book", "Skill Builder", "Free courses and\nstructured paths.", False),
        ("02", "Practice", "terminal", "Labs & Workshops", "Hands-on in a real\nAWS environment.", False),
        ("03", "Build", "layers", "AWS Services", "Small working apps\non cloud credits.", False),
        ("04", "Proof", "badge", "Profile & Community", "Public profile, posts,\nprojects and talks.", True),
    ]
    cw = 2.66
    ch = 2.66
    gap = (CONTENT_W - 4 * cw) / 3  # ~0.398 in
    cy = 2.26
    for i, (num, title, icon, sub, desc, hi) in enumerate(steps):
        cx = MARGIN_X + i * (cw + gap)
        border = PURPLE if hi else HAIRLINE
        add_rect(s2, cx, cy, cw, ch, fill_color=SURFACE, line_color=border, line_pt=1.0 if hi else 0.85)
        add_rect(s2, cx, cy, cw, 0.06, fill_color=PURPLE if hi else BORDER_MID, line_color=None)
        add_text(s2, cx + 0.24, cy + 0.24, 0.6, 0.24, num,
                 font=FONT_MONO, size_pt=10, color=TEXT_MUTED if not hi else TEXT_LIGHT, bold=True)
        add_outline_icon(s2, icon, cx + cw - 0.56, cy + 0.24, size=0.34, color=TEXT_WHITE)
        add_text(s2, cx + 0.24, cy + 0.86, cw - 0.48, 0.44, title,
                 font=FONT_SANS, size_pt=24, color=TEXT_WHITE, bold=True)
        add_text(s2, cx + 0.24, cy + 1.38, cw - 0.48, 0.28, sub,
                 font=FONT_MONO, size_pt=10, color=TEXT_LIGHT if hi else TEXT_GRAY, bold=False)
        add_line(s2, cx + 0.24, cy + 1.76, cx + cw - 0.24, cy + 1.76, color=HAIRLINE, width_pt=0.65)
        add_text(s2, cx + 0.24, cy + 1.92, cw - 0.48, 0.58, desc,
                 font=FONT_SANS, size_pt=12.5, color=TEXT_GRAY, line_spacing=1.22)
        if i < 3:
            add_line(s2, cx + cw + 0.07, cy + ch / 2, cx + cw + gap - 0.07, cy + ch / 2,
                     color=TEXT_GRAY, width_pt=1.2, arrow_end=True)

    # One strong line callout (sharp left purple bar)
    add_rect(s2, MARGIN_X, 5.26, CONTENT_W, 0.78, fill_color=SURFACE, line_color=HAIRLINE, line_pt=0.75)
    add_rect(s2, MARGIN_X, 5.26, 0.08, 0.78, fill_color=PURPLE, line_color=None)
    add_text(s2, MARGIN_X + 0.30, 5.26, CONTENT_W - 0.50, 0.78,
             "A certificate alone is not enough. Industry wants proof that you built something.",
             font=FONT_SANS, size_pt=18.5, color=TEXT_WHITE, bold=True, valign=MSO_ANCHOR.MIDDLE)

    # Plain hashtags
    add_text(s2, MARGIN_X, 6.26, CONTENT_W, 0.26, "# roadmap   # learn-by-building   # proof-of-work",
             font=FONT_MONO, size_pt=9.5, color=TEXT_MUTED)

    add_notes(s2, """[SLIDE 2 — ROADMAP | ~2 minutes]

Kya bolna hai:
"Is poore session ka theme yeh 4 alfaz hain: Seekho. Practice. Build. Proof.
Aksar students sirf videos dekhte hain aur phir ruk jaate hain. Humara roadmap clear hai:
1. Learn — AWS Skill Builder se structured course lo.
2. Practice — real AWS environment mein hands-on labs aur workshops karo.
3. Build — credits aur Free Tier use karke chhote projects deploy karo.
4. Proof — Builder Center profile, articles, GitHub aur community mein apna kaam dikhao.

Aagli har slide inhi 4 steps mein se kisi aik ko deep mein cover karegi. Yad rakhein: aaj ki industry sirf PDF certificate dekh kar hire nahi karti — woh aapka banaya hua kaam dekhna chahti hai."

Demo cue:
Abhi slide par hi rahein. Agli slide par hum live demo shuru karenge.

Practical tip (zor se bolne ke liye):
"Jab bhi koi naya cloud concept seekho, uske baad 1 chhota sa live project ya post zaroor banao — learning tabhi proof banti hai." """)

    # ==========================================================================
    # SLIDE 3 — AWS BUILDER CENTER
    # ==========================================================================
    s3 = setup_content_slide(
        prs, 3, TOTAL,
        kicker="BUILDER CENTER",
        heading="AWS Builder Center",
        sublead="Your free home for an AWS profile, community learning, workshops, and events.",
        right_meta="builder.aws.com"
    )

    # 3 Benefits only (clean stacked horizontal rows with thin white outline icons)
    benefits = [
        ("badge", "Your public builder profile and badges", "Show verified learning and activity with one shareable link."),
        ("community", "Articles, Spaces and community learning", "Read real tutorials, join topic Spaces, and follow builders."),
        ("calendar", "Workshops, hackathons and Student Rewards", "Free events, team challenges, and student-only perks."),
    ]
    ry = 2.16
    for i, (icon, main, detail) in enumerate(benefits):
        add_outline_icon(s3, icon, MARGIN_X + 0.04, ry + 0.14, size=0.34, color=TEXT_WHITE)
        add_text(s3, MARGIN_X + 0.58, ry + 0.06, 10.6, 0.34, main,
                 font=FONT_SANS, size_pt=19, color=TEXT_WHITE, bold=True)
        add_text(s3, MARGIN_X + 0.58, ry + 0.40, 10.6, 0.26, detail,
                 font=FONT_SANS, size_pt=12.5, color=TEXT_GRAY)
        if i < 2:
            add_line(s3, MARGIN_X, ry + 0.72, 13.333 - MARGIN_X, ry + 0.72, color=HAIRLINE, width_pt=0.65)
        ry += 0.80

    # Simple 3-box diagram: Builder ID = Student card -> Builder Center = Campus -> AWS Account = Lab
    add_text(s3, MARGIN_X, 4.58, 6.0, 0.22, "HOW THE THREE ACCOUNTS WORK TOGETHER",
             font=FONT_MONO, size_pt=9, color=TEXT_MUTED, char_spacing=0.6)

    boxes = [
        ("Builder ID", "= Student card", "One free login for learning\nand community platforms.", False),
        ("Builder Center", "= Campus", "Profile, Spaces, articles,\nworkshops and hackathons.", True),
        ("AWS Account", "= Lab", "Console where you run\nreal cloud services.", False),
    ]
    bw = 3.55
    bh = 1.24
    bgap = (CONTENT_W - 3 * bw) / 2  # ~0.59 in
    by = 4.86
    for i, (title, analogy, desc, hi) in enumerate(boxes):
        bx = MARGIN_X + i * (bw + bgap)
        add_rect(s3, bx, by, bw, bh, fill_color=SURFACE, line_color=PURPLE if hi else BORDER_MID, line_pt=1.1 if hi else 0.8)
        add_rect(s3, bx, by, bw, 0.05, fill_color=PURPLE if hi else BORDER_MID, line_color=None)
        add_text(s3, bx + 0.22, by + 0.16, bw - 0.44, 0.32, title,
                 font=FONT_SANS, size_pt=17, color=TEXT_WHITE, bold=True)
        add_text(s3, bx + 0.22, by + 0.48, bw - 0.44, 0.24, analogy,
                 font=FONT_MONO, size_pt=10.5, color=TEXT_LIGHT if hi else TEXT_GRAY, bold=True)
        add_text(s3, bx + 0.22, by + 0.74, bw - 0.44, 0.42, desc,
                 font=FONT_SANS, size_pt=11, color=TEXT_GRAY, line_spacing=1.15)
        if i < 2:
            add_line(s3, bx + bw + 0.09, by + bh / 2, bx + bw + bgap - 0.09, by + bh / 2,
                     color=TEXT_GRAY, width_pt=1.2, arrow_end=True)

    # Hashtags row
    add_text(s3, MARGIN_X, 6.28, CONTENT_W, 0.26, "# builder-center   # community   # badges",
             font=FONT_MONO, size_pt=9.5, color=TEXT_MUTED)

    add_notes(s3, """[SLIDE 3 — AWS BUILDER CENTER | ~3 minutes slides + ~6 minutes LIVE DEMO]

Kya bolna hai:
"Sab se pehli confusion jo beginners ko hoti hai: AWS mein 3 alag cheezein hain. Inhein university analogy se samjho:
• AWS Builder ID = aapka Student Card (sirf email se banta hai, koi credit card nahi chahiye).
• AWS Builder Center = aapka Campus (jahan profile, badges, Spaces, articles, workshops aur hackathons milte hain).
• AWS Account = aapka Lab (jahan actual cloud services chalte hain aur billing hoti hai).

Is liye aaj hi Builder ID bana kar apna Builder Center profile complete karna hai — yeh aapka public cloud identity card hai."

Demo cue — AB LIVE DEMO PAR SWITCH KAREIN:
1. Browser mein builder.aws.com open karein.
2. Apna Builder Center profile dikhayein — bio, photo/avatar, links, aur badges section.
3. Left/top navigation se 'Spaces' khol kar 1 active Space dikhayein (jaise Student ya AI/Cloud Space).
4. Koi 1 useful community article khol kar scroll karein — batayein ke students yahan se seekh bhi sakte hain aur likh bhi sakte hain.

Practical tip (zor se bolne ke liye):
"Your profile is public proof, not just an account. Complete it properly — bio, real name, skills aur portfolio link daalein!" """)

    # ==========================================================================
    # SLIDE 4 — AWS SKILL BUILDER
    # ==========================================================================
    s4 = setup_content_slide(
        prs, 4, TOTAL,
        kicker="SKILL BUILDER",
        heading="AWS Skill Builder",
        sublead="Official AWS platform to learn cloud step by step and prepare for certifications.",
        right_meta="skillbuilder.aws"
    )

    cards4 = [
        ("01", "play", "Free self-paced courses and learning paths",
         "Follow guided tracks from cloud basics to AI and developer roles."),
        ("02", "terminal", "Hands-on labs in a real AWS environment",
         "Practice inside temporary sandbox accounts safely."),
        ("03", "shield", "Certification exam preparation",
         "Official domains, practice questions, and exam readiness steps."),
    ]
    cw4 = 3.74
    ch4 = 2.50
    gap4 = (CONTENT_W - 3 * cw4) / 2
    cy4 = 2.22
    for i, (num, icon, title, desc) in enumerate(cards4):
        cx = MARGIN_X + i * (cw4 + gap4)
        add_rect(s4, cx, cy4, cw4, ch4, fill_color=SURFACE, line_color=HAIRLINE, line_pt=0.85)
        add_rect(s4, cx, cy4, cw4, 0.05, fill_color=PURPLE if i == 1 else BORDER_MID, line_color=None)
        add_text(s4, cx + 0.24, cy4 + 0.22, 0.6, 0.24, num,
                 font=FONT_MONO, size_pt=10, color=TEXT_MUTED, bold=True)
        add_outline_icon(s4, icon, cx + cw4 - 0.58, cy4 + 0.22, size=0.34, color=TEXT_WHITE)
        add_text(s4, cx + 0.24, cy4 + 0.78, cw4 - 0.48, 0.86, title,
                 font=FONT_SANS, size_pt=18.5, color=TEXT_WHITE, bold=True, line_spacing=1.18)
        add_line(s4, cx + 0.24, cy4 + 1.72, cx + cw4 - 0.24, cy4 + 1.72, color=HAIRLINE, width_pt=0.65)
        add_text(s4, cx + 0.24, cy4 + 1.88, cw4 - 0.48, 0.48, desc,
                 font=FONT_SANS, size_pt=12.5, color=TEXT_GRAY, line_spacing=1.2)

    # Comparison strip (Free vs Premium)
    add_rect(s4, MARGIN_X, 5.04, CONTENT_W, 1.00, fill_color=SURFACE, line_color=BORDER_MID, line_pt=0.8)
    add_rect(s4, MARGIN_X, 5.04, 0.08, 1.00, fill_color=PURPLE, line_color=None)

    add_tag_block(s4, MARGIN_X + 0.30, 5.20, "FREE", fill=None, border=BORDER_LIGHT, text_color=TEXT_WHITE, size_pt=8.5, pad_x=0.14, h=0.24)
    add_text(s4, MARGIN_X + 1.18, 5.19, 3.8, 0.26, "Start with Builder ID — no card needed",
             font=FONT_SANS, size_pt=12, color=TEXT_GRAY)

    add_line(s4, MARGIN_X + 5.25, 5.18, MARGIN_X + 5.25, 5.46, color=HAIRLINE, width_pt=0.75)

    add_tag_block(s4, MARGIN_X + 5.48, 5.20, "PREMIUM", fill=PURPLE, text_color=TEXT_WHITE, size_pt=8.5, pad_x=0.14, h=0.24)
    add_text(s4, MARGIN_X + 6.56, 5.19, 5.0, 0.26, "Full hands-on labs & official practice exams",
             font=FONT_SANS, size_pt=12, color=TEXT_GRAY)

    add_line(s4, MARGIN_X + 0.30, 5.56, 13.333 - MARGIN_X - 0.25, 5.56, color=HAIRLINE, width_pt=0.6)
    add_text(s4, MARGIN_X + 0.30, 5.64, CONTENT_W - 0.60, 0.30,
             "Free account to start. Premium unlocks full labs and practice exams.",
             font=FONT_SANS, size_pt=15.5, color=TEXT_WHITE, bold=True)

    add_text(s4, MARGIN_X, 6.28, CONTENT_W, 0.26, "# skill-builder   # free-courses   # hands-on-labs",
             font=FONT_MONO, size_pt=9.5, color=TEXT_MUTED)

    add_notes(s4, """[SLIDE 4 — AWS SKILL BUILDER | ~2 minutes slides + ~6 minutes LIVE DEMO]

Kya bolna hai:
"Ab doosra step hai: Learn aur Practice. Is ke liye AWS Skill Builder sab se best official jagah hai.
Yahan aapko 3 cheezein milti hain:
1. Free self-paced courses aur structured learning paths.
2. Hands-on labs jo real AWS environment mein chalti hain.
3. Official certification exam preparation.

Shuru karne ke liye free Builder ID hi kaafi hai — Premium mein full labs aur practice exams unlock hote hain. Aur agli slide mein batata hoon students yeh Premium FREE mein kaise le sakte hain!"

Demo cue — AB LIVE DEMO PAR SWITCH KAREIN:
1. Browser mein skillbuilder.aws open karein aur sign in dikhayein.
2. 'Learning Plans' ya search mein 'Cloud Essentials' / beginner path open karein.
3. Ek free course khol kar dikhayein ke lessons, progress tracking aur completion badge kahan milta hai.
4. Ek Hands-on Lab (AWS Builder Lab) ka preview/page dikhayein — explain karein ke is mein temporary AWS console milta hai, apna card use nahi hota.

Practical tip (zor se bolne ke liye):
"Do not collect 20 random courses. Finish one path, then build a project. Depth beats quantity in industry." """)

    # ==========================================================================
    # SLIDE 5 — FREE COURSES, LABS, HACKATHONS AND STUDENT REWARDS
    # ==========================================================================
    s5 = setup_content_slide(
        prs, 5, TOTAL,
        kicker="STUDENT REWARDS",
        heading="Free for students",
        sublead="Verified students can unlock Skill Builder Premium, credits, and an exam voucher.",
        right_meta="REWARD LADDER"
    )

    ladder = [
        ("STEP 01", "Verify student\nstatus", "Confirm via your\nstudent email", 1.98, False),
        ("STEP 02", "12 months Skill\nBuilder Premium", "Full labs & exam\nprep unlocked", 2.21, False),
        ("STEP 03", "7 badges =\n$10 credits", "First milestone\nfor building", 2.44, False),
        ("STEP 04", "14 badges =\n+$20 credits", "Build larger\ncloud demos", 2.67, False),
        ("STEP 05", "21 badges =\nexam voucher", "Move toward\ncertification", 2.90, True),
    ]
    lw = 2.13
    lgap = (CONTENT_W - 5 * lw) / 4  # ~0.295 in
    base_bottom = 4.94
    for i, (step_lbl, main_txt, sub_txt, h, hi) in enumerate(ladder):
        lx = MARGIN_X + i * (lw + lgap)
        ly = base_bottom - h
        add_rect(s5, lx, ly, lw, h, fill_color=SURFACE_ALT if hi else SURFACE,
                 line_color=PURPLE if hi else BORDER_MID, line_pt=1.2 if hi else 0.8)
        add_rect(s5, lx, ly, lw, 0.06, fill_color=PURPLE if hi else BORDER_LIGHT, line_color=None)
        if hi:
            add_tag_block(s5, lx + 0.16, ly + 0.16, step_lbl, fill=PURPLE, text_color=TEXT_WHITE, size_pt=8.2, pad_x=0.10, h=0.23)
        else:
            add_text(s5, lx + 0.18, ly + 0.18, lw - 0.36, 0.22, step_lbl,
                     font=FONT_MONO, size_pt=9, color=TEXT_MUTED, bold=True)
        add_text(s5, lx + 0.18, ly + 0.50, lw - 0.36, 0.68, main_txt,
                 font=FONT_SANS, size_pt=14.2, color=TEXT_WHITE, bold=True, line_spacing=1.18)
        add_line(s5, lx + 0.18, base_bottom - 0.66, lx + lw - 0.18, base_bottom - 0.66, color=HAIRLINE, width_pt=0.6)
        add_text(s5, lx + 0.18, base_bottom - 0.54, lw - 0.36, 0.44, sub_txt,
                 font=FONT_SANS, size_pt=11, color=TEXT_GRAY, line_spacing=1.15)
        if i < 4:
            mid_y = base_bottom - 0.96
            add_line(s5, lx + lw + 0.04, mid_y, lx + lw + lgap - 0.04, mid_y,
                     color=TEXT_GRAY, width_pt=1.15, arrow_end=True)

    # Bottom highlight line
    add_rect(s5, MARGIN_X, 5.18, CONTENT_W, 0.84, fill_color=SURFACE, line_color=HAIRLINE, line_pt=0.75)
    add_rect(s5, MARGIN_X, 5.18, 0.08, 0.84, fill_color=PURPLE, line_color=None)
    add_text(s5, MARGIN_X + 0.30, 5.26, CONTENT_W - 0.50, 0.36,
             "Badges come from Builder Center community activity, not only course completion.",
             font=FONT_SANS, size_pt=16.5, color=TEXT_WHITE, bold=True)
    add_text(s5, MARGIN_X + 0.30, 5.64, CONTENT_W - 0.50, 0.24,
             "WORKSHOPS  ·  ARTICLES  ·  HACKATHONS  ·  COMMUNITY PARTICIPATION",
             font=FONT_MONO, size_pt=9, color=TEXT_GRAY, char_spacing=0.4)

    add_text(s5, MARGIN_X, 6.28, CONTENT_W, 0.26, "# student-rewards   # hackathons   # workshops",
             font=FONT_MONO, size_pt=9.5, color=TEXT_MUTED)

    add_notes(s5, """[SLIDE 5 — FREE FOR STUDENTS & HACKATHONS | ~2 minutes slides + ~6 minutes LIVE DEMO]

Kya bolna hai:
"Yeh slide students ke liye sab se important hai. Agar aap student hain, toh Builder Center par verification ke baad yeh reward ladder open hota hai:
1. Verify student status →
2. 12 months Skill Builder Premium →
3. 7 badges = $10 credits →
4. 14 badges = +$20 credits →
5. 21 badges = exam voucher.

Yad rakhna: yeh badges sirf courses khatam karne se nahi milte — yeh Builder Center ki community activity (articles, workshops, hackathons, participation) se milte hain."

Demo cue — AB LIVE DEMO PAR SWITCH KAREIN:
1. IMPORTANT (sirf speaker ke liye): Apna own Rewards page live mat kholna agar woh abhi 'Unavailable' show kar raha ho! Is slide ko ladder aur steps se hi samjhao.
2. Builder Center par Workshops page open karein — dikhayein free guided workshops kaise filter aur start karte hain.
3. builder.aws.com/build/hackathons open karein.
4. Koi 1 hackathon khol kar LIVE dikhayein ke building shuru karne se pehle 3 cheezein hamesha parhein: deadline, team size, aur eligibility rules.

Practical tip & Community story (zor se bolne ke liye):
"Hackathons akele nahi, teams jeetti hain! Main ne Pakistan mein OmniCrew tech community start ki aur OmniCrew x Olostep hackathon organize kiya — wahan dekha ke jo teams rules dhyan se parh kar simple, working demo banati hain, wohi jeetti hain." """)

    # ==========================================================================
    # SLIDE 6 — AWS CREDITS, SAFELY
    # ==========================================================================
    s6 = setup_content_slide(
        prs, 6, TOTAL,
        kicker="CREDITS & BILLING",
        heading="AWS credits, safely",
        sublead="Credits let you learn on real infrastructure — protect them with budgets first.",
        right_meta="aws.amazon.com/free"
    )

    pts6 = [
        ("wallet", "New AWS account: up to $200 in credits",
         "Explore eligible services under the free plan before spending anything."),
        ("credit", "Credits pay eligible AWS charges. They are not cash.",
         "Always check expiry dates and service terms before redeeming."),
        ("alert", "Set a budget alert before you build anything.",
         "Get email warnings immediately if usage approaches your limit."),
    ]
    py6 = 2.18
    for i, (icon, main, sub) in enumerate(pts6):
        add_outline_icon(s6, icon, MARGIN_X + 0.04, py6 + 0.14, size=0.34, color=TEXT_WHITE)
        add_text(s6, MARGIN_X + 0.58, py6 + 0.06, 10.6, 0.34, main,
                 font=FONT_SANS, size_pt=19, color=TEXT_WHITE, bold=True)
        add_text(s6, MARGIN_X + 0.58, py6 + 0.40, 10.6, 0.26, sub,
                 font=FONT_SANS, size_pt=12.5, color=TEXT_GRAY)
        if i < 2:
            add_line(s6, MARGIN_X, py6 + 0.76, 13.333 - MARGIN_X, py6 + 0.76, color=HAIRLINE, width_pt=0.65)
        py6 += 0.84

    # Small flow diagram: Billing -> Credits -> Redeem credit
    add_text(s6, MARGIN_X, 4.74, 5.0, 0.22, "HOW TO REDEEM A CREDIT CODE",
             font=FONT_MONO, size_pt=9, color=TEXT_MUTED, char_spacing=0.6)

    flow6 = [("Billing", False), ("Credits", False), ("Redeem credit", True)]
    fw6 = 2.38
    fh6 = 0.90
    fg6 = 0.48
    fy6 = 5.04
    for i, (label, hi) in enumerate(flow6):
        fx = MARGIN_X + i * (fw6 + fg6)
        add_rect(s6, fx, fy6, fw6, fh6, fill_color=SURFACE_ALT if hi else SURFACE,
                 line_color=PURPLE if hi else BORDER_MID, line_pt=1.1 if hi else 0.8)
        add_rect(s6, fx, fy6, fw6, 0.05, fill_color=PURPLE if hi else BORDER_MID, line_color=None)
        add_text(s6, fx, fy6 + 0.05, fw6, fh6 - 0.05, label,
                 font=FONT_SANS, size_pt=16, color=TEXT_WHITE, bold=True,
                 align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        if i < 2:
            add_line(s6, fx + fw6 + 0.06, fy6 + fh6 / 2, fx + fw6 + fg6 - 0.06, fy6 + fh6 / 2,
                     color=TEXT_GRAY, width_pt=1.2, arrow_end=True)

    # Compact safety note box on right
    nx = 9.08
    nw = 13.333 - MARGIN_X - nx  # 3.503 in
    add_rect(s6, nx, fy6, nw, fh6, fill_color=SURFACE, line_color=HAIRLINE, line_pt=0.8)
    add_rect(s6, nx, fy6, 0.06, fh6, fill_color=BORDER_LIGHT, line_color=None)
    add_text(s6, nx + 0.22, fy6 + 0.16, nw - 0.34, 0.20, "BEFORE REDEEMING",
             font=FONT_MONO, size_pt=8.5, color=TEXT_MUTED, char_spacing=0.5)
    add_text(s6, nx + 0.22, fy6 + 0.40, nw - 0.34, 0.40,
             "Check expiry date & eligible services in Billing Console.",
             font=FONT_SANS, size_pt=11.5, color=TEXT_LIGHT, line_spacing=1.15)

    add_text(s6, MARGIN_X, 6.28, CONTENT_W, 0.26, "# aws-credits   # billing-safety   # budgets",
             font=FONT_MONO, size_pt=9.5, color=TEXT_MUTED)

    add_notes(s6, """[SLIDE 6 — AWS CREDITS, SAFELY | ~2 minutes slides + ~6 minutes LIVE DEMO]

Kya bolna hai:
"Ab aate hain AWS credits par — jo log sab se zyada poochte hain.
1. Naye AWS account par aapko up to $200 tak credits mil sakte hain.
2. Yeh credits eligible AWS charges pay karte hain — yeh cash nahi hain, aap bank mein withdraw nahi kar sakte.
3. Kuch bhi deploy karne se PEHLE budget alert lagao taa ke surprise bill kabhi na aaye.

Free Tier free plan 6 months ya credits khatam hone tak chalta hai (jo pehle ho). Is liye credit redeem karne se pehle uski expiry date aur terms zaroor parh lein."

Demo cue — AB LIVE DEMO PAR SWITCH KAREIN:
1. AWS Console open karein → search 'Billing and Cost Management'.
2. Left menu se 'Credits' page dikhayein (path: Billing → Credits → Redeem credit).
3. WARNING (sirf speaker ke liye): Screen share karte waqt apna credit code, AWS Account ID, ya email kabhi screen par show na hone dein!
4. 'AWS Budgets' open karein → 'Create budget' dikhayein (Zero spend ya monthly cost alert email ke saath).

Practical tip (zor se bolne ke liye):
"Getting credits is easy. Building a project without wasting them is the real skill." """)

    # ==========================================================================
    # SLIDE 7 — ACCESS AND USE AWS SERVICES
    # ==========================================================================
    s7 = setup_content_slide(
        prs, 7, TOTAL,
        kicker="AWS CONSOLE",
        heading="Your first AWS service",
        sublead="Follow these four steps every time you test or build in the AWS Console.",
        right_meta="04 STEPS"
    )

    s7_steps = [
        ("01", "monitor", "1. Open AWS Console", "Sign in using your\ndaily IAM user."),
        ("02", "globe", "2. Select your region", "Keep all resources\nin the same region."),
        ("03", "search", "3. Search the service", "Try Amazon S3 or\nAWS Lambda first."),
        ("04", "trash", "4. Delete resources\nafter use", "Clean up so nothing\nkeeps running."),
    ]
    sw = 2.70
    sh = 2.48
    sgap = (CONTENT_W - 4 * sw) / 3
    sy = 2.26
    for i, (num, icon, title, desc) in enumerate(s7_steps):
        sx = MARGIN_X + i * (sw + sgap)
        hi = (i == 3)  # highlight cleanup habit
        add_rect(s7, sx, sy, sw, sh, fill_color=SURFACE, line_color=PURPLE if hi else HAIRLINE, line_pt=1.0 if hi else 0.85)
        add_rect(s7, sx, sy, sw, 0.05, fill_color=PURPLE if hi else BORDER_MID, line_color=None)
        add_text(s7, sx + 0.22, sy + 0.22, 0.6, 0.24, num,
                 font=FONT_MONO, size_pt=10, color=TEXT_MUTED, bold=True)
        add_outline_icon(s7, icon, sx + sw - 0.54, sy + 0.22, size=0.33, color=TEXT_WHITE)
        add_text(s7, sx + 0.22, sy + 0.80, sw - 0.44, 0.72, title,
                 font=FONT_SANS, size_pt=18, color=TEXT_WHITE, bold=True, line_spacing=1.18)
        add_line(s7, sx + 0.22, sy + 1.62, sx + sw - 0.22, sy + 1.62, color=HAIRLINE, width_pt=0.65)
        add_text(s7, sx + 0.22, sy + 1.78, sw - 0.44, 0.54, desc,
                 font=FONT_SANS, size_pt=12.5, color=TEXT_GRAY, line_spacing=1.2)
        if i < 3:
            add_line(s7, sx + sw + 0.06, sy + sh / 2, sx + sw + sgap - 0.06, sy + sh / 2,
                     color=TEXT_GRAY, width_pt=1.15, arrow_end=True)

    # Security line banner (sharp square, white lock icon, purple left accent bar)
    add_rect(s7, MARGIN_X, 5.10, CONTENT_W, 0.90, fill_color=SURFACE, line_color=BORDER_MID, line_pt=0.9)
    add_rect(s7, MARGIN_X, 5.10, 0.08, 0.90, fill_color=PURPLE, line_color=None)
    add_outline_icon(s7, "lock", MARGIN_X + 0.30, 5.36, size=0.36, color=TEXT_WHITE)
    add_tag_block(s7, MARGIN_X + 0.86, 5.42, "SECURITY", fill=None, border=BORDER_LIGHT,
                  text_color=TEXT_LIGHT, size_pt=8.5, pad_x=0.12, h=0.25)
    add_text(s7, MARGIN_X + 1.98, 5.10, CONTENT_W - 2.20, 0.90,
             "Turn on MFA. Never upload access keys to GitHub.",
             font=FONT_SANS, size_pt=19, color=TEXT_WHITE, bold=True, valign=MSO_ANCHOR.MIDDLE)

    add_text(s7, MARGIN_X, 6.28, CONTENT_W, 0.26, "# aws-console   # iam-security   # first-deploy",
             font=FONT_MONO, size_pt=9.5, color=TEXT_MUTED)

    add_notes(s7, """[SLIDE 7 — YOUR FIRST AWS SERVICE | ~2 minutes slides + ~6 minutes LIVE DEMO]

Kya bolna hai:
"AWS Console mein 200+ services hain, dekh kar ghabrana nahi! Har dafa bas yeh 4 simple steps follow karo:
1. AWS Console open karo (root account sirf setup ke liye hai — daily kaam ke liye IAM user use karo).
2. Top-right se apna Region select karo (warna baad mein resources dhoondne mein mushkil hoti hai).
3. Search bar mein apni service dhoondo (e.g. Amazon S3 ya AWS Lambda).
4. Kaam khatam hone ke baad resources DELETE karna kabhi mat bhoolo!

Aur sab se zaroori security rule: MFA on rakho aur access keys kabhi GitHub par push mat karo — bots minutes mein chori kar lete hain."

Demo cue — AB LIVE DEMO PAR SWITCH KAREIN:
1. AWS Console mein top-right Region selector dikhayein.
2. Search bar mein 'S3' (ya 'Lambda') search karein.
3. Live ek chhota S3 bucket (unique naam ke saath) ya ek simple Lambda function create karein.
4. Test/preview dikhayein aur phir LIVE usi waqt us resource ko DELETE karein taa ke cleanup habit students ke dimagh mein baith jaye!

Practical tip (zor se bolne ke liye):
"A small live project is stronger than big empty claims — aur root account ko rozana use mat karna!" """)

    # ==========================================================================
    # SLIDE 8 — INDUSTRY, BRANDING AND COMMUNITY
    # ==========================================================================
    s8 = setup_content_slide(
        prs, 8, TOTAL,
        kicker="INDUSTRY & BRAND",
        heading="Proof creates opportunities",
        sublead="Turn what you learn into visible work that mentors and recruiters can find.",
        right_meta="COMMUNITY"
    )

    chain = [
        ("user", "Profile", False),
        ("layers", "Project", False),
        ("doc", "Article / Post", False),
        ("community", "Community", False),
        ("mic", "Talk /\nOpportunity", True),
    ]
    chw = 2.04
    chh = 1.48
    chgap = (CONTENT_W - 5 * chw) / 4  # ~0.408 in
    chy = 2.24
    for i, (icon, label, hi) in enumerate(chain):
        cx = MARGIN_X + i * (chw + chgap)
        add_rect(s8, cx, chy, chw, chh, fill_color=SURFACE_ALT if hi else SURFACE,
                 line_color=PURPLE if hi else BORDER_MID, line_pt=1.2 if hi else 0.8)
        add_rect(s8, cx, chy, chw, 0.06, fill_color=PURPLE if hi else BORDER_LIGHT, line_color=None)
        add_outline_icon(s8, icon, cx + (chw - 0.34) / 2, chy + 0.28, size=0.34, color=TEXT_WHITE)
        add_text(s8, cx + 0.12, chy + 0.74, chw - 0.24, 0.56, label,
                 font=FONT_SANS, size_pt=14.5, color=TEXT_WHITE, bold=True,
                 align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, line_spacing=1.12)
        if i < 4:
            add_line(s8, cx + chw + 0.06, chy + chh / 2, cx + chw + chgap - 0.06, chy + chh / 2,
                     color=TEXT_GRAY, width_pt=1.2, arrow_end=True)

    # Three short lines
    add_line(s8, MARGIN_X, 4.02, 13.333 - MARGIN_X, 4.02, color=HAIRLINE, width_pt=0.75)
    lines8 = [
        ("01", "Build in public, with real work."),
        ("02", "One useful post or article every week."),
        ("03", "Community is where mentors, teams and invitations come from."),
    ]
    ly8 = 4.24
    for num, txt in lines8:
        add_rect(s8, MARGIN_X, ly8 + 0.08, 0.07, 0.18, fill_color=PURPLE, line_color=None)
        add_text(s8, MARGIN_X + 0.18, ly8 + 0.04, 0.40, 0.26, num,
                 font=FONT_MONO, size_pt=10.5, color=TEXT_LIGHT, bold=True)
        add_text(s8, MARGIN_X + 0.62, ly8, 10.8, 0.36, txt,
                 font=FONT_SANS, size_pt=19, color=TEXT_WHITE, bold=True)
        ly8 += 0.46

    # Real speaker proof strip (ONLY allowed facts!)
    add_rect(s8, MARGIN_X, 5.70, CONTENT_W, 0.44, fill_color=SURFACE, line_color=HAIRLINE, line_pt=0.75)
    add_rect(s8, MARGIN_X, 5.70, 0.07, 0.44, fill_color=PURPLE, line_color=None)
    add_text(s8, MARGIN_X + 0.24, 5.70, CONTENT_W - 0.36, 0.44,
             "AWS Community Day Lahore 2026 Speaker  ·  Founder, OmniCrew  ·  Former Regional Captain, AWS Student Builder Groups",
             font=FONT_MONO, size_pt=9.2, color=TEXT_LIGHT, valign=MSO_ANCHOR.MIDDLE)

    add_text(s8, MARGIN_X, 6.28, CONTENT_W, 0.26, "# build-in-public   # branding   # community",
             font=FONT_MONO, size_pt=9.5, color=TEXT_MUTED)

    add_notes(s8, """[SLIDE 8 — INDUSTRY, BRANDING & COMMUNITY | ~3 minutes]

Kya bolna hai:
"Yeh chain dekhein: Profile → Project → Article / Post → Community → Talk / Opportunity.
Meri apni story bilkul seedhi hai: maine bhi community ke zariye seekha, apne projects aur learnings share kiye, phir Pakistan mein OmniCrew start kiya (OmniCrew x Olostep hackathon organize kiya), AWS Student Builder Groups ka former Regional Captain raha (role ended December 2026), aur AWS Community Day Lahore 2026 mein 'Building and Deploying AI-Powered Web Apps with AWS Amplify and Amazon Bedrock' par speaker bana. Aur aaj aap sab ke saamne Mardan ke students se baat kar raha hoon!

Message simple hai: log unhi builders ko invite karte hain jinhein woh dekh sakte hain. Invisible talent ko opportunity nahi milti."

Demo cue:
Agar waqt ho toh 1 minute ke liye mubasharghazi.me ya apna 1 Builder Center article briefly show kar sakte hain as real proof example. Warna slides par hi rakhein aur story par focus karein.

Practical tip (zor se bolne ke liye):
"No copy-paste motivational posts! Sirf real work, real learning, aur real mistakes share karo — wahi aapka asli brand hai." """)

    # ==========================================================================
    # SLIDE 9 — YOUR 7-DAY PLAN
    # ==========================================================================
    s9 = setup_content_slide(
        prs, 9, TOTAL,
        kicker="7-DAY PLAN",
        heading="Start this week",
        sublead="One small step a day turns zero experience into real proof.",
        right_meta="ACTION PLAN"
    )

    # Compact 7-day plan in two columns
    left_days = [
        ("DAY 01", "Builder ID + complete profile"),
        ("DAY 02", "Student verification"),
        ("DAY 03", "First Skill Builder course"),
        ("DAY 04", "One hands-on lab"),
    ]
    right_days = [
        ("DAY 05", "One workshop"),
        ("DAY 06", "AWS account + budget alert"),
        ("DAY 07", "Small project + one post about it"),
    ]
    col_w = 5.65
    # Left column
    dy = 2.08
    for i, (day, task) in enumerate(left_days):
        if i == 0:
            add_rect(s9, MARGIN_X, dy + 0.06, 0.07, 0.20, fill_color=PURPLE, line_color=None)
            add_text(s9, MARGIN_X + 0.15, dy + 0.05, 0.78, 0.24, day,
                     font=FONT_MONO, size_pt=9.5, color=TEXT_WHITE, bold=True)
        else:
            add_text(s9, MARGIN_X, dy + 0.05, 0.88, 0.24, day,
                     font=FONT_MONO, size_pt=9.5, color=TEXT_MUTED, bold=True)
        add_text(s9, MARGIN_X + 0.96, dy + 0.01, col_w - 1.0, 0.32, task,
                 font=FONT_SANS, size_pt=15, color=TEXT_WHITE, bold=(i == 0))
        if i < 3:
            add_line(s9, MARGIN_X, dy + 0.44, MARGIN_X + col_w, dy + 0.44, color=HAIRLINE, width_pt=0.65)
        dy += 0.52

    # Right column
    rx = MARGIN_X + col_w + 0.533
    dy = 2.08
    for i, (day, task) in enumerate(right_days):
        if i == 2:
            add_rect(s9, rx, dy + 0.06, 0.07, 0.20, fill_color=PURPLE, line_color=None)
            add_text(s9, rx + 0.15, dy + 0.05, 0.78, 0.24, day,
                     font=FONT_MONO, size_pt=9.5, color=TEXT_WHITE, bold=True)
        else:
            add_text(s9, rx, dy + 0.05, 0.88, 0.24, day,
                     font=FONT_MONO, size_pt=9.5, color=TEXT_MUTED, bold=True)
        add_text(s9, rx + 0.96, dy + 0.01, col_w - 1.0, 0.32, task,
                 font=FONT_SANS, size_pt=15, color=TEXT_WHITE, bold=(i == 2))
        add_line(s9, rx, dy + 0.44, rx + col_w, dy + 0.44, color=HAIRLINE, width_pt=0.65)
        dy += 0.52

    # Subtle reminder slot in row 4 of right column
    add_tag_block(s9, rx, dy + 0.03, "HOMEWORK", fill=None, border=BORDER_LIGHT,
                  text_color=TEXT_WHITE, size_pt=8.4, pad_x=0.10, h=0.25)
    add_text(s9, rx + 1.18, dy + 0.01, col_w - 1.22, 0.30, "Create your Builder ID today",
             font=FONT_SANS, size_pt=14, color=TEXT_GRAY)

    # Hairline before links
    add_line(s9, MARGIN_X, 4.30, 13.333 - MARGIN_X, 4.30, color=HAIRLINE, width_pt=0.75)

    # Official links row in monospace (ALL 5 allowed links)
    add_text(s9, MARGIN_X, 4.48, 3.0, 0.22, "OFFICIAL LINKS",
             font=FONT_MONO, size_pt=8.8, color=TEXT_MUTED, char_spacing=0.6)
    add_text(s9, MARGIN_X, 4.74, CONTENT_W, 0.54,
             "builder.aws.com  ·  skillbuilder.aws  ·  aws.amazon.com/free  ·  builder.aws.com/build/hackathons  ·  mubasharghazi.me",
             font=FONT_MONO, size_pt=10.8, color=TEXT_LIGHT, line_spacing=1.35)

    # Deep navy (#001A66) banner at bottom with white rectangular button (NO date / NO coming soon)
    by9, bh9 = 5.44, 0.96
    add_rect(s9, MARGIN_X, by9, CONTENT_W, bh9, fill_color=NAVY, line_color=None)
    add_text(s9, MARGIN_X + 0.36, by9, 8.2, bh9,
             "Aaj account banao, kal se builder bano.",
             font=FONT_SANS, size_pt=22, color=TEXT_WHITE, bold=True, valign=MSO_ANCHOR.MIDDLE)
    btn_w, btn_h = 2.55, 0.50
    btn_x = MARGIN_X + CONTENT_W - btn_w - 0.34
    btn_y = by9 + (bh9 - btn_h) / 2
    add_rect(s9, btn_x, btn_y, btn_w, btn_h, fill_color=PURE_WHITE, line_color=None)
    add_text(s9, btn_x, btn_y, btn_w, btn_h, "START BUILDING",
             font=FONT_SANS, size_pt=11.5, color=PURE_BLACK, bold=True,
             align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, char_spacing=0.6)

    add_notes(s9, """[SLIDE 9 — 7-DAY PLAN | ~2 minutes]

Kya bolna hai:
"Yeh raha aapka 7-day homework plan — roz sirf 30 minute do aur 1 week mein aap zero se builder ban jaoge:
• Day 1: Builder ID banao + apna profile complete karo.
• Day 2: Student verification apply karo.
• Day 3: Apna pehla Skill Builder course shuru karo.
• Day 4: Ek hands-on lab complete karo.
• Day 5: Ek workshop join karo.
• Day 6: AWS account set up karo + budget alert lagao!
• Day 7: Ek chhota project banao aur us par ek post likho.

Saare official links screen par hain: builder.aws.com, skillbuilder.aws, aws.amazon.com/free, builder.aws.com/build/hackathons, aur mera portfolio mubasharghazi.me."

Demo cue:
Abhi slide 9 dikha kar links note karne dein, phir Slide 10 (Let's Connect) par switch karein Q&A ke liye.

Practical tip (zor se bolne ke liye):
"Aaj raat sone se pehle apna Builder ID zaroor bana lena. Aaj account banao, kal se builder bano!" """)

    # ==========================================================================
    # SLIDE 10 — LET'S CONNECT & Q&A (LARGE QR CODES)
    # ==========================================================================
    s10 = setup_content_slide(
        prs, 10, TOTAL,
        kicker="Q&A & CONNECT",
        heading="Let's connect",
        sublead="Scan to follow updates, resources, and future community sessions.",
        right_meta="THANK YOU"
    )

    # Left column: Q&A prompt + speaker details + portfolio link
    add_rect(s10, MARGIN_X, 2.34, 4.95, 2.74, fill_color=SURFACE, line_color=HAIRLINE, line_pt=0.85)
    add_rect(s10, MARGIN_X, 2.34, 4.95, 0.06, fill_color=PURPLE, line_color=None)
    add_tag_block(s10, MARGIN_X + 0.30, 2.66, "Q & A", fill=None, border=BORDER_LIGHT,
                  text_color=TEXT_WHITE, size_pt=9.5, pad_x=0.16, h=0.28)
    add_text(s10, MARGIN_X + 0.30, 3.12, 4.35, 0.56, "Questions?",
             font=FONT_SANS, size_pt=30, color=TEXT_WHITE, bold=True)
    add_text(s10, MARGIN_X + 0.30, 3.68, 4.35, 0.54,
             "Ask anything about Builder Center,\nSkill Builder, labs, credits, or hackathons.",
             font=FONT_SANS, size_pt=13, color=TEXT_GRAY, line_spacing=1.25)
    add_line(s10, MARGIN_X + 0.30, 4.38, MARGIN_X + 4.65, 4.38, color=HAIRLINE, width_pt=0.65)
    add_text(s10, MARGIN_X + 0.30, 4.54, 4.35, 0.30, "mubasharghazi.me",
             font=FONT_MONO, size_pt=13, color=TEXT_LIGHT, bold=True)

    # Bottom speaker line under card
    add_text(s10, MARGIN_X, 5.42, 5.2, 0.34, "Mubashar Ghazi",
             font=FONT_SANS, size_pt=19, color=TEXT_WHITE, bold=True)
    add_text(s10, MARGIN_X, 5.79, 5.6, 0.44,
             "Software Engineer | Cloud & AI\nAWS Certified | Community Builder",
             font=FONT_SANS, size_pt=12.5, color=TEXT_GRAY, line_spacing=1.25)

    # Right side: TWO LARGE, SCANNABLE QR CODES in sharp square white frames
    qr_linkedin = "mubasharghazi-linkdein-qrcode.png"
    qr_whatsapp = "whatsapp-channel.png"
    card_w, card_h = 3.10, 3.68
    qr_img_sz = 2.66
    qy10 = 2.34
    gap10 = 0.44
    qx_start = 13.333 - MARGIN_X - (2 * card_w + gap10)  # 6.043 in

    for idx, (qfile, qtitle, qsub) in enumerate([
        (qr_linkedin, "LINKEDIN", "Connect & follow posts"),
        (qr_whatsapp, "WHATSAPP CHANNEL", "Resources & updates"),
    ]):
        cx = qx_start + idx * (card_w + gap10)
        add_rect(s10, cx, qy10, card_w, card_h, fill_color=SURFACE, line_color=BORDER_MID, line_pt=0.9)
        add_rect(s10, cx, qy10, card_w, 0.06, fill_color=PURPLE if idx == 0 else BORDER_LIGHT, line_color=None)
        # White square quiet zone for crisp scanning
        qbx = cx + (card_w - qr_img_sz) / 2
        qby = qy10 + 0.24
        add_rect(s10, qbx, qby, qr_img_sz, qr_img_sz, fill_color=PURE_WHITE, line_color=None)
        if os.path.exists(qfile):
            s10.shapes.add_picture(qfile, Inches(qbx + 0.08), Inches(qby + 0.08),
                                   width=Inches(qr_img_sz - 0.16), height=Inches(qr_img_sz - 0.16))
        add_text(s10, cx + 0.16, qby + qr_img_sz + 0.16, card_w - 0.32, 0.24, qtitle,
                 font=FONT_MONO, size_pt=11, color=TEXT_WHITE, bold=True, align=PP_ALIGN.CENTER, char_spacing=0.6)
        add_text(s10, cx + 0.16, qby + qr_img_sz + 0.40, card_w - 0.32, 0.22, qsub,
                 font=FONT_SANS, size_pt=11, color=TEXT_GRAY, align=PP_ALIGN.CENTER)

    add_notes(s10, """[SLIDE 10 — LET'S CONNECT & Q&A | ~5 minutes]

Kya bolna hai:
"Thank you so much for joining! Ab 5 minutes Q&A ke liye hain — jo bhi sawaal hai chat mein pooch lein ya mic open karein.

Aap LinkedIn aur WhatsApp Channel ke bade QR codes scan karke connect kar sakte hain. Wahan main regular cloud, AI aur student opportunities ke resources share karta hoon. Mera portfolio mubasharghazi.me bhi saamne hai."

Demo cue:
Q&A ke dauran yeh slide screen par hi rakhein taa ke har student aasani se QR codes scan kar sake.

Practical tip / closing (zor se bolne ke liye):
"Jab aap apna pehla Builder Center profile ya project post karein, toh LinkedIn par mujhe tag zaroor karein — I'd love to see and support your work!" """)

    prs.save(output_path)
    print(f"Saved: {output_path}")

if __name__ == "__main__":
    out = os.path.join(os.getcwd(), "AWS_Zero_to_Builder_Mubashar_Ghazi.pptx")
    build_deck(out)
