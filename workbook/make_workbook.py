"""Write fit_for_fast_data.xlsx, a clean workbook for Excel, Tableau or Power BI.  Run: python make_workbook.py"""
import json, pathlib
import pandas as pd
from openpyxl import Workbook
from openpyxl.drawing.image import Image
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter as L
from openpyxl.worksheet.properties import PageSetupProperties
from openpyxl.worksheet.table import Table, TableStyleInfo
H = pathlib.Path(__file__).parent; D = H / "../dashboard"
RED = "8E1022"; head = PatternFill("solid", fgColor=RED); white = Font(name="Arial", bold=True, color="FFFFFF"); base = Font(name="Arial", size=10)
wb = Workbook(); wb.remove(wb.active)

def sheet(name, cols, rows, widths, note=None, fmt={}):
    w = wb.create_sheet(name); w.append(cols)
    for r in rows: w.append(list(r))
    for row in w.iter_rows(min_row=2):
        for c in row:
            c.font = base; c.alignment = Alignment(vertical="top", wrap_text=isinstance(c.value, str) and len(c.value) > 40)
            if c.column in fmt: c.number_format = fmt[c.column]
    for c in w[1]: c.font = white; c.fill = head; c.alignment = Alignment(wrap_text=True, vertical="center")
    for i, x in enumerate(widths, 1): w.column_dimensions[L(i)].width = x
    w.freeze_panes = "A2"
    t = Table(displayName=name.replace(" ", "_"), ref=f"A1:{L(len(cols))}{w.max_row}"); t.tableStyleInfo = TableStyleInfo(name="TableStyleLight1", showRowStripes=True); w.add_table(t)
    return w

s = wb.create_sheet("Summary"); s.sheet_view.showGridLines = False
y = pd.read_json(D / "bowler_years.json", dtype={"id": str}); S = json.loads((D / "summary.json").read_text())
n = len(y) + 1
for a, v in {"A2": "Fit For Fast: fast bowler workloads", "A3": "Men's match bowling only. Training, nets, sudden jumps and rest days between matches are not included. Shows what matches demanded, not how much bowling is safe.",
             "A5": "Heavy week, balls in 7 days", "B5": 234, "C5": "Change this blue number to test another level"}.items(): s[a] = v
s["A2"].font = Font(name="Arial", size=16, bold=True, color=RED); s["B5"].font = Font(name="Arial", size=11, bold=True, color="0000FF")
s.merge_cells("A3:F3"); s["A3"].alignment = Alignment(wrap_text=True, vertical="top"); s.row_dimensions[3].height = 32
logo = Image(D / "logo/fff-with-name-white-background.png"); logo.width, logo.height = 167, 80; s.add_image(logo, "A1"); s.row_dimensions[1].height = 64
def block(r, title, rows):
    for c, v in enumerate([title, "Playing years", "With a heavy week", "Share"], 1):
        x = s.cell(r, c, v); x.font = white; x.fill = head; x.alignment = Alignment(horizontal="right" if c > 1 else "left")
    for k, (lab, cond) in enumerate(rows, r + 1):
        s.cell(k, 1, lab); s.cell(k, 2, f"=COUNTIFS({cond})"); s.cell(k, 3, f"=COUNTIFS({cond},Bowler_years!$I$2:$I${n},\">=\"&$B$5)"); s.cell(k, 4, f'=IF(B{k}=0,"",C{k}/B{k})').number_format = "0%"
rng = lambda c: f"Bowler_years!${c}$2:${c}${n}"
block(7, "Age", [("Under 23", f'{rng("E")},"<23"'), ("23 to 24", f'{rng("E")},">=23",{rng("E")},"<25"'), ("25 to 29", f'{rng("E")},">=25",{rng("E")},"<30"'), ("30 and over", f'{rng("E")},">=30"'), ("All, including unknown age", f'{rng("D")},">0"')])
block(14, "Country", [(c, f'{rng("C")},A{15 + i}') for i, c in enumerate(y.country.value_counts().index[:8])])
for row in s.iter_rows(min_row=5):
    for c in row:
        if c.font.name != "Arial": c.font = base
