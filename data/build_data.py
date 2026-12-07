"""Consolidate every workout log from the Drive "Log" folder into data/workouts.json.

Each source spreadsheet uses its own layout, so each one is transcribed here as a
compact table and expanded into one record per exercise per session:
    {d: "YYYY-MM-DD", p: program id, ex: lift, v: variant|None, w: weight|None,
     reps: [reps per set], note: str|None}
Only sets that were logged as done are kept (checked boxes where the sheet has them).
"""
import json, datetime as dt, pathlib

OUT = pathlib.Path(__file__).with_name("workouts.json")
D = lambda s: dt.date.fromisoformat(s)
recs, programs, bodyweight, cardio = [], [], [], []


def add(day, pid, ex, w, reps, v=None, note=None):
    if isinstance(reps, str):
        reps = scheme(reps)
    recs.append(dict(d=day.isoformat(), p=pid, ex=ex, v=v, w=w, reps=reps, note=note))


def scheme(s):
    """'5x5' -> [5]*5, '1RM' -> [1], 'x5,4,4' -> [5,4,4]"""
    if s == "1RM":
        return [1]
    if s.startswith("x"):
        return [int(x) for x in s[1:].split(",")]
    sets, reps = s.split("x")
    return [int(reps)] * int(sets)


def prog(pid, name, start, end, src, how):
    programs.append(dict(id=pid, name=name, start=start, end=end, src=src, dates=how))


# ---------------------------------------------------------------- 2018-19 One Lift Per Day
def olpd(pid, start, week_slots, L, cutoff=None):
    """L: dict lift -> 9 entries 'weight/scheme'. Mon, Tue, Thu, Fri layout."""
    day_of = {"Bench": (0, None), "Seated press": (0, None), "Squat": (1, None), "SLDL": (1, None),
              "Press": (3, None), "Light squat": (4, "light"), "Deadlift": (4, None), "Row": (4, None)}
    bw_acc = {0: [("Push-up", "4x11")], 1: [("Pull-up", "3x10")], 3: [("Dip", "3x10"), ("Fly", "5x12")]}
    for i, slot in enumerate(week_slots):
        monday = D(start) + dt.timedelta(weeks=slot)
        for lift, cells in L.items():
            off, var = day_of[lift]
            day = monday + dt.timedelta(days=off)
            if cutoff and day > D(cutoff):
                continue
            w, s = cells.split()[i].split("/")
            add(day, pid, "Squat" if lift == "Light squat" else lift, float(w), s, v=var)
        for off, items in bw_acc.items():
            day = monday + dt.timedelta(days=off)
            if cutoff and day > D(cutoff):
                continue
            for ex, s in items:
                add(day, pid, ex, None, s)


T = lambda vals, s: " ".join(f"{v}/{s}" for v in vals.split())
prog("olpd1", "One Lift Per Day (block 1)", "2018-07-30", "2018-10-12",
     "1v8Nwupdm14VPLj--DZi4D0v7Kz6iSbe_3OcaS5z9M0I",
     "9 weeks with a deload week after weeks 3 and 6, fitted to the sheet's 08/01 to 10/12 range")
olpd("olpd1", "2018-07-30", [0, 1, 2, 4, 5, 6, 8, 9, 10], {
    "Bench": "157.5/5x5 170/5x3 185/5x1 167.5/5x5 182.5/5x3 197.5/5x1 180/5x5 195/5x3 212.5/5x1",
    "Seated press": T("82.5 85 87.5 90 92.5 97.5 100 102.5 105", "4x11"),
    "Squat": "190/5x5 205/5x3 222.5/5x1 202.5/5x5 217.5/5x3 235/5x1 212.5/5x5 230/5x3 247.5/5x1",
    "SLDL": T("165 167.5 170 172.5 177.5 180 182.5 187.5 190", "2x10"),
    "Press": "120/5x1 110/5x5 120/5x3 132.5/5x1 122.5/5x5 135/5x3 147.5/5x1 135/5x5 147.5/5x3",
    "Light squat": T("152.5 155 157.5 162.5 165 167.5 170 175 175", "3x5"),
    "Deadlift": "275/1RM 247.5/1x5 267.5/1x3 287.5/1RM 260/1x5 282.5/1x3 305/1RM 275/1x5 297.5/1x3",
    "Row": T("120 122.5 125 127.5 130 132.5 135 137.5 140", "4x11"),
})
prog("olpd2", "One Lift Per Day (block 2)", "2018-10-22", "2018-12-21",
     "1riDnRDcaFyIAF8YUvQTDoTeVmrKyuxjLGyPvocZ4zWw", "9 weeks in a row from Monday 10/22")
