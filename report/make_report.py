"""Build the Math 407 computer project report as a PDF.

Run from anywhere:   python report/make_report.py
Output:              report/Math407_report.pdf

All numbers live in the DATA section below, so after re-running an experiment
you only update them there. Figures are read from problem1/.
"""
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (Image, KeepTogether, Paragraph, SimpleDocTemplate,
                                Spacer, Table, TableStyle)

ROOT = Path(__file__).resolve().parent.parent
FIG = ROOT / "problem1"
OUT = Path(__file__).resolve().parent / "Math407_report.pdf"

# ============================================================================
# DATA: edit these after re-running anything
# ============================================================================
AUTHOR = "Xiaoqian Xiang"
DATE = "December 2026"

# Problem 1(b), N = 100,000, seed 407: (estimate, standard error) in million km^2
AREAS = {
    "Africa":                    (30.05, 0.38),
    "Antarctica (land only)":    (12.28, 0.25),
    "Antarctica + ice shelves":  (13.69, 0.26),
}

# Convergence study, 30 repetitions per N: (N, mean in M km^2, observed rel. error %, theory %)
CONVERGENCE = {
    "Africa":     [(1_000, 29.43, 13.22, 12.65), (10_000, 30.28, 4.33, 4.00),
                   (100_000, 29.93, 1.39, 1.27), (1_000_000, 30.00, 0.39, 0.40)],
    "Antarctica": [(1_000, 12.90, 23.31, 18.95), (10_000, 13.96, 6.37, 5.99),
                   (100_000, 13.77, 2.09, 1.90), (1_000_000, 13.82, 0.65, 0.60)],
}

# NIST STS: passing streams out of 100, per test (None = still to fill in).
# The first entry of each row is the /dev/urandom control.
# Columns: /dev/urandom control, Champernowne, Copeland-Erdos
NIST = [
    ("Frequency",                     "100", "2",   "2"),
    ("Block Frequency",               "100", "0",   "0"),
    ("Cumulative Sums (fwd / rev)",   "100 / 100", "0 / 0", "0 / 0"),
    ("Runs",                          "100", "1",   "0"),
    ("Longest Run of Ones",           "99", "3",   "34"),
    ("Binary Matrix Rank",            "100", "33",  "45"),
    ("Discrete Fourier Transform",    "98", "0",   "0"),
    ("Non-overlapping Template (148)", "96–100", "≤ 2", "≤ 2"),
    ("Overlapping Template",          "100", "0",   "5"),
    ("Universal",                     "99", "0",   "0"),
    ("Approximate Entropy",           "99", "0",   "0"),
    ("Random Excursions (+ Variant)", "60–64 of 64", "n/a", "n/a"),
    ("Serial (two statistics)",       "100 / 100", "8 / 99", "0 / 100"),
    ("Linear Complexity",             "100", "99",  "100"),
]

# randtest vs NIST on stream 1 (first 10^6 bits) of the random control
STREAM1 = {"frequency": "0.464169", "rank": "0.176493"}

# ============================================================================
# Fonts: a serif TTF with Greek and math symbols (macOS first, then Linux)
# ============================================================================
FONT_CANDIDATES = [
    ("/System/Library/Fonts/Supplemental/Times New Roman.ttf",
     "/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf",
     "/System/Library/Fonts/Supplemental/Times New Roman Italic.ttf",
     "/System/Library/Fonts/Supplemental/Times New Roman Bold Italic.ttf"),
    ("/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
     "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
     "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf",
     "/usr/share/fonts/truetype/liberation/LiberationSerif-BoldItalic.ttf"),
]
for paths in FONT_CANDIDATES:
    if all(Path(p).exists() for p in paths):
        for name, p in zip(("Serif", "Serif-B", "Serif-I", "Serif-BI"), paths):
            pdfmetrics.registerFont(TTFont(name, p))
        pdfmetrics.registerFontFamily("Serif", normal="Serif", bold="Serif-B",
                                      italic="Serif-I", boldItalic="Serif-BI")
        break
else:
    raise SystemExit("No serif TTF font found; add its path to FONT_CANDIDATES.")

# ============================================================================
# Styles and helpers
# ============================================================================
BODY = ParagraphStyle("body", fontName="Serif", fontSize=11, leading=14.5,
                      alignment=TA_JUSTIFY, spaceAfter=7)
