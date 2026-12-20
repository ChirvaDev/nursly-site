"""Excel overtime tracker -> assets/downloads/nurse-overtime-tracker.xlsx

    pip install XlsxWriter && python3 _tools/make_overtime_xlsx.py

Weekly overtime the way US federal law counts it: hours past the limit in a fixed 7-day week, paid on the week's
regular rate (base + differentials, averaged over the hours). "Half" is the premium part that the
"no tax on overtime" deduction looks at: overtime hours x regular rate x 0.5, also when overtime pays double.
"""
import datetime, pathlib, site, sys
sys.path.append(site.getusersitepackages())
import xlsxwriter

ROOT = pathlib.Path(__file__).resolve().parent.parent
START = datetime.date(2026, 12, 27)  # Sunday of the week that contains January 1, 2027
ROWS, WEEKS = 300, 53
serial = lambda d: (d - datetime.date(1899, 12, 30)).days


def build(path, shifts=()):
    """shifts: [(date, start, end, break, typed hours, extra per hour)], only used by the test."""
    wb = xlsxwriter.Workbook(str(path))
    wb.set_properties({"title": "Nurse Overtime Tracker", "author": "Nursly · nursly.app"})
    F = lambda **k: wb.add_format({"font_name": "Arial", "font_size": 11, "font_color": "#14151A", "valign": "vcenter", **k})
    box = dict(border=1, border_color="#DDDFEA")
    h1, sub, sec = F(bold=True, font_size=20), F(font_color="#6B6F84"), F(bold=True, font_color="#5468EE", font_size=12)
    head = F(bold=True, font_color="#FFFFFF", bg_color="#14151A", align="center", text_wrap=True)
    lab, link = F(**box), F(font_color="#5468EE", underline=1)
    inp = lambda **k: F(bg_color="#EEF0FF", align="center", **box, **k)
    out = lambda **k: F(align="center", **box, **k)
    tot = lambda **k: F(bold=True, bg_color="#EEF0FF", align="center", **box, **k)
    money, hrs, day, tm = '#,##0.00', '0.##', 'mmm d, yyyy', 'h:mm AM/PM'
    s, w, k = wb.add_worksheet("Start"), wb.add_worksheet("Shifts"), wb.add_worksheet("Weeks")
    for sh in (s, w, k):
        sh.hide_gridlines(2)
    last, wl = ROWS + 1, WEEKS + 1

    s.set_column("A:A", 40); s.set_column("B:B", 18); s.set_column("C:C", 70); s.set_row(0, 34)
    s.write("A1", "Nurse overtime tracker", h1)
    s.write("A2", "1. Change the purple cells here.  2. Add each shift on the Shifts sheet.  3. See overtime per week on the Weeks sheet.", sub)
    s.write("A4", "Your pay", sec)
    for i, (a, v, nf, note) in enumerate([
            ("First day of your first pay week", START, day, "Tracking 2026? Use the first day of the pay week that includes January 1, 2026"),
            ("Base hourly rate", 40, money, "Any currency"),
            ("Overtime after (hours a week)", 40, hrs, "Weekly overtime only, not daily or 8 and 80"),
            ("Overtime multiplier", 1.5, "0.0#", "1.5 = time and a half, 2 = double time"),
            ("Usual unpaid break (minutes)", 30, "0", "Used when the Break cell of a shift is empty")]):
        s.write(4 + i, 0, a, lab)
        (s.write_datetime if isinstance(v, datetime.date) else s.write)(4 + i, 1, v, inp(num_format=nf))
        s.write(4 + i, 2, note, sub)
    s.write("A11", "Your year so far", sec)
    for i, (a, col, nf, note) in enumerate([
            ("Hours worked", "C", hrs, ""), ("Overtime hours", "D", hrs, ""), ("Overtime pay", "F", money, "Before tax, at the full overtime rate"),
            ("The extra half of it", "G", money, "US: compare with code TT in box 12 of your W-2 (tax year = when you were paid)")]):
        s.write(11 + i, 0, a, lab)
        s.write_formula(11 + i, 1, f"=SUM(Weeks!{col}2:{col}{wl})", tot(num_format=nf), 0)
        s.write(11 + i, 2, note, sub)
    s.write("A17", "Estimates before tax. Not payroll, tax or legal advice.", sub)
    s.write_url("A18", "https://nursly.app/overtime-tracker-template", link, "nursly.app: how to use this tracker")

    w.set_row(0, 34); w.freeze_panes(1, 1)
    for c, (n, wd) in enumerate([("Date", 14), ("Start", 12), ("End", 12), ("Break (min)", 10), ("Or type hours", 11), ("Hours", 9),
                                 ("Extra per hour", 11), ("Regular pay", 12), ("Week of", 14), ("Why (short staffed, swap, stayed late)", 40)]):
        w.set_column(c, c, wd); w.write(0, c, n, head)
    f = {c: inp(num_format=n) for c, n in ((0, day), (1, tm), (2, tm), (3, "0"), (4, hrs), (6, money))}
    note = F(bg_color="#EEF0FF", **box)
    for r in range(1, ROWS + 1):
        x = r + 1
        row = shifts[r - 1] if r <= len(shifts) else (None,) * 6
        for c, v in zip((0, 1, 2, 3, 4, 6), row):
            if v is None: w.write_blank(r, c, None, f[c])
            elif isinstance(v, (datetime.date, datetime.time)): w.write_datetime(r, c, v, f[c])
            else: w.write(r, c, v, f[c])
        w.write_blank(r, 9, None, note)
        w.write_formula(r, 5, f'=IF(A{x}="","",IF(E{x}<>"",E{x},IF(OR(B{x}="",C{x}=""),0,ROUND(MAX(0,MOD(C{x}-B{x},1)*24-IF(D{x}="",Start!$B$9,D{x})/60),2))))', out(num_format=hrs), "")
        w.write_formula(r, 7, f'=IF(A{x}="","",F{x}*(Start!$B$6+G{x}))', out(num_format=money), "")
        w.write_formula(r, 8, f'=IF(A{x}="","",Start!$B$5+7*INT((A{x}-Start!$B$5)/7))', out(num_format=day), "")
    w.repeat_rows(0); w.fit_to_pages(1, 0); w.set_landscape(); w.set_footer("&L&8nursly.app&R&8&P")

    k.set_row(0, 48); k.freeze_panes(1, 1); k.set_column("A:A", 14); k.set_column("B:I", 13)
    for c, n in enumerate(["Week of", "Shifts", "Hours", "Overtime hours", "Regular rate", "Overtime pay", "The extra half", "Overtime hours on pay stub", "Missing hours"]):
        k.write(0, c, n, head)
    R = lambda c: f"Shifts!${c}$2:${c}${last}"
    for i in range(WEEKS):
        r, x = i + 1, i + 2
        k.write_formula(r, 0, f"=Start!$B$5+{7 * i}", out(num_format=day), serial(START) + 7 * i)
        k.write_formula(r, 1, f'=COUNTIFS({R("I")},A{x},{R("F")},">0")', out(), 0)
        k.write_formula(r, 2, f'=SUMIFS({R("F")},{R("I")},A{x})', out(num_format=hrs), 0)
        k.write_formula(r, 3, f'=MAX(0,C{x}-Start!$B$7)', out(num_format=hrs), 0)
        k.write_formula(r, 4, f'=IF(C{x}=0,0,SUMIFS({R("H")},{R("I")},A{x})/C{x})', out(num_format=money), 0)
        k.write_formula(r, 5, f'=D{x}*E{x}*Start!$B$8', out(num_format=money), 0)
        k.write_formula(r, 6, f'=D{x}*E{x}*MAX(0,MIN(0.5,Start!$B$8-1))', out(num_format=money), 0)
        k.write_blank(r, 7, None, inp(num_format=hrs))
        k.write_formula(r, 8, f'=IF(H{x}="","",ROUND(D{x}-H{x},2))', out(num_format=hrs), "")
    k.write(wl, 0, "Total", tot())
    for c in range(1, 9):
        L = "ABCDEFGHI"[c]
        if c == 4: k.write_blank(wl, c, None, tot())
        else: k.write_formula(wl, c, f"=SUM({L}2:{L}{wl})", tot(num_format=money if c in (5, 6) else hrs), 0)
    k.conditional_format(1, 3, WEEKS, 3, {"type": "cell", "criteria": ">", "value": 0, "format": wb.add_format({"bold": True, "font_color": "#5468EE"})})
    k.conditional_format(1, 8, WEEKS, 8, {"type": "formula", "criteria": "=AND(ISNUMBER($I2),$I2>0)", "format": wb.add_format({"bold": True, "font_color": "#B3261E", "bg_color": "#FDE7E5"})})
    k.repeat_rows(0); k.fit_to_pages(1, 0); k.set_footer("&L&8nursly.app&R&8&P")
    s.activate(); wb.close()


if __name__ == "__main__":
    p = ROOT / "assets" / "downloads" / "nurse-overtime-tracker.xlsx"
    build(p)
    print(p.relative_to(ROOT), f"{p.stat().st_size // 1024} KB")
