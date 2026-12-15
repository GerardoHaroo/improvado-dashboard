"""Writes the PBIR report (one page, every visual) of the Improvado Executive Summary recreation."""
import hashlib
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).parent
REP = ROOT / "pbip" / "Improvado_Dashboard.Report"
DEF = REP / "definition"
PAGE_ID = "e115a9ffef46e8bf9340"
PAGE = DEF / "pages" / PAGE_ID
VIS_SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.15.0/schema.json"
T = "Marketing"

NAV, NAV2, NAV3, ACCENT = "#28224F", "#352E63", "#3E3770", "#E5408A"
PURPLE, INK, MUTED = "#7C3FD6", "#2B2B3A", "#6F6D80"
CH_COLORS = {"Programmatic": "#7C3FD6", "Paid Search": "#E86AA6", "Paid Social": "#74C3EF", "Organic": "#F07A2A"}


# ---------------- expression helpers ----------------
def L(v):
    if isinstance(v, bool):
        s = "true" if v else "false"
    elif isinstance(v, int):
        s = f"{v}L"
    elif isinstance(v, float):
        s = f"{v}D"
    else:
        s = "'" + str(v).replace("'", "''") + "'"
    return {"expr": {"Literal": {"Value": s}}}


def C(hexcol):
    return {"solid": {"color": L(hexcol)}}


def MC(measure):  # color driven by a measure (fx > field value)
    return {"solid": {"color": {"expr": {"Measure": {"Expression": {"SourceRef": {"Entity": T}}, "Property": measure}}}}}


def col(entity, prop):
    return {"Column": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}}


def mea(prop):
    return {"Measure": {"Expression": {"SourceRef": {"Entity": T}}, "Property": prop}}


def proj(field, display=None, active=None):
    kind = "Column" if "Column" in field else "Measure"
    ent = field[kind]["Expression"]["SourceRef"]["Entity"]
    prop = field[kind]["Property"]
    p = {"field": field, "queryRef": f"{ent}.{prop}", "nativeQueryRef": prop}
    if display:
        p["displayName"] = display
    if active is not None:
        p["active"] = active
    return p


def props(**kw):
    return [{"properties": {k: (v if isinstance(v, dict) and ("expr" in v or "solid" in v) else L(v)) for k, v in kw.items()}}]


_z = [0]
visuals = []


def container(bg=None, radius=0, shadow=False, border=None, title=None, padding=None):
    o = {"title": props(show=False)}
    o["background"] = [{"properties": {"show": L(bg is not None), **({"color": C(bg), "transparency": L(0.0)} if bg else {})}}]
    o["border"] = [{"properties": {"show": L(bool(border)), **({"color": C(border)} if border else {}), "radius": L(float(radius))}}]
    if not shadow:
        o["dropShadow"] = [{"properties": {"show": L(False)}}]
    if shadow:
        o["dropShadow"] = [{"properties": {"show": L(True), "color": C("#28224F"), "transparency": L(86.0),
                                            "position": L("Outer"), "preset": L("Bottom")}}]
    if padding is not None:
        o["padding"] = [{"properties": {k: L(float(padding)) for k in ("top", "bottom", "left", "right")}}]
    o["visualHeader"] = props(show=False)
    return o


def add(key, vtype, x, y, w, h, visual_extra, cont, header=False):
    name = hashlib.md5(key.encode()).hexdigest()[:20]
    _z[0] += 1
    cobj = dict(cont)
    if header:
        cobj.pop("visualHeader", None)
    v = {"$schema": VIS_SCHEMA, "name": name,
         "position": {"x": x, "y": y, "z": _z[0] * 100, "height": h, "width": w, "tabOrder": _z[0]},
         "visual": {"visualType": vtype, **visual_extra, "visualContainerObjects": cobj, "drillFilterOtherVisuals": True}}
    visuals.append((name, v))
    return name


