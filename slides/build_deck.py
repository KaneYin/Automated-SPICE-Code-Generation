"""Build the ECE 594 final-presentation draft on top of the course template.

Usage (python-pptx and Pillow required):
    python slides/build_deck.py ["/path/to/ECE 594 Final Template.pptx"] [out.pptx]

Figures come from VIZ/figures (run VIZ/make_figures.py first). Every number on
the slides is taken from EXPERIMENT_LOG.md or recomputed by VIZ/ from runs/.
"""
from __future__ import annotations

import copy
import sys
from pathlib import Path

from lxml import etree
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

REPO = Path(__file__).resolve().parent.parent
FIG = REPO / "VIZ" / "figures"
TEMPLATE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home() / "Downloads" / "ECE 594 Final Template.pptx"
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else REPO / "slides" / "ECE594_Final_Draft.pptx"

NAVY, RED, INK, GRAY, MUTE = "001E62", "D50032", "1A1A1A", "55544F", "8A8985"
LIGHT, PALE_BLUE, PALE_RED, PALE_GREEN = "F3F3F1", "E8F0FB", "FBE9EE", "E6F5EE"
MODE = {"full_history": "8A8985", "latest_feedback": "EDA100", "llm_summary": "E87BA4",
        "structured_state": "2A78D6", "structured_ledger": "1BAF7A"}
CODE_FONT = "Courier New"


def rgb(h):
    return RGBColor.from_string(h)


# ------------------------------------------------------------------ deck helpers
prs = Presentation(str(TEMPLATE))
LAYOUT = prs.slide_layouts.get_by_name("1_Title and Content")
title_slide = prs.slides[0]
proto = prs.slides[1]
SLIDE_NUM = next(sh for sh in proto.shapes if sh.name.startswith("Slide Number"))._element


def new_slide(title, notes=""):
    s = prs.slides.add_slide(LAYOUT)
    for ph in list(s.placeholders):
        if ph.placeholder_format.idx != 0:
            ph._element.getparent().remove(ph._element)
    t = s.shapes.title
    t.text_frame.text = title
    p = t.text_frame.paragraphs[0]
    p.runs[0].font.size = Pt(28)
    p.runs[0].font.bold = False
    t.width = Inches(8.4)
    s.shapes._spTree.append(copy.deepcopy(SLIDE_NUM))
    if notes:
        s.notes_slide.notes_text_frame.text = notes
    return s


def _runs(p, parts, size, color, bold, font, italic=False):
    if isinstance(parts, str):
        parts = [(parts, {})]
    for text, o in parts:
        r = p.add_run()
        r.text = text
        f = r.font
        f.size = Pt(o.get("size", size))
        f.bold = o.get("bold", bold)
        f.italic = o.get("italic", italic)
        f.color.rgb = rgb(o.get("color", color))
        f.name = o.get("font", font)
        if o.get("sub"):
            r._r.get_or_add_rPr().set("baseline", "-25000")
        if o.get("sup"):
            r._r.get_or_add_rPr().set("baseline", "30000")


def text(s, x, y, w, h, paras, size=14, color=INK, bold=False, align=PP_ALIGN.LEFT, font="Arial",
         anchor=MSO_ANCHOR.TOP, margin=0.0, space_after=4, italic=False, name=None):
    """paras: str | list of (str | list[(text, opts)])"""
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        tb.name = name
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    for side in ("left", "right", "top", "bottom"):
        setattr(tf, f"margin_{side}", Inches(margin))
    if isinstance(paras, str):
        paras = [paras]
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(space_after)
        _runs(p, para, size, color, bold, font, italic)
    return tb


def bullets(s, x, y, w, h, items, size=15, color=INK, space_after=6, font="Arial"):
    """items: str | (str|runs, level)."""
    tb = text(s, x, y, w, h, [""], size=size, color=color, font=font)
    tf = tb.text_frame
    first = True
    for it in items:
        content, lvl = (it if isinstance(it, tuple) else (it, 0))
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        _runs(p, content, size - 2 * lvl, color if lvl == 0 else GRAY, False, font)
        p.space_after = Pt(space_after)
        pPr = p._p.get_or_add_pPr()
        indent = 0.22 + 0.25 * lvl
        pPr.set("marL", str(int(Inches(indent))))
        pPr.set("indent", str(int(-Inches(0.2))))
        for tag in ("a:buNone", "a:buChar", "a:buAutoNum"):
            for e in pPr.findall(qn(tag)):
                pPr.remove(e)
        clr = etree.SubElement(pPr, qn("a:buClr"))
        etree.SubElement(clr, qn("a:srgbClr")).set("val", RED if lvl == 0 else MUTE)
        etree.SubElement(pPr, qn("a:buChar")).set("char", "•" if lvl == 0 else "–")
    return tb


def box(s, x, y, w, h, fill=LIGHT, line=None, paras=None, size=12, color=INK, bold=False,
        align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, rounded=True, font="Arial", lw=1.25, margin=0.06,
        name=None, dash=False):
    shp = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE,
                             Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        shp.name = name
    if rounded:
        shp.adjustments[0] = 0.12
    if fill:
        shp.fill.solid()
        shp.fill.fore_color.rgb = rgb(fill)
    else:
        shp.fill.background()
    if line:
        shp.line.color.rgb = rgb(line)
        shp.line.width = Pt(lw)
        if dash:
            shp.line.dash_style = 4  # dash
    else:
        shp.line.fill.background()
    shp.shadow.inherit = False
    tf = shp.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    for side in ("left", "right", "top", "bottom"):
        setattr(tf, f"margin_{side}", Inches(margin))
    if paras is not None:
        if isinstance(paras, str):
            paras = [paras]
        for i, para in enumerate(paras):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.alignment = align
            _runs(p, para, size, color, bold, font)
    return shp


def arrow(s, x1, y1, x2, y2, color=GRAY, width=1.75, head=True, dash=False):
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = rgb(color)
    c.line.width = Pt(width)
    ln = c.line._get_or_add_ln()
    if dash:
        etree.SubElement(ln, qn("a:prstDash")).set("val", "dash")
    if head:
        t = etree.SubElement(ln, qn("a:tailEnd"))
        t.set("type", "triangle")
        t.set("w", "med")
        t.set("len", "med")
    return c


def elbow(s, pts, color=GRAY, width=1.75):
    """Polyline through points; arrowhead on the last segment."""
    for i in range(len(pts) - 1):
        arrow(s, *pts[i], *pts[i + 1], color=color, width=width, head=(i == len(pts) - 2))


ALT = {
    "fig1_baseline_growth": "Input tokens per request in Run 002 rise from a median of 1,360 to 4,684 to 8,498 across three generations.",
    "fig2_failure_taxonomy": "Of 67 failure messages, 56 are technical slips, 5 have a hidden reason, and 6 are real circuit problems.",
    "fig3_repair_input": "Mean input tokens per generation by mode; full history grows to 7.2k (API) and 13.2k (local), structured modes stay near 2-3k.",
    "fig4_tokens_cost": "Input tokens, output tokens and API cost per mode for 140 attempts; structured modes cut input 53% and cost 22-23%.",
    "fig5_pass_rates": "pass@1 and pass@5 per mode with 95% bootstrap intervals; all intervals overlap.",
    "fig6_paired_forest": "Paired per-task pass@1 difference versus full history for qwen and DeepSeek, with 95% intervals.",
    "fig7_tradeoff": "Total tokens versus pass@1 per mode in three experiments.",
    "fig8_autofix": "Total tokens for six auto-fix and lint combinations; auto-fix on uses 21.8-23.5k versus 36.9k at equal passes.",
}


