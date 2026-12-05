"""String diagrams of the creature-voice system, drawn in the style of CCN String Diagrams
(lossofgenerality/ccn-string-diagrams): black strings with end dots, blue italic object labels,
rounded boxes with italic labels. As in Turaev & Virelizier (2017, §2.1), a diagram is read from
bottom (inputs) to top (outputs); strings side by side are a tensor product.
Writes diagrams/*.svg.  python3 tools/diagrams.py
© Computational Classnotes · CC BY-NC-SA 4.0"""
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "diagrams"
INK, BLUE, MUTED, ACCENT = "#1d1b16", "#2d4a7a", "#6b665a", "#A6271B"
MATH = "'STIX Two Math','Cambria Math','Latin Modern Math','STIX Two Text','Times New Roman',serif"


class D:
    def __init__(self, w, h, title):
        self.w, self.h, self.title, self.parts = w, h, title, []

    def string(self, x1, y1, x2, y2, dashed=False):
        dash = ' stroke-dasharray="6 5"' if dashed else ""
        if x1 == x2:
            self.parts.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{INK}" stroke-width="2.6"{dash}/>')
        else:
            my = (y1 + y2) / 2
            self.parts.append(f'<path d="M{x1},{y1} C{x1},{my} {x2},{my} {x2},{y2}" fill="none" stroke="{INK}" stroke-width="2.6"{dash}/>')

    def end(self, x, y, label, below):
        self.parts.append(f'<circle cx="{x}" cy="{y}" r="5" fill="{INK}"/>')
        ty = y + 26 if below else y - 14
        self.label(x, ty, label)

    def label(self, x, y, label, size=20, color=BLUE, anchor="middle", italic=True):
        style = "italic" if italic else "normal"
        self.parts.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{MATH}" font-style="{style}" font-size="{size}" fill="{color}">{label}</text>')

    def note(self, x, y, text, anchor="start"):
        self.parts.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="Inter,system-ui,sans-serif" font-size="12.5" fill="{MUTED}">{escape(text)}</text>')

    def box(self, x, y, w, h, label, sub=None, frozen=False):
        fill = "#f6f4ee" if frozen else "#ffffff"
        self.parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" fill="{fill}" stroke="{INK}" stroke-width="2.6"/>')
        cy = y + h / 2 + (7 if not sub else -2)
        self.label(x + w / 2, cy, label, size=21, color=INK)
        if sub:
            self.note(x + w / 2, y + h / 2 + 17, sub, anchor="middle")

    def svg(self):
        body = "\n".join(self.parts)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" role="img" aria-label="{escape(self.title)}">\n'
                f'<title>{escape(self.title)}</title>\n<rect width="100%" height="100%" fill="#ffffff"/>\n{body}\n</svg>\n')


def pipeline():
    """From the team's text to two voice adapters and a scorecard, for one creature c."""
    d = D(760, 860, "From the team's text to a voice and a scorecard")
    # bottom inputs
    d.end(470, 800, "T", True); d.end(150, 800, "W", True)
    d.note(492, 806, "team's conversations")
    d.note(172, 806, "base weights (Gemma 4 E2B)")
    # parse: T -> R_c
    d.string(470, 800, 470, 715); d.box(390, 655, 160, 60, "parse", "pyon_to_training.py")
    d.string(470, 655, 470, 590)
    d.label(492, 625, "R<tspan baseline-shift='sub' font-size='14'>c</tspan>", anchor="start")
    # split: R_c -> R_train ⊗ R_test
    d.box(390, 530, 160, 60, "split", "split_holdout.py")
    d.string(430, 530, 330, 400)   # train rows go left to train box
    d.string(510, 530, 600, 210)   # test rows go up right to scorecard
    d.label(330, 470, "R<tspan baseline-shift='sub' font-size='14'>c</tspan><tspan baseline-shift='super' font-size='14'>train</tspan>", anchor="end")
    d.label(612, 400, "R<tspan baseline-shift='sub' font-size='14'>c</tspan><tspan baseline-shift='super' font-size='14'>test</tspan>", anchor="start")
    # train: W ⊗ R_train -> W ⊗ Δ_c
    d.string(150, 800, 190, 400)
    d.box(130, 340, 260, 60, "train", "LoRA r = 16 · Apple GPU (MPS)")
    d.string(190, 340, 190, 210)
    d.string(330, 340, 400, 210)
    d.label(176, 290, "W", anchor="end")
    d.label(410, 290, "Δ<tspan baseline-shift='sub' font-size='14'>c</tspan>", anchor="start")
    # scorecard: W ⊗ Δ_c ⊗ R_test -> S
    d.box(150, 150, 490, 60, "score", "scorecard.py · fit, voices, honesty, memory")
    d.string(395, 150, 395, 70)
    d.end(395, 70, "S", False)
    d.note(417, 76, "scorecard")
    d.note(20, 30, "Read from bottom to top. One creature c ∈ {Mochi, Onigiri}; the base W is frozen and shared.")
    return d