def text(key, x, y, w, h, paras, bg=None, radius=0, shadow=False, valign="top", padding=None, border=None):
    """paras: list of (text, size, color, bold, align) or None for spacer."""
    ps = []
    for p in paras:
        if p is None:
            ps.append({"textRuns": [{"value": ""}]})
            continue
        t, size, color, bold, align = p
        style = {"fontSize": f"{size}pt", "color": color, "fontFamily": "Segoe UI"}
        if bold:
            style["fontWeight"] = "bold"
        ps.append({"textRuns": [{"value": t, "textStyle": style}], "horizontalTextAlignment": align})
    extra = {"objects": {"general": [{"properties": {"paragraphs": ps}}]}}
    if valign != "top":
        extra["objects"]["general"][0]["properties"]["verticalAlignment"] = L(valign)  # ignored if unsupported
    return add(key, "textbox", x, y, w, h, extra, container(bg, radius, shadow, border, padding=padding))


# =====================================================================
# Sidebar
# =====================================================================
text("side_bg", 0, 0, 274, 1210, [None], bg=NAV)
text("logo_mark", 26, 30, 40, 40, [("im", 13, "#FFFFFF", True, "center")], bg="#B03BE0", radius=20, padding=4)
text("logo_word", 70, 26, 200, 50, [("improvado", 24, "#FFFFFF", False, "left")])
text("nav_title", 18, 118, 240, 36, [("Marketing Insights", 11, "#A7A3C7", False, "left")])
text("nav_group", 0, 168, 274, 182, [
    ("Cross Channel", 11, "#E8E6F7", False, "left"), None,
    ("        Executive Summary", 10.5, "#FFFFFF", True, "left"), None,
    ("        Channel Performance", 10, "#D8D5EE", False, "left"), None,
    ("        Channel Segments & Trends", 10, "#D8D5EE", False, "left")], bg=NAV2, padding=16)
text("nav_accent", 266, 204, 8, 44, [None], bg=ACCENT)
nav_items = ["Paid Ads x Google Analytics", "Paid Search", "Paid Social", "Search Engine Opt.",
             "Organic Social", "Programmatic", "eCommerce"]
paras = []
for i, n in enumerate(nav_items):
    paras.append((n, 11, "#D8D5EE", False, "left"))
    if i < len(nav_items) - 1:
        paras.append(None)
text("nav_list", 12, 392, 250, 330, paras)
text("help_box", 12, 952, 246, 236, [None, None, ("Need Help?", 13, "#FFFFFF", True, "center"), None,
                                     ("Contact Improvado", 11, "#D8D5EE", False, "center"),
                                     ("Data Source Dictionary", 11, "#D8D5EE", False, "center"),
                                     ("MCDM Dictionary", 11, "#D8D5EE", False, "center"),
                                     ("Improvado? Ask AI", 11, "#D8D5EE", False, "center")], bg=NAV3, radius=10, padding=10)
text("help_q", 109, 928, 48, 48, [("?", 16, "#FFFFFF", True, "center")], bg="#8F5BE8", radius=24, border="#FFFFFF", padding=4)

# =====================================================================
# Top filter bar (label + dropdown slicer per filter, date range slicer)
# =====================================================================
text("top_bg", 274, 0, 1726, 48, [None], bg=NAV)


def slicer(key, x, y, w, h, field, mode="Dropdown", general_filter=None):
    objs = {"data": props(mode=mode),
            "header": props(show=False),
            "items": props(fontColor=C("#FFFFFF"), background=C(NAV), textSize=10.0),
            "selection": props(selectAllCheckboxEnabled=True, singleSelect=False)}
    if mode == "Between":
        objs = {"data": [{"properties": {"startDate": {"expr": {"Literal": {"Value": "datetime'2023-01-01T00:00:00'"}}}, "mode": L(mode)}}],
                "header": props(show=False),
                "date": props(fontColor=C("#FFFFFF"), background=C(NAV), textSize=10.0),
                "slider": props(show=False)}
    if general_filter:
        objs["general"] = [{"properties": {"filter": {"filter": general_filter}}}]
    extra = {"query": {"queryState": {"Values": {"projections": [proj(field)]}}}, "objects": objs}
    return add(key, "slicer", x, y, w, h, extra, container(NAV, 10, False, "#B9B5D6"))