olpd("olpd2", "2018-10-22", range(9), {
    "Bench": "170/5x5 185/5x3 200/5x1 182.5/5x5 197.5/5x3 215/5x1 195/5x5 210/5x3 227.5/5x1",
    "Seated press": T("95 97.5 100 100 100 102.5 102.5 105 105", "4x11"),
    "Squat": "200/5x5 215/5x3 232.5/5x1 210/5x5 227.5/5x3 245/5x1 222.5/5x5 240/5x3 260/5x1",
    "SLDL": T("175 177.5 180 182.5 187.5 190 192.5 195 197.5", "2x10"),
    "Press": "140/5x1 127.5/5x5 137.5/5x3 147.5/5x1 132.5/5x5 142.5/5x3 152.5/5x1 137.5/5x5 147.5/5x3",
    "Light squat": T("160 162.5 165 167.5 172.5 175 177.5 182.5 185", "3x5"),
    "Deadlift": "290/1RM 260/1x5 282.5/1x3 305/1RM 275/1x5 297.5/1x3 320/1RM 287.5/1x5 310/1x3",
    "Row": T("130 132.5 135 137.5 140 142.5 145 147.5 150", "4x11"),
})
prog("olpd3", "One Lift Per Day (block 3)", "2018-12-31", "2019-02-14",
     "1joDJ_yiZl2itr2BUNLWX_a1Ne4D-HmHJXS9oLGuxd7o",
     "weekly from Monday 12/31; sessions after the sheet's end date (2/14) are left out")
olpd("olpd3", "2018-12-31", range(9), {
    "Bench": "177.5/5x5 192.5/5x3 210/5x1 190/5x5 205/5x3 222.5/5x1 202.5/5x5 217.5/5x3 235/5x1",
    "Seated press": T("97.5 100 100 102.5 102.5 105 105 107.5 107.5", "4x11"),
    "Squat": "212.5/5x5 230/5x3 247.5/5x1 225/5x5 242.5/5x3 262.5/5x1 237.5/5x5 255/5x3 275/5x1",
    "SLDL": T("182.5 187.5 190 192.5 195 197.5 200 202.5 205", "2x10"),
    "Press": "145/5x1 130/5x5 140/5x3 150/5x1 135/5x5 145/5x3 155/5x1 140/5x5 150/5x3",
    "Light squat": T("170 175 175 180 182.5 187.5 190 192.5 195", "3x5"),
    "Deadlift": "305/1RM 275/1x5 297.5/1x3 320/1RM 287.5/1x5 310/1x3 332.5/1RM 297.5/1x5 322.5/1x3",
    "Row": T("137.5 140 142.5 145 147.5 150 152.5 155 157.5", "4x11"),
}, cutoff="2019-02-14")

# ---------------------------------------------------------------- 2019 Texas method
prog("texas", "Texas Method", "2019-03-04", "2019-04-18",
     "1RzLhXcBGwPwDBQ51RWc-QYqvplih0L3nkr0B8icl7ag",
     "Mon/Wed/Fri from Monday 3/04; sessions after 4/18 are left out")