def lora():
    """One adapted projection: h = W₀x + B(Ax), with r = 16."""
    d = D(560, 640, "One adapted layer: h = W0 x + B A x")
    d.end(280, 580, "x", True); d.note(300, 586, "d numbers in")
    d.box(200, 500, 160, 46, "copy")
    d.string(280, 580, 280, 546)
    d.string(240, 500, 150, 400); d.string(320, 500, 410, 450)
    d.box(70, 340, 160, 60, "W<tspan baseline-shift='sub' font-size='15'>0</tspan>", "frozen", frozen=True)
    d.box(350, 400, 120, 50, "A", None)
    d.string(410, 400, 410, 330)
    d.label(424, 372, "ℝ<tspan baseline-shift='super' font-size='13'>16</tspan>", anchor="start")
    d.box(350, 280, 120, 50, "B", None)
    d.note(480, 430, "trained", anchor="start"); d.note(480, 310, "trained", anchor="start")
    d.string(150, 340, 240, 200); d.string(410, 280, 320, 200)
    d.box(200, 154, 160, 46, "+")
    d.string(280, 154, 280, 80)
    d.end(280, 80, "h", False); d.note(300, 86, "d′ numbers out")
    d.note(20, 30, "Every q, k, v, o, gate, up and down projection of the language model gets its own A and B.")
    return d


def answer():
    """Answering a newcomer: the identity switch, then either the team's fixed reply or the voice."""
    d = D(820, 900, "Answering a newcomer")
    d.end(140, 840, "q", True); d.note(160, 846, "newcomer's line")
    d.end(430, 840, "m", True); d.note(450, 846, "memory")
    d.end(560, 840, "k", True); d.note(580, 846, "card")
    d.end(700, 840, "W ⊗ Δ<tspan baseline-shift='sub' font-size='14'>c</tspan>", True)
    d.string(140, 840, 140, 760)
    d.box(60, 700, 160, 60, "σ", "identity_switch.py")
    d.string(100, 700, 100, 560); d.string(180, 700, 330, 520)
    d.label(88, 640, "id", anchor="end")
    d.label(272, 640, "other", anchor="start")
    d.box(40, 500, 120, 60, "fixed", "team’s lines")
    d.string(430, 840, 430, 520); d.string(560, 840, 520, 520); d.string(700, 820, 620, 520)
    d.box(290, 460, 380, 60, "voice", "Gemma 4 E2B with the creature’s Δ on")
    d.string(100, 500, 300, 330); d.string(480, 460, 400, 330)
    d.label(150, 420, "r", anchor="end"); d.label(470, 400, "r′", anchor="start")
    d.box(230, 270, 240, 60, "approve", "a person, in the queue")
    d.string(350, 270, 350, 190)
    d.box(270, 130, 160, 60, "post", "Discourse, via MCP")
    d.string(350, 130, 350, 70)
    d.end(350, 70, "p", False)
    d.note(20, 30, "σ routes q to exactly one branch (id or other): only one of r, r′ is ever made, so the model never answers an identity question it caught.")
    return d


def setups():
    """The three set-ups the scorecard compares."""
    d = D(900, 520, "The three set-ups compared")
    cols = [(150, "plain", ["q"], "G"), (450, "card", ["k", "m", "q"], "G"), (750, "voice", ["k", "m", "q", "Δ<tspan baseline-shift='sub' font-size='14'>c</tspan>"], "G")]
    for x, name, ins, g in cols:
        n = len(ins)
        xs = [x + (i - (n - 1) / 2) * 52 for i in range(n)]
        for xi, lab in zip(xs, ins):
            d.end(xi, 440, lab, True)
            d.string(xi, 440, xi if n == 1 else x + (xi - x) * 0.7, 300)
        d.box(x - 110, 240, 220, 60, g, {"plain": "base model alone", "card": "base + card + memory", "voice": "base + card + memory + voice"}[name], frozen=True)
        d.string(x, 240, x, 120)
        d.end(x, 120, "r", False)
        d.label(x, 70, name, size=17, color=ACCENT, italic=False)
    return d


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for name, fn in (("pipeline", pipeline), ("lora", lora), ("answer", answer), ("setups", setups)):
        (OUT / f"{name}.svg").write_text(fn().svg(), encoding="utf-8")
        print("wrote", OUT / f"{name}.svg")
