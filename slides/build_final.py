"""Fill the team's final-presentation file with the project content.

    python slides/build_final.py slides/team_source.pptx slides/ECE594_Final.pptx

Starts from the team's deck (UIC template, Times New Roman, black text) and keeps
its title, motivation, benchmark and Q&A slides. Slides that described work we did
not do (SPICEPilot++, parameter tuning, a spec-driven benchmark) are replaced.
Figures come from VIZ/figures_academic (VIZ_THEME=academic VIZ/make_figures.py),
formulas from VIZ/figures/formula_*.png (VIZ/latex/build.sh).
Every number is from EXPERIMENT_LOG.md / VIZ/data, see slides/build_deck.py notes.
"""
from __future__ import annotations

import copy
import io
import sys
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
FIG = ROOT / "VIZ" / "figures_academic"
FORM = ROOT / "VIZ" / "figures"
FONT = "Times New Roman"
MONO = "Courier New"
BLACK = RGBColor(0, 0, 0)
GRAY = RGBColor(0x59, 0x59, 0x59)
LIGHT = RGBColor(0xBF, 0xBF, 0xBF)
RED = RGBColor(0xA5, 0x00, 0x21)

src, out = sys.argv[1], sys.argv[2]
prs = Presentation(src)
S = list(prs.slides)  # original order, 0-based
LAYOUT = S[6].slide_layout
SLDNUM_XML = copy.deepcopy(next(sh._element for sh in S[1].shapes
                                if sh.is_placeholder and sh.placeholder_format.idx == 12))


# ------------------------------------------------------------------ helpers
def style_run(r, size=None, bold=None, italic=None, color=BLACK, font=FONT, underline=None):
    f = r.font
    f.name = font
    rpr = r._r.get_or_add_rPr()
    for tag in ("a:cs", "a:ea"):
        el = rpr.find(qn(tag))
        if el is None:
            el = etree.SubElement(rpr, qn(tag))
        el.set("typeface", font)
    if size:
        f.size = Pt(size)
    if bold is not None:
        f.bold = bold
    if italic is not None:
        f.italic = italic
    if underline is not None:
        f.underline = underline
    if color is not None:
        f.color.rgb = color


def set_bullet(p, kind, level_indent=0.28):
    """kind: None (no bullet), 'dot', 'num'."""
    pPr = p._p.get_or_add_pPr()
    for tag in ("a:buNone", "a:buChar", "a:buAutoNum", "a:buFont"):
        for el in pPr.findall(qn(tag)):
            pPr.remove(el)
    if kind is None:
        pPr.set("marL", "0")
        pPr.set("indent", "0")
        etree.SubElement(pPr, qn("a:buNone"))
        return
    ind = int(Inches(level_indent))
    pPr.set("marL", str(ind))
    pPr.set("indent", str(-ind))
    bf = etree.SubElement(pPr, qn("a:buFont"))
    bf.set("typeface", FONT)
    if kind == "num":
        an = etree.SubElement(pPr, qn("a:buAutoNum"))
        an.set("type", "arabicPeriod")
    else:
        bc = etree.SubElement(pPr, qn("a:buChar"))
        bc.set("char", "•")


def fill(tf, paras, size=18, color=BLACK, space=6, align=None, font=FONT, line=None):
    """paras: list of items. item = str | dict(runs=[(text, fmt)], bullet=..., size=..)"""
    tf.word_wrap = True
    for extra in tf.paragraphs[1:]:
        extra._p.getparent().remove(extra._p)
    p0 = tf.paragraphs[0]._p
    for child in list(p0):
        if child.tag != qn("a:pPr"):
            p0.remove(child)
    first = True
    for item in paras:
        if isinstance(item, str):
            item = {"runs": [(item, {})]}
        elif isinstance(item, tuple):
            item = {"runs": [item]}
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        for t in list(p.runs):
            t._r.getparent().remove(t._r)
        set_bullet(p, item.get("bullet"))
        if align is not None:
            p.alignment = align
        p.space_after = Pt(item.get("space", space))
        if line:
            p.line_spacing = line
        for text, fmt in item["runs"]:
            r = p.add_run()
            r.text = text
            style_run(r, size=fmt.get("size", item.get("size", size)), bold=fmt.get("b", False),
                      italic=fmt.get("i", False), color=fmt.get("color", item.get("color", color)),
                      font=fmt.get("font", font), underline=fmt.get("u"))
    return tf


def text(slide, x, y, w, h, paras, size=18, anchor=MSO_ANCHOR.TOP, margin=0.05, **kw):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.vertical_anchor = anchor
    for side in ("left", "right", "top", "bottom"):
        setattr(tf, f"margin_{side}", Inches(margin))
    fill(tf, paras, size=size, **kw)
    return tb


def B(t, **f):
    return (t, dict(b=True, **f))


def I(t, **f):
    return (t, dict(i=True, **f))


def R(t, **f):
    return (t, f)


def bullet(*runs, size=None, space=None):
    d = {"runs": [r if isinstance(r, tuple) else (r, {}) for r in runs], "bullet": "dot"}
    if size:
        d["size"] = size
    if space is not None:
        d["space"] = space
    return d


def caption(slide, y, s, x=0.35, w=9.3):
    return text(slide, x, y, w, 0.3, [R(s, color=GRAY)], size=11)


def picture(slide, path, x, y, w=None, h=None, alt=""):
    from PIL import Image
    iw, ih = Image.open(path).size
    if w and h:
        if iw / ih > w / h:
            h2 = w * ih / iw
            y += (h - h2) / 2
            h = h2
        else:
            w2 = h * iw / ih
            x += (w - w2) / 2
            w = w2
    elif w:
        h = w * ih / iw
    else:
        w = h * iw / ih
    pic = slide.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(w), Inches(h))
    pic._element.nvPicPr.cNvPr.set("descr", alt)
    return pic


def picture_blob(slide, blob, x, y, w, alt=""):
    from PIL import Image
    iw, ih = Image.open(io.BytesIO(blob)).size
    pic = slide.shapes.add_picture(io.BytesIO(blob), Inches(x), Inches(y), Inches(w), Inches(w * ih / iw))
    pic._element.nvPicPr.cNvPr.set("descr", alt)
    return pic