for a, x in zip("ABCDEF", [34, 15, 20, 12, 14, 14]): s.column_dimensions[a].width = x
s["A24"] = "Country is the bowler's country in cricketdata. Most England rows are county bowlers. Do not compare countries without checking which competitions they play in."
s.merge_cells("A24:F24"); s["A24"].alignment = Alignment(wrap_text=True, vertical="top"); s["A24"].font = base; s.row_dimensions[24].height = 30

sheet("Bowler_years", ["bowler_id", "name", "country", "year", "age", "long_matches", "week_start", "week_end", "peak_7day_balls", "certain_balls"],
      [(r.id, r["name"], r.country, r.year, None if pd.isna(r.age) else r.age, r.matches, pd.Timestamp(r.end) - pd.Timedelta(days=6), pd.Timestamp(r.end), r.balls, r.certain) for _, r in y.iterrows()],
      [12, 26, 16, 8, 8, 13, 13, 13, 16, 14], fmt={5: "0.0", 7: "dd mmm yyyy", 8: "dd mmm yyyy"})
ln = {"short": "Up to 80 overs", "normal": "80 to 120 overs", "long": "Over 120 overs"}
sheet("Overs_to_expect", ["match", "bowling_innings", "opposition_bats", "low_overs", "middle_overs", "high_overs", "innings_counted"],
      [("Test" if k.split("-")[0] == "Test" else "Other first-class", int(k.split("-")[1]), ln[k.split("-")[2]], *S["plan"][k]) for m in ("Test", "MDM") for i in "12" for q in ln for k in [f"{m}-{i}-{q}"]],
      [18, 16, 18, 12, 14, 12, 16], fmt={4: "0", 5: "0", 6: "0", 7: "#,##0"})
sheet("Trend", ["competition", "year", "share_heavy", "bowlers"], [(c, a, v / 100, b) for c, z in S["trend"].items() for a, v, b in z], [22, 8, 13, 10], fmt={3: "0%"})
sheet("Test_teams", ["team", "share_heavy", "playing_years"], [(t, v / 100, k) for t, v, k in S["teams"]], [18, 13, 14], fmt={2: "0%"})
sheet("Spell_length", ["spell_overs", "share_of_spells"], [("10 or more" if k == 10 else k, v / 100) for k, v in S["spells"]], [14, 16], fmt={2: "0.0%"})
sheet("Dictionary", ["sheet", "column", "meaning"], [
 ("Bowler_years", "bowler_id", "Cricsheet ID. Always join on this, not on the name."), ("Bowler_years", "country", "Country in cricketdata. A county bowler from England may never have played for England."),
 ("Bowler_years", "age", "Age on the last day of the heaviest week. Blank for 3 rows."), ("Bowler_years", "long_matches", "Test and other multi-day matches that year. Every row has 5 or more."),
 ("Bowler_years", "peak_7day_balls", "Most balls bowled in any 7 days that year, in all formats, with wides and no-balls. Match files do not say which day each ball was bowled, so this is an estimate."),
 ("Bowler_years", "certain_balls", "The part of that total from matches that fit wholly inside the 7 days, so the estimate cannot change it."),
 ("Overs_to_expect", "low_overs, high_overs", "10th and 90th percentile. About 8 in 10 innings fall between them."), ("Overs_to_expect", "bowling_innings", "1 is the first time the bowler's team bowls in the match, 2 is the second."),
 ("Trend", "share_heavy", "Share of bowlers with 5 or more matches in that competition who had a week of 234 or more balls in it."), ("Test_teams", "share_heavy", "The same, using Test balls only. Teams with fewer than 30 playing years are left out."),
 ("Spell_length", "share_of_spells", "Share of 36,354 fast-bowler spells in men's Tests."),
 ("All", "Sources", "Matches to 21 December 2026: Cricsheet, cricsheet.org (Open Data Commons Attribution License). Birth dates and styles: cricketdata, github.com/robjhyndman/cricketdata (GPL-3). The 234 level: English county fast bowler study, pmc.ncbi.nlm.nih.gov/articles/PMC6540320."),
], [18, 24, 95])
for w in wb: w.page_setup.orientation = "landscape"; w.page_setup.fitToWidth = 1; w.page_setup.fitToHeight = 0; w.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True); w.print_title_rows = "1:1" if w.title != "Summary" else None
wb.save(H / "fit_for_fast_data.xlsx"); print("saved", len(y), "bowler-years")
