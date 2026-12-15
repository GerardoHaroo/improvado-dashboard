"""Writes the TMDL semantic model (Marketing fact + Date table + measures) into the PBIP project."""
import uuid
from pathlib import Path

ROOT = Path(__file__).parent
SM = ROOT / "pbip" / "Improvado_Dashboard.SemanticModel" / "definition"
CSV = (ROOT.parent / "data" / "marketing_daily.csv").resolve()


def measure(name, expr, fmt=None, folder=None, hidden=False):
    q = f"'{name}'" if not name.replace("_", "").isalnum() else name
    lines = expr.strip("\n").splitlines()
    if len(lines) == 1:
        out = f"\tmeasure {q} = {lines[0].strip()}\n"
    else:
        out = f"\tmeasure {q} =\n" + "".join(f"\t\t\t{l}\n" for l in lines)
    if fmt:
        out += f"\t\tformatString: {fmt}\n"
    if folder:
        out += f"\t\tdisplayFolder: {folder}\n"
    if hidden:
        out += "\t\tisHidden\n"
    return out + "\n"


def pp(base):
    return f"""
VAR _min = MIN ( 'Date'[Date] )
VAR _days = DATEDIFF ( _min, MAX ( 'Date'[Date] ), DAY ) + 1
RETURN
    IF ( [PP Has Data],
        CALCULATE ( [{base}],
            FILTER ( ALL ( 'Date' ), 'Date'[Date] >= _min - _days && 'Date'[Date] <= _min - 1 ) ) )
"""


def label(m, scale_expr, fmt, suffix=""):
    return f"""
VAR d = [{m}] - [{m} PP]
RETURN IF ( ISBLANK ( [{m} PP] ), "–",
    IF ( d >= 0, "▲ ", "▼ " ) & FORMAT ( {scale_expr}, "{fmt}" ) & "{suffix}" )
"""


M = ""
M += measure("Spend", "SUM ( Marketing[spend_raw] )", r'\$#,0.00', "Base")
M += measure("Impressions", "SUM ( Marketing[impressions_raw] )", "#,0", "Base")
M += measure("Clicks", "SUM ( Marketing[clicks_raw] )", "#,0", "Base")
M += measure("Conversions", "SUM ( Marketing[conversions_raw] )", "#,0", "Base")
M += measure("Video Views", "SUM ( Marketing[video_views_raw] )", "#,0", "Base")
M += measure("CTR", "DIVIDE ( [Clicks], [Impressions] )", "0.00%", "Base")
M += measure("Impressions (M)", "DIVIDE ( [Impressions], 1000000 )", '#,0.0"M"', "Base")
M += measure("CPM", "DIVIDE ( [Spend], [Impressions] ) * 1000", r'\$#,0.00', "Base")
M += measure("CPC", "DIVIDE ( [Spend], [Clicks] )", r'\$#,0.00', "Base")
M += measure("Conversion Rate", "DIVIDE ( [Conversions], [Clicks] )", "0.00%", "Base")
M += measure("CPA", "DIVIDE ( [Spend], [Conversions] )", r'\$#,0.00', "Base")
# KPI display values (short units like the original cards)
M += measure("Spend KPI", 'FORMAT ( [Spend] / 1000000, "$#,0.00" ) & "M"', None, "KPI")
M += measure("Impressions KPI", 'FORMAT ( [Impressions] / 1000000, "#,0.00" ) & "M"', None, "KPI")
M += measure("Video Views KPI", 'FORMAT ( [Video Views] / 1000000, "#,0.00" ) & "M"', None, "KPI")
M += measure("Conversions KPI", 'FORMAT ( [Conversions] / 1000, "#,0.0" ) & "K"', None, "KPI")

M += measure("PP Has Data", """
VAR _min = MIN ( 'Date'[Date] )
VAR _days = DATEDIFF ( _min, MAX ( 'Date'[Date] ), DAY ) + 1
RETURN _min - _days >= DATE ( 2022, 1, 1 )
""", None, "Previous period", hidden=True)
for b in ["Spend", "Impressions", "Clicks", "Conversions", "Video Views"]:
    M += measure(f"{b} PP", pp(b), "#,0", "Previous period")
M += measure("CTR PP", "DIVIDE ( [Clicks PP], [Impressions PP] )", "0.00%", "Previous period")
M += measure("CPM PP", "DIVIDE ( [Spend PP], [Impressions PP] ) * 1000", r'\$#,0.00', "Previous period")
M += measure("CPC PP", "DIVIDE ( [Spend PP], [Clicks PP] )", r'\$#,0.00', "Previous period")
M += measure("Conversion Rate PP", "DIVIDE ( [Conversions PP], [Clicks PP] )", "0.00%", "Previous period")

DFMT = '0.0%  ▲;-0.0%  ▼;0.0%'
M += measure("Impressions % Δ", """
VAR p = [Impressions PP]
RETURN IF ( NOT ISBLANK ( p ) && p <> 0, DIVIDE ( [Impressions] - p, p ) )
""", DFMT, "Deltas")
M += measure("CTR % Δ", """
VAR p = [CTR PP]
RETURN IF ( NOT ISBLANK ( p ) && p <> 0, DIVIDE ( [CTR] - p, p ) )
""", DFMT, "Deltas")