TITLE = ParagraphStyle("title", parent=BODY, fontName="Serif-B", fontSize=17,
                       leading=21, alignment=TA_CENTER, spaceAfter=4)
SUB = ParagraphStyle("sub", parent=BODY, fontSize=11.5, alignment=TA_CENTER, spaceAfter=2)
H1 = ParagraphStyle("h1", parent=BODY, fontName="Serif-B", fontSize=14, leading=18,
                    spaceBefore=12, spaceAfter=6, alignment=0)
H2 = ParagraphStyle("h2", parent=BODY, fontName="Serif-B", fontSize=12, leading=15,
                    spaceBefore=8, spaceAfter=4, alignment=0)
EQ = ParagraphStyle("eq", parent=BODY, alignment=TA_CENTER, spaceBefore=2, spaceAfter=8)
CAP = ParagraphStyle("cap", parent=BODY, fontSize=9.5, leading=12, spaceAfter=10)
CELL = ParagraphStyle("cell", parent=BODY, fontSize=10, leading=12.5, alignment=0, spaceAfter=0)
CELLC = ParagraphStyle("cellc", parent=CELL, alignment=TA_CENTER)
REF = ParagraphStyle("ref", parent=BODY, fontSize=10, leading=13, leftIndent=14,
                     firstLineIndent=-14, spaceAfter=3, alignment=0)

TODO = '<font color="#c0392b"><b>[fill in]</b></font>'


def p(text, style=BODY):
    return Paragraph(text, style)


def figure(path, width, caption):
    img = Image(str(path))
    img.drawHeight = width * img.imageHeight / img.imageWidth
    img.drawWidth = width
    img.hAlign = "CENTER"
    return KeepTogether([img, Spacer(1, 4), p(caption, CAP)])


def table(rows, col_widths, header_rows=1, caption=None):
    cells = [[Paragraph(str(c), CELL if j == 0 else CELLC) for j, c in enumerate(r)]
             for r in rows]
    t = Table(cells, colWidths=col_widths, hAlign="CENTER")
    t.setStyle(TableStyle([
        ("LINEABOVE", (0, 0), (-1, 0), 0.9, colors.black),
        ("LINEBELOW", (0, header_rows - 1), (-1, header_rows - 1), 0.6, colors.black),
        ("LINEBELOW", (0, -1), (-1, -1), 0.9, colors.black),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 2.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
    ]))
    parts = [t]
    if caption:
        parts = [p(caption, CAP), t]
    return KeepTogether(parts + [Spacer(1, 10)])


def rel(est, ref):
    return f"{(est - ref) / ref * 100:+.1f}%"


# ============================================================================
# Content
# ============================================================================
story = []
story += [
    p("MATH 407: The Computer Project", TITLE),
    p("Uniform sampling on the sphere and testing binary sequences for randomness", SUB),
    p(AUTHOR if AUTHOR else '<font color="#c0392b"><b>[Your name]</b></font>', SUB),
    p(DATE, SUB),
    Spacer(1, 10),
]

# ---------------------------------------------------------------- Problem 1
FIG1 = figure(FIG / "sphere_1000.png", 3.0 * inch,
    "<b>Figure 1.</b> One thousand independent uniform points on the unit sphere, generated "
    "with the procedure above (<font face='Courier'>problem1/sphereSam.py</font>).")
story.append(p("Problem 1. Uniform sampling on the sphere", H1))
story.append(p("1(a) The sampling procedure", H2))
story.append(p(
    "Describe a point on the unit sphere by its longitude θ in [0, 2π) and its polar angle "
    "φ in [0, π], measured down from the North Pole, so that "
    "(<i>x</i>, <i>y</i>, <i>z</i>) = (sin φ cos θ, sin φ sin θ, cos φ). "
    "A uniform point is one whose probability of landing in a region equals the region's "
    "area divided by 4π. Since the area element of the sphere is "
    "d<i>A</i> = sin φ dφ dθ, the pair (θ, φ) has joint density"))