TA = {0: [("Squat", None, "212.5 217.5 222.5 227.5", ["5x5", "5x5", "5x5", "3x5"]),
          ("Bench", None, "177.5 182.5 187.5 192.5", ["5x5", "5x5", "5x5", "3x5"]), ("Chin-up", None, None, "3x10")],
      2: [("Squat", "light", "180 185 190 192.5", "2x5"), ("Press", "light", "102.5 107.5 110 115", "3x5"),
          ("Pull-up", None, None, "3x10")],
      4: [("Squat", None, "240 245 250 255", "1x5"), ("Bench", None, "200 205 210 215", "1x5"),
          ("Deadlift", None, "270 275 280 285", "1x5")]}
TB = {0: [("Squat", None, "215 220 225 230", "5x5"), ("Press", None, "125 130 135 140", "5x5"), ("Chin-up", None, None, "3x10")],
      2: [("Squat", "light", "182.5 187.5 192.5 195", "2x5"), ("Bench", "light", "160 165 170 175", "3x5"),
          ("Pull-up", None, None, "3x10")],
      4: [("Squat", None, "242.5 247.5 252.5 257.5", "1x5"), ("Press", None, "142.5 147.5 152.5 157.5", "1x5"),
          ("Deadlift", None, "272.5 277.5 282.5 287.5", "1x5")]}