def _border(tc, side, w_pt, color="000000"):
    tcPr = tc.get_or_add_tcPr()
    tag = {"T": "a:lnT", "B": "a:lnB", "L": "a:lnL", "R": "a:lnR"}[side]
    for el in tcPr.findall(qn(tag)):
        tcPr.remove(el)
    ln = etree.SubElement(tcPr, qn(tag))
    if w_pt == 0:
        ln.set("w", "0")
        etree.SubElement(ln, qn("a:noFill"))
        return
    ln.set("w", str(int(Pt(w_pt))))
    sf = etree.SubElement(ln, qn("a:solidFill"))
    c = etree.SubElement(sf, qn("a:srgbClr"))
    c.set("val", color)


def table(slide, x, y, w, rows, col_w, size=13, row_h=0.36, header=True, mono_cols=()):
    """Booktabs-style table: rules above and below the header and at the bottom, no fills."""
    nr, nc = len(rows), len(rows[0])
    gt = slide.shapes.add_table(nr, nc, Inches(x), Inches(y), Inches(w), Inches(row_h * nr))
    tbl = gt.table
    tblPr = tbl._tbl.tblPr
    for a in ("firstRow", "bandRow"):
        tblPr.set(a, "0")
    sid = tblPr.find(qn("a:tableStyleId"))
    if sid is None:
        sid = etree.SubElement(tblPr, qn("a:tableStyleId"))
    sid.text = "{2D5ABB26-0587-4C30-8999-92F81FD0307C}"  # No Style, No Grid
    for j, cw in enumerate(col_w):
        tbl.columns[j].width = Inches(cw)
    for i in range(nr):
        tbl.rows[i].height = Inches(row_h)
        for j in range(nc):
            cell = tbl.cell(i, j)
            cell.fill.background()
            cell.margin_left = cell.margin_right = Inches(0.06)
            cell.margin_top = cell.margin_bottom = Inches(0.03)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            v = rows[i][j]
            runs = v if isinstance(v, list) else [(str(v), {})]
            hdr = header and i == 0
            fnt = MONO if j in mono_cols and not hdr else FONT
            fill(cell.text_frame, [{"runs": [(t, dict(f, b=f.get("b", hdr), font=f.get("font", fnt)))
                                             for t, f in runs]}],
                 size=size, space=0)
            for side in "LR":
                _border(cell._tc, side, 0)
            _border(cell._tc, "T", 1.5 if i == 0 else (0.75 if (header and i == 1) else 0))
            _border(cell._tc, "B", 1.5 if i == nr - 1 else (0.75 if hdr else 0))
    return gt


def box(slide, x, y, w, h, paras, size=13, line=BLACK, lw=1.0, dash=False, fill_rgb=None, bold_first=True):
    sp = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    sp.shadow.inherit = False
    if fill_rgb is None:
        sp.fill.background()
    else:
        sp.fill.solid()
        sp.fill.fore_color.rgb = fill_rgb
    sp.line.color.rgb = line
    sp.line.width = Pt(lw)
    if dash:
        from pptx.enum.dml import MSO_LINE
        sp.line.dash_style = MSO_LINE.DASH
    tf = sp.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    for side in ("left", "right"):
        setattr(tf, f"margin_{side}", Inches(0.06))
    items = []
    for k, ptxt in enumerate(paras):
        if isinstance(ptxt, str):
            items.append({"runs": [(ptxt, {"b": bold_first and k == 0})], "space": 0})
        else:
            items.append({"runs": ptxt, "space": 0})
    fill(tf, items, size=size, align=PP_ALIGN.CENTER, space=0)
    return sp


def arrow(slide, x1, y1, x2, y2, color=BLACK, w=1.25):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = color
    c.line.width = Pt(w)
    ln = c.line._get_or_add_ln()
    te = etree.SubElement(ln, qn("a:tailEnd"))
    te.set("type", "triangle")
    te.set("w", "med")
    te.set("len", "med")
    return c


def set_title(slide, title):
    tf = slide.shapes.title.text_frame
    fill(tf, [{"runs": [(title, {})], "space": 0}], size=32)


def notes(slide, s):
    slide.notes_slide.notes_text_frame.text = s


def new_slide(title, sub=None):
    """Same layout and look as the team's content slides; optional subheading line."""
    s = prs.slides.add_slide(LAYOUT)
    set_title(s, title)
    for ph in list(s.placeholders):
        if ph.placeholder_format.idx == 13:
            ph._element.getparent().remove(ph._element)
    s.shapes._spTree.append(copy.deepcopy(SLDNUM_XML))
    if sub:
        text(s, 0.35, 1.25, 9.3, 0.45, [R(sub)], size=22)
    return s


def body_placeholder(slide):
    return next(ph for ph in slide.placeholders if ph.placeholder_format.idx == 13)


# ------------------------------------------------------------------ keep + edit team slides
title_sl, mot1, mot2, bench, qa = S[0], S[1], S[2], S[4], S[12]
spicepilot_blob = next(sh for sh in S[3].shapes if sh.shape_type == 13).image.blob

# slide 2: core problem
fill(body_placeholder(mot1).text_frame, [
    {"runs": [("Core problem:", {})], "bullet": None},
    {"runs": [("To test a circuit in simulation you have to write a testbench: a source on every input "
               "net and the right analysis (OP, DC, AC, transient). Doing this by hand is slow, and it "
               "gets slower as circuits grow.", {})], "bullet": "num"},
    {"runs": [("LLM assistants are already common in digital design. Analog work is newer: SPICEPilot, "
               "AnalogCoder, AnalogCoder-Pro and AnalogAgent have the model write PySpice code and "
               "check it in the ngspice simulator.", {})], "bullet": "num"},
    {"runs": [("These systems repair mistakes by sending the simulator's error back to the model. Each "
               "retry resends the whole conversation, so every repair costs more tokens than the last. "
               "That cost is what this project measures and reduces.", {})], "bullet": "num"},
], size=22, space=10)
for p in body_placeholder(mot1).text_frame.paragraphs[1:]:
    p._p.get_or_add_pPr().set("marL", "514350")
    p._p.get_or_add_pPr().set("indent", "-514350")
notes(mot1, "Testing a circuit means writing a testbench by hand, which is slow. LLM tools for analog circuits "
      "now exist (SPICEPilot, AnalogCoder, AnalogCoder-Pro, AnalogAgent). They all fix errors by feeding the "
      "simulator output back to the model, and that loop resends the full conversation on every retry. "
      "Our project is about the token cost of that loop.")