M += measure("Spend Δ Label", """
VAR d = [Spend] - [Spend PP]
RETURN IF ( ISBLANK ( [Spend PP] ), "–",
    IF ( d >= 0, "▲ ", "▼ " )
        & IF ( ABS ( d ) >= 1000000, FORMAT ( ABS ( d ) / 1000000, "$#,0.00" ) & "M", FORMAT ( ABS ( d ) / 1000, "$#,0.00" ) & "K" ) )
""", None, "Deltas")
M += measure("CPM Δ Label", label("CPM", "ABS ( d )", "$#,0.00"), None, "Deltas")
M += measure("CTR Δ Label", label("CTR", "ABS ( d )", "0.00%"), None, "Deltas")
M += measure("CPC Δ Label", label("CPC", "ABS ( d )", "$#,0.00"), None, "Deltas")
M += measure("Video Views Δ Label", label("Video Views", "ABS ( d ) / 1000000", "#,0.00", "M"), None, "Deltas")
M += measure("Impressions Δ Label", label("Impressions", "ABS ( d ) / 1000000", "#,0.00", "M"), None, "Deltas")
M += measure("Conversions Δ Label", label("Conversions", "ABS ( d ) / 1000", "#,0.0", "K"), None, "Deltas")
M += measure("Conversion Rate Δ Label", label("Conversion Rate", "ABS ( d )", "0.00%"), None, "Deltas")
for m, better in [("Spend", ">="), ("CTR", ">="), ("Video Views", ">="), ("Impressions", ">="),
                  ("Conversions", ">="), ("Conversion Rate", ">="), ("CPM", "<="), ("CPC", "<=")]:
    M += measure(f"{m} Δ Color", f'IF ( [{m}] {better} [{m} PP], "#2F9D55", "#E5484D" )', None, "Deltas")
M += measure("Impr Δ Color", 'IF ( [Impressions % Δ] >= 0, "#2F9D55", "#E5484D" )', None, "Deltas")
M += measure("CTR Δ Pct Color", 'IF ( [CTR % Δ] >= 0, "#2F9D55", "#E5484D" )', None, "Deltas")


def col(name, dtype, fmt=None, summ="none", src=None, extra=""):
    q = f"'{name}'" if " " in name else name
    s = f"\tcolumn {q}\n\t\tdataType: {dtype}\n"
    if fmt:
        s += f"\t\tformatString: {fmt}\n"
    s += f"\t\tsummarizeBy: {summ}\n\t\tsourceColumn: {src or name}\n{extra}\n"
    return s


csv_path = str(CSV)
marketing = "table Marketing\n\n" + M
marketing += col("date", "dateTime", "Long Date")
for c in ["channel", "data_source", "campaign", "ad_set"]:
    marketing += col(c, "string")
for c in ["impressions", "clicks", "conversions", "video_views"]:
    marketing += col(c + "_raw", "int64", "0", "sum", src=c, extra="\t\tisHidden\n")
marketing += col("spend_raw", "double", r'\$#,0.00', "sum", src="spend", extra="\t\tisHidden\n")
marketing += f"""\tpartition Marketing = m
		mode: import
		source =
				let
				    Source = Csv.Document(File.Contents("{csv_path}"), [Delimiter = ",", Columns = 10, Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
				    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
				    Typed = Table.TransformColumnTypes(Promoted, {{{{"date", type date}}, {{"channel", type text}}, {{"data_source", type text}}, {{"campaign", type text}}, {{"ad_set", type text}}, {{"impressions", Int64.Type}}, {{"clicks", Int64.Type}}, {{"spend", type number}}, {{"conversions", Int64.Type}}, {{"video_views", Int64.Type}}}}, "en-US")
				in
				    Typed

"""

date_tbl = "table Date\n\tdataCategory: Time\n\n"
date_tbl += col("Date", "dateTime", "Long Date", src="[Date]", extra="\t\tisKey\n")
date_tbl += col("Year", "int64", "0", src="[Year]")
date_tbl += col("Month Num", "int64", "0", src="[Month Num]")
date_tbl += col("Month Year", "string", src="[Month Year]", extra="\t\tsortByColumn: 'Month Index'\n")
date_tbl += col("Month Index", "int64", "0", src="[Month Index]", extra="\t\tisHidden\n")
date_tbl += col("Week Start", "dateTime", "Short Date", src="[Week Start]")
date_tbl += col("Quarter", "string", src="[Quarter]")
date_tbl += """\tpartition Date = calculated
		mode: import
		source =
				ADDCOLUMNS (
				    CALENDAR ( DATE ( 2022, 1, 1 ), DATE ( 2023, 12, 31 ) ),
				    "Year", YEAR ( [Date] ),
				    "Month Num", MONTH ( [Date] ),
				    "Month Year", FORMAT ( [Date], "mmm yyyy" ),
				    "Month Index", YEAR ( [Date] ) * 12 + MONTH ( [Date] ),
				    "Week Start", [Date] - WEEKDAY ( [Date], 3 ),
				    "Quarter", "Q" & QUARTER ( [Date] ) & " " & YEAR ( [Date] )
				)

"""

(SM / "tables").mkdir(exist_ok=True)
(SM / "tables" / "Marketing.tmdl").write_text(marketing, encoding="utf-8")
(SM / "tables" / "Date.tmdl").write_text(date_tbl, encoding="utf-8")
(SM / "relationships.tmdl").write_text(
    "relationship 6f1c2a4e-9b3d-4e1a-8c55-2d7f0a9b1e01\n\tfromColumn: Marketing.date\n\ttoColumn: Date.Date\n\n",
    encoding="utf-8")

model = (SM / "model.tmdl").read_text(encoding="utf-8")
if "ref table Marketing" not in model:
    model = model.rstrip("\n") + "\n\nref table Marketing\nref table Date\n"
    (SM / "model.tmdl").write_text(model, encoding="utf-8")
print("model written")
