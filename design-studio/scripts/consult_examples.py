"""Examples of consult_kit in two densities and three palettes. All names and
numbers are invented. Study the moves, then compose your own pages: do not copy
a layout unless the content has the same shape.

    python consult_examples.py OUTDIR
"""
import sys, json, pathlib
from consult_kit import *

WINE = Palette("#6C1221", "#1C4F59", "#4E4548", "#A9854F")
NAVY = Palette("#1F3A5F", "#1F6F6B", "#59616B", "#B7873B")
PINE = Palette("#24503F", "#8A5A2B", "#55574F", "#B9962F")
NAV = [("Context", "flag"), ("Evidence", "book-open"), ("Area", "map-pinned"), ("Method", "workflow"), ("Plan", "calendar")]
SRC = "invented sample data, for layout only."
GEO = pathlib.Path(__file__).resolve().parent.parent / "assets" / "specs" / "fictional_region.geojson"

def region(p, x, y, w, h, hot=(1, 2)):
    """thematic map from GeoJSON; a real job uses maps.py or peta_dasar.py"""
    fs = json.loads(GEO.read_text(encoding="utf-8"))["features"]
    rings = [[f["geometry"]["coordinates"][0]] if f["geometry"]["type"] == "Polygon" else [q[0] for q in f["geometry"]["coordinates"]] for f in fs]
    xs = [c[0] for f in rings for r in f for c in r]; ys = [c[1] for f in rings for r in f for c in r]
    k = min((w - 30) / (max(xs) - min(xs)), (h - 30) / (max(ys) - min(ys)))
    ox, oy = x + (w - (max(xs) - min(xs))*k)/2, y + (h - (max(ys) - min(ys))*k)/2
    p.outline(x, y, w, h)
    for i, f in enumerate(rings):
        for r in f:
            p.draw(path("M" + " L".join(f"{ox+(a-min(xs))*k:.1f},{oy+(max(ys)-b)*k:.1f}" for a, b, *_ in r) + " Z",
                        fill=p.p.tint(p.p.a, .75 if i in hot else .12 + .05*(i % 3)), stroke=WHITE, sw=2))

# ================= DENSE: argument pages that are read =================
def d_context(pal):
    p = Page(pal, "dense", "Evening visits doubled in five years while opening hours stayed the same, so the current timetable no longer matches when people come",
             NAV, 0, 3, SRC, running="Sample deck")
    p.heading(48, 168, 460, "Busiest districts", "by branch catchment", "tab"); region(p, 48, 214, 460, 590)
    p.draw(rect(56, 814, 14, 14, pal.tint(pal.a, .75), 2)); p.T(78, 811, 0, "Most crowded", 14, INK, 700)
    p.heading(536, 168, 500, "Two shifts", "from the gate counter", "tab")
    p.T(536, 216, 0, "Visits after 5 pm per week", 16, INK, 800)
    p.bar(636, 248, 300, 28, .52, pal.tint(pal.g, .45), "2021", "212"); p.bar(636, 286, 300, 28, 1, pal.a, "2026", "431")
    p.T(1070, 216, 0, "Change in loans, by branch", 16, INK, 800); p.columns(1070, 318, 480, 70, ["A", "B", "C", "D", "E"], [2, 3, 1, 4, 2], pal.g, lambda v: f"+{v}%")
    p.heading(536, 376, 1016, "Why the timetable needs checking", "", "tab")
    for i, (h, b) in enumerate([("Hours shape access", "Workers can only come after office hours."), ("Branches differ", "One timetable covers very different neighbourhoods."),
                                ("Demand is uneven", "A quiet weekday morning, a full Saturday."), ("Records exist", "Gate counts, loans and bookings share a branch code.")]):
        x = 536 + i*254; p.badge(str(i+1), x + 16, 442, 16); p.rule(x + 36, 442, x + 246, 442) if i < 3 else None
        p.T(x, 472, 236, h, 18, INK, 800); p.T(x, 502, 232, b, 15, MUTE)
    p.outline(536, 578, 1016, 56, pal.a); p.T(536, 594, 1016, "So test it: would later hours reach people who cannot come now?", 18, pal.a, 800, "center")
    p.heading(536, 668, 1016, "Pressure today", "", "tab")
    for i, (v, c) in enumerate([("18%", "of evenings with every seat taken"), ("4", "branches that turn readers away weekly"), ("96", "members who asked for later closing")]):
        p.kpi(536 + i*345, 718, v, c, w=280)
        if i: p.rule(520 + i*345, 726, 520 + i*345, 808)
    return p