def picture(s, path, x, y, w=None, h=None, name=None):
    iw, ih = Image.open(path).size
    if w and h:
        r = min(w / iw, h / ih)
        pw, ph = iw * r, ih * r
        x, y = x + (w - pw) / 2, y + (h - ph) / 2
    elif w:
        pw, ph = w, w * ih / iw
    else:
        ph, pw = h, h * iw / ih
    pic = s.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(pw), Inches(ph))
    if name:
        pic.name = name
    pic._element.nvPicPr.cNvPr.set("descr", ALT.get(Path(path).stem, ""))
    return pic


def table(s, x, y, w, rows, col_w, size=11, header_fill=NAVY, row_h=0.32, bold_first_col=False,
          fills=None, aligns=None):
    nr, nc = len(rows), len(rows[0])
    gt = s.shapes.add_table(nr, nc, Inches(x), Inches(y), Inches(w), Inches(row_h * nr))
    tbl = gt.table
    tblPr = tbl._tbl.tblPr
    for a in ("bandRow", "firstRow"):
        tblPr.set(a, "0")
    style = tblPr.find(qn("a:tableStyleId"))
    if style is not None:
        style.text = "{5940675A-B579-460E-94D1-54222C63F5DA}"  # No Style, Table Grid
    for j, cw in enumerate(col_w):
        tbl.columns[j].width = Inches(cw)
    for i, row in enumerate(rows):
        tbl.rows[i].height = Inches(row_h)
        for j, val in enumerate(row):
            cell = tbl.cell(i, j)
            cell.margin_left = cell.margin_right = Inches(0.06)
            cell.margin_top = cell.margin_bottom = Inches(0.03)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = (aligns[j] if aligns else PP_ALIGN.LEFT)
            hdr = i == 0
            parts = val if isinstance(val, list) else [(str(val), {})]
            _runs(p, parts, size, "FFFFFF" if hdr else INK, hdr or (bold_first_col and j == 0), "Arial")
            cell.fill.solid()
            if hdr:
                cell.fill.fore_color.rgb = rgb(header_fill)
            elif fills and fills.get((i, j)):
                cell.fill.fore_color.rgb = rgb(fills[(i, j)])
            else:
                cell.fill.fore_color.rgb = rgb("FFFFFF" if i % 2 else "F6F6F4")
    return gt


def stat(s, x, y, w, number, label, color=RED, num_size=34, label_size=12, h=1.25):
    box(s, x, y, w, h, fill=LIGHT)
    text(s, x + 0.12, y + 0.08, w - 0.24, 0.62, [[(number, {"bold": True})]], size=num_size, color=color,
         anchor=MSO_ANCHOR.MIDDLE)
    text(s, x + 0.12, y + 0.7, w - 0.24, h - 0.75, label, size=label_size, color=GRAY)


def source(s, txt):
    text(s, 0.4, 6.92, 6.9, 0.35, txt, size=9, color=MUTE, anchor=MSO_ANCHOR.MIDDLE)


def dot(s, x, y, d, color):
    c = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(d), Inches(d))
    c.fill.solid()
    c.fill.fore_color.rgb = rgb(color)
    c.line.fill.background()
    return c


def num_badge(s, x, y, n, color=RED, d=0.34, size=13):
    c = dot(s, x, y, d, color)
    tf = c.text_frame
    for side in ("left", "right", "top", "bottom"):
        setattr(tf, f"margin_{side}", 0)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    _runs(p, str(n), size, "FFFFFF", True, "Arial")
    return c


# ================================================================== 1. title
def fill_title():
    s = title_slide
    t = next(sh for sh in s.shapes if sh.name == "Title 1")
    t.left, t.top, t.width, t.height = Inches(0.39), Inches(2.55), Inches(4.4), Inches(2.3)
    tf = t.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.BOTTOM
    p = tf.paragraphs[0]
    _runs(p, "Token-Efficient LLM SPICE Code Generation", 32, "FFFFFF", True, "Calibri")
    p2 = tf.add_paragraph()
    p2.space_before = Pt(8)
    _runs(p2, "Structured repair context on the AnalogCoder-Pro loop", 17, "D9D9D9", False, "Calibri")
    rule = next(sh for sh in s.shapes if sh.name == "Rectangle 57")
    rule.top = Inches(5.0)
    text(s, 0.39, 5.15, 4.6, 1.2,
         [[("Archisman Giri, Yinkun Qu, Zhengyang Li", {"bold": True})],
          "ECE 594 · Final presentation (draft)"],
         size=17, color="FFC000", font="Calibri", space_after=6)
    s.notes_slide.notes_text_frame.text = (
        "Our project: make LLM-driven SPICE code generation cheaper in tokens without losing pass rate. "
        "We build on the AnalogCoder-Pro generate–simulate–repair loop and change what the model is sent on each repair.")


# ================================================================== 2. problem
def slide_problem():
    s = new_slide("Problem: LLMs Need a Simulator",
                  "Recap from the proposal: writing SPICE testbenches by hand is slow, and LLMs make domain mistakes. "
                  "The field's answer (SPICEPilot, AnalogCoder) is to run the simulator and feed errors back. "
                  "That loop is what we optimize.")
    bullets(s, 0.4, 1.45, 4.55, 3.3, [
        "Circuit design needs simulation: the right sources on every net and the right analysis (OP, DC, AC, transient)",
        "Writing testbenches by hand is slow, especially for large circuits",
        "LLMs can automate it but make domain slips: wrong W/L, wrong analysis type, AC input on a digital circuit",
        "Fix used by prior work: generate → simulate → feed the error back → regenerate",
    ], size=15)
    # loop diagram on the right
    cx, cy = 5.35, 1.6
    box(s, cx + 1.1, cy, 2.3, 0.62, fill=NAVY, paras=[[("LLM writes PySpice", {"bold": True})]], color="FFFFFF", size=13)
    box(s, cx + 1.1, cy + 1.45, 2.3, 0.62, fill=PALE_BLUE, line="2A78D6",
        paras=[[("ngspice simulates", {"bold": True})], "OP · DC · AC · transient"], size=12)
    box(s, cx + 1.1, cy + 2.9, 2.3, 0.62, fill=PALE_GREEN, line="1BAF7A",
        paras=[[("Checker: pass?", {"bold": True})]], size=13)
    arrow(s, cx + 2.25, cy + 0.62, cx + 2.25, cy + 1.45)
    arrow(s, cx + 2.25, cy + 2.07, cx + 2.25, cy + 2.9)
    elbow(s, [(cx + 1.1, cy + 3.21), (cx + 0.3, cy + 3.21), (cx + 0.3, cy + 0.31), (cx + 1.1, cy + 0.31)], color=RED, width=2)
    text(s, cx - 0.35, cy + 1.45, 0.62, 0.9, [[("fail:", {"bold": True})], "error", "text"], size=11, color=RED,
         align=PP_ALIGN.CENTER)
    text(s, cx + 3.45, cy + 3.36, 0.9, 0.35, "pass ✓", size=13, color="1BAF7A", bold=True)
    # bottom message
    box(s, 0.4, 5.25, 9.2, 1.35, fill=PALE_RED,
        paras=[[("The catch: ", {"bold": True, "color": RED}),
                ("every repair resends the whole conversation, so each retry costs more than the last. "
                 "Our goal is the same pass rate for fewer tokens.", {})]],
        size=16, align=PP_ALIGN.LEFT, margin=0.2)