# slide 3: why LLMs and PySpice (keep the AnalogCoder figure)
bp = body_placeholder(mot2)
bp.top, bp.height = Inches(1.25), Inches(2.45)
fill(bp.text_frame, [
    {"runs": [("Why LLMs and PySpice?", {})], "bullet": None, "size": 22},
    bullet("A circuit can be written as a diagram, a SPICE netlist, or Python code using PySpice. "
           "AnalogCoder chose PySpice because LLMs write Python well [1]."),
    bullet("The model's code is run, ngspice simulates it, and a checker decides pass or fail. "
           "If it fails, the error goes back to the model for up to 2 more tries [1, 2]."),
    bullet("AnalogCoder already noticed that token use keeps climbing with each extra attempt, "
           "which is why it stops after three [1]."),
], size=17, space=5)
caption(mot2, 6.83, "Figure: the same common-source amplifier as a circuit diagram, SPICE code and Python code (from AnalogCoder [1]).")
notes(mot2, "This figure is from the AnalogCoder paper. AnalogCoder writes circuits as Python with PySpice because "
      "LLMs are good at Python, then simulates them with ngspice. A checker decides pass or fail, and failures "
      "are sent back for at most two repairs. AnalogCoder capped it at three attempts because token use keeps "
      "growing with each attempt. That observation is our starting point.")

# slide 5: benchmark (fresh copy of the table image, real caption)
for sh in list(bench.shapes):
    if sh.shape_type == 13:
        sh._element.getparent().remove(sh._element)
picture(bench, FORM / "benchmark_table.png", 0.35, 1.3, w=9.3,
        alt="Table of the 28 AnalogCoder-Pro benchmark tasks with level, type and description")
bp = body_placeholder(bench)
bp.top, bp.height = Inches(4.95), Inches(1.9)
fill(bp.text_frame, [
    bullet("We use the 28 AnalogCoder-Pro tasks and their checkers without changes [2]; the paper groups "
           "them into 13 circuit types."),
    bullet("Difficulty follows AnalogCoder: the number of components and how they are connected [1]."),
    bullet("We did not add any tasks. Building a larger benchmark was in the proposal but was not done."),
], size=17, space=4)
notes(bench, "These are the 28 tasks from AnalogCoder-Pro, used unchanged with their own checkers. The paper says "
      "13 circuit types (the four passive filters count as one family). We did not build a new benchmark; that "
      "proposal item is not done.")


# ------------------------------------------------------------------ new slides
def slide_previous_works():
    s = new_slide("Previous Works & Bottleneck", "LLM-based analog circuit generation")
    rows = [
        ["Work", "What it does", "Evaluation"],
        ["SPICEPilot (2024) [3]", "Prompt-based PySpice generation with curated instructions and examples",
         "Pass@k; benchmark ranked by transistor count"],
        ["AnalogCoder (AAAI 2025) [1]", "Training-free; simulator-feedback repair loop; library of reusable subcircuits",
         "24 tasks; Pass@1, Pass@5, #Solved"],
        ["AnalogCoder-Pro (2025) [2]", "Adds waveform-image diagnosis and Bayesian-optimization sizing",
         "28 tasks, 13 types; Pass@k, n = 30"],
        ["AnalogAgent (2026) [4]", "Multi-agent design with a memory of past fixes",
         "30 tasks; Pass@k and tokens to first success"],
    ]
    table(s, 0.35, 1.85, 9.3, rows, [2.45, 4.0, 2.85], size=14, row_h=0.62)
    text(s, 0.35, 5.25, 9.3, 1.5, [
        bullet("All four use the same loop: generate code, simulate, send the error back, regenerate."),
        bullet("Tokens are mentioned but never the main target. AnalogCoder caps attempts at three because "
               "token use keeps rising [1]; AnalogAgent reports about 40K tokens to first success for "
               "AnalogCoder-Pro [4]."),
    ], size=16, space=5)
    notes(s, "Four related systems. SPICEPilot is prompt based. AnalogCoder adds the feedback loop and a tool library. "
          "AnalogCoder-Pro adds waveform images and sizing. AnalogAgent adds multiple agents and a memory. All of "
          "them use the generate-simulate-repair loop. Token cost shows up in two places: AnalogCoder's choice of "
          "three attempts and AnalogAgent's tokens-to-first-success number. Nobody targets it directly.")


def slide_why_pro():
    s = new_slide("Previous Works & Bottleneck", "Why we built on AnalogCoder-Pro instead of SPICEPilot")
    picture_blob(s, spicepilot_blob, 0.35, 1.9, 4.6, alt="SPICEPilot pipeline figure")
    caption(s, 3.6, "SPICEPilot pipeline (from [3]).", w=4.6)
    text(s, 5.15, 1.85, 4.5, 4.9, [
        bullet("Our proposal started from SPICEPilot and planned to extend it."),
        bullet("Its public repository has the prompt, the circuit list and sample outputs. There is no "
               "runnable generate, simulate and repair loop, and the paper validates designs by expert review."),
        bullet("Measuring token savings takes thousands of unattended runs with an automatic pass/fail. "
               "AnalogCoder-Pro provides that: a runner, per-type checkers and 28 tasks [2]."),
        bullet("From SPICEPilot we kept the problem framing, PySpice with ngspice, and Pass@k."),
    ], size=16, space=8)
    notes(s, "The proposal was built around SPICEPilot. When we tried to run it, the public repo turned out to have "
          "prompts, a circuit list and sample outputs, but no loop we could run, and validation in the paper is done "
          "by an expert. For a token study we need many automatic runs with automatic grading, so we moved to "
          "AnalogCoder-Pro, which has a runner and checkers.")


def slide_baseline():
    s = new_slide("Previous Works & Bottleneck", "Baseline: the AnalogCoder-Pro loop with full history")
    picture(s, FIG / "fig1_baseline_growth.png", 0.3, 1.85, w=5.6,
            alt="Input tokens per request grow from 1.4k to 4.7k to 8.5k across three generations")
    caption(s, 6.85, "Run 002: qwen3.5:9b local (Ollama, Q4_K_M), 28 tasks × 1 trial, up to 3 generations.")
    text(s, 6.05, 1.9, 3.6, 4.6, [
        bullet(B("393k"), R(" tokens for one pass over 28 tasks; 14 passed")),
        bullet(B("85%"), R(" of input tokens are spent in repair calls")),
        bullet(B("78%"), R(" of all tokens went to tasks that still failed")),
        bullet(B("20 of 63"), R(" replies were cut off at the 4,096-token output cap")),
        bullet("A repair request carries the task plus every earlier answer and error, so it grows with each retry."),
    ], size=16, space=8)
    notes(s, "Our first full baseline: AnalogCoder-Pro's own loop with a local qwen3.5 9B model on all 28 tasks. "
          "It used 393 thousand tokens. 85 percent of the input went to repair calls, and 78 percent of all tokens "
          "went to tasks that failed anyway. The median request grows from 1.4k to 4.7k to 8.5k tokens.")