for wk in range(8):
    tbl, i = (TA, wk // 2) if wk % 2 == 0 else (TB, wk // 2)
    monday = D("2019-03-04") + dt.timedelta(weeks=wk)
    for off, items in tbl.items():
        day = monday + dt.timedelta(days=off)
        if day > D("2019-04-18"):
            continue
        for ex, var, ws, s in items:
            s = s[i] if isinstance(s, list) else s
            add(day, "texas", ex, float(ws.split()[i]) if ws else None, s, v=var)

# ---------------------------------------------------------------- 2019-20 Novice AB (Starting Strength app)
prog("nab19", "Novice linear progression", "2019-09-30", "2020-01-15",
     "1yBUZELqGjYNLkvrQdPiMbsq6yD8q56pbGz5ULFsMGl4",
     "Mon/Wed/Fri; dated from your Thanksgiving (week 9) and Christmas (week 13) notes, so it starts 9/30/2019, "
     "not the 11/01 in the file name. Only the 'Followed from App' sheet is used; 'Case in Book' is the book's example")
NAB = [  # per week: Mon | Wed | Fri ; entries 'Lift weight [scheme]'  (default 3x5, Deadlift 1x5, Clean 5x3)
    "Squat 125; Press 85; Deadlift 175 | Squat 135; Bench 125; Deadlift 185 | Squat 145; Press 90; Deadlift 195",
    "Squat 155; Bench 130; Deadlift 205 | Squat 165; Press 95; Deadlift 215 | Squat 175; Bench 135; Deadlift 225",
    "Squat 185; Press 100; Deadlift 235 | Squat 195; Bench 140; Deadlift 245 | Squat 205; Press 105; Deadlift 255",
    "Squat 210; Bench 145; Clean 105 | Squat 215; Press 110; Deadlift 265 | Squat 220; Bench 150; Clean 115",
    "Squat 225; Press 115; Deadlift 270 | Squat 230; Bench 155; Clean 125 | Squat 235; Press 120; Deadlift 275",
    "Squat 240; Bench 160; Clean 130 | Squat 245; Press 125; Deadlift 280 | Squat 250; Bench 165; Clean 135",
    "Squat 255; Press 130; Deadlift 285 | Squat 260; Bench 170; Clean 140 | Squat 265; Press 132.5; Deadlift 290",
    "Squat 270; Bench 175; Clean 145 | LSquat 215; Press 140 x5,4,4; Deadlift 295 | Squat 275; Bench 180; Clean 150",
    "Squat 280; Press 140; Deadlift 300 | LSquat 225; Bench 185; Clean 155 | Squat 285; Press 142.5; Deadlift 305",
    "Squat 290; Bench 190; Clean 160 x3,3,2,2,1,1 | LSquat 235; Press 144; Deadlift 310 | Squat 295; Bench 195; Clean 160 x2,2,1,2,2,1,1,2,1,1",
    "Squat 300; Press 145.5; Deadlift 315 | LSquat 240; Bench 200; Clean 145 | Squat 305; Press 147; Deadlift 320",
    "Squat 310; Bench 205; Clean 150 | LSquat 250; Press 148.5; Deadlift 325 | Squat 315; Bench 210; Clean 155",
    "Squat 320; Press 150; Deadlift 330 | LSquat 250; Bench 215; Clean 160 | Squat 325; Press 151.5; Deadlift 335",
    "Squat 330; Bench 220 x4,0,5,4,2; Chin-up 0 x2,6,3 | LSquat 270; Press 153; Deadlift 340 | Squat 335; Bench 220; Clean 165",
    "Squat 340; Press 154.5; Chin-up 0 x4,7,4 | LSquat 280; Bench 225 x4,4,2,0; Deadlift 345 | Squat 345; Press 156; Clean 170 x1",
    "Squat 350 1x5; Squat 330 2x5; Bench 210; Chin-up 0 x5,7,5 | LSquat 290; Press 157.5 x5,4,2; Deadlift 350 |",
]
NAB_NOTES = {(8, 2): "Started creatine; failed press", (9, 0): "Thanksgiving week, subpar diet",
             (10, 0): "Failed cleans", (11, 2): "Reset power cleans", (13, 0): "Christmas week; new barbell",
             (14, 0): "Elbow and shoulder pain while benching", (15, 4): "Elbow pain; one clean at 170 then stopped cleans",
             (16, 0): "Bench reset (very hard); switched to intermediate"}
DEF = {"Deadlift": "1x5", "Clean": "5x3"}
for wk, line in enumerate(NAB, 1):
    monday = D("2019-09-30") + dt.timedelta(weeks=wk - 1)
    for off, day_s in zip((0, 2, 4), line.split("|")):
        for j, e in enumerate(x.strip() for x in day_s.split(";") if x.strip()):
            parts = e.split()
            ex, w = parts[0], float(parts[1])
            s = parts[2] if len(parts) > 2 else DEF.get(ex, "3x5")
            var = "light" if ex == "LSquat" else None
            ex = {"LSquat": "Squat", "Clean": "Power clean"}.get(ex, ex)
            note = NAB_NOTES.get((wk, off)) if j == 0 else None
            add(monday + dt.timedelta(days=off), "nab19", ex, w, s, v=var, note=note)
for wk, bw in [(1, 170), (5, 180), (10, 195), (13, 200), (15, 207)]:
    bodyweight.append(dict(d=(D("2019-09-30") + dt.timedelta(weeks=wk - 1)).isoformat(), lb=bw))


# ---------------------------------------------------------------- 2020 HLM 3-week cycles
def hlm(pid, start, weeks):
    for wk, (mon, wed, fri) in enumerate(weeks):
        monday = D(start) + dt.timedelta(weeks=wk)
        for off, items in ((0, mon), (2, wed), (4, fri)):
            for it in items:
                ex, var, w, s, *note = it
                add(monday + dt.timedelta(days=off), pid, ex, w, s, v=var, note=note[0] if note else None)


def wkH(sq_top, sq_back, chin, dl, press, lsq, b_top, b_back, msq, sldl):
    mon = [("Squat", None, sq_top[0], sq_top[1]), ("Squat", None, sq_back[0], sq_back[1]),
           ("Incline bench", None, None, "4x7"), ("Chin-up", None, chin, "5x5")]
    wed = [("Deadlift", None, dl[0], dl[1]), ("Press", None, press[0], press[1]), ("Squat", "light", lsq, "3x5")]
    fri = [("Bench", None, b_top[0], b_top[1]), ("Bench", None, b_back[0], b_back[1]),
           ("Squat", "medium", msq[0], msq[1], *msq[2:])]
    if sldl:
        fri.append(("SLDL", None, sldl[0], sldl[1], *sldl[2:]))
    return mon, wed, fri


prog("hlm1", "Heavy-light-medium, 3-week waves", "2020-01-20", "2020-02-28",
     "1H3xLUkiH4uUgV-jKrxbUZz-0PQmfqPc_0neDgyt3exc", "Mon/Wed/Fri from Monday 1/20")
hlm("hlm1", "2020-01-20", [
    wkH((320, "1x5"), (300, "3x5"), 0, (300, "4x5"), (140.5, "5x5"), 240, (200, "1x5"), (190, "3x5"), (300, "4x5"), (240, "3x5")),
    wkH((340, "1x3"), (300, "4x5"), 1, (340, "3x4"), (148.5, "4x5"), 245, (212.5, "1x3"), (190, "4x5"), (305, "4x5"), (240, "4x4")),
    wkH((360, "1x2"), (300, "5x5"), 2, (380, "2x3"), (157, "x5,5,4"), 250, (225, "1x2"), (190, "5x5"), (310, "4x5"), (240, "4x5")),
    wkH((325, "1x5"), (305, "3x5"), 3, (305, "4x5"), (142.5, "5x5"), 245, (205, "1x5"), (190, "3x5"), (305, "4x5"), (245, "3x5")),
    wkH((345, "1x3"), (305, "4x5"), 4, (345, "3x4"), (151, "4x4"), 250, (217, "1x3"), (190, "4x5"), (310, "4x5"), (245, "4x4")),
    wkH((365, "1x2"), (305, "5x5"), 5, (385, "2x3"), (159, "3x3"), 255, (229.5, "1x2"), (190, "5x5"),
        (315, "2x5", "Did 2 sets, tweaked right knee"), None),
])
prog("hlm2", "Heavy-light-medium, 3-week waves (2nd run)", "2020-03-02", "2020-04-16",
     "1p3OicS7csyHEq47NgheMHhidKgIovPnqlvIe_u7X7_c", "Mon/Wed/Fri from Monday 3/02")
hlm("hlm2", "2020-03-02", [
    wkH((330, "1x5"), (310, "4x5"), 6, (310, "4x5"), (143.5, "5x5"), 245, (207.5, "1x5"), (195, "4x5"), (310, "4x5"), (245, "3x5")),
    wkH((350, "1x3"), (310, "3x5"), 7, (350, "3x4"), (152, "4x4"), 250, (221, "1x3"), (195, "3x5"),
        (315, "2x5", "Did 2 sets, knee tweaked slightly"), (245, "4x4")),
    wkH((370, "1x2"), (310, "2x5"), 8, (390, "2x3"), (160.5, "3x3"), 255, (234, "1x2"), (195, "2x5"), (320, "4x5"),
        (245, "1x5", "Did 1 set, stopped over overtraining worry")),
    wkH((330, "1x5"), (310, "4x5"), 9, (310, "4x5"), (146, "5x5"), 250, (212.5, "1x5"), (200, "4x5"),
        (310, "4x5", "Knee still tweaked, tired"), (250, "4x5")),
    wkH((355, "1x3"), (310, "3x5"), 10, (355, "3x4"), (154.5, "4x4"), 255, (225.5, "1x3"), (200, "3x5"),
        (315, "x3,4,5"), (250, "4x4", "Worried about overtraining")),
    wkH((375, "1x2"), (310, "x1"), 11, (395, "x3,1"), (163, "3x3"), 260, (238.5, "1x2"), (200, "2x5"),
        (320, "1x3", "Did 1x3, too tired; skipped SLDL"), None),
])

# ---------------------------------------------------------------- 2025 Feb-May (dated rows)
prog("rand25", "Daily alternating 5x5", "2025-02-13", "2025-05-08",
     "1jHPFg4IyDFvL_SNGR7rOpqhpsboG5Ht0KGJPP4x_IUA", "exact dates from the sheet")
Y = "2025-"
B25 = "02-13 45,02-15 50,02-17 55,02-19 60,02-21 65,02-23 70,02-27 75,03-01 80,03-04 85,03-06 90,03-08 95,03-11 100,03-13 105,03-21 110,03-24 115,03-26 120,03-28 125,04-01 130,04-03 135,04-07 140,04-09 145,04-11 150,04-16 155,04-21 160,04-23 162.5,04-25 165,04-29 167.5,05-02 170,05-08 172.5"
S25 = "02-14 45,02-16 55,02-20 65,02-22 75,02-28 85,03-03 95,03-07 105,03-10 115,03-14 125,03-23 135,03-27 145,03-31 155,04-04 165,04-08 175,04-14 185,04-18 190,04-24 195,04-28 200,05-07 205"
DL25 = "02-18 95,02-26 115,03-05 135,03-12 155,03-25 175,04-02 195,04-10 215,04-22 235,04-30 245"
PULL = "5 5 5 5 5 6 6 6 6 7 7 7 8 8 8 9 9 9 2x5 2x5 2x5 2x5+1 2x5+1 2x5+1 2x5+2 2x5+2 2x5+2 2x5+3 2x5+3"
CHIN = "5 5 5 5 5 6 6 6 6 7 7 7 8 8 8 9 9 9 2x5 2x5 2x5 2x5+1 2x5+1 2x5+1 2x5+2 2x5+2 2x5+2 2x5+3"


def bwreps(t):
    if "x" not in t:
        return [int(t)]
    base, *extra = t.split("+")
    return scheme(base) + [int(e) for e in extra]


bench_days = [(Y + e.split()[0], float(e.split()[1])) for e in B25.split(",")]
for (d, w), r in zip(bench_days, PULL.split()):
    add(D(d), "rand25", "Bench", w, "4x5" if d == "2025-05-08" else "5x5")
    add(D(d), "rand25", "Pull-up", None, bwreps(r))
lower = sorted([(Y + e.split()[0], "Squat", float(e.split()[1]), "5x5") for e in S25.split(",")] +
               [(Y + e.split()[0], "Deadlift", float(e.split()[1]), "1x5") for e in DL25.split(",")])
for (d, ex, w, s), r in zip(lower, CHIN.split()):
    add(D(d), "rand25", ex, w, s)
    add(D(d), "rand25", "Chin-up", None, bwreps(r))


# ---------------------------------------------------------------- 2025 Novice AB blocks (Mon/Wed/Fri, all 3x5)
def nab(pid, start, weeks):
    for wk, line in enumerate(weeks):
        monday = D(start) + dt.timedelta(weeks=wk)
        for off, day_s in zip((0, 2, 4), line.split("|")):
            for e in day_s.split(","):
                ex, w = e.split()
                ex = {"sq": "Squat", "pr": "Press", "dl": "Deadlift", "be": "Bench", "ch": "Chin-up", "pu": "Pull-up"}[ex]
                add(monday + dt.timedelta(days=off), pid, ex, float(w), "1x5" if ex == "Deadlift" else "3x5")


prog("nab25a", "Novice A/B (summer)", "2025-07-28", "2025-08-22",
     "1zD2ezKlt18J4eDIMF1YraGStywxIxHaMoa1JeF-Oszw", "Mon/Wed/Fri from Monday 7/28")
nab("nab25a", "2025-07-28", [
    "sq 95,pr 45,dl 135|sq 100,be 75,ch 0|sq 105,pr 47.5,dl 145",
    "sq 110,be 80,pu 0|sq 115,pr 50,dl 155|sq 120,be 85,ch 2.5",
    "sq 125,pr 52.5,dl 165|sq 130,be 90,pu 2.5|sq 135,pr 55,dl 175",
    "sq 140,be 95,ch 5|sq 145,pr 57.5,dl 185|sq 150,be 100,pu 5"])
prog("nab25b", "Novice A/B (late summer)", "2025-08-25", "2025-09-19",
     "1ehMzw0OB77qmL9iXEfUy-769mxWPagVjagtq-qFi2Rs", "Mon/Wed/Fri from Monday 8/25")
nab("nab25b", "2025-08-25", [
    "sq 150,pr 57.5,dl 185|sq 155,be 100,ch 5|sq 160,pr 60,dl 195",
    "sq 165,be 105,pu 5|sq 170,pr 62.5,dl 205|sq 175,be 110,ch 7.5",
    "sq 180,pr 65,dl 215|sq 185,be 115,pu 7.5|sq 190,pr 67.5,dl 225",
    "sq 195,be 120,ch 10|sq 200,pr 70,dl 235|sq 205,be 125,pu 10"])
prog("nab25c", "Novice A/B (fall)", "2025-09-22", "2025-09-26",
     "1kHnrQoBXnnbFk6qrP-FzwAWsBJt2QrzuSvtc-0ympzo", "Mon/Wed/Fri; only week 1 is checked off")
nab("nab25c", "2025-09-22", ["sq 205,pr 70,dl 235|sq 210,be 125,ch 10|sq 215,pr 72.5,dl 245"])


# ---------------------------------------------------------------- 2026 "everyday" sheets (one row per day)
def everyday(pid, start, base, n_done, pull0, pull_sets=None, cardio_rows=(), cardio_kind=None, pull_reps="3x5",
             lift_inc=None):
    """Rows cycle bench / squat / press / deadlift; a chin/pull alternation rides along on non-deadlift
    rows (or every row when pull_every_row). base = starting weights; +5 lb per cycle unless lift_inc."""
    lifts = [("Bench", "5x5"), ("Squat", "3x5"), ("Press", "5x5"), ("Deadlift", "1x5")]
    k = 0
    for i in range(n_done):
        day = D(start) + dt.timedelta(days=i)
        (ex, s), cyc = lifts[i % 4], i // 4
        inc = (lift_inc or {}).get((ex, cyc), 5 * cyc)
        add(day, pid, ex, base[ex] + inc, s)
        if ex != "Deadlift" or pull_reps == "5x5":
            sets = (pull_sets or {}).get(i, None)
            reps = scheme(pull_reps) if sets is None else [5] * sets
            if reps:
                add(day, pid, "Chin-up" if k % 2 == 0 else "Pull-up", pull0 + 1.25 * (k // 2), reps)
            k += 1
        if i + 1 in cardio_rows:
            cardio.append(dict(d=day.isoformat(), kind=cardio_kind))


prog("jan26", "Daily rotation, January", "2026-01-04", "2026-01-22",
     "1pUtzJ2ACzIUuwyrFAK5HZdxoG5FXnAK2A1C3Orgdszg", "exact day numbers from the sheet")
everyday("jan26", "2026-01-04", {"Bench": 115, "Squat": 165, "Press": 95, "Deadlift": 185}, 19, 5,
         pull_reps="5x5", lift_inc={("Press", 4): 17.5})
for day, lb in [(4, 152), (5, 153.4), (6, 154.8), (7, 153), (8, 152.2), (11, 153.6), (12, 156), (13, 152.4),
                (17, 152.4), (19, 151.5), (23, 150.5)]:
    bodyweight.append(dict(d=f"2026-01-{day:02d}", lb=lb))

prog("bb26", "Heavy-light-medium, 3 days a week", "2026-02-01", "2026-05-21",
     "1tsRNpnBwOkyPws6kNYY4oVMPxxJIiUrNA85SpVtnucE",
     "weekend/Tue/Thu from Sunday 2/01; breaks in week 9 (back pain) and week 12 (work travel)")
BBW = [1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 13, 14]
BB = dict(
    sun_sq="185 190 195 200 205 210 215 220 225 230 235 240", press="60 65 70 75 80 82.5 85 87.5 90 92.5 95 97.5",
    pull="10 12.5 15 17.5 20 22.5 25 27.5 30 32.5 35 37.5",
    tue_sq="147.5 152.5 155 160 165 167.5 172.5 175 180 185 187.5 192.5",
    incl="75 80 85 90 95 97.5 100 102.5 105 107.5 110 112.5", dl="225 230 235 240 245 250 255 260 265 270 275 280",
    thu_sq="167.5 170 175 180 185 190 192.5 197.5 202.5 207.5 212.5 215",
    bench="115 120 125 130 135 137.5 140 142.5 145 147.5 150 152.5")
BB = {k: [float(x) for x in v.split()] for k, v in BB.items()}
for i, wk in enumerate(BBW):
    sun = D("2026-02-01") + dt.timedelta(weeks=wk - 1)
    heavy = "5x5" if wk <= 4 else "5x3" if wk <= 10 else "5x1"
    note = {10: "Back after a week off for back pain", 13: "Back after a week off for work travel"}.get(wk)
    add(sun, "bb26", "Squat", BB["sun_sq"][i], heavy, note=note)
    add(sun, "bb26", "Press", BB["press"][i], "3x5" if wk <= 10 else "3x3")
    add(sun, "bb26", "Pull-up", BB["pull"][i], "3x5")
    tue = sun + dt.timedelta(days=2)
    add(tue, "bb26", "Squat", BB["tue_sq"][i], "3x5" if wk <= 10 else "3x3", v="light")
    add(tue, "bb26", "Incline bench", BB["incl"][i], "3x5")
    add(tue, "bb26", "Deadlift", BB["dl"][i], "5x1")
    thu = sun + dt.timedelta(days=4)
    add(thu, "bb26", "Squat", BB["thu_sq"][i], "3x5", v="medium")
    add(thu, "bb26", "Bench", BB["bench"][i], heavy)
    add(thu, "bb26", "Chin-up", BB["pull"][i], "3x5")

prog("hiit26", "Daily rotation + HIIT", "2026-07-13", "2026-08-03",
     "1Hmw5qRqNea6j4RR8WVamiKXvzeyUuUmiHr5ZSacEWsA",
     "the sheet has no dates; assumed one row per day from Monday 7/13 (it was created 7/12)")
everyday("hiit26", "2026-07-13", {"Bench": 135, "Squat": 185, "Press": 95, "Deadlift": 225}, 22, 0,
         cardio_rows=(1, 2, 3, 4, 5, 6, 9, 11, 12, 13), cardio_kind="HIIT")

prog("dec26", "Daily rotation + cardio", "2026-12-01", "2026-12-07",
     "17F_h58GNYji9wN1O8L233t7-UV2sZZb1B1Uk4l3VgN8", "one row per day from 12/01 (in progress)")
everyday("dec26", "2026-12-01", {"Bench": 115, "Squat": 155, "Press": 95, "Deadlift": 185}, 7, 5,
         pull_sets={0: 0, 1: 2}, cardio_rows=(1, 6, 7), cardio_kind="Cardio")

# ---------------------------------------------------------------- write
recs.sort(key=lambda r: (r["d"], r["p"]))
for p in programs:
    ds = [r["d"] for r in recs if r["p"] == p["id"]]
    p["first"], p["last"], p["sessions"] = min(ds), max(ds), len(set(ds))
data = dict(programs=sorted(programs, key=lambda p: p["first"]), records=recs,
            bodyweight=sorted(bodyweight, key=lambda b: b["d"]), cardio=cardio)
OUT.write_text(json.dumps(data, separators=(",", ":")))
print(f"{len(recs)} records, {len({r['d'] for r in recs})} sessions, {len(programs)} programs -> {OUT.name}")