# ================================================================== 3. motivation (Run 002 stats)
def slide_motivation():
    s = new_slide("Motivation: Repairs Eat the Tokens",
                  "First full baseline (Run 002): AnalogCoder-Pro's own loop, local qwen3.5:9b, all 28 tasks, one trial. "
                  "Repair calls are 85% of all input tokens, and 78% of tokens went to tasks that failed anyway. "
                  "Nearly a third of replies hit the 4,096-token output cap.")
    stat(s, 0.4, 1.5, 2.15, "393k", "tokens for one pass over 28 tasks (14 passed)", color=NAVY)
    stat(s, 2.7, 1.5, 2.15, "85%", "of input tokens are spent in repair calls")
    stat(s, 5.0, 1.5, 2.15, "78%", "of all tokens go to tasks that still fail")
    stat(s, 7.3, 1.5, 2.3, "20 / 63", "replies cut off at the 4,096-token output cap", color=GRAY)
    picture(s, FIG / "fig1_baseline_growth.png", 0.4, 2.95, w=5.6, h=3.85)
    bullets(s, 6.15, 3.15, 3.45, 3.6, [
        "Full history: request r carries the task plus every earlier answer and error",
        "Median input grows 1.4k → 4.7k → 8.5k tokens across 3 generations",
        "Cut-off replies with no code are resent and paid for again",
        "Upstream feedback names the wrong layer: a Python NameError gets “check the circuit topology”",
    ], size=13, space_after=7)
    source(s, "Run 002 · AnalogCoder-Pro loop · qwen3.5:9b (Ollama, Q4_K_M) · 28 tasks × 1 trial · max 3 generations")


# ================================================================== 4. SPICEPilot -> AnalogCoder
def slide_why_analogcoder():
    s = new_slide("From SPICEPilot to AnalogCoder-Pro",
                  "Our proposal started from SPICEPilot (Vungarala et al., 2024). When we tried to build on it, the public repo "
                  "turned out to be a prompt file, a circuit list and folders of generated outputs: no runnable generate-simulate-repair "
                  "loop, and the paper's validation step is a human expert. A token-optimization study needs a loop that runs thousands "
                  "of times unattended with an automatic pass/fail, so we moved to AnalogCoder-Pro, which has exactly that. "
                  "We kept SPICEPilot's problem framing (LLM domain slips) and the PySpice/ngspice toolchain.")
    rows = [
        ["", "SPICEPilot (proposal start)", "AnalogCoder-Pro (what we use)"],
        ["Public code", "Prompt file, circuit list, sample outputs; no runnable loop", "Full runner: generation, simulation, repair"],
        ["Pass / fail", "Human expert reviews and corrects errors", "Automatic ngspice checker per task type"],
        ["Benchmark", "Difficulty = transistor count; 60 circuits in paper, ~114 listed in repo", "28 tasks, 13 circuit types, fixed testbenches"],
        ["Feedback repair", "Described in the paper", "Implemented: up to 3 generations per attempt"],
        ["Metric", "pass@k", "pass@k, #Solved"],
    ]
    fills = {(i, 2): PALE_GREEN for i in range(1, 6)}
    table(s, 0.4, 1.45, 9.2, rows, [1.55, 3.85, 3.8], size=12, row_h=0.5, bold_first_col=True, fills=fills)
    box(s, 0.4, 4.7, 4.45, 1.95, fill=LIGHT, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, margin=0.15,
        paras=[[("Kept from SPICEPilot", {"bold": True, "color": NAVY})],
               "• Problem framing: LLM domain slips in SPICE",
               "• PySpice + ngspice as the target language",
               "• pass@k evaluation"], size=13)
    box(s, 5.15, 4.7, 4.45, 1.95, fill=PALE_RED, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, margin=0.15,
        paras=[[("Why switch", {"bold": True, "color": RED})],
               "• Token savings must be measured over thousands of unattended runs",
               "• That needs an automatic, repeatable pass/fail, which only AnalogCoder-Pro ships"], size=13)
    source(s, "SPICEPilot: github.com/ACADLab/SPICEPilot, arXiv:2410.20553 · AnalogCoder-Pro: github.com/laiyao1/AnalogCoderPro @05542af")


# ================================================================== 5. pass definition
def slide_pass_definition():
    s = new_slide("What Counts as a Pass",
                  "We use the definition of AnalogCoder (Lai et al., AAAI 2025) and AnalogCoder-Pro, unchanged. "
                  "A generated program passes only if every stage passes: the code runs, ngspice solves it with no floating node, "
                  "and the task-type checker accepts the simulated behavior. pass@k is the unbiased estimator from Chen et al. 2021 "
                  "that AnalogCoder uses. We report 'acceptance by the unchanged upstream checkers', not 'correct circuit': "
                  "thresholds are loose and topology is not checked.")
    stages = [("Code\nextracted", "NO_CODE"), ("Python\nruns", "PYTHON_ERROR"), ("ngspice\nconverges", "SIM / FLOATING"),
              ("DC sweep +\nstatic rules*", "BIAS / NAMING"), ("Functional\ncheck / testbench", "FUNCTION_CHECK")]
    x0, w, gap = 0.4, 1.62, 0.27
    for i, (lab, fail) in enumerate(stages):
        x = x0 + i * (w + gap)
        box(s, x, 1.45, w, 0.8, fill=PALE_BLUE if i < 4 else PALE_GREEN, line="2A78D6" if i < 4 else "1BAF7A",
            paras=[[(ln, {"bold": True})] for ln in lab.split("\n")], size=12)
        text(s, x, 2.28, w, 0.3, "fail → " + fail, size=9, color=RED, align=PP_ALIGN.CENTER)
        if i < 4:
            arrow(s, x + w, 1.85, x + w + gap, 1.85)
    text(s, 0.4, 2.6, 9.2, 0.3, "* basic tasks (amplifiers, inverters, current mirrors, op-amps); complex tasks run the task testbench instead",
         size=10, color=MUTE)
    # formulas
    box(s, 0.4, 3.05, 9.2, 0.75, fill="FFFFFF", line="D9D9D9", rounded=False,
        paras=[[("Pass(x) = ", {"bold": True}),
                ("𝟙[exec(x)] · 𝟙[sim(x) converges] · 𝟙[checker", {}), ("type", {"sub": True}),
                ("(sim(x)) accepts]", {})]], size=18, font="Cambria Math")
    box(s, 0.4, 3.95, 9.2, 0.95, fill="FFFFFF", line="D9D9D9", rounded=False,
        paras=[[("pass@k = ", {"bold": True}), ("E", {}), ("tasks", {"sub": True}),
                ("[ 1 − C(n − c, k) / C(n, k) ]", {})],
               [("n = trials per task, c = passing trials   (AnalogCoder: n = 15–30;  ours: n = 5, k ∈ {1, 5})",
                 {"size": 12, "color": GRAY})]], size=18, font="Cambria Math")
    bullets(s, 0.4, 5.05, 9.2, 1.75, [
        [("One trial", {"bold": True}), (" = initial answer + up to 2 repairs (3 generations), exactly as AnalogCoder", {})],
        [("#Solved", {"bold": True}), (" = tasks passed at least once in n trials", {})],
        [("Cost metric (ours): ", {"bold": True}), ("T = Σ", {}), ("calls", {"sub": True}),
         (" (input + output tokens), including summary and waveform calls; USD from the provider's billed cost", {})],
    ], size=13, space_after=5)