def slide_bottleneck():
    s = new_slide("Previous Works & Bottleneck", "Bottleneck: most failures are coding slips")
    picture(s, FIG / "fig2_failure_taxonomy.png", 0.3, 1.85, w=5.6,
            alt="Bar chart: 56 of 67 failures are coding slips, 6 are circuit errors")
    caption(s, 6.85, "Hand classification of every feedback message in Runs 002, 004 and 006 to 010 (qwen3.5:9b, local).")
    text(s, 6.05, 1.9, 3.6, 4.6, [
        bullet("We read all 67 repair-feedback messages from the early runs: 56 coding slips, 5 with no visible "
               "reason, 6 real circuit errors."),
        bullet(B("Bottleneck 1: "), R("every repair resends old, often cut-off replies.")),
        bullet(B("Bottleneck 2: "), R("a full model call is spent on fixes like pF → u_pF.")),
        bullet("Upstream feedback can point at the wrong layer: a Python NameError was answered with "
               "\"check the circuit topology\"."),
    ], size=16, space=8)
    notes(s, "We read every failure message by hand. Most were not circuit mistakes: cut-off replies, unit names like "
          "pF that PySpice does not define, elements defined twice. Only 6 of 67 were wrong circuits. That gives two "
          "bottlenecks: the repair context is large and mostly old replies, and many repairs are spent on slips a "
          "program could fix.")


def slide_metrics():
    s = new_slide("Metrics")
    rows = [
        ("formula_pass.png", 0.5,
         [R("A design passes only if the code runs ("), I("e"), R(" = 0), ngspice simulates it ("), I("s"),
          R(" = 0), and every check for its circuit type holds. The checkers are AnalogCoder-Pro's, unchanged [2].")]),
        ("formula_passk.png", 0.5,
         [R("Chance that at least one of "), I("k"), R(" trials passes [1, 2]. We use "), I("n"),
          R(" = 5 trials per task (the papers use 15 to 30) and "), I("k"),
          R(" = 1, 5. One trial = first answer + up to 2 repairs.")]),
        ("formula_repair_success.png", 0.6,
         [R("Repair success (ours): the share of failed first answers that a repair fixed. "
            "This is the step our modes change.")]),
        ("formula_tokens.png", 0.55,
         [R("Token cost (ours): input + output tokens over every model call, plus billed USD. "
            "AnalogAgent reports a related number, tokens to first success [4].")]),
    ]
    from PIL import Image
    y = 1.3
    for img, _, runs in rows:
        px_h = Image.open(FORM / img).size[1]
        h = px_h / 400 * 0.75
        picture(s, FORM / img, 0.45, y, h=h, alt=img)
        text(s, 0.35, y + h + 0.05, 9.3, 0.7, [bullet(*runs, size=15)], size=15)
        y += h + 0.76
    notes(s, "Same pass definition and Pass@k as AnalogCoder and AnalogCoder-Pro. A design passes only if the code "
          "runs, the simulator converges and the type checker accepts it. We run 5 trials per task instead of 15 to 30 "
          "because of budget. We add two measures of our own: repair success, which looks only at attempts whose first "
          "answer failed, and total token cost over every call.")


def slide_solution():
    s = new_slide("Proposed Solution")
    items = [
        ("1. Define the question",
         "How many tokens does the repair loop spend, and how much of that can we remove without lowering the pass rate?"),
        ("2. Keep the benchmark fixed",
         "Use the AnalogCoder-Pro tasks and checkers unchanged, so a change in pass rate can only come from our method."),
        ("3. Change only the repair step",
         "Record tokens and cost for every call, add five repair-context modes, and add a zero-token auto-fix "
         "and lint gate before simulation."),
    ]
    paras = []
    for head, body in items:
        paras.append({"runs": [(head, {"i": True, "u": True})], "bullet": None, "size": 22, "space": 4})
        paras.append({"runs": [(body, {})], "bullet": None, "size": 20, "space": 22})
    text(s, 0.35, 1.35, 9.3, 5.4, paras)
    notes(s, "Three steps. The question is about tokens in the repair loop. We keep the benchmark and checkers fixed so "
          "the comparison is fair. Then we change only what happens at repair time: we measure every call, add five "
          "ways of building the repair request, and add a free code fixer before simulation.")


def slide_architecture():
    s = new_slide("Implementation & Demonstration", "Pipeline architecture")
    up = dict(line=BLACK, lw=1.0)
    ours = dict(line=RED, lw=2.25)
    A, Bx, C, W = 0.45, 3.7, 6.95, 2.6
    r1, r2, r3, H = 1.95, 3.35, 4.75, 0.95
    box(s, A, r1, W, H, ["Task", "28 AnalogCoder-Pro tasks"], **up)
    box(s, Bx, r1, W, H, ["Usage accounting (ours)", "tokens and USD for every call"], dash=True, **ours)
    box(s, C, r1, W, H, ["PASS", "design accepted, trial ends"], **up)
    box(s, A, r2, W, H, ["LLM", "writes a plan + PySpice code"], **up)
    box(s, Bx, r2, W, H, ["Auto-fix + lint gate (ours)", "units, keyword params, duplicates"], **ours)
    box(s, C, r2, W, H, ["ngspice + type checker", "OP / DC / AC / transient"], **up)
    box(s, C, r3, W, H, ["Feedback", "first failing stage (upstream)"], **up)
    box(s, A, r3, Bx + W - A, H, ["Context strategy (ours)",
                                 "builds the next repair request: one of 5 modes"], **ours)
    m = H / 2
    arrow(s, A + W / 2, r1 + H, A + W / 2, r2)                   # task -> LLM
    arrow(s, A + W, r2 + m, Bx, r2 + m)                          # LLM -> autofix
    arrow(s, Bx + W, r2 + m, C, r2 + m)                          # autofix -> sim
    arrow(s, C + W / 2, r2, C + W / 2, r1 + H)                   # sim -> pass
    arrow(s, C + W / 2, r2 + H, C + W / 2, r3)                   # sim -> feedback
    arrow(s, C, r3 + m, Bx + W, r3 + m)                          # feedback -> context
    arrow(s, A + 0.5, r3, A + 0.5, r2 + H)                       # context -> LLM
    text(s, C + W / 2 + 0.05, r1 + H + 0.08, 0.8, 0.3, [R("pass")], size=12)
    text(s, C + W / 2 + 0.05, r2 + H + 0.08, 0.8, 0.3, [R("fail")], size=12)
    text(s, A + 0.55, r2 + H + 0.06, 2.0, 0.3, [R("repair (≤ 2)")], size=12)
    arrow(s, Bx + W / 2, r1 + H, Bx + W / 2, r2, color=GRAY, w=0.75)
    text(s, 0.35, 5.95, 9.3, 0.9, [
        {"runs": [("Thin black: AnalogCoder-Pro, unchanged.  Red: our additions.  ", {}),
                  ("With all our options off, requests are byte-identical to upstream (tested end to end).", {})],
         "size": 14},
    ], size=14)
    notes(s, "Black boxes are the unchanged AnalogCoder-Pro loop: the model writes code, ngspice simulates it, the checker "
          "passes or fails it, and the feedback goes back for at most two repairs. Red boxes are ours: the context "
          "strategy that rewrites only the repair requests, the auto-fix and lint gate between the model's code and the "
          "simulator, and the usage accounting that records every call. With our options off, the requests are identical "
          "to upstream.")