def d_compare(pal):
    p = Page(pal, "dense", "Earlier work counts visits, surveys members or pilots longer hours, but none links the three for each branch",
             NAV, 1, 4, SRC, running="Sample deck")
    cols = [("1. Visit counting", [("Author A (2019)", "Gate counters show sharp peaks that daily totals hide."), ("Author B (2021)", "Visits rise only when a branch is within walking distance."), ("Author C (2024)", "Study and borrowing visits peak at different hours.")], "Demand has a daily shape.", "Counts do not say who is missing.", pal.a),
            ("2. Member surveys", [("Author D (2020)", "Members ask for evenings more than for weekends."), ("Author E (2023)", "Non-members rarely appear in the sample."), ("Author F (2025)", "Stated plans overstate actual attendance.")], "Members want evenings.", "Non-members are not heard.", pal.b),
            ("3. Opening-hour pilots", [("Author G (2022)", "Longer hours raised visits in a central branch."), ("Author H (2024)", "Gains faded after the first months in another."), ("Author I (2025)", "Staff cost rose faster than use in small branches.")], "Longer hours can work.", "Branch context is rarely compared.", pal.g)]
    for i, (h, refs, known, gap, c) in enumerate(cols):
        x = 48 + i*508; p.heading(x, 168, 488, h, "", "tab", c)
        for j, (a, b) in enumerate(refs):
            y = 218 + j*94; p.T(x, y, 488, a, 16, c, 800); p.T(x, y + 24, 488, b, 15, INK); p.rule(x, y + 82, x + 488, y + 82, sw=.7)
        p.fill(x, 506, 92, 44, pal.g); p.T(x, 509, 92, "Already<br>known", 13, WHITE, 800, "center"); p.soft(x + 92, 506, 396, 44, pal.g, .09); p.T(x + 104, 518, 380, known, 15, INK)
        p.T(x, 560, 92, "Still<br>open", 13, c, 800, "center"); p.T(x + 104, 568, 384, gap, 15, INK, 800)
    p.elbow([(292, 606), (292, 628), (800, 628)], head=False); p.elbow([(1308, 606), (1308, 628), (800, 628)], head=False)
    p.wedge(800, 640, 460, 20, "down", t=.3)
    p.soft(48, 658, 1504, 156, pal.a, .08); p.T(48, 672, 1504, "This review answers the three together, branch by branch", 19, pal.a, 800, "center")
    for i, (h, b) in enumerate([("Read the whole day", "Hourly counts show where demand is cut off."), ("Ask non-members too", "A short street survey near each branch."), ("Compare like with like", "Pilot and control branches of similar size.")]):
        x = 72 + i*500; p.badge(str(i+1), x + 14, 736, 14); p.T(x + 40, 724, 430, h, 17, INK, 800); p.T(x + 40, 752, 430, b, 14, MUTE)
    return p

