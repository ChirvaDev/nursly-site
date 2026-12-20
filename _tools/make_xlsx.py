"""Excel version of the nurse shift schedule template -> assets/downloads/.

    pip install XlsxWriter && python3 _tools/make_xlsx.py

Pay math is the same as /nurse-overtime-calculator and the app: differentials are a % of base,
the holiday multiplier applies to the stacked rate, weekly overtime is paid on the full rate,
PTO is paid at base and never counts toward overtime.
"""
import datetime, pathlib, site, sys
sys.path.append(site.getusersitepackages())
import xlsxwriter

ROOT = pathlib.Path(__file__).resolve().parent.parent
YEAR = 2027


def build(path, days=366, shifts=None):
    """shifts: {row index from 0: (code, holiday, other hours)}, only used by the test."""
    wb = xlsxwriter.Workbook(str(path))
    wb.set_properties({"title": f"{YEAR} Nurse Shift Schedule", "author": "Nursly · nursly.app"})
    F = lambda **k: wb.add_format({"font_name": "Arial", "font_size": 11, "font_color": "#14151A", "valign": "vcenter", **k})
    h1, sub = F(bold=True, font_size=20), F(font_color="#6B6F84")
    head = F(bold=True, font_color="#FFFFFF", bg_color="#14151A", align="center", text_wrap=True)
    sec = F(bold=True, font_color="#5468EE", font_size=12)
    box = dict(border=1, border_color="#DDDFEA")
    lab = F(**box)
    inp = lambda **k: F(bg_color="#EEF0FF", align="center", **box, **k)
    out = lambda **k: F(align="center", **box, **k)
    link = F(font_color="#5468EE", underline=1)
    money, hrs, pct, tm = '#,##0.00', '0.##', '0%', 'h:mm AM/PM'

    s = wb.add_worksheet("Settings"); w = wb.add_worksheet("Shifts"); m = wb.add_worksheet("Months")
    for sh in (s, w, m):
        sh.hide_gridlines(2)

    # --- Settings
    s.set_column("A:A", 34); s.set_column("B:E", 15); s.set_column("F:F", 46)
    s.set_row(0, 34)
    s.write("A1", "Nurse shift schedule", h1)
    s.write("A2", "1. Change the purple cells here.  2. Type shift codes on the Shifts sheet.  3. See totals on the Months sheet.", sub)
    s.write("A4", "Your pay", sec)
    rows = [("First day of the schedule", datetime.date(YEAR, 1, 1), "mmm d, yyyy", "Start on the first day of a pay week for exact overtime"),
            ("Base hourly rate", 40, money, "Any currency"),
            ("Night differential", .15, pct, "Percent of base. $6 on a $40 base is 15%"),
            ("Evening differential", 0, pct, "Applies to the whole E shift"),
            ("Weekend differential", 0, pct, "Shifts that start on Saturday or Sunday"),
            ("Holiday multiplier", 1.5, "0.0#", "1.5 = time and a half"),
            ("Overtime after (hours a week)", 40, "0.#", "Weekly overtime only, not daily or 8 and 80"),
            ("Overtime multiplier", 1.5, "0.0#", ""),
            ("Week starts on", "Sunday", "@", "Sunday or Monday, as on your pay stub")]
    for i, (a, v, nf, note) in enumerate(rows):
        r = 4 + i
        s.write(r, 0, a, lab)
        (s.write_datetime if isinstance(v, datetime.date) else s.write)(r, 1, v, inp(num_format=nf))
        s.write(r, 2, note, sub)
    s.data_validation("B13", {"validate": "list", "source": ["Sunday", "Monday"]})
    s.write("A15", "Your shifts", sec)
    for c, t in enumerate(["Shift", "Code", "Start", "End", "Unpaid break (min)", "Paid hours"]):
        s.write(15, c, t, head)
    t = datetime.time
    types = [("Day", "D", t(7), t(19, 30), 30), ("Night", "N", t(19), t(7, 30), 30), ("Evening", "E", t(15), t(23, 30), 30),
             ("Paid time off", "PTO", t(7), t(19), 0), ("On-call", "OC", None, None, 0), ("Off", "O", None, None, 0)]
    for i, (n, c, a, b, br) in enumerate(types):
        r = 16 + i
        s.write(r, 0, n, lab); s.write(r, 1, c, out(bold=True))
        for col, v in ((2, a), (3, b)):
            s.write_datetime(r, col, v, inp(num_format=tm)) if v else s.write_blank(r, col, None, inp(num_format=tm))
        s.write(r, 4, br, inp())
        x = r + 1
        hours = 0 if a is None else ((b.hour * 60 + b.minute - a.hour * 60 - a.minute) % 1440 - br) / 60
        s.write_formula(r, 5, f'=IF(OR(C{x}="",D{x}=""),0,ROUND(MAX(0,MOD(D{x}-C{x},1)*24-E{x}/60),2))', out(num_format=hrs), hours)
    s.write("A24", "Estimated gross pay before tax. Not payroll or legal advice.", sub)
    s.write_url("A25", "https://nursly.app/nurse-shift-schedule-template", link, "nursly.app: printable version and pay calculator")

    # --- Shifts
    cols = [("Date", 14), ("Day", 8), ("Shift", 9), ("Holiday?", 10), ("Other hours", 12), ("Paid hours", 11), ("Week of", 13),
            ("Overtime hours", 11), ("Pay", 13), ("Notes", 30)]
    w.set_row(0, 34)
    for c, (n, wd) in enumerate(cols):
        w.set_column(c, c, wd); w.write(0, c, n, head)
    w.freeze_panes(1, 1)
    f = dict(d=out(num_format="mmm d, yyyy"), dd=out(num_format="ddd"), c=inp(bold=True), i=inp(), h=inp(num_format=hrs),
             o=out(num_format=hrs), m=out(num_format=money), n=F(bg_color="#EEF0FF", **box))
    last = days + 1
    S = "Settings!"
    for k in range(days):
        r, x = k + 1, k + 2
        date = datetime.date(YEAR, 1, 1) + datetime.timedelta(k)
        w.write_formula(r, 0, f"={S}$B$5" if k == 0 else f"=A{x-1}+1", f["d"], (date - datetime.date(1899, 12, 30)).days)
        w.write_formula(r, 1, f"=A{x}", f["dd"], (date - datetime.date(1899, 12, 30)).days)
        code, hol, other = (shifts or {}).get(k, ("", "", ""))
        for c, v, fm in ((2, code, "c"), (3, hol, "i"), (4, other, "h")):
            w.write(r, c, v, f[fm]) if v != "" else w.write_blank(r, c, None, f[fm])
        w.write_formula(r, 5, f'=IF(C{x}="","",IF(E{x}<>"",E{x},IFERROR(INDEX({S}$F$17:$F$22,MATCH(C{x},{S}$B$17:$B$22,0)),0)))', f["o"], "")
        w.write_formula(r, 6, f'=A{x}-WEEKDAY(A{x},IF({S}$B$13="Monday",2,1))+1', f["d"], (date - datetime.date(1899, 12, 30)).days - (date.weekday() + 1) % 7)
        # Hours past the weekly limit: everything worked this week up to today, minus what was already overtime.
        a = max(2, x - 6)
        upto = f'(SUMIFS(F${a}:F{x},G${a}:G{x},G{x})-SUMIFS(F${a}:F{x},G${a}:G{x},G{x},C${a}:C{x},"PTO"))'.replace("$", "")
        w.write_formula(r, 7, f'=IF(OR(C{x}="",C{x}="PTO"),"",MAX(0,MIN(F{x},{upto}-{S}$B$11)))', f["o"], "")
        rate = (f'{S}$B$6*(1+IF(C{x}="N",{S}$B$7,0)+IF(C{x}="E",{S}$B$8,0)+IF(WEEKDAY(A{x},2)>5,{S}$B$9,0))'
                f'*IF(D{x}="Y",{S}$B$10,1)')
        w.write_formula(r, 8, f'=IF(C{x}="","",IF(C{x}="PTO",F{x}*{S}$B$6,{rate}*(F{x}+H{x}*({S}$B$12-1))))', f["m"], "")
        w.write_blank(r, 9, None, f["n"])
    w.data_validation(1, 2, days, 2, {"validate": "list", "source": f"={S}$B$17:$B$22", "error_message": "Use D, N, E, PTO, OC or O."})
    w.data_validation(1, 3, days, 3, {"validate": "list", "source": ["Y"]})
    for code, bg, fg in (("D", "#FFF1CF", "#7A5200"), ("N", "#DDE2FF", "#3445B8"), ("E", "#FFE3D6", "#8A3D17"), ("PTO", "#DDF6E3", "#1C6B33")):
        w.conditional_format(1, 2, days, 2, {"type": "cell", "criteria": "==", "value": f'"{code}"', "format": wb.add_format({"bg_color": bg, "font_color": fg})})
    w.conditional_format(1, 0, days, 1, {"type": "formula", "criteria": "=WEEKDAY($A2,2)>5", "format": wb.add_format({"bg_color": "#F3F4FB"})})
    w.conditional_format(1, 7, days, 7, {"type": "formula", "criteria": '=AND(ISNUMBER($H2),$H2>0)', "format": wb.add_format({"bold": True, "font_color": "#5468EE"})})
    w.repeat_rows(0); w.fit_to_pages(1, 0); w.set_footer("&L&8nursly.app&R&8&P")

    # --- Months
    heads = ["Month", "Shifts", "Paid hours", "Night shifts", "Weekend shifts", "Overtime hours", "Holiday hours", "Estimated pay"]
    m.set_column("A:A", 18); m.set_column("B:H", 13); m.set_row(0, 34)
    for c, n in enumerate(heads):
        m.write(0, c, n, head)
    R = lambda col: f"Shifts!${col}$2:${col}${last}"
    for i in range(12):
        r, x = i + 1, i + 2
        d = datetime.date(YEAR, i + 1, 1)
        m.write_formula(r, 0, f"=DATE(YEAR({S}$B$5),MONTH({S}$B$5)+{i},1)", out(num_format="mmmm yyyy"), (d - datetime.date(1899, 12, 30)).days)
        span = f'{R("A")},">="&A{x},{R("A")},"<"&EDATE(A{x},1)'
        work = "+".join(f'COUNTIFS({span},{R("C")},"{c}")' for c in "DNE")
        m.write_formula(r, 1, "=" + work, out(), 0)
        m.write_formula(r, 2, f'=SUMIFS({R("F")},{span})', out(num_format=hrs), 0)
        m.write_formula(r, 3, f'=COUNTIFS({span},{R("C")},"N")', out(), 0)
        m.write_formula(r, 4, f'=SUMPRODUCT(({R("A")}>=A{x})*({R("A")}<EDATE(A{x},1))*(WEEKDAY({R("A")},2)>5)*(({R("C")}="D")+({R("C")}="N")+({R("C")}="E")))', out(), 0)
        m.write_formula(r, 5, f'=SUMIFS({R("H")},{span})', out(num_format=hrs), 0)
        m.write_formula(r, 6, f'=SUMIFS({R("F")},{span},{R("D")},"Y")', out(num_format=hrs), 0)
        m.write_formula(r, 7, f'=SUMIFS({R("I")},{span})', out(num_format=money), 0)
    tot = lambda **k: F(bold=True, bg_color="#EEF0FF", align="center", **box, **k)
    m.write(13, 0, "Total", tot())
    for c in range(1, 8):
        L = "ABCDEFGH"[c]
        m.write_formula(13, c, f"=SUM({L}2:{L}13)", tot(num_format=money if c == 7 else hrs), 0)
    s.activate()
    wb.close()


if __name__ == "__main__":
    out_path = ROOT / "assets" / "downloads" / f"nurse-shift-schedule-template-{YEAR}.xlsx"
    build(out_path)
    print(out_path.relative_to(ROOT), f"{out_path.stat().st_size // 1024} KB")