# ================================================================== 6. bottleneck: failure taxonomy
def slide_bottleneck():
    s = new_slide("Bottleneck: Mostly Coding Slips",
                  "We read all 67 failure messages from the early runs. 56 are technical: the reply was cut off, a unit name "
                  "like pF instead of u_pF, an element defined twice, a testbench naming contract. Only 6 are real circuit mistakes. "
                  "So two bottlenecks: (1) the repair context is large and mostly old replies; (2) many repairs are spent on "
                  "slips a program could fix for free.")
    picture(s, FIG / "fig2_failure_taxonomy.png", 0.35, 1.4, w=5.75, h=4.2)
    box(s, 6.3, 1.5, 3.3, 2.1, fill=PALE_BLUE, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, margin=0.15,
        paras=[[("Bottleneck 1: context", {"bold": True, "color": "2A78D6"})],
               [("Every repair resends old, often cut-off replies. Input grows linearly with each retry.", {"size": 12})]],
        size=14)
    box(s, 6.3, 3.75, 3.3, 2.1, fill=PALE_RED, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, margin=0.15,
        paras=[[("Bottleneck 2: wasted repairs", {"bold": True, "color": RED})],
               [("A full LLM round trip is spent fixing pF → u_pF or a duplicate element name.", {"size": 12})]],
        size=14)
    text(s, 0.4, 5.75, 9.2, 0.9,
         [[("Example: ", {"bold": True}), ("NameError: name 'pF' is not defined", {"font": CODE_FONT}),
           ("  appeared on task 14's first answer in all five modes. Upstream feedback then asked the model to "
            "\"identify structural errors in the circuit topology\".", {})]], size=12, color=GRAY)
    source(s, "Hand classification of every repair-feedback message, Runs 002, 004, 006–010 · qwen3.5:9b local")


# ================================================================== 7. architecture
def slide_architecture():
    s = new_slide("Proposed Solution: Overview",
                  "General structure. Blue: pinned upstream AnalogCoder-Pro, never modified (77 file hashes verified each run), "
                  "so the default configuration is byte-identical to the baseline. Red: our two additions. "
                  "(1) A context-strategy layer in the transport that rewrites only repair requests. "
                  "(2) A zero-token auto-fix and lint gate between code extraction and simulation. "
                  "Gray: usage accounting that records every call for the analysis.")
    # nodes (top row)
    box(s, 0.4, 1.95, 1.45, 0.9, fill=LIGHT, line=MUTE, paras=[[("Task", {"bold": True})], "28 circuits", "13 types"], size=11)
    box(s, 2.25, 1.85, 2.3, 1.1, fill="2A5DB0", paras=[[("Upstream runner", {"bold": True})], "AnalogCoder-Pro (pinned)",
                                                         "keeps full conversation"], color="FFFFFF", size=11)
    box(s, 5.05, 1.8, 2.35, 1.2, fill=PALE_RED, line=RED, lw=2,
        paras=[[("① Context strategy", {"bold": True, "color": RED})], "rewrites repair requests", "5 modes, 0 extra tokens*"],
        size=11)
    box(s, 7.9, 1.95, 1.7, 0.9, fill="DCD8F5", line="6250D6", paras=[[("LLM", {"bold": True})], "qwen3.5-9B / API"], size=11)
    arrow(s, 1.85, 2.4, 2.25, 2.4)
    arrow(s, 4.55, 2.4, 5.05, 2.4)
    text(s, 4.5, 2.05, 0.6, 0.3, "msgs", size=9, color=MUTE, align=PP_ALIGN.CENTER)
    arrow(s, 7.4, 2.4, 7.9, 2.4)
    text(s, 7.35, 2.05, 0.6, 0.3, "sent", size=9, color=MUTE, align=PP_ALIGN.CENTER)
    elbow(s, [(8.75, 1.95), (8.75, 1.55), (3.4, 1.55), (3.4, 1.85)], color="6250D6")
    text(s, 4.9, 1.27, 2.7, 0.26, "reply: plan + PySpice code", size=9, color="6250D6", align=PP_ALIGN.CENTER)
    # extraction -> autofix -> sim
    box(s, 2.25, 3.35, 2.3, 0.95, fill=PALE_RED, line=RED, lw=2,
        paras=[[("② Auto-fix + lint gate", {"bold": True, "color": RED})], "units, keyword params,", "duplicates, subcircuits"],
        size=11)
    arrow(s, 3.4, 2.95, 3.4, 3.35)
    text(s, 3.45, 3.0, 1.3, 0.3, "extracted code", size=9, color=MUTE)
    box(s, 2.25, 4.7, 2.3, 0.9, fill=PALE_BLUE, line="2A78D6",
        paras=[[("ngspice via PySpice", {"bold": True})], "OP · DC · AC · transient"], size=11)
    arrow(s, 3.4, 4.3, 3.4, 4.7)
    box(s, 0.4, 4.7, 1.45, 0.9, fill=PALE_GREEN, line="1BAF7A", paras=[[("PASS", {"bold": True})], "*_success.py"], size=11)
    arrow(s, 2.25, 5.15, 1.85, 5.15, color="1BAF7A")
    box(s, 5.05, 4.7, 2.35, 0.9, fill=LIGHT, line=MUTE,
        paras=[[("Templated feedback", {"bold": True})], "first failing stage only"], size=11)
    arrow(s, 4.55, 5.15, 5.05, 5.15, color=RED)
    text(s, 4.48, 5.18, 0.65, 0.3, "fail", size=9, color=RED, align=PP_ALIGN.CENTER)
    elbow(s, [(6.6, 4.7), (6.6, 3.0)], color=RED)
    text(s, 6.65, 3.5, 1.2, 0.55, ["appended; next", "generation (≤ 3)"], size=9, color=RED)
    # lint gate shortcut
    elbow(s, [(4.55, 3.82), (5.6, 3.82), (5.6, 4.7)], color=RED)
    text(s, 4.62, 3.5, 1.0, 0.3, "gate: skip sim", size=9, color=RED)
    # accounting
    box(s, 7.9, 3.35, 1.7, 2.25, fill=LIGHT, line=MUTE, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, margin=0.1,
        paras=[[("Recorded per call", {"bold": True})], "phase & generation", "input / output / cached tokens",
               "USD cost", "derived repair state", "auto-fix & lint log"], size=10)
    arrow(s, 8.75, 2.85, 8.75, 3.35, dash=True, color=MUTE)
    # legend
    text(s, 0.4, 5.9, 9.2, 0.9,
         [[("Blue ", {"bold": True, "color": "2A5DB0"}), ("= upstream, unchanged · ", {}),
           ("Red ", {"bold": True, "color": RED}), ("= our additions · ", {}),
           ("Gray ", {"bold": True, "color": GRAY}), ("= measurement.   ", {}),
           ("* llm_summary is the one mode that spends extra model calls.", {"italic": True})],
          [("With all flags off, requests are byte-identical to upstream (tested end to end).", {})]],
         size=12, color=GRAY)