story.append(p("<i>f</i>(θ, φ) = sin φ / (4π),   0 ≤ θ &lt; 2π,  0 ≤ φ ≤ π.", EQ))
story.append(p(
    "The density factors, so θ and φ are independent, with θ ~ Uniform(0, 2π) and φ having "
    "density sin φ / 2. The factor sin φ is the radius of the circle of latitude at polar "
    "angle φ: thin bands near the poles have very little area. Its CDF is "
    "<i>F</i>(φ) = (1 − cos φ)/2, and inverse-CDF sampling, <i>F</i>(φ) = <i>U</i> with "
    "<i>U</i> ~ Uniform(0, 1), gives cos φ = 1 − 2<i>U</i>. In other words, the height "
    "<i>z</i> = cos φ is uniform on [−1, 1] (Archimedes' hat-box theorem: bands of equal "
    "height have equal area). The algorithm is therefore:"))
story.append(p(
    "θ ~ Uniform(0, 2π),   <i>z</i> ~ Uniform(−1, 1),   "
    "<i>x</i> = √(1 − <i>z</i><super>2</super>) cos θ,   "
    "<i>y</i> = √(1 − <i>z</i><super>2</super>) sin θ,", EQ))
story.append(p(
    "using sin φ = √(1 − <i>z</i><super>2</super>). Taking φ uniform instead would be wrong: "
    "it gives the tiny polar bands as many points as the large equatorial band, so points "
    "pile up at the poles."))
story.append(FIG1)
story.append(p(
    "Two numerical checks with <i>N</i> = 10<super>5</super> points "
    "(fixed seed) agree with uniformity. The fraction of points in the northern hemisphere is "
    "0.5003 (expected 1/2), and the fraction within 30° of the equator, i.e. |<i>z</i>| &lt; 1/2, "
    "is 0.5020 (expected 1/2; the naive method would give 1/3). Both deviations are within "
    "about one standard error, √(0.25/<i>N</i>) ≈ 0.0016. An alternative method normalizes a "
    "vector of three independent standard normals; it works because the multivariate normal "
    "density depends only on the distance from the origin."))


story.append(p("1(b) Estimating the areas of Africa and Antarctica", H2))
story.append(p(
    "Model the Earth as a sphere of radius <i>R</i> = 6371 km, with total area "
    "4π<i>R</i><super>2</super> ≈ 5.10 × 10<super>8</super> km<super>2</super>. If <i>N</i> "
    "uniform points are placed on it and <i>H</i> of them land in a region of area <i>A</i>, "
    "then <i>H</i> ~ Binomial(<i>N</i>, <i>p</i>) with <i>p</i> = <i>A</i>/(4π<i>R</i><super>2</super>), "
    "and the unbiased estimator and its standard error are"))
story.append(p(
    "<i>Â</i> = (<i>H</i>/<i>N</i>) · 4π<i>R</i><super>2</super>,    "
    "SE(<i>Â</i>) = 4π<i>R</i><super>2</super> √(<i>p</i>(1 − <i>p</i>)/<i>N</i>),    "
    "relative SE = √((1 − <i>p</i>)/(<i>N p</i>)).", EQ))
story.append(p(
    "Each point is converted to latitude arcsin <i>z</i> and longitude atan2(<i>y</i>, <i>x</i>). "
    "Continent outlines come from Natural Earth (1:50m): Africa is the union of all countries "
    "whose continent field is Africa, and Antarctica is taken both as the land polygon alone "
    "and together with the separate Antarctic ice-shelf layer. Membership is tested with a "
    "point-in-polygon routine (shapely) in the longitude–latitude plane. This is valid for "
    "Antarctica because its polygon is closed along the −90° edge of the map, which Figure 2 "
    "confirms visually."))
story.append(figure(FIG / "hits_map.png", 6.0 * inch,
    "<b>Figure 2.</b> The first 20,000 of the 10<super>5</super> sample points, colored by the "
    "region they fall in. On this map the points look denser near the equator; that is the "
    "projection, not the sampler. A band of latitude is drawn with full width at every "
    "latitude, so its true area (proportional to cos(latitude)) is spread over more paper "
    "near the poles."))

area_rows = [["Region", "Estimate (10<super>6</super> km<super>2</super>)",
              "Standard value", "Relative difference"]]
ref = {"Africa": 30.0, "Antarctica (land only)": 14.2, "Antarctica + ice shelves": 14.2}
for name, (est, se) in AREAS.items():
    area_rows.append([name, f"{est:.2f} ± {se:.2f}", f"{ref[name]:.0f}", rel(est, ref[name])])
story.append(table(area_rows, [2.1 * inch, 1.6 * inch, 1.3 * inch, 1.4 * inch],
    caption="<b>Table 1.</b> Area estimates with <i>N</i> = 10<super>5</super> points "
            "(± one standard error)."))