def d_flow(pal):
    p = Page(pal, "dense", "The review runs from one branch dataset to a tested timetable, then to a staffing plan and its cost",
             NAV, 3, 9, SRC, running="Sample deck")
    lanes = [("Data", "preparation", "database", 180, pal.g), ("Step 1", "pick a timetable", "clock", 326, pal.a), ("Step 2", "staffing", "users", 472, pal.b), ("Step 3", "cost and reach", "coins", 618, pal.g)]
    for a, b, ic, y, c in lanes:
        p.soft(48, y, 1504, 128, c, .06); p.fill(48, y, 150, 128, c, shadow=True); p.icon(ic, 110, y + 18, 26, WHITE)
        p.T(48, y + 58, 150, a, 19, WHITE, 800, "center"); p.T(48, y + 86, 150, b, 14, WHITE, 500, "center")
    def row(y, items, x=232, w=270, step=320):
        for i, (t, s) in enumerate(items):
            p.node(x + i*step, y, w, 64, t, s)
            if i < len(items) - 1: p.elbow([(x + i*step + w, y + 32), (x + (i+1)*step, y + 32)])
    row(212, [("Gate and loans", "hourly"), ("Bookings and staff", "rooms, shifts"), ("Cleaning", "join and check")]); p.node(1270, 220, 250, 48, "Branch dataset", kind="end", c=pal.g); p.elbow([(1142, 244), (1270, 244)])
    row(358, [("Draft options", "three timetables"), ("Run the pilot", "eight weeks")]); p.elbow([(822, 390), (872, 390)]); p.diamond(990, 390, 236, 92, "More visits and<br>new members?")
    p.node(1270, 366, 250, 48, "Chosen timetable", kind="end"); p.elbow([(1108, 390), (1270, 390)]); p.T(1116, 368, 0, "yes", 14, pal.a, 800)
    p.elbow([(990, 436), (990, 448), (687, 448), (687, 422)], pal.a, dash="6 5"); p.T(1006, 433, 0, "no: next option", 14, pal.a, 800)
    p.elbow([(1395, 268), (1395, 316), (367, 316), (367, 358)]); p.elbow([(1395, 414), (1395, 462), (367, 462), (367, 504)])
    row(504, [("Peak profile", "per hour"), ("Shift patterns", "per branch")]); p.node(872, 504, 270, 64, "Staff check", "workload", "check"); p.elbow([(822, 536), (872, 536)]); p.node(1270, 512, 250, 48, "Roster by branch", kind="end", c=pal.b); p.elbow([(1142, 536), (1270, 536)])
    p.elbow([(1395, 560), (1395, 608), (367, 608), (367, 650)])
    row(650, [("Cost each roster", "per year"), ("Group branches", "three classes"), ("Add up the need", "by district")])
    for i, t in enumerate(["Cost per visit", "Branches to phase in", "Budget needed"]): p.node(247 + i*320, 720, 240, 24, t, kind="end", c=pal.cycle(i), size=13)
    return p

def d_schedule(pal):
    p = Page(pal, "dense", "Six months to the final report, with each step handing its output to the next", NAV, 4, 12, SRC, running="Sample deck")
    p.heading(48, 168, 1504, "Schedule", "January to June", "tab")
    p.gantt(48, 218, 360, ["Jan", "Feb", "Mar", "Apr", "May", "Jun"],
            [("Plan and approval", 0, 1.6, pal.tint(pal.g, .45)), ("Data collection", .8, 2.4, pal.tint(pal.g, .45)), ("Cleaning and dry run", 1.8, 2.8, pal.tint(pal.g, .7)),
             ("Step 1: timetable pilot", 2.4, 3.8, pal.a), ("Step 2: staffing rosters", 3.6, 4.6, pal.b), ("Step 3: cost and reach", 4.2, 5.3, pal.g),
             ("Writing", 1.0, 5.6, pal.tint(pal.g, .45)), ("Review and decision", 5.0, 6.0, pal.x)], 190, now=1, rh=42)
    p.heading(48, 640, 1504, "Expected outputs", "", "tab")
    for i, (ic, h, b) in enumerate([("target", "A tested timetable", "Tried in branches of each size."), ("users", "Staff rosters", "Cover the peaks without longer shifts."), ("coins", "Budget by district", "Which branches to extend first.")]):
        x = 48 + i*508; p.fill(x, 686, 488, 130, pal.cycle(i), shadow=True); p.badge(ic, x + 46, 726, 24, "#ffffff", pal.cycle(i))
        p.T(x + 84, 712, 390, h, 22, WHITE, 800); p.T(x + 24, 764, 440, b, 17, WHITE)
    return p