filters = [("Data Source", "data_source", 290), ("Channel", "channel", 620),
           ("Campaign", "campaign", 950), ("Ad Set", "ad_set", 1280)]
icons = {"Data Source": "🛢", "Channel": "📁", "Campaign": "🔎", "Ad Set": "⑂"}
for label, c, x in filters:
    text(f"flt_lbl_{c}", x, 8, 104, 32, [(f"{icons[label]} {label}", 10, "#D5D2EA", False, "left")], padding=6)
    slicer(f"flt_{c}", x + 104, 7, 186, 34, col(T, c))

date_filter = {
    "Version": 2,
    "From": [{"Name": "d", "Entity": "Date", "Type": 0}],
    "Where": [{"Condition": {"Comparison": {"ComparisonKind": 2,
                                            "Left": {"Column": {"Expression": {"SourceRef": {"Source": "d"}}, "Property": "Date"}},
                                            "Right": {"Literal": {"Value": "datetime'2023-01-01T00:00:00'"}}}}}]}
text("flt_lbl_date", 1590, 8, 36, 32, [("📅", 11, "#D5D2EA", False, "left")], padding=6)
slicer("flt_date", 1626, 3, 364, 42, col("Date", "Date"), mode="Between", general_filter=date_filter)

# =====================================================================
# KPI cards
# =====================================================================
KPIS = [  # title, value measure, numeric?, delta label, delta color, sparkline measure
    ("Spend", "Spend KPI", False, "Spend Δ Label", "Spend Δ Color", "Spend"),
    ("CPM", "CPM", True, "CPM Δ Label", "CPM Δ Color", "CPM"),
    ("CTR", "CTR", True, "CTR Δ Label", "CTR Δ Color", "CTR"),
    ("CPC", "CPC", True, "CPC Δ Label", "CPC Δ Color", "CPC"),
    ("Video Views", "Video Views KPI", False, "Video Views Δ Label", "Video Views Δ Color", "Video Views"),
    ("Impressions", "Impressions KPI", False, "Impressions Δ Label", "Impressions Δ Color", "Impressions"),
    ("Conversions", "Conversions KPI", False, "Conversions Δ Label", "Conversions Δ Color", "Conversions"),
    ("Conversion Rate", "Conversion Rate", True, "Conversion Rate Δ Label", "Conversion Rate Δ Color", "Conversion Rate"),
]
XS, YS, KW, KH = [303, 571, 835, 1099], [66, 322], 224, 233


def card(key, x, y, w, h, measure, size, color=None, color_measure=None, numeric=False):
    labels = {"fontSize": L(float(size)), "fontFamily": L("'Segoe UI'"),
              "color": MC(color_measure) if color_measure else C(color or "#1F1F2B")}
    if numeric:
        labels["labelDisplayUnits"] = L(1.0)
        labels["labelPrecision"] = L(2)
    extra = {"query": {"queryState": {"Values": {"projections": [proj(mea(measure))]}}},
             "objects": {"labels": [{"properties": labels}], "categoryLabels": props(show=False)}}
    return add(key, "card", x, y, w, h, extra, container(padding=0))


def sparkline(key, x, y, w, h, measure, color="#8A4FE0"):
    extra = {"query": {"queryState": {
        "Category": {"projections": [proj(col("Date", "Date"))]},
        "Y": {"projections": [proj(mea(measure))]}},
        "sortDefinition": {"sort": [{"field": col("Date", "Date"), "direction": "Ascending"}], "isDefaultSort": True}},
        "objects": {"categoryAxis": props(show=False, gridlineShow=False),
                    "valueAxis": props(show=False, gridlineShow=False),
                    "legend": props(show=False),
                    "dataPoint": [{"properties": {"fill": C(color)}}],
                    "lineStyles": props(strokeWidth=2.0, lineChartType="linear", showMarker=False)}}
    return add(key, "lineChart", x, y, w, h, extra, container(padding=0))