story.append(p(
    "Africa agrees with the assignment value to within one standard error. Antarctica's land "
    "polygon gives 12.3 million km<super>2</super>, 18% below the assignment value, far more "
    "than its 2% standard error. The gap is systematic: the usual figure for Antarctica "
    "(about 14.2 million km<super>2</super>; the assignment rounds it to 15) includes the "
    "floating ice shelves, which Natural Earth keeps in a separate layer. Adding them gives "
    f"13.7 million km<super>2</super>, within {rel(13.69, 14.2)[1:]} of 14.2."))

story.append(p("How the accuracy improves with more points", H2))
story.append(p(
    "For each <i>N</i> = 10<super>3</super>, …, 10<super>6</super> the whole estimate was "
    "repeated 30 times with fresh points, and the spread of the 30 estimates was used as the "
    "observed random error. Measuring the spread rather than the distance to the reference "
    "value separates random error from systematic error (map, model, rounded references)."))
conv_rows = [["<i>N</i>", "Africa: mean", "observed", "theory",
              "Antarctica: mean", "observed", "theory"]]
for (n, ma, oa, ta), (_, mb, ob, tb) in zip(CONVERGENCE["Africa"], CONVERGENCE["Antarctica"]):
    conv_rows.append([f"{n:,}", f"{ma:.2f}", f"{oa:.2f}%", f"{ta:.2f}%",
                      f"{mb:.2f}", f"{ob:.2f}%", f"{tb:.2f}%"])
story.append(table(conv_rows, [0.85 * inch] + [0.92 * inch] * 6,
    caption="<b>Table 2.</b> Mean estimate (10<super>6</super> km<super>2</super>) and relative "
            "error over 30 repetitions, compared with √((1 − <i>p</i>)/(<i>Np</i>)). "
            "Antarctica includes the ice shelves."))
story.append(figure(FIG / "convergence.png", 3.9 * inch,
    "<b>Figure 3.</b> Observed relative error against <i>N</i> on log–log axes, with the "
    "theoretical lines of slope −1/2."))

story.append(p("Discussion", H2))
story.append(p(
    "<b>Are the relative errors similar?</b> No, and they should not be. The relative standard "
    "error √((1 − <i>p</i>)/(<i>Np</i>)) grows as the target shrinks. Africa covers "
    "<i>p</i> ≈ 0.059 of the sphere and Antarctica <i>p</i> ≈ 0.027, so Antarctica's relative "
    "error should be larger by √[((1 − 0.027)/0.027) / ((1 − 0.059)/0.059)] ≈ 1.5. Table 2 "
    "shows this at every <i>N</i>. (In absolute terms Antarctica's error is the smaller one, "
    "since √(<i>p</i>(1 − <i>p</i>)) is smaller.)"))
story.append(p(
    "<b>How does accuracy improve with more points?</b> The error falls like 1/√<i>N</i>, the "
    "law of large numbers with the CLT rate: each tenfold increase in <i>N</i> divides the "
    "error by √10 ≈ 3.2, so every additional correct digit costs 100 times more points. The "
    "observed points scatter around the theoretical lines by 10–20%, as expected, because each "
    "standard deviation is itself estimated from only 30 repetitions (relative uncertainty "
    "about 1/√(2·29) ≈ 13%)."))
story.append(p(
    "<b>Random versus systematic error.</b> At <i>N</i> = 10<super>6</super> the random error "
    "is below 1%, so what remains is systematic, and more points cannot remove it: how each "
    "continent is defined (the ice shelves; small islands that Natural Earth does not assign "
    "to Africa), the simplified 1:50m coastlines, the spherical model of a slightly flattened "
    "Earth, and the rounding of the reference values themselves. The Antarctica example shows "
    "that the largest of these was a question of definition, not of probability."))