# ================= CLEAN: presented pages, one idea each =================
def c_roadmap(pal):
    p = Page(pal, "clean", "One question is answered in three steps: choose a timetable, plan the staff, then count the cost", NAV, 0, 5, running="Sample deck")
    p.outline(48, 196, 1504, 92, pal.a, lift=True); p.T(80, 229, 0, "Main question", 20, pal.a, 800)
    p.T(340, 227, 1180, "Which opening hours reach the most residents within the current budget?", 23, INK, 800)
    p.chevrons(48, 320, 1504, 104, [("Step 1", "Choose the hours"), ("Step 2", "Plan the staff"), ("Step 3", "Count the cost")])
    for i, (q, o) in enumerate([("Which timetable brings new visitors?", "A tested timetable"), ("How many people are needed at each hour?", "One roster per branch"), ("What does it cost, and where first?", "Phased budget by district")]):
        x = 78 + i*501; c = pal.cycle(i)
        p.outline(x, 444, 442, 116, c, lift=True); p.T(x + 24, 474, 394, q, 20, INK, 500, "center", 1.4); p.wedge(x + 221, 582, 210, 18, c=c)
        p.fill(x, 604, 442, 110, c, shadow=True); p.T(x, 622, 442, "Output", 17, WHITE, 500, "center"); p.T(x + 16, 652, 410, o, 23, WHITE, 800, "center")
    p.soft(48, 750, 1504, 70, pal.g, .1); p.fill(48, 750, 220, 70, pal.g); p.T(48, 772, 220, "Scope", 19, WHITE, 800, "center")
    for i, (ic, a, b) in enumerate([("map-pin", "Area", "Four branches in the city"), ("database", "Data", "Gate counts and loans"), ("triangle-alert", "Limit", "No new buildings")]):
        x = 300 + i*420; p.badge(ic, x + 22, 785, 19); p.T(x + 54, 761, 0, a, 15, pal.a, 800); p.T(x + 54, 783, 0, b, 18, INK, 600)
    return p

def c_drivers(pal):
    p = Page(pal, "clean", "Visits depend on things the library can change and things it can only take into account", NAV, 3, 8, running="Sample deck")
    for side, (x, head, sub, c, items) in enumerate([(48, "Given", "outside our control", pal.b, [("map-pin", "Distance from home", "metres", "down", "fewer visits"), ("users", "Residents nearby", "within 1 km", "up", "more visits"), ("school", "Schools nearby", "count", "up", "more visits"), ("calendar", "Exam season", "weeks", "", "varies")]),
                                                    (1032, "Levers", "what we can change", pal.a, [("clock", "Closing time", "hour", "up", "more visits"), ("wifi", "Study seats", "with power", "up", "more visits"), ("megaphone", "Events", "per month", "up", "more visits")])]):
        p.heading(x, 190, 520, head, sub, "text", c)
        for i, (ic, a, b, d, t) in enumerate(items):
            y = 236 + i*112; p.soft(x, y, 520, 96, c, .09); p.badge(ic, x + 44, y + 48, 25, c)
            p.T(x + 84, y + 20, 0, a, 22, INK, 800); p.T(x + 84, y + 56, 0, b, 16, MUTE)
            if d: p.wedge(x + 440, y + 36, 40, 20, d, c)
            else: p.draw(rect(x + 420, y + 34, 40, 5, c))
            p.T(x + 370, y + 62, 140, t, 14, c, 800, "center")
    p.draw(circle(800, 448, 128, pal.a)); p.T(672, 402, 256, "Y", 26, WHITE, 800, "center"); p.T(672, 436, 256, "Visits", 30, WHITE, 800, "center")
    p.block_arrow(620, 448, "right", pal.b, 56, 76); p.block_arrow(980, 448, "left", pal.a, 56, 76)
    p.soft(48, 712, 1504, 100, pal.g, .1); p.badge("triangle-alert", 100, 762, 28, pal.g)
    p.T(148, 732, 0, "Left out on purpose", 20, pal.a, 800); p.T(148, 764, 1380, "Online loans: they follow a different pattern and need their own review.", 19, INK, 600)
    return p