# ================================================================== 8. five modes
def slide_modes():
    s = new_slide("Five Repair-Context Modes",
                  "The five modes differ only in what one repair request contains. Initial generation is identical in all modes. "
                  "P is the task prompt, A_j the j-th answer, F_j the j-th feedback, S a model-written summary, C the latest code, "
                  "and σ the harness-built state. Full history grows with every repair; the structured modes are bounded. "
                  "Only llm_summary pays for extra model calls.")
    rows = [
        ("full_history", "Full history (baseline)", [("P", 1.0, NAVY), ("A₁", 1.25, MUTE), ("F₁", 0.55, "C9C8C2"),
                                                       ("A₂", 1.25, MUTE), ("F₂", 0.55, "C9C8C2")],
         "Iᵣ = P + Σ (Aⱼ + Fⱼ),  j < r", "grows"),
        ("latest_feedback", "Latest feedback", [("P", 1.0, NAVY), ("Aᵣ₋₁", 1.25, MUTE), ("Fᵣ₋₁", 0.55, "C9C8C2")],
         "Iᵣ = P + Aᵣ₋₁ + Fᵣ₋₁", "1 reply"),
        ("llm_summary", "LLM summary", [("P", 1.0, NAVY), ("S ≤150 w", 0.75, MODE["llm_summary"]), ("C", 0.55, MUTE),
                                         ("F", 0.55, "C9C8C2")],
         "Iᵣ = P + S + C + F  (+ summary call)", "+1 call"),
        ("structured_state", "Structured state", [("P", 1.0, NAVY), ("state σ", 1.15, MODE["structured_state"])],
         "Iᵣ = P + |σ|,  |σ| bounded", "0 calls"),
        ("structured_ledger", "Structured ledger", [("P", 1.0, NAVY), ("σ + ledger", 1.45, MODE["structured_ledger"])],
         "Iᵣ = P + |σ| + |ledger|", "0 calls"),
    ]
    y = 1.45
    text(s, 2.25, y, 3.0, 0.3, "What one repair request carries", size=11, color=MUTE, bold=True)
    text(s, 7.05, y, 2.6, 0.3, "Input size of repair r", size=11, color=MUTE, bold=True)
    y += 0.35
    for key, label, blocks, formula, tag in rows:
        dot(s, 0.4, y + 0.17, 0.2, MODE[key])
        text(s, 0.68, y + 0.02, 1.6, 0.5, [[(label, {"bold": True})]], size=12, anchor=MSO_ANCHOR.MIDDLE)
        x = 2.25
        for name, w, col in blocks:
            box(s, x, y + 0.04, w * 0.92, 0.46, fill=col, paras=[[(name, {"bold": True})]], color="FFFFFF", size=10,
                rounded=False, margin=0.02)
            x += w * 0.92 + 0.04
        text(s, 7.05, y + 0.02, 2.6, 0.5, [[(formula, {"font": "Cambria Math"})]], size=12, anchor=MSO_ANCHOR.MIDDLE)
        y += 0.68
    # state anatomy
    box(s, 0.4, 5.35, 9.2, 1.45, fill=PALE_BLUE, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, margin=0.13,
        paras=[[("State σ is written by the harness, not the model (0 tokens, cannot invent facts): ", {"bold": True, "color": "1C5CAB"}),
                ("latest candidate code · verified facts (checks already passed) · failure layer + class · trimmed evidence "
                 "(≤ 15 lines, innermost traceback frame) · layer-specific instruction.", {})],
               [("Ledger adds: ", {"bold": True, "color": "12805A"}),
                ("one line per attempt (code diff → failure) · rollback to the candidate that got furthest · "
                 "“try a different approach” after two identical failures.", {})]],
        size=12)


# ================================================================== 9. state example + classes
def slide_state():
    s = new_slide("The Structured Repair State",
                  "A real state block from Run 010, task 18, third call. The conversation upstream had grown to 25,797 characters; "
                  "the request sent was 8,588 characters, 2,695 input tokens, against 7,557 at the same call in full history. "
                  "Classification maps the templated upstream feedback to a failure class and a layer; the layer picks the instruction. "
                  "A Python error gets 'fix the statement, keep the topology', not 'check the topology'.")
    code = ["## Repair state", "ATTEMPT: 3 of 3", "CANDIDATE (attempt 2):", "  <57 lines of PySpice code>",
            "FAILURE: layer=PYTHON_API", "         class=PYTHON_ERROR", "EVIDENCE:", '  File "p18_0_1.py", line 52',
            "  circuit.R('R_load', 'Vout',", "      circuit.gnd, 1@TeraOhm)", "  NameError: name 'TeraOhm'",
            "      is not defined", "TRIED (do not repeat):", "  1. no code produced -> NO_CODE",
            "  2. new design -> PYTHON_ERROR", "INSTRUCTION: Python/PySpice usage", "  error, not topology. Fix the",
            "  failing statement, keep topology."]
    b = box(s, 0.4, 1.45, 4.4, 4.95, fill="1F2A3C", align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, margin=0.14,
            paras=[[(ln, {"color": "7EE2A8" if not ln.startswith(("FAILURE", "INSTRUCTION", "TRIED", "EVIDENCE", "##", "ATTEMPT", "CANDIDATE"))
                          else "FFFFFF", "bold": ln.startswith(("FAILURE", "INSTRUCTION", "TRIED", "##"))})] for ln in code],
            size=11, font=CODE_FONT, rounded=True)
    text(s, 0.4, 6.42, 4.4, 0.4, [[("2,695", {"bold": True, "color": "1BAF7A"}), (" input tokens vs ", {}),
                                   ("7,557", {"bold": True, "color": GRAY}), (" in full history (same call)", {})]],
         size=12, color=GRAY)
    rows = [["Failure class", "Layer", "Rank"],
            ["NO_CODE", "OUTPUT_FORMAT", "0"],
            ["PYTHON_ERROR, TIMEOUT", "PYTHON_API", "1"],
            ["  ↳ 5 finer Python classes (unit, duplicate, …)", "PYTHON_API", "1"],
            ["SIMULATION_FAILURE, FLOATING", "NETLIST", "2"],
            ["NODE_NAMING", "NETLIST", "3"],
            ["OPERATING_POINT", "BIAS", "3"],
            ["DC_SWEEP, FUNCTION_CHECK", "BEHAVIOR", "4"]]
    table(s, 5.05, 1.45, 4.55, rows, [2.5, 1.55, 0.5], size=10, row_h=0.4,
          aligns=[PP_ALIGN.LEFT, PP_ALIGN.LEFT, PP_ALIGN.CENTER])
    bullets(s, 5.05, 5.0, 4.55, 1.85, [
        "Rank = how far the candidate got; drives “verified facts” and rollback",
        "Evidence strips template text, paths, simulator version noise",
        "Task prompt first, state last: stable prefix for prompt caching",
    ], size=12, space_after=4)