# ---------------------------------------------------------------- Problem 2
story.append(p("Problem 2. Distinguishing random from cooked-up binary sequences", H1))
story.append(p("The sequences", H2))
story.append(p(
    "Both sequences were generated in C++ by a program <font face='Courier'>gen</font> that "
    "writes the first <i>n</i> bits as ASCII characters. The binary digits of each integer "
    "are read from most significant to least significant with bit shifts. Champernowne's "
    "sequence concatenates 0, 1, 2, 3, …; the Copeland–Erdős sequence concatenates the primes, "
    "found with a sieve of Eratosthenes. By the prime number theorem, the primes up to "
    "<i>x</i> contribute about (<i>x</i>/ln <i>x</i>)·log<sub>2</sub> <i>x</i> = <i>x</i>/ln 2 "
    "bits, so sieving up to <i>x</i> = <i>n</i> is always enough. Following the assignment, "
    "the prime sequence starts with 0 1 even though 0 and 1 are not prime; "
    "As a control, 10<super>8</super> bits were read from the "
    "operating system's random source <font face='Courier'>/dev/urandom</font>."))

story.append(p("Tests implemented by hand", H2))
story.append(p(
    "<b>Frequency (monobit) test.</b> Map each bit to ±1 and let <i>S<sub>n</sub></i> be the "
    "sum. Under randomness <i>S<sub>n</sub></i>/√<i>n</i> is approximately standard normal by "
    "the CLT, so with <i>s</i> = |<i>S<sub>n</sub></i>|/√<i>n</i> the two-sided p-value is "
    "erfc(<i>s</i>/√2). On NIST's worked example 1011010101 the program returns 0.527, "
    "NIST's published value."))
story.append(p(
    "<b>Binary matrix rank test.</b> Cut the sequence into 1024-bit blocks and fill each into "
    "a 32 × 32 matrix over GF(2), the field {0, 1} with arithmetic mod 2. Its rank is computed "
    "by Gaussian elimination in which adding one row to another is a single XOR of two 32-bit "
    "words. A random matrix of this kind has full rank with probability "
    "∏<sub><i>k</i>=1</sub><super>32</super> (1 − 2<super>−<i>k</i></super>) ≈ 0.2888: row "
    "<i>i</i> + 1 must avoid the 2<super><i>i</i></super> vectors spanned by the previous rows. "
    "Rank 31 has probability ≈ 0.5776, and rank ≤ 30 the remaining ≈ 0.1336. Note that random "
    "0/1 matrices are often singular, unlike real-valued ones. The counts in these three "
    "classes are compared with their expectations by a χ<super>2</super> statistic with 2 "
    "degrees of freedom, whose tail is exactly <i>e</i><super>−χ²/2</super>. The rank routine "
    "was checked on a 4 × 4 matrix done by hand (rank 3) and on all 16 matrices of size "
    "2 × 2, of which 6 = 16 · (3/8) have full rank."))
story.append(p(
    f"On the first 10<super>6</super> bits of the control sequence these programs give "
    f"p-values {STREAM1['frequency']} (frequency) and {STREAM1['rank']} (rank), identical to "
    f"the values the NIST suite reports for the same stream."))

story.append(p("The NIST Statistical Test Suite", H2))
story.append(p(
    "The full battery of NIST SP 800-22 (STS 2.1.2, 15 tests) was run on each 10<super>8</super>-bit "
    "file, split into 100 streams of 10<super>6</super> bits. Each test produces 100 p-values. "
    "A test is passed if at least 96 of the 100 streams have p ≥ 0.01, and if the p-values "
    "look uniform on (0, 1). Even for perfectly random data about 1% of streams fail any given "
    "test by chance, which is why the criterion is a proportion and not a single p-value."))
nist_rows = [["Test", "Random control", "Champernowne", "Copeland–Erdős"]]
for name, r, c, q in NIST:
    nist_rows.append([name, r if r is not None else TODO, c, q])
story.append(table(nist_rows, [2.55 * inch, 1.25 * inch, 1.25 * inch, 1.25 * inch],
    caption="<b>Table 3.</b> Number of streams (out of 100) passing at level 0.01. The pass "
            "threshold is 96. Random Excursions applies only to streams whose ±1 random walk "
            "returns to zero at least 500 times: 64 of the control's streams qualify (pass "
            "threshold 60 of 64), and essentially none of the two sequences' do (“n/a”). "
            "For the Non-overlapping Template test, the entry is the range over its 148 "
            "templates."))