def c_merge(pal):
    p = Page(pal, "clean", "Branch use is read as the result of its space, its service and its setting", NAV, 1, 6, "Invented sample data.", running="Sample deck")
    for i, (k, a, b) in enumerate([("A", "Space", "seats, rooms, power"), ("B", "Service", "hours, staff, events"), ("C", "Setting", "residents, schools, transit")]):
        y = 196 + i*108; c = [pal.g, pal.b, pal.a][i]; p.soft(48, y, 700, 94, c, .11); p.badge(k, 100, y + 47, 31, c); p.T(152, y + 14, 0, a, 24, c, 800); p.T(152, y + 52, 0, b, 19, INK)
    p.ribbons(770, [243, 351, 459], 950, 351, colors=[pal.g, pal.b, pal.a]); p.wedge(964, 351, 94, 30, "right")
    p.fill(988, 198, 564, 308, pal.a, shadow=True); p.T(988, 236, 564, "Visits per week", 20, pal.tint(pal.x, .4), 700, "center"); p.T(988, 280, 564, "V = f(A, B, C)", 56, WHITE, 800, "center", 1.3)
    p.T(1018, 392, 504, "Gain = the change in visits after B changes, with A and C held in view", 20, WHITE, 600, "center", 1.45)
    p.heading(48, 536, 1504, "Ideas used, and where")
    for i, (a, b, c, ic) in enumerate([("Peak load", "Demand bunches in hours", "sets the hours", "trending-up"), ("Catchment", "Distance limits visits", "branch groups", "map-pin"), ("User groups", "Needs differ by age", "event plan", "users"),
                                        ("Trial and control", "Compare similar branches", "pilot design", "search"), ("Workload", "Longer days tire staff", "roster limits", "clock"), ("Equity", "Some areas have less", "phasing order", "scale")]):
        x = 48 + (i % 3)*506; y = 576 + (i//3)*126; p.outline(x, y, 492, 112, lift=True)
        p.T(x + 20, y + 10, 0, a, 21, INK, 800); p.T(x + 20, y + 42, 0, b, 18, MUTE); p.badge(ic, x + 452, y + 36, 21)
        for k, op in ((0, .4), (14, 1)): p.draw(path(f"M{x+20+k},{y+80} l8,0 l10,9 l-10,9 l-8,0 l10,-9 z", fill=pal.a, extra=f"opacity='{op}'"))
        p.T(x + 62, y + 76, 0, c, 18, pal.a, 800)
    return p

def c_tests(pal):
    p = Page(pal, "clean", "A timetable is adopted only if the pilot shows a gain and passes three checks", NAV, 3, 9, running="Sample deck")
    p.heading(48, 190, 500, "1 · Rotate the late night")
    for r in range(5):
        for k in range(5):
            x, y = 48 + k*96, 232 + r*50; on = r == k
            p.fill(x, y, 88, 42, pal.a) if on else p.outline(x, y, 88, 42)
            p.T(x, y + 10, 88, "late" if on else "usual", 15, WHITE if on else MUTE, 800, "center")
    p.T(48, 492, 470, "Each branch takes one late week in turn, so season affects all alike.", 17, INK)
    p.heading(600, 190, 900, "2 · Options tried, smallest change first")
    for i, (a, b) in enumerate([("A", "one late day"), ("B", "two late days"), ("C", "late daily"), ("D", "Sunday"), ("E", "both")]):
        cx = 650 + i*212; p.draw(circle(cx, 290, 50, pal.a if i == 0 else WHITE, pal.tint(pal.a, .4), 2)); p.T(cx - 50, 276, 100, a, 22, WHITE if i == 0 else pal.a, 800, "center")
        p.T(cx - 90, 352, 180, b, 16, MUTE, 500, "center")
        if i < 4: p.block_arrow(cx + 106, 290, "right", pal.a, 32, 40)
    for i, (a, b) in enumerate([("Visits rise clearly", "against the usual timetable"), ("New members appear", "not only the same visitors")]):
        x = 600 + i*482; p.outline(x, 408, 470, 100, lift=True); p.T(x, 428, 470, a, 21, pal.a, 800, "center"); p.T(x, 466, 470, b, 16, INK, 500, "center")
    p.heading(48, 556, 1504, "3 · The chosen timetable still has to pass")
    for i, (a, b) in enumerate([("Affordable", "Fits the staff budget for a full year"), ("Workable", "No shift longer than agreed"), ("Fair", "Small branches gain too")]):
        x = 48 + i*374; p.outline(x, 600, 330, 128, lift=True); p.T(x + 16, 620, 298, a, 21, INK, 800, "center"); p.T(x + 20, 660, 290, b, 16, MUTE, 500, "center"); p.block_arrow(x + 352, 664, "right", pal.g if i < 2 else pal.a, 28, 36)
    p.fill(1170, 600, 382, 128, pal.a, shadow=True); p.badge("award", 1232, 664, 30, "#ffffff", pal.a); p.T(1280, 634, 250, "Adopt<br>it", 26, WHITE, 800)
    p.soft(48, 752, 1504, 54, pal.g, .1); p.T(48, 766, 1504, "If any check fails, move to the next smallest option.", 18, INK, 800, "center")
    return p

def c_numbers(pal):
    p = Page(pal, "clean", "Use is highest near the two large schools and lowest in the outer districts", NAV, 2, 7, "Invented sample data.", running="Sample deck")
    p.heading(48, 186, 600, "Visits by district"); region(p, 48, 226, 600, 590, hot=(0, 3))
    p.heading(690, 186, 400, "Events per year"); p.columns(690, 388, 400, 130, list("12345"), [620, 840, 790, 560, 430], pal.tint(pal.g, .45))
    p.heading(1150, 186, 400, "Loans, thousand per year"); p.columns(1150, 388, 400, 130, list("12345"), [40, 52, 57, 68, 61])
    p.table(690, 430, [320, 170, 170, 200], ["Branch", "Seats", "Members", "Visits a day"],
            [["North", 640, 212, "41"], ["East", 580, 307, "58"], ["South", 410, 155, "49"], ["West", 525, 298, "66"], ["All four", "2,155", 972, "55"]], 40, 17, highlight=(4,))
    p.heading(690, 694, 800, "Profile")
    p.fill(690, 730, 270, 84, pal.a, shadow=True); p.T(690, 738, 270, "66 visits", 28, WHITE, 800, "center"); p.T(690, 780, 270, "a day at the west branch", 14, WHITE, 500, "center")
    for i, (v, c) in enumerate([("38%", "members under 18"), ("12 min", "median walk to a branch")]):
        x = 980 + i*292; p.soft(x, 730, 272, 84, pal.g, .1); p.T(x, 738, 272, v, 28, INK, 800, "center"); p.T(x, 780, 272, c, 14, MUTE, 500, "center")
    return p

def cover(pal, title, sub):
    b = box(0, 0, W, H, f"background:linear-gradient(115deg,{mix(pal.a, '#000000', .25)},{pal.a} 62%,{mix(pal.a, WHITE, .12)})")
    for i in range(14):   # quiet geometry instead of a stock photo; use a real photo when there is one
        for j in range(8):
            if (i*7 + j*3) % 5 < 2: b += box(880 + i*52, 70 + j*52, 46, 46, f"background:{WHITE};opacity:{.03 + ((i + j) % 4)*.025}")
    b += text(96, 250, 0, "PROPOSAL · SAMPLE DECK", 17, pal.tint(pal.x, .6), 800, extra="letter-spacing:2px;")
    b += text(96, 300, 1000, title, 66, WHITE, 800, lh=1.12) + text(96, 510, 900, sub, 24, pal.tint(pal.a, .12), 500, lh=1.45)
    return b + box(96, 690, 90, 6, f"background:{pal.x}") + text(96, 716, 700, "Name of presenter · Organisation · Month Year", 18, WHITE, 600)

if __name__ == "__main__":
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "consult_examples")
    save([d_context(WINE), d_compare(WINE), d_flow(NAVY), d_schedule(NAVY)], out / "dense", pptx=out / "dense.pptx")
    save([cover(PINE, "Opening the library when people can come", "Testing later hours branch by branch, to decide where to extend first"),
          c_roadmap(PINE), c_drivers(NAVY), c_merge(WINE), c_tests(PINE), c_numbers(NAVY)], out / "clean", pptx=out / "clean.pptx")