def slide_modes():
    s = new_slide("Implementation & Demonstration", "Five repair-context modes")
    rows = [
        ["Mode", "What one repair request carries", "Input of repair r"],
        ["Full history (baseline)", "Task prompt + every earlier answer and feedback", "P + Σ (Aⱼ + Fⱼ),  j < r"],
        ["Latest feedback", "Task prompt + last answer + last feedback", "P + Aᵣ₋₁ + Fᵣ₋₁"],
        ["LLM summary", "Task prompt + model-written summary + latest code + feedback (1 extra call)", "P + S + C + F"],
        ["Structured state", "Task prompt + state σ built by our code", "P + |σ|"],
        ["Structured ledger", "σ + one line per earlier attempt, rollback, repeat warning", "P + |σ| + |ledger|"],
    ]
    table(s, 0.35, 1.85, 9.3, rows, [2.3, 4.6, 2.4], size=14, row_h=0.58)
    text(s, 0.35, 5.5, 9.3, 1.35, [
        bullet(R("State σ costs no model call: latest code, checks already passed, failure layer and class, "
                 "error evidence trimmed to 15 lines, and an instruction for that layer.")),
        bullet("The first request is identical in every mode; only the repairs differ."),
    ], size=15, space=4)
    notes(s, "P is the task prompt, A an answer, F a feedback message, S a summary written by the model, C the latest code, "
          "and sigma the state our code builds. Full history grows with every repair. The structured modes stay bounded. "
          "Only LLM summary spends extra model calls. The first request is the same in all modes.")


def slide_demo():
    s = new_slide("Implementation & Demonstration", "Example: one structured repair request (Run 010, task 18)")
    code = ("ATTEMPT: 3 of 3\n"
            "CANDIDATE (attempt 2):\n  <57 lines of PySpice code>\n"
            "FAILURE: layer=PYTHON_API\n         class=PYTHON_ERROR\n"
            "EVIDENCE:\n  File \"p18_0_1.py\", line 52\n"
            "  circuit.R('R_load', 'Vout',\n      circuit.gnd, 1@TeraOhm)\n"
            "  NameError: name 'TeraOhm'\n      is not defined\n"
            "TRIED (do not repeat):\n  1. no code produced -> NO_CODE\n  2. new design -> PYTHON_ERROR\n"
            "INSTRUCTION: Python/PySpice usage\n  error, not topology. Fix the\n  failing statement, keep topology.")
    tb = text(s, 0.35, 1.85, 4.55, 3.75, [{"runs": [(ln, {"font": MONO})], "space": 0} for ln in code.split("\n")],
              size=11, margin=0.12)
    tb.line.color.rgb = BLACK
    tb.line.width = Pt(0.75)
    text(s, 5.1, 1.85, 4.55, 4.75, [
        bullet("At this call the upstream conversation was 25,797 characters long."),
        bullet(R("Our request: "), B("2,695"), R(" input tokens. Full history at the same call: "), B("7,557"), R(".")),
        bullet("The failure layer picks the instruction: a Python error gets \"fix the statement, keep the "
               "topology\", not \"check the topology\"."),
        bullet("Task prompt first, state last, so the start of every request stays the same for prompt caching."),
    ], size=16, space=8)
    notes(s, "A real state block from our logs. The model had failed twice: once with no code and once with a unit name "
          "PySpice does not have. The state gives the latest code, the error, what was tried, and an instruction that "
          "matches the failure layer. This request was 2,695 input tokens; the full-history request at the same point "
          "was 7,557.")


def slide_autofix():
    s = new_slide("Implementation & Demonstration", "Zero-token auto-fix and lint gate")
    rows = [
        ["Rule", "Action", "Example"],
        ["AF-UNIT", "rewrite", "5@volt → 5@u_V;  pF → u_pF"],
        ["AF-KWPARAM", "rewrite", "is=1e-14 → IS=1e-14"],
        ["LINT-DUP-ELEMENT", "report / gate", "Xop defined on lines 22 and 49"],
        ["LINT-UNKNOWN-API", "report / gate", "circuit.connect(...)"],
        ["LINT-SUBCIRCUIT", "report / gate", "opamp used but never registered"],
    ]
    table(s, 0.35, 1.8, 9.3, rows, [2.6, 1.8, 4.9], size=13, row_h=0.36)
    caption(s, 6.85, "Runs 013 to 018: qwen3.5:9b local, tasks 7, 14, 24, one trial each; first answers identical in all six runs.")
    picture(s, FIG / "fig8_autofix.png", 0.3, 4.05, w=4.4, alt="Total tokens for six auto-fix and lint settings")
    text(s, 5.2, 4.15, 4.45, 2.7, [
        bullet("No model call. Strings and comments are never touched; ambiguous names are reported, not guessed."),
        bullet("Task 14 failed only on pF. With auto-fix it passed on the first answer in 3 of 3 runs."),
        bullet("Total tokens fell 36 to 41% with the same 2 of 3 passes."),
    ], size=14, space=6)
    notes(s, "This targets the second bottleneck. Auto-fix rewrites only slips that have one correct answer, like a unit "
          "name PySpice does not define. Lint reports what cannot be fixed safely; in gate mode the simulation is skipped "
          "and the precise finding becomes the feedback. It is a small test: three tasks, one trial.")