# ================================================================== 10. autofix
def slide_autofix():
    s = new_slide("Zero-Token Auto-Fix and Lint Gate",
                  "Targets bottleneck 2. Auto-fix rewrites only unambiguous slips at the token level: an undefined unit name used "
                  "after @ (pF to u_pF, volt to u_V; 78 verified mappings against PySpice 1.5's 277 units) and Python keywords used as "
                  "SPICE parameters (is= to IS=, verified in ngspice). Lint reports what cannot be fixed safely; in gate mode the "
                  "simulation is skipped and the precise finding becomes the feedback. Passes on rewritten code are reported "
                  "separately as 'pass after auto-fix'. In this controlled test all six runs got the same first answer.")
    rows = [["Rule", "Action", "Example"],
            ["AF-UNIT", "rewrite", "5@volt → 5@u_V;  pF → u_pF"],
            ["AF-KWPARAM", "rewrite", "is=1e-14 → IS=1e-14"],
            ["LINT-DUP-ELEMENT", "report / gate", "Xop defined on lines 22 and 49"],
            ["LINT-UNKNOWN-API", "report / gate", "circuit.connect(...)"],
            ["LINT-SUBCIRCUIT", "report / gate", "opamp used, never registered"],
            ["LINT-UNDEFINED-UNIT", "report / gate", "5.0 * volt (unsafe to rewrite)"]]
    table(s, 0.4, 1.45, 4.5, rows, [1.65, 1.0, 1.85], size=10, row_h=0.4)
    bullets(s, 0.4, 4.4, 4.5, 2.4, [
        "No model call; strings and comments never touched",
        "Ambiguous names (u_mf: mF or MF?) are reported, never guessed",
        "Pinned upstream files unchanged; with flags off the run is byte-identical",
        [("Task 14: first answer failed only on ", {}), ("pF", {"font": CODE_FONT}),
         (" → passes at generation 0 with auto-fix in 3/3 runs", {})],
    ], size=12, space_after=5)
    picture(s, FIG / "fig8_autofix.png", 5.05, 1.45, w=4.55, h=3.6)
    stat(s, 5.05, 5.25, 2.2, "−36 to −41%", "total tokens, same 2/3 passes", color="2A78D6", num_size=22, h=1.25)
    stat(s, 7.4, 5.25, 2.2, "−24 to −32%", "wall time", color="2A78D6", num_size=22, h=1.25)
    source(s, "Runs 013–018 · qwen3.5:9b local · tasks 7, 14, 24 · one trial")


# ================================================================== 11. setup
def slide_setup():
    s = new_slide("Experimental Setup",
                  "Everything shares the AnalogCoder-Pro protocol: 3 generations per attempt, temperature 0.5, seed 42, "
                  "PySpice 1.5, ngspice 47. Runs differ only in the flag under test. The main result is E3: 700 attempts with "
                  "5 trials per task, which gives task-bootstrap confidence intervals. All API runs together cost about $1.5.")
    rows = [["", "Model / serving", "Tasks × trials", "Purpose", "Runs"],
            ["E1", "qwen3.5:9b, local Ollama (Q4_K_M)", "28 × 1", "Baseline, bottleneck analysis", "002"],
            ["E2", "qwen3.5:9b local, 16k output cap", "20 Med/Hard × 1, 5 modes", "Modes on hard tasks", "L021–L026"],
            [[("E3", {"bold": True, "color": RED})], [("qwen3.5-9B API (DeepInfra bf16)", {"bold": True})], [("28 × 5, 5 modes", {"bold": True})],
             [("Main comparison, CIs", {"bold": True})], "034–038"],
            ["E4", "DeepSeek-V4-Flash API (fp8)", "14 hard × 5, 5 modes", "Second model", "029–033"],
            ["E5", "DeepSeek-V4-Flash, GPT-6-Luna API", "28 × 1, 5 modes", "Cheap-model screening", "019–028"],
            ["E6", "qwen3.5:9b local", "3 × 1, 6 flag combos", "Auto-fix / lint ablation", "013–018"],
            ["E7", "qwen3.5:9b local", "task 23 × 1", "Output cap 4k vs 16k", "011–012"]]
    table(s, 0.4, 1.45, 9.2, rows, [0.45, 3.05, 2.2, 2.4, 1.1], size=11, row_h=0.42,
          fills={(3, j): PALE_RED for j in range(5)})
    stat(s, 0.4, 5.15, 2.15, "28", "AnalogCoder-Pro tasks, 13 circuit types (Easy 1–8, Med 14–18, Hard rest)", color=NAVY,
         label_size=10, h=1.6)
    stat(s, 2.7, 5.15, 2.15, "1,050", "attempts with 5 trials (E3 + E4)", color=NAVY, label_size=11, h=1.6)
    stat(s, 5.0, 5.15, 2.15, "≈ $1.5", "total API spend for every API experiment", color=NAVY, label_size=11, h=1.6)
    stat(s, 7.3, 5.15, 2.3, "0", "changes to upstream code (77 hashes verified)", color=NAVY, label_size=11, h=1.6)


# ================================================================== 12. result: flat requests
def slide_result_flat():
    s = new_slide("Result 1: Repair Requests Stay Flat",
                  "Mean input tokens per generation. All modes start from the same 1.3k-token first request. Full history climbs "
                  "with every repair (7.2k by repair 2 via API, 13.2k locally where replies are longer). Structured state and ledger "
                  "stay near 2–3k. Latest feedback drops at repair 2 because it keeps only one reply, but that reply can be long. "
                  "LLM summary looks cheap per request but pays for the summary call, shown included here.")
    picture(s, FIG / "fig3_repair_input.png", 0.35, 1.4, w=9.3, h=3.9)
    stat(s, 0.4, 5.4, 2.95, "−70%", "repair-2 input vs full history (API: 7.2k → 2.2k)", color="2A78D6", num_size=28, h=1.35)
    stat(s, 3.55, 5.4, 2.95, "−74%", "repair-stage input, local Med/Hard (301k → 80k)", color="2A78D6", num_size=28, h=1.35)
    stat(s, 6.7, 5.4, 2.9, "≈ 0", "extra calls: state is built by the harness", color="1BAF7A", num_size=28, h=1.35)


# ================================================================== 13. result: tokens & cost
def slide_result_tokens():
    s = new_slide("Result 2: Half the Input Tokens",
                  "E3, 140 attempts per mode. Input tokens fall 53% with both structured modes. Output rises 9 to 12%: repair "
                  "replies are longer on average (2.4-2.6k vs 2.1k tokens), and first answers to identical prompts also vary by "
                  "about 10% between runs, so part of it is sampling noise. The cost saving is therefore 22 to 23%, not 50%. LLM summary saves input on the repair call but its summary calls cancel it out: it costs the same as "
                  "the baseline. On this API, output dominates time, so wall time does not fall.")
    picture(s, FIG / "fig4_tokens_cost.png", 0.35, 1.4, w=9.3, h=3.5)
    bullets(s, 0.4, 5.05, 9.2, 1.75, [
        [("Input: ", {"bold": True}), ("1.27M → 0.60M tokens (−53%) for both structured modes", {})],
        [("Output: ", {"bold": True}), ("+9 to +12% (repair replies average 2.4–2.6k vs 2.1k tokens); output is now ~60% of the total", {})],
        [("Cost: ", {"bold": True}), ("$0.245 → $0.188 per 140 attempts (−23%); LLM summary saves nothing once its own calls are paid", {})],
    ], size=13, space_after=5)