for i, (title, vm, numeric, dl, dc, sm) in enumerate(KPIS):
    x, y = XS[i % 4], YS[i // 4]
    k = title.replace(" ", "_").lower()
    text(f"kpi_bg_{k}", x, y, KW, KH, [(title, 14, "#4B4A5C", False, "center")], bg="#FFFFFF", radius=12, shadow=True, padding=14)
    card(f"kpi_val_{k}", x + 6, y + 44, KW - 12, 58, vm, 27, numeric=numeric)
    card(f"kpi_dlt_{k}", x + 6, y + 100, KW - 12, 34, dl, 12, color_measure=dc)
    sparkline(f"kpi_spk_{k}", x + 14, y + 132, KW - 28, 94, sm)

# =====================================================================
# Trend chart: spend by channel over time (drillable Month > Week > Day)
# =====================================================================
text("chart_bg", 303, 578, 1021, 612, [None], bg="#FFFFFF", radius=12, shadow=True)
dp = [{"properties": {"fill": C("#8A4FE0")}}]
for ch, colr in CH_COLORS.items():
    dp.append({"properties": {"fill": C(colr)}, "selector": {"data": [{"scopeId": {"Comparison": {
        "ComparisonKind": 0, "Left": col(T, "channel"), "Right": {"Literal": {"Value": f"'{ch}'"}}}}}]}})
trend = {"query": {"queryState": {
    "Category": {"projections": [proj(col("Date", "Month Year"), active=True), proj(col("Date", "Week Start")), proj(col("Date", "Date"))]},
    "Series": {"projections": [proj(col(T, "channel"))]},
    "Y": {"projections": [proj(mea("Spend"))]}},
    "sortDefinition": {"sort": [{"field": col("Date", "Month Year"), "direction": "Ascending"}], "isDefaultSort": True}},
    "objects": {"legend": props(show=True, position="Top", showTitle=False, fontSize=11.0),
                "categoryAxis": props(showAxisTitle=False, gridlineShow=True, fontSize=11.0, labelColor=C("#333333")),
                "valueAxis": props(showAxisTitle=False, gridlineShow=True, fontSize=11.0, labelColor=C("#333333")),
                "dataPoint": dp,
                "lineStyles": props(strokeWidth=2.0, lineChartType="linear", showMarker=False)}}
add("trend", "lineChart", 315, 600, 997, 580, trend, container(padding=6), header=True)


# =====================================================================
# Tables
# =====================================================================
def grad(measure, lo, hi):
    return {"solid": {"color": {"expr": {"FillRule": {
        "Input": mea(measure),
        "FillRule": {"linearGradient2": {
            "min": {"color": {"Literal": {"Value": f"'{lo}'"}}},
            "max": {"color": {"Literal": {"Value": f"'{hi}'"}}},
            "nullColoringStrategy": {"strategy": {"Literal": {"Value": "'asZero'"}}}}}}}}}}


def sel(measure):
    return {"data": [{"dataViewWildcard": {"matchingOption": 1}}], "metadata": f"{T}.{measure}"}


def table(key, x, y, w, h, dim, dim_label, title, glyph):
    text(f"{key}_bg", x, y, w, h, [None], bg="#FFFFFF", radius=12, shadow=True)
    text(f"{key}_icon", x + 20, y + 14, 38, 38, [(glyph, 13, "#FFFFFF", False, "center")], bg=PURPLE, radius=19, padding=3)
    text(f"{key}_title", x + 64, y + 12, w - 90, 44, [(title, 16, INK, False, "left")], padding=4)
    extra = {"query": {"queryState": {"Values": {"projections": [
        proj(col(T, dim), dim_label), proj(mea("Impressions (M)"), "Impressions"), proj(mea("Impressions % Δ"), "% Δ"),
        proj(mea("CTR")), proj(mea("CTR % Δ"), "% Δ ")]}},
        "sortDefinition": {"sort": [{"field": mea("Impressions (M)"), "direction": "Descending"}], "isDefaultSort": True}},
        "objects": {
            "grid": props(gridVertical=False, gridHorizontal=True, gridHorizontalColor=C("#ECECF2"), rowPadding=7.0, textSize=11.5,
                          outlineColor=C("#FFFFFF")),
            "columnHeaders": props(fontColor=C(MUTED), backColor=C("#FFFFFF"), outline="None", fontSize=12.0, wordWrap=False),
            "values": [{"properties": {"fontColorPrimary": C(INK), "backColorPrimary": C("#FFFFFF"),
                                       "fontColorSecondary": C(INK), "backColorSecondary": C("#FFFFFF"),
                                       "outline": L("None"), "fontSize": L(12.0), "wordWrap": L(False)}},
                       {"properties": {"backColor": grad("Impressions (M)", "#F1E9FD", "#D3BFF7")}, "selector": sel("Impressions (M)")},
                       {"properties": {"backColor": grad("CTR", "#F1E9FD", "#C9AEF5")}, "selector": sel("CTR")},
                       {"properties": {"fontColor": MC("Impr Δ Color")}, "selector": sel("Impressions % Δ")},
                       {"properties": {"fontColor": MC("CTR Δ Pct Color")}, "selector": sel("CTR % Δ")}],
            "total": props(totals=False)}}
    widths = {f"{T}.{dim}": 246.0, f"{T}.Impressions (M)": 100.0, f"{T}.Impressions % Δ": 88.0, f"{T}.CTR": 80.0, f"{T}.CTR % Δ": 86.0}
    extra["objects"]["columnWidth"] = [{"properties": {"value": L(v)}, "selector": {"metadata": k}} for k, v in widths.items()]
    add(key, "tableEx", x + 6, y + 60, w - 12, h - 66, extra, container(padding=2))


table("tbl_channel", 1351, 66, 630, 312, "channel", "Channel", "Channel Performance", "◎")
table("tbl_source", 1351, 398, 630, 400, "data_source", "Source", "Data Source Performance", "◔")
table("tbl_campaign", 1351, 818, 630, 374, "campaign", "Campaign", "Campaign Performance", "▰")

# =====================================================================
# Write files
# =====================================================================
if (PAGE / "visuals").exists():
    shutil.rmtree(PAGE / "visuals")
for name, v in visuals:
    d = PAGE / "visuals" / name
    d.mkdir(parents=True)
    (d / "visual.json").write_text(json.dumps(v, indent=2, ensure_ascii=False), encoding="utf-8")

page = json.loads((PAGE / "page.json").read_text(encoding="utf-8"))
page.update({"displayName": "Executive Summary", "displayOption": "FitToPage", "height": 1210, "width": 2000,
             "objects": {"background": [{"properties": {"color": C("#EEEDF3"), "transparency": L(0.0)}}],
                         "outspace": [{"properties": {"color": C(NAV), "transparency": L(0.0)}}]}})
(PAGE / "page.json").write_text(json.dumps(page, indent=2), encoding="utf-8")

# custom theme (colors + fonts only; container styling is set per visual above)
theme = {"name": "Improvado Executive Summary",
         "dataColors": ["#7C3FD6", "#E86AA6", "#74C3EF", "#F07A2A", "#2F9D55", "#E5484D", "#8A4FE0", "#B9B5D6"],
         "background": "#FFFFFF", "foreground": INK, "tableAccent": PURPLE,
         "good": "#2F9D55", "bad": "#E5484D", "neutral": MUTED}
res = REP / "StaticResources" / "RegisteredResources"
res.mkdir(parents=True, exist_ok=True)
(res / "ImprovadoTheme.json").write_text(json.dumps(theme, indent=2), encoding="utf-8")
rep = json.loads((DEF / "report.json").read_text(encoding="utf-8"))
ver = rep["themeCollection"]["baseTheme"]["reportVersionAtImport"]
rep["themeCollection"]["customTheme"] = {"name": "ImprovadoTheme.json", "reportVersionAtImport": ver, "type": "RegisteredResources"}
rep["resourcePackages"] = [p for p in rep["resourcePackages"] if p["name"] != "RegisteredResources"] + [
    {"name": "RegisteredResources", "type": "RegisteredResources",
     "items": [{"name": "ImprovadoTheme.json", "path": "ImprovadoTheme.json", "type": "CustomTheme"}]}]
rep.setdefault("settings", {})["useStylableVisualContainerHeader"] = False
(DEF / "report.json").write_text(json.dumps(rep, indent=2), encoding="utf-8")
print(f"{len(visuals)} visuals written")