def slide_setup():
    s = new_slide("Experimental Results & Trade-offs", "Experimental setup")
    rows = [
        ["", "Model / serving", "Tasks × trials", "Purpose"],
        ["E1", "qwen3.5:9b, local Ollama (Q4_K_M)", "28 × 1", "Baseline and bottleneck"],
        ["E2", "qwen3.5:9b local, 16k output cap", "20 Med/Hard × 1, 5 modes", "Modes on hard tasks"],
        ["E3", "qwen3.5-9B API (DeepInfra bf16)", "28 × 5, 5 modes", "Main comparison with CIs"],
        ["E4", "DeepSeek-V4-Flash API", "14 hard × 5, 5 modes", "Second model"],
        ["E5", "DeepSeek-V4-Flash, GPT-6 Luna, Qwen3.6-35B-A3B, Llama-3.3-70B API", "28 × 1, 4 to 5 modes",
         "Model comparison"],
        ["E6", "qwen3.5:9b local", "3 × 1, 6 settings", "Auto-fix / lint ablation"],
    ]
    table(s, 0.35, 1.85, 9.3, rows, [0.55, 3.6, 2.6, 2.55], size=14, row_h=0.46)
    text(s, 0.35, 5.45, 9.3, 1.4, [
        bullet("Same protocol everywhere: up to 3 generations per trial, temperature 0.5, PySpice 1.5, ngspice 47."),
        bullet("Upstream code unchanged (77 file hashes checked every run). All API runs together cost about $2.20."),
    ], size=15, space=5)
    notes(s, "E3 is the main result: 28 tasks, 5 trials, 5 modes, 700 attempts, enough for confidence intervals. E4 repeats "
          "the comparison on DeepSeek for its 14 hardest tasks. E5 runs four more models once each, to see how the "
          "result changes with the model. The others are smaller runs for the baseline, hard tasks and the auto-fix test.")


def slide_res_input():
    s = new_slide("Experimental Results & Trade-offs", "Comparative performance: repair requests stop growing")
    picture(s, FIG / "fig3_repair_input.png", 0.35, 1.8, w=9.3, alt="Mean input tokens per generation for five modes")
    caption(s, 6.85, "LLM summary includes its summary call; waveform-analysis calls excluded. Means over attempts that reached each generation.")
    text(s, 0.35, 5.7, 9.3, 1.2, [
        bullet("At repair 2 the structured modes send 2.2k to 2.3k input tokens; full history sends 7.2k (−70%)."),
        bullet("On the local Medium/Hard run, repair-stage input fell from 301k to 80k tokens (−74%)."),
    ], size=15, space=4)
    notes(s, "All modes start from the same 1.3k-token request. Full history climbs with every repair. The structured modes "
          "stay around 2 to 3k. LLM summary includes the cost of its summary call here.")


def slide_res_tokens():
    s = new_slide("Experimental Results & Trade-offs", "Input tokens halve, cost falls 23%")
    picture(s, FIG / "fig4_tokens_cost.png", 0.35, 1.85, w=9.3, alt="Input tokens, output tokens and cost per mode")
    caption(s, 6.85, "E3: qwen3.5-9B API (DeepInfra bf16), 28 tasks × 5 trials = 140 attempts per mode; cost = billed usage.cost.")
    text(s, 0.35, 5.25, 9.3, 1.6, [
        bullet(R("Input: 1.27M → 0.60M tokens ("), B("−53%"), R(") with either structured mode.")),
        bullet("Output rose 9 to 12%: repair replies got longer (2.4k to 2.6k vs 2.1k tokens). Output is now "
               "about 60% of all tokens."),
        bullet("Cost: $0.245 → $0.188 per 140 attempts (−23%). LLM summary saves nothing once its own calls are paid, "
               "as Lindenbauer et al. found for coding agents [6]."),
    ], size=15, space=4)
    notes(s, "Input tokens fall by about half. Output goes up 9 to 12 percent; the repair replies are longer, and first "
          "answers also vary about 10 percent between runs, so part of this is noise. Because output now dominates, the "
          "cost saving is 23 percent, not 50.")


def slide_res_pass():
    s = new_slide("Experimental Results & Trade-offs", "Pass rate does not drop")
    picture(s, FIG / "fig5_pass_rates.png", 0.35, 1.8, w=9.3, alt="pass@1 and pass@5 per mode with confidence intervals")
    caption(s, 6.85, "E3, n = 5 trials per task. Whiskers: 95% bootstrap CI over the 28 tasks.")
    text(s, 0.35, 5.3, 9.3, 1.6, [
        bullet("Pass@1 ranges from 45.7% (full history) to 51.4% (ledger). All 95% intervals overlap: no significant difference."),
        bullet("Pass@5 rose from 67.9% to 82.1% for the ledger, but each mode has only 28 yes/no values."),
        bullet("Repair success on tasks 9 to 28: 12% full history, 26% structured state (+13.8 pp, CI +3.8 to +23.1), "
               "21% ledger (+8.9 pp, CI +0.3 to +16.7)."),
    ], size=15, space=4)
    notes(s, "Pass rate is the same within noise. The clearest difference is repair success on the Medium and Hard tasks: "
          "a failed first answer was fixed 12 percent of the time with full history and 26 percent with structured state.")


def slide_models_fig():
    s = new_slide("Experimental Results & Trade-offs", "Model comparison: five models on the same 28 tasks")
    picture(s, FIG / "fig9_models.png", 0.95, 1.72, w=8.1, alt="Pass rate and tokens per attempt for five models and five modes")
    caption(s, 6.5, "qwen3.5-9B: Runs 034 to 038, vision on. Others: one trial, text only. Output cap 16k, except DeepSeek "
            "and GPT-6 Luna (uncapped). The Qwen3.6 LLM-summary run was stopped and discarded.")
    notes(s, "Same 28 tasks, checkers, auto-fix and lint gate on five models, ordered by size: qwen3.5-9B, Qwen3.6-35B-A3B "
          "(3B active), Llama-3.3-70B, DeepSeek-V4-Flash, and OpenAI's GPT-6 Luna, whose size is not published. The top "
          "row is the share of attempts that passed, split into first answer and after repair. The bottom row is tokens "
          "per attempt. Only qwen3.5-9B has five trials; for the others each bar is 28 yes/no results.")
    return s