# ================================================================== 14. result: pass rates
def slide_result_pass():
    s = new_slide("Result 3: Pass Rate Holds",
                  "pass@1 spans 45.7 to 51.4% across modes and every interval overlaps. pass@5 trends up for the structured modes "
                  "(67.9% to 82.1%) but rests on 28 yes/no values per mode. On the Medium/Hard tasks 9–28, the share of failed first "
                  "answers that a repair rescued was 12% for full history, 26% structured state, 21% ledger; both intervals "
                  "exclude zero, only just for the ledger. Honest summary: same pass rate at about half the input.")
    picture(s, FIG / "fig5_pass_rates.png", 0.35, 1.4, w=9.3, h=3.45)
    rows = [["Tasks 9–28 (Med/Hard)", "Full history", "Struct. state", "Struct. ledger", "Latest fb.", "LLM summary"],
            ["Repair success", "12%", "26%", "21%", "15%", "21%"],
            ["Δ vs full history (95% CI)", "—", "+13.8 pp [+3.8, +23.1]", "+8.9 pp [+0.3, +16.7]", "+3.0 [−6.1, +11.9]",
             "+8.6 [−1.7, +20.0]"]]
    table(s, 0.4, 5.0, 9.2, rows, [2.0, 1.15, 1.75, 1.75, 1.25, 1.3], size=10, row_h=0.42,
          fills={(1, 2): PALE_BLUE, (2, 2): PALE_BLUE, (1, 3): PALE_GREEN, (2, 3): PALE_GREEN},
          aligns=[PP_ALIGN.LEFT] + [PP_ALIGN.CENTER] * 5)
    source(s, "E3: qwen3.5-9B API, 28 tasks × 5 trials · repair success = repair passes ÷ attempts whose first answer failed")


# ================================================================== 15. trade-off scatter
def slide_tradeoff():
    s = new_slide("Trade-off: Cost vs. Pass Rate",
                  "Each dot is one mode in one experiment. The x-axis is total tokens relative to full history, the y-axis pass@1. "
                  "Token savings appear in every experiment (structured modes at 56 to 80% of baseline tokens). The pass-rate effect "
                  "does not generalize: with qwen it is neutral to slightly positive; with DeepSeek-V4-Flash on its 14 hardest tasks "
                  "the structured modes pass 10 to 14 points less.")
    picture(s, FIG / "fig7_tradeoff.png", 0.35, 1.4, w=9.3, h=3.75)
    box(s, 0.4, 5.3, 4.5, 1.45, fill=PALE_GREEN, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, margin=0.13,
        paras=[[("Holds everywhere", {"bold": True, "color": "12805A"})],
               [("Structured modes use 56–80% of baseline tokens in all three experiments.", {"size": 12})]], size=14)
    box(s, 5.1, 5.3, 4.5, 1.45, fill=PALE_RED, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, margin=0.13,
        paras=[[("Model-dependent", {"bold": True, "color": RED})],
               [("DeepSeek repairs less without its own previous plan in context (hypothesis, not yet isolated).", {"size": 12})]],
        size=14)


# ================================================================== 16. forest
def slide_forest():
    s = new_slide("Trade-off: Where It Hurts",
                  "Paired per-task differences against full history with task-bootstrap 95% intervals. For qwen every interval "
                  "crosses zero. For DeepSeek, structured state loses 14.3 points and its interval reaches zero at best. "
                  "Our reading of the request contents: full history keeps the model's own design plan and the upstream "
                  "'explain each change' instruction; the structured state sends only code, failure and a short instruction. "
                  "A stronger model may lean on its plan. This is a hypothesis; the ablation in future work would test it.")
    picture(s, FIG / "fig6_paired_forest.png", 0.35, 1.4, w=5.95, h=5.3)
    bullets(s, 6.45, 1.55, 3.15, 5.2, [
        [("qwen3.5-9B: ", {"bold": True}), ("all intervals cross 0; ledger +5.7 pp [−0.7, +12.1]", {})],
        [("DeepSeek-V4-Flash: ", {"bold": True}), ("structured state −14.3 pp; repair success 27% → 16%", {})],
        [("Likely cause: ", {"bold": True}), ("the state drops the model's design plan and the “explain each change” step", {})],
        [("Same first request, different first answers: ", {"bold": True}),
         ("provider sampling is not seed-stable, so only the repair step is controlled", {})],
    ], size=13, space_after=9)


# ================================================================== 17. other trade-offs
def slide_tradeoffs_other():
    s = new_slide("Other Trade-offs",
                  "Output budget: raising the cap from 4k to 16k let the baseline finish its replies (6 to 9 of 20 Medium/Hard) "
                  "but cost 61% more tokens; on task 23 the cap was the cause of 'no code', yet removing it gave +80% tokens and "
                  "still no pass. LLM summary: compaction by the model cost as much as it saved, matching what Lindenbauer et al. "
                  "found for software agents. Uncapped output can loop: two GPT-6-Luna replies ran to 64k tokens.")
    rows = [["Choice", "Gain", "Cost", "Evidence"],
            ["Output cap 4k → 16k", "Baseline 6/20 → 9/20 Med/Hard; replies at cap 20 → 6", "+61% tokens", "E2, Runs 019–022"],
            ["Larger cap on task 23", "Code produced on every generation", "+80% tokens, still fails", "E7"],
            ["LLM-written summary", "Smaller repair call", "Extra call per repair; ≈ 0 net saving", "E1–E3"],
            ["Latest feedback only", "Simple, −32% input", "Still resends a long reply", "E3"],
            ["Structured state / ledger", "−53% input, −23% cost", "Drops design plan; −14 pp on DeepSeek", "E3, E4"],
            ["Auto-fix + lint gate", "Fewer wasted repairs", "Changes what is measured: reported separately", "E6"],
            ["No output cap (API)", "Never truncates", "Two replies looped to 64k tokens", "E5"]]
    table(s, 0.4, 1.45, 9.2, rows, [2.1, 2.85, 2.7, 1.55], size=11, row_h=0.5)
    box(s, 0.4, 5.65, 9.2, 1.1, fill=LIGHT, align=PP_ALIGN.LEFT, margin=0.18,
        paras=[[("Lesson: ", {"bold": True, "color": RED}),
                ("context engineering fixes the input side. Once input is small, output (long plans, loops) is the "
                 "dominant cost and needs its own controls.", {})]], size=15)