story.append(p("Discussion", H2))
story.append(p(
    "<b>Champernowne.</b> Every <i>k</i>-bit integer starts with a 1, and its other "
    "<i>k</i> − 1 bits are balanced on average, so among <i>k</i>-bit integers the fraction of "
    "ones is 1/2 + 1/(2<i>k</i>). Tens of millions of bits into the sequence the integers have "
    "<i>k</i> ≈ 22 bits, so a 10<super>6</super>-bit stream has <i>S<sub>n</sub></i> ≈ "
    "<i>n</i>/<i>k</i>, about √<i>n</i>/<i>k</i> ≈ 45 standard deviations from zero. The "
    "frequency test, and every test sensitive to the proportion of ones, rejects with p-values "
    "so small that NIST's incomplete gamma function underflows. The two streams that pass are "
    "an instructive exception: a stream holds only about 45,000 consecutive integers, so their "
    "top bits hardly change, and when that fixed prefix happens to be rich in zeros it cancels "
    "the leading-one bias."))
story.append(p(
    "<b>Copeland–Erdős.</b> Every prime except 2 is odd, so each prime both starts and ends "
    "with a 1. The excess of ones is about 1/<i>k</i>, twice Champernowne's, and with "
    "<i>k</i> ≈ 26 the frequency statistic is about 77 standard deviations. Each boundary "
    "between consecutive primes is also a guaranteed “11”, so the sequence alternates too "
    "rarely and the runs test fails on all 100 streams. On the other hand, primes are "
    "irregularly spaced, so the bits inside each number look more scrambled than those of "
    "consecutive integers, and the structure-based tests (rank 45/100, longest run 34/100) "
    "do somewhat better than for Champernowne, though still far below 96."))
story.append(p(
    "<b>What the passes mean.</b> Both sequences pass the linear complexity test: neither is "
    "generated by a short linear feedback shift register. Passing some tests therefore proves "
    "nothing; a sequence is declared non-random as soon as one well-chosen test rejects it. "
    "The random control, by contrast, passes every test, including all 148 templates (lowest "
    "96/100) and the random excursion tests. A few of its uniformity P-values are small "
    "(the smallest is 0.0004, for one template), but all stay above NIST's 0.0001 cutoff; "
    "with about 190 statistics computed, a few small values are expected by chance, the "
    "multiple-testing effect."))
story.append(p(
    "<b>Randomness as normality.</b> Both numbers are normal in base 2 (Champernowne, 1933; "
    "Copeland and Erdős, 1946): every block of <i>m</i> bits occurs with limiting frequency "
    "2<super>−<i>m</i></super>. There is no contradiction with the test results, because "
    "normality is a statement about the limit, and the tests examine finite stretches. The "
    "biases 1/(2<i>k</i>) and 1/<i>k</i> vanish only as <i>k</i> ≈ log<sub>2</sub> of the "
    "position grows. For Champernowne to look balanced in a 10<super>6</super>-bit stream "
    "(within two standard deviations) we would need √<i>n</i>/<i>k</i> &lt; 2, i.e. "
    "<i>k</i> &gt; 500, which happens only beyond position 2<super>500</super>. So the "
    "simplest possible distinguisher, the frequency test on 10<super>6</super> bits, separates "
    "both sequences from coin flips decisively, even though both are random in the sense of "
    "normal numbers."))

# ---------------------------------------------------------------- Code and references
story.append(p("Code, tools and references", H1))
story.append(p(
    "Problem 1 is written in Python (numpy, matplotlib, geopandas, shapely) and Problem 2 in "
    "C++17 (<font face='Courier'>gen</font> for the sequences, "
    "<font face='Courier'>randtest</font> for the frequency and rank tests, "
    "<font face='Courier'>rank_check</font> for the hand-worked checks), built with a Makefile. "
    "The code is kept in a GitHub repository. The project "
    "was developed with help from Claude."))
for r in [
    "L. Bassham et al., <i>A Statistical Test Suite for Random and Pseudorandom Number "
    "Generators for Cryptographic Applications</i>, NIST SP 800-22 Rev. 1a, 2010; software "
    "STS 2.1.2, csrc.nist.gov.",
    "Natural Earth, 1:50m Admin 0 – Countries and Antarctic Ice Shelves, naturalearthdata.com.",
]:
    story.append(p("• " + r, REF))


# ============================================================================
def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Serif", 9)
    canvas.drawCentredString(letter[0] / 2, 0.55 * inch, str(doc.page))
    canvas.restoreState()


doc = SimpleDocTemplate(str(OUT), pagesize=letter, leftMargin=inch, rightMargin=inch,
                        topMargin=0.9 * inch, bottomMargin=0.9 * inch,
                        title="MATH 407 Computer Project", author=AUTHOR or "")
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print(f"wrote {OUT}")