def slide_models_text():
    s = new_slide("Experimental Results & Trade-offs", "What the model comparison shows")
    rows = [
        ["Model", "Passed (all modes)", "First answer", "Input saved by structured state"],
        ["qwen3.5-9B (5 trials)", "46 to 51%", "29 to 34%", "−53%"],
        ["Qwen3.6-35B-A3B (1 trial)", "14 to 21 of 28", "11 to 17 of 28", "−36%"],
        ["Llama-3.3-70B (1 trial)", "11 to 15 of 28", "8 to 11 of 28", "−28%"],
        ["DeepSeek-V4-Flash (1 trial)", "16 to 21 of 28", "13 to 17 of 28", "−22%"],
        ["GPT-6 Luna (1 trial)", "21 to 23 of 28", "18 to 20 of 28", "−12%"],
    ]
    table(s, 0.35, 1.8, 9.3, rows, [2.85, 2.0, 1.85, 2.6], size=14, row_h=0.4)
    text(s, 0.35, 4.4, 9.3, 2.45, [
        bullet("Size did not predict skill. Llama-3.3-70B solved 8 of 28 on the first answer, the same rate as "
               "qwen3.5-9B; Qwen3.6-35B-A3B, with 3B active parameters, solved 15."),
        bullet("Structured state cut input on all five models. Passes against full history: 13 vs 12 (Llama), "
               "20 vs 17 (Qwen3.6), 18 vs 18 (DeepSeek), 21 vs 23 (GPT-6 Luna)."),
        bullet("With one trial, modes in the same model differ by up to 7 tasks (Qwen3.6: 14 to 21), so we do not "
               "rank modes from these runs."),
        bullet("Run problems: GPT-6 Luna hit OpenAI moderation rejections and two 64k-token loops; Qwen3.6 had one "
               "timeout and one provider rate limit. All count as failures."),
    ], size=14, space=4)
    notes(s, "Model size alone does not tell you how well a model writes these circuits: the 70B Llama, released in "
          "December 2024, does no better than the 9B qwen. The token saving holds on every model. The pass-rate "
          "differences between modes are within what one trial can show.")
    return s


def slide_expect():
    s = new_slide("Experimental Results & Trade-offs", "What to expect on other models")
    picture(s, FIG / "fig10_expect.png", 0.35, 1.75, w=9.3, alt="Input saved versus repair share, and cut per repair versus answer length")
    caption(s, 6.85, "Structured state vs full history. Cut per repair = drop in mean input per repair request. qwen3.5-9B: 5 trials; others: 1.")
    text(s, 0.35, 5.4, 9.3, 1.45, [
        bullet(R("Input saved ≈ "), B("share of input spent on repairs × cut per repair request"), R(".")),
        bullet("Models that fail often and write long answers gain most (qwen3.5-9B 53%, Qwen3.6 36%). Strong, brief "
               "models gain least (DeepSeek 22%, GPT-6 Luna 12%)."),
        bullet("Less input is not always a lower bill: Qwen3.6 output costs 14× its input and its structured-state run "
               "wrote 10% more output, so cost rose 4%."),
    ], size=14, space=3)
    notes(s, "Our method only changes repair requests, so the saving is the share of input that goes to repairs times "
          "how much each repair request shrinks. Weaker models repair more, which raises the first factor. Full history "
          "resends the model's earlier answers, so models that write long answers have more to cut, which raises the "
          "second. The product matches the measured saving for all five models. In practice: expect about half the "
          "input for a small or wordy model, and 10 to 20 percent for a strong model that answers briefly. Cost depends "
          "on output too, and output is not what we changed.")
    return s


def slide_tradeoff():
    s = new_slide("Experimental Results & Trade-offs", "Trade-off analysis: tokens vs. pass rate")
    picture(s, FIG / "fig7_tradeoff.png", 0.35, 1.8, w=9.3, alt="Total tokens vs pass@1 for three experiments")
    caption(s, 6.85, "Left of the vertical line: cheaper than baseline. Above the horizontal line: more passes. The local panel is one trial (about ±20 pp).")
    text(s, 0.35, 5.75, 9.3, 1.2, [
        bullet("Structured modes used 56% to 80% of the baseline tokens in all three experiments."),
        bullet("Pass rate held or rose slightly for qwen3.5-9B. For DeepSeek-V4-Flash it fell 10 to 14 points."),
    ], size=15, space=4)
    notes(s, "Each point is one mode in one experiment. The token saving shows up everywhere. The pass-rate effect does not: "
          "neutral to slightly positive for qwen, clearly worse for DeepSeek on its hardest tasks.")


def slide_hurts():
    s = new_slide("Experimental Results & Trade-offs", "Where it hurts")
    picture(s, FIG / "fig6_paired_forest.png", 0.25, 1.8, w=6.1, alt="Paired pass@1 differences vs full history")
    caption(s, 6.85, "Mean over tasks of (mode − full history), 95% task-bootstrap CI. An interval that crosses 0 means no detectable difference.")
    text(s, 6.45, 1.85, 3.25, 5.0, [
        bullet("qwen3.5-9B: every interval crosses 0."),
        bullet("DeepSeek-V4-Flash: structured state −14.3 pp; repair success fell from 27% to 16%."),
        bullet("Our guess: the state drops the model's own design plan and the \"explain each change\" step. "
               "We have not tested this yet."),
        bullet("Output cap 4k → 16k raised baseline passes from 6 to 9 of 20 hard tasks but cost 61% more tokens."),
        bullet("Without a cap, two API replies looped to 64k tokens."),
    ], size=14, space=5)
    notes(s, "Paired per-task differences against full history. For qwen nothing is significant. For DeepSeek the "
          "structured state loses 14 points. We think the cause is that the state leaves out the model's previous plan, "
          "but that is a hypothesis we have not tested. The output cap is its own trade-off: a bigger cap helps the "
          "baseline finish replies but costs more tokens.")


def slide_contrib():
    s = new_slide("Conclusion", "Our contributions")
    text(s, 0.35, 1.85, 9.3, 3.3, [
        {"runs": [("Per-call token and cost accounting for the AnalogCoder-Pro loop, with the upstream code left unchanged.", {})], "bullet": "num"},
        {"runs": [("Five repair-context modes, including a structured repair state built by code rather than by the model.", {})], "bullet": "num"},
        {"runs": [("A zero-token auto-fix and lint gate for common PySpice slips.", {})], "bullet": "num"},
        {"runs": [("A measured comparison: 28 tasks × 5 trials × 5 modes on qwen3.5-9B, plus DeepSeek-V4-Flash and "
                   "local runs, with bootstrap confidence intervals.", {})], "bullet": "num"},
    ], size=18, space=8)
    text(s, 0.35, 5.1, 9.3, 1.75, [
        {"runs": [("Built on prior work: ", {"b": True}),
                  ("the generate, simulate and repair loop, the PySpice + ngspice toolchain, the 28-task benchmark and "
                   "checkers (AnalogCoder [1], AnalogCoder-Pro [2]), and the Pass@k metric [5].", {})], "bullet": None},
    ], size=16)
    notes(s, "What is ours and what is not. The loop, the benchmark, the checkers and the metric come from AnalogCoder and "
          "AnalogCoder-Pro. Our work is the measurement layer, the five context modes with the structured state, the "
          "auto-fix and lint gate, and the experiments.")