# ================================================================== 18. conclusion
def slide_conclusion():
    s = new_slide("Conclusion",
                  "Summary in three claims we can defend with data, one we cannot, and an honest account of what from the "
                  "proposal is not done.")
    items = [
        ("2A78D6", "Structured repair state halves input tokens",
         "−53% input and −23% cost over 700 attempts; repair requests flat at ~2k tokens instead of growing with each retry."),
        ("1BAF7A", "Pass rate is preserved for qwen3.5-9B",
         "pass@1 45.7% → 49–51% (not significant); repair success on hard tasks up from 12% to 21–26%."),
        ("D50032", "But it is model-dependent",
         "DeepSeek-V4-Flash lost 10–14 points on its hardest tasks; the dropped design plan is the suspected cause."),
        ("55544F", "Free fixes before simulation pay off",
         "Zero-token auto-fix turned a pF slip into a first-try pass and cut tokens 36–41% on the ablation set."),
    ]
    y = 1.45
    for col, head, body in items:
        dot(s, 0.45, y + 0.12, 0.3, col)
        text(s, 0.95, y, 4.3, 1.1, [[(head, {"bold": True})], [(body, {"size": 12, "color": GRAY})]], size=15, space_after=2)
        y += 1.3
    rows = [["Proposal item", "Status"],
            ["Simulator feedback so the LLM can diagnose and revise", [("Done: layer-routed structured state, ledger, rollback", {"color": "12805A", "bold": True})]],
            ["Automated pass/fail evaluation", [("Done: AnalogCoder-Pro checkers, 5 trials, CIs", {"color": "12805A", "bold": True})]],
            ["Token / cost accounting", [("Done (added): per-call tokens and USD", {"color": "12805A", "bold": True})]],
            ["Numerical sizing optimization (W/L, bias)", [("Not implemented", {"color": RED, "bold": True})]],
            ["Larger spec-driven benchmark", [("Not done: used the 28 Pro tasks", {"color": RED, "bold": True})]]]
    table(s, 5.45, 1.45, 4.15, rows, [2.1, 2.05], size=10, row_h=0.62)


# ================================================================== 19. next experiments
def slide_next():
    s = new_slide("Next Experiments",
                  "Ordered by how much each would change our conclusions per unit of effort.")
    items = [
        ("Plan-restoring ablation", "Add the previous design plan (or a 3-line plan digest) to the structured state. Tests the "
                                    "DeepSeek hypothesis directly; one flag, same 14 tasks × 5."),
        ("Field ablations of σ", "Remove evidence trimming, verified facts, layer instruction, ledger, rollback one at a time "
                                 "(E3 setup). Separates 'less history' from 'better instruction'."),
        ("More trials, more models", "n = 10 on the 20 Med/Hard tasks for qwen and DeepSeek; add one stronger model "
                                     "(e.g. GPT-4.1-class) to see if the effect flips with capability."),
        ("Output-side controls", "Ask for code before explanation; stop on repetition. Output is now ~60% of tokens."),
        ("Auto-fix × context modes at scale", "Factorial (auto-fix on/off × 5 modes) on all 28 tasks × 5 to measure the "
                                               "two levers' interaction."),
        ("Stricter checking", "Re-score passing circuits with tighter thresholds and a topology check, since a pass is "
                              "'accepted by the upstream checker', not 'correct design'."),
    ]
    y = 1.45
    for i, (head, body) in enumerate(items):
        col = i % 2
        row = i // 2
        x = 0.4 + col * 4.7
        yy = 1.45 + row * 1.75
        box(s, x, yy, 4.5, 1.6, fill=LIGHT, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, margin=0.12)
        num_badge(s, x + 0.14, yy + 0.14, i + 1, color=RED if i < 2 else NAVY)
        text(s, x + 0.6, yy + 0.12, 3.8, 0.4, [[(head, {"bold": True})]], size=14)
        text(s, x + 0.6, yy + 0.5, 3.8, 1.05, body, size=11, color=GRAY)


# ================================================================== 20. references
def slide_refs():
    s = new_slide("References")
    refs = [
        "Y. Lai et al., “AnalogCoder: Analog Circuit Design via Training-Free Code Generation,” AAAI 2025. arXiv:2405.14918.",
        "Y. Lai et al., “AnalogCoder-Pro,” arXiv:2508.02518, 2025. Code: github.com/laiyao1/AnalogCoderPro (rev. 05542af).",
        "D. Vungarala, S. Alam, A. Ghosh, S. Angizi, “SPICEPilot: Navigating SPICE Code Generation and Simulation with AI Guidance,” "
        "arXiv:2410.20553, 2024. github.com/ACADLab/SPICEPilot.",
        "M. Chen et al., “Evaluating Large Language Models Trained on Code,” arXiv:2107.03374, 2021 (pass@k estimator).",
        "T. Olausson et al., “Is Self-Repair a Silver Bullet for Code Generation?” ICLR 2024. arXiv:2306.09896.",
        "P. Laban et al., “LLMs Get Lost in Multi-Turn Conversation,” arXiv:2505.06120, 2025.",
        "T. Lindenbauer et al., “The Complexity Trap: Simple Observation Masking Is as Efficient as LLM Summarization for "
        "Agent Context Management,” arXiv:2508.21433, 2025.",
        "Y. Wu et al., “StateFlow: Enhancing LLM Task-Solving through State-Driven Workflows,” arXiv:2403.11322, 2024.",
        "AutoChip follow-up: “Can EDA Tool Feedback Improve Verilog Generation by LLMs?” arXiv:2411.11856, 2024.",
    ]
    bullets(s, 0.4, 1.45, 9.2, 5.4, refs, size=12, space_after=7)


# ================================================================== 21. closing (dark)
def slide_closing():
    """Duplicate the title slide's artwork for a closing slide."""
    src = title_slide
    s = prs.slides.add_slide(src.slide_layout)
    for ph in list(s.placeholders):
        ph._element.getparent().remove(ph._element)
    bg = src._element.cSld.find(qn("p:bg"))
    if bg is not None:
        s._element.cSld.insert(0, copy.deepcopy(bg))
    ovr = src._element.find(qn("p:clrMapOvr"))
    if ovr is not None:
        old = s._element.find(qn("p:clrMapOvr"))
        if old is not None:
            s._element.remove(old)
        s._element.cSld.addnext(copy.deepcopy(ovr))
    rid_map = {}
    for rel in src.part.rels.values():
        if "image" in rel.reltype:
            rid_map[rel.rId] = s.part.relate_to(rel.target_part, rel.reltype)
    for shp in src.shapes:
        if shp.name in ("Title 1",) or shp.is_placeholder or shp.shape_type == 17:
            continue
        el = copy.deepcopy(shp._element)
        for b in el.iter(qn("a:blip")):
            old = b.get(qn("r:embed"))
            if old in rid_map:
                b.set(qn("r:embed"), rid_map[old])
        s.shapes._spTree.append(el)
    text(s, 0.39, 3.0, 4.4, 1.8, [[("Thank you", {"bold": True})], [("Questions?", {"size": 22, "color": "D9D9D9"})]],
         size=36, color="FFFFFF", font="Calibri", anchor=MSO_ANCHOR.BOTTOM)
    text(s, 0.39, 5.15, 4.6, 1.2, ["Code, figures and run log:", "VIZ/ · EXPERIMENT_LOG.md · docs/"],
         size=15, color="FFC000", font="Calibri")


# ================================================================== build
fill_title()
slide_problem()
slide_motivation()
slide_why_analogcoder()
slide_pass_definition()
slide_bottleneck()
slide_architecture()
slide_modes()
slide_state()
slide_autofix()
slide_setup()
slide_result_flat()
slide_result_tokens()
slide_result_pass()
slide_tradeoff()
slide_forest()
slide_tradeoffs_other()
slide_conclusion()
slide_next()
slide_refs()
slide_closing()

# drop the template's empty prototype content slide
sldIdLst = prs.slides._sldIdLst
for sldId in list(sldIdLst):
    if prs.slides.part.related_part(sldId.rId) is proto.part:
        prs.part.drop_rel(sldId.rId)
        sldIdLst.remove(sldId)

OUT.parent.mkdir(parents=True, exist_ok=True)
prs.save(str(OUT))
print(OUT)