def slide_findings():
    s = new_slide("Conclusion", "What we found")
    text(s, 0.35, 1.85, 9.3, 3.4, [
        bullet("The structured repair state cut input tokens by 53% and cost by 23% over 700 attempts. Repair requests "
               "stay near 2k tokens instead of growing with each retry."),
        bullet("Pass rate did not change for qwen3.5-9B (45.7% → 49 to 51%, not significant). Repair success on the hard "
               "tasks rose from 12% to between 21% and 26%."),
        bullet("The effect depends on the model: DeepSeek-V4-Flash passed 10 to 14 points less on its hardest tasks."),
        bullet("Stronger models need fewer repairs, so there is less to save: GPT-6 Luna passed 21 to 23 of 28 and "
               "structured state cut its input by only 12%."),
        bullet("Fixing slips before simulation is cheap: auto-fix cut tokens 36 to 41% on a small test set."),
    ], size=17, space=8)
    text(s, 0.35, 5.35, 9.3, 1.5, [
        {"runs": [("Not done from the proposal: ", {"b": True}),
                  ("numerical sizing (W/L, bias) and a larger specification-driven benchmark.", {})], "bullet": None},
    ], size=16)
    notes(s, "Four findings. The token saving is solid. The pass rate is unchanged for qwen. DeepSeek did worse, so the "
          "method is model dependent. Auto-fix helps but was tested on only three tasks. Two proposal items were not done.")


def slide_future():
    s = new_slide("Future Work")
    text(s, 0.35, 1.35, 9.3, 5.4, [
        bullet(B("Plan-restoring ablation: "), R("add the model's previous design plan to the structured state and rerun "
                                                 "DeepSeek on its 14 hard tasks × 5. This tests our guess directly.")),
        bullet(B("Remove one state field at a time "), R("(evidence trimming, verified facts, layer instruction, ledger, "
                                                         "rollback) to see which part matters.")),
        bullet(B("More trials for the stronger models: "), R("GPT-6 Luna and DeepSeek ran one trial per task; five "
                                                              "trials would give them confidence intervals like qwen's.")),
        bullet(B("Output-side limits: "), R("code before explanation, stop on repetition. Output is now about 60% of tokens.")),
        bullet(B("Stricter checking: "), R("tighter thresholds and a topology check, since a pass today means the upstream "
                                           "checker accepted it.")),
        bullet(B("Scaling the benchmark "), R("to larger mixed-signal circuits.")),
    ], size=18, space=10)
    notes(s, "Ordered by how much each would change our conclusions. The first one tests the DeepSeek explanation.")


def slide_refs():
    s = new_slide("References")
    refs = [
        "[1] Y. Lai et al., \"AnalogCoder: Analog Circuit Design via Training-Free Code Generation,\" AAAI 2025. arXiv:2405.14918.",
        "[2] Y. Lai et al., \"AnalogCoder-Pro: Unifying Analog Circuit Generation and Optimization via Multi-modal LLMs,\" "
        "arXiv:2508.02518, 2025. Code: github.com/laiyao1/AnalogCoderPro.",
        "[3] D. Vungarala, S. Alam, A. Ghosh, S. Angizi, \"SPICEPilot: Navigating SPICE Code Generation and Simulation "
        "with AI Guidance,\" arXiv:2410.20553, 2024. github.com/ACADLab/SPICEPilot.",
        "[4] Z. Bao et al., \"AnalogAgent: Self-Improving Analog Circuit Design Automation with LLM Agents,\" "
        "arXiv:2603.23910, 2026.",
        "[5] M. Chen et al., \"Evaluating Large Language Models Trained on Code,\" arXiv:2107.03374, 2021.",
        "[6] T. Lindenbauer et al., \"The Complexity Trap: Simple Observation Masking Is as Efficient as LLM Summarization "
        "for Agent Context Management,\" arXiv:2508.21433, 2025.",
    ]
    text(s, 0.35, 1.35, 9.3, 5.4, [{"runs": [(r, {})], "bullet": None} for r in refs], size=15, space=10)


builders = [slide_previous_works, slide_why_pro, slide_baseline, slide_bottleneck, slide_metrics, slide_solution,
            slide_architecture, slide_modes, slide_demo, slide_autofix, slide_setup, slide_res_input,
            slide_res_tokens, slide_res_pass, slide_models_fig, slide_models_text, slide_expect, slide_tradeoff, slide_hurts, slide_contrib, slide_findings,
            slide_future, slide_refs]
n_before = len(prs.slides)
for b in builders:
    b()
new = list(prs.slides)[n_before:]
NEW = {b.__name__: s for b, s in zip(builders, new)}

# ------------------------------------------------------------------ drop replaced slides, set order
sldIdLst = prs.slides._sldIdLst
ids = {s.slide_id: el for s, el in zip(prs.slides, list(sldIdLst))}
drop = [S[i] for i in (3, 5, 6, 7, 8, 9, 10, 11)]
for s in drop:
    el = ids[s.slide_id]
    prs.part.drop_rel(el.get(qn("r:id")))
    sldIdLst.remove(el)
order = [title_sl, mot1, mot2, NEW["slide_previous_works"], NEW["slide_why_pro"], NEW["slide_baseline"],
         NEW["slide_bottleneck"], bench, NEW["slide_metrics"], NEW["slide_solution"], NEW["slide_architecture"],
         NEW["slide_modes"], NEW["slide_demo"], NEW["slide_autofix"], NEW["slide_setup"], NEW["slide_res_input"],
         NEW["slide_res_tokens"], NEW["slide_res_pass"], NEW["slide_models_fig"],
         NEW["slide_models_text"], NEW["slide_expect"], NEW["slide_tradeoff"], NEW["slide_hurts"],
         NEW["slide_contrib"], NEW["slide_findings"], NEW["slide_future"], NEW["slide_refs"], qa]
els = {s.slide_id: el for s, el in zip(prs.slides, list(sldIdLst))}
want = [els[s.slide_id] for s in order]
for el in list(sldIdLst):
    sldIdLst.remove(el)
for el in want:
    sldIdLst.append(el)

prs.save(out)
print(out, len(order), "slides")
