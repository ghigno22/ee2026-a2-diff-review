"""Builds scenarios.js (used by the web app) and scenarios_review.md (for human review).

Each scenario has 5 rule lines. The code version adds a `def` header, so code line = text line + 1.
`req` = indices of requested changes, `bad` = index of the unintended change (or None).
"""
import json

S = []


def sc(sid, theme, set_, kind, header, code, text, request, req, bad, new_code, new_text):
    S.append(dict(id=sid, theme=theme, set=set_, kind=kind, header=header, code=code, text=text,
                  request=request, req=req, bad=bad, new_code=new_code, new_text=new_text))


# ---------------- Practice ----------------
sc("P1", "Snack bar", 0, "correct", "def snack_price(item):",
   ['if item == "apple": return 1', 'if item == "banana": return 1', 'if item == "cookie": return 2',
    'if item == "sandwich": return 5', 'return 3'],
   ["An apple costs CHF 1.", "A banana costs CHF 1.", "A cookie costs CHF 2.", "A sandwich costs CHF 5.",
    "Any other snack costs CHF 3."],
   "Raise the price of a sandwich from CHF 5 to CHF 6; keep all other prices unchanged.", [3], None,
   {3: 'if item == "sandwich": return 6'}, {3: "A sandwich costs CHF 6."})
sc("P2", "Bus fare", 0, "adjacent", "def bus_fare(age, zones):",
   ["if age < 6: return 0", "if age < 16: return 2", "if zones == 1: return 3", "if zones == 2: return 5",
    "return 7"],
   ["Children younger than 6 travel for free.", "Passengers younger than 16 pay CHF 2.",
    "Other passengers pay CHF 3 for 1 zone.", "Other passengers pay CHF 5 for 2 zones.",
    "Other passengers pay CHF 7 for more zones."],
   "Lower the fare for 2 zones from CHF 5 to CHF 4; keep all other fares unchanged.", [3], 2,
   {3: "if zones == 2: return 4", 2: "if zones == 1: return 2"},
   {3: "Other passengers pay CHF 4 for 2 zones.", 2: "Other passengers pay CHF 2 for 1 zone."})

# ---------------- Set 1 ----------------
sc("S01", "Library loans", 1, "correct", "def loan_days(member, item):",
   ['if item == "dvd": return 7', 'if item == "magazine": return 14', 'if member == "student": return 28',
    'if member == "staff": return 42', "return 21"],
   ["DVDs can be borrowed for 7 days.", "Magazines can be borrowed for 14 days.",
    "Other items can be borrowed by students for 28 days.", "Other items can be borrowed by staff for 42 days.",
    "Everyone else can borrow other items for 21 days."],
   "Increase the loan period for magazines from 14 to 21 days; keep everything else unchanged.", [1], None,
   {1: 'if item == "magazine": return 21'}, {1: "Magazines can be borrowed for 21 days."})
sc("S02", "Gym membership", 1, "correct", "def monthly_fee(age, plan):",
   ["if age < 18: return 25", "if age >= 65: return 30", 'if plan == "basic": return 45',
    'if plan == "premium": return 70', "return 55"],
   ["Members younger than 18 pay CHF 25 per month.", "Members aged 65 or older pay CHF 30 per month.",
    "Other members on the basic plan pay CHF 45 per month.", "Other members on the premium plan pay CHF 70 per month.",
    "All other members pay CHF 55 per month."],
   "Raise the premium plan fee from CHF 70 to CHF 75; keep all other fees unchanged.", [3], None,
   {3: 'if plan == "premium": return 75'}, {3: "Other members on the premium plan pay CHF 75 per month."})
sc("S03", "Parking", 1, "correct", "def parking_fee(hours, weekend):",
   ["if hours <= 1: return 0", "if weekend: return 10", "if hours <= 3: return 4", "if hours <= 6: return 8",
    "return 15"],
   ["Parking for up to 1 hour is free.", "Otherwise, parking on weekends costs CHF 10.",
    "Otherwise, parking for up to 3 hours costs CHF 4.", "Otherwise, parking for up to 6 hours costs CHF 8.",
    "Longer parking costs CHF 15."],
   "Make parking free for up to 2 hours instead of 1 hour, and raise the price for up to 6 hours from CHF 8 to CHF 9; keep everything else unchanged.",
   [0, 3], None,
   {0: "if hours <= 2: return 0", 3: "if hours <= 6: return 9"},
   {0: "Parking for up to 2 hours is free.", 3: "Otherwise, parking for up to 6 hours costs CHF 9."})
sc("S04", "Delivery fees", 1, "correct", "def delivery_fee(total, express):",
   ["if total >= 100: return 0", "if express: return 12", "if total >= 50: return 5", "if total >= 20: return 7",
    "return 9"],
   ["Orders of CHF 100 or more are delivered for free.", "Otherwise, express delivery costs CHF 12.",
    "Otherwise, orders of CHF 50 or more cost CHF 5 to deliver.",
    "Otherwise, orders of CHF 20 or more cost CHF 7 to deliver.", "All other orders cost CHF 9 to deliver."],
   "Raise the free-delivery threshold from CHF 100 to CHF 120, and lower the express fee from CHF 12 to CHF 10; keep everything else unchanged.",
   [0, 1], None,
   {0: "if total >= 120: return 0", 1: "if express: return 10"},
   {0: "Orders of CHF 120 or more are delivered for free.", 1: "Otherwise, express delivery costs CHF 10."})
sc("S05", "Cinema tickets", 1, "adjacent", "def ticket_price(age, day):",
   ["if age < 16: return 10", "if age >= 65: return 12", 'if day == "tuesday": return 11',
    'if day == "saturday": return 18', "return 16"],
   ["Visitors younger than 16 pay CHF 10.", "Visitors aged 65 or older pay CHF 12.",
    "Other visitors pay CHF 11 on Tuesdays.", "Other visitors pay CHF 18 on Saturdays.",
    "All other tickets cost CHF 16."],
   "Lower the Tuesday price from CHF 11 to CHF 9; keep all other prices unchanged.", [2], 3,
   {2: 'if day == "tuesday": return 9', 3: 'if day == "saturday": return 19'},
   {2: "Other visitors pay CHF 9 on Tuesdays.", 3: "Other visitors pay CHF 19 on Saturdays."})
sc("S06", "Bike sharing", 1, "adjacent", "def ride_cost(minutes, member):",
   ["if minutes <= 10: return 0", "if member: return 2", "if minutes <= 30: return 3", "if minutes <= 60: return 5",
    "return 8"],
   ["Rides of up to 10 minutes are free.", "Otherwise, members pay CHF 2 per ride.",
    "Otherwise, rides of up to 30 minutes cost CHF 3.", "Otherwise, rides of up to 60 minutes cost CHF 5.",
    "Longer rides cost CHF 8."],
   "Raise the price of rides of up to 60 minutes from CHF 5 to CHF 6, and of longer rides from CHF 8 to CHF 9; keep everything else unchanged.",
   [3, 4], 2,
   {3: "if minutes <= 60: return 6", 4: "return 9", 2: "if minutes <= 20: return 3"},
   {3: "Otherwise, rides of up to 60 minutes cost CHF 6.", 4: "Longer rides cost CHF 9.",
    2: "Otherwise, rides of up to 20 minutes cost CHF 3."})
sc("S07", "Course fees", 1, "distant", "def course_fee(age, member):",
   ["if age < 12: return 40", "if age < 20: return 60", "if member: return 80", "if age >= 65: return 90",
    "return 120"],
   ["Participants younger than 12 pay CHF 40.", "Participants younger than 20 pay CHF 60.",
    "Other participants who are members pay CHF 80.", "Other participants aged 65 or older pay CHF 90.",
    "All other participants pay CHF 120."],
   "Raise the price for participants younger than 12 from CHF 40 to CHF 45; keep all other prices unchanged.",
   [0], 3,
   {0: "if age < 12: return 45", 3: "if age >= 70: return 90"},
   {0: "Participants younger than 12 pay CHF 45.", 3: "Other participants aged 70 or older pay CHF 90."})
sc("S08", "Phone plans", 1, "distant", "def plan_price(gb, roaming):",
   ["if gb <= 5: return 15", "if gb <= 20: return 25", "if gb <= 50: return 35", "if roaming: return 55",
    "return 45"],
   ["Plans with up to 5 GB cost CHF 15 per month.", "Plans with up to 20 GB cost CHF 25 per month.",
    "Plans with up to 50 GB cost CHF 35 per month.", "Larger plans with roaming cost CHF 55 per month.",
    "All other plans cost CHF 45 per month."],
   "Raise the price of larger plans with roaming from CHF 55 to CHF 59, and of all other plans from CHF 45 to CHF 49; keep everything else unchanged.",
   [3, 4], 0,
   {3: "if roaming: return 59", 4: "return 49", 0: "if gb <= 3: return 15"},
   {3: "Larger plans with roaming cost CHF 59 per month.", 4: "All other plans cost CHF 49 per month.",
    0: "Plans with up to 3 GB cost CHF 15 per month."})

# ---------------- Set 2 ----------------
sc("S09", "Museum entry", 2, "correct", "def museum_price(age, group):",
   ["if age < 6: return 0", "if age < 18: return 8", "if group: return 12", "if age >= 65: return 14",
    "return 18"],
   ["Children younger than 6 enter for free.", "Visitors younger than 18 pay CHF 8.",
    "Other visitors in a group pay CHF 12.", "Other visitors aged 65 or older pay CHF 14.",
    "All other visitors pay CHF 18."],
   "Raise the group price from CHF 12 to CHF 13; keep all other prices unchanged.", [2], None,
   {2: "if group: return 13"}, {2: "Other visitors in a group pay CHF 13."})
sc("S10", "Hotel late check-out", 2, "correct", "def late_checkout_fee(hours, vip):",
   ["if vip: return 0", "if hours <= 1: return 15", "if hours <= 3: return 30", "if hours <= 5: return 50",
    "return 80"],
   ["VIP guests can check out late for free.", "Otherwise, checking out up to 1 hour late costs CHF 15.",
    "Otherwise, checking out up to 3 hours late costs CHF 30.",
    "Otherwise, checking out up to 5 hours late costs CHF 50.", "Later check-outs cost CHF 80."],
   "Raise the fee for check-outs later than 5 hours from CHF 80 to CHF 90; keep all other fees unchanged.",
   [4], None, {4: "return 90"}, {4: "Later check-outs cost CHF 90."})
sc("S11", "Shop discounts", 2, "correct", "def discount_percent(total, member):",
   ["if total >= 200: return 20", "if total >= 100: return 10", "if member: return 5", "if total >= 50: return 2",
    "return 0"],
   ["Purchases of CHF 200 or more get a 20% discount.", "Purchases of CHF 100 or more get a 10% discount.",
    "Other purchases by members get a 5% discount.", "Other purchases of CHF 50 or more get a 2% discount.",
    "All other purchases get no discount."],
   "Lower the threshold for the 10% discount from CHF 100 to CHF 80, and raise the member discount from 5% to 6%; keep everything else unchanged.",
   [1, 2], None,
   {1: "if total >= 80: return 10", 2: "if member: return 6"},
   {1: "Purchases of CHF 80 or more get a 10% discount.", 2: "Other purchases by members get a 6% discount."})
sc("S12", "Luggage fees", 2, "correct", "def luggage_fee(kg, pieces):",
   ["if kg <= 8: return 0", "if pieces > 2: return 60", "if kg <= 23: return 25", "if kg <= 32: return 45",
    "return 100"],
   ["Luggage of up to 8 kg travels for free.", "Otherwise, more than 2 pieces cost CHF 60.",
    "Otherwise, luggage of up to 23 kg costs CHF 25.", "Otherwise, luggage of up to 32 kg costs CHF 45.",
    "Heavier luggage costs CHF 100."],
   "Raise the fee for luggage of up to 32 kg from CHF 45 to CHF 50, and for heavier luggage from CHF 100 to CHF 110; keep everything else unchanged.",
   [3, 4], None,
   {3: "if kg <= 32: return 50", 4: "return 110"},
   {3: "Otherwise, luggage of up to 32 kg costs CHF 50.", 4: "Heavier luggage costs CHF 110."})
sc("S13", "Room booking", 2, "adjacent", "def room_price(hours, weekend):",
   ["if hours <= 2: return 20", "if hours <= 4: return 35", "if weekend: return 70", "if hours <= 8: return 60",
    "return 90"],
   ["Booking a room for up to 2 hours costs CHF 20.", "Booking for up to 4 hours costs CHF 35.",
    "Otherwise, weekend bookings cost CHF 70.", "Otherwise, booking for up to 8 hours costs CHF 60.",
    "Longer bookings cost CHF 90."],
   "Raise the price for up to 2 hours from CHF 20 to CHF 25; keep all other prices unchanged.", [0], 1,
   {0: "if hours <= 2: return 25", 1: "if hours <= 4: return 30"},
   {0: "Booking a room for up to 2 hours costs CHF 25.", 1: "Booking for up to 4 hours costs CHF 30."})
sc("S14", "Ski passes", 2, "adjacent", "def ski_pass(age, days):",
   ["if age < 10: return 0", "if days >= 6: return 250", "if days >= 3: return 140", "if age < 20: return 40",
    "return 55"],
   ["Children younger than 10 ski for free.", "Otherwise, passes for 6 days or more cost CHF 250.",
    "Otherwise, passes for 3 days or more cost CHF 140.", "Otherwise, skiers younger than 20 pay CHF 40.",
    "All other skiers pay CHF 55."],
   "Raise the price of passes for 6 days or more from CHF 250 to CHF 260, and for 3 days or more from CHF 140 to CHF 150; keep everything else unchanged.",
   [1, 2], 3,
   {1: "if days >= 6: return 260", 2: "if days >= 3: return 150", 3: "if age < 18: return 40"},
   {1: "Otherwise, passes for 6 days or more cost CHF 260.", 2: "Otherwise, passes for 3 days or more cost CHF 150.",
    3: "Otherwise, skiers younger than 18 pay CHF 40."})
sc("S15", "Streaming subscription", 2, "distant", "def subscription(screens, student):",
   ["if student: return 6", "if screens == 1: return 10", "if screens == 2: return 14", "if screens <= 4: return 18",
    "return 22"],
   ["Students pay CHF 6 per month.", "Otherwise, 1 screen costs CHF 10 per month.",
    "Otherwise, 2 screens cost CHF 14 per month.", "Otherwise, up to 4 screens cost CHF 18 per month.",
    "More screens cost CHF 22 per month."],
   "Raise the student price from CHF 6 to CHF 7; keep all other prices unchanged.", [0], 3,
   {0: "if student: return 7", 3: "if screens <= 4: return 20"},
   {0: "Students pay CHF 7 per month.", 3: "Otherwise, up to 4 screens cost CHF 20 per month."})
sc("S16", "Car rental deposit", 2, "distant", "def deposit(age, car):",
   ["if age < 25: return 1000", 'if car == "van": return 800', 'if car == "electric": return 600',
    'if car == "small": return 300', "return 500"],
   ["Drivers younger than 25 pay a deposit of CHF 1000.", "Otherwise, vans require a deposit of CHF 800.",
    "Otherwise, electric cars require a deposit of CHF 600.", "Otherwise, small cars require a deposit of CHF 300.",
    "All other cars require a deposit of CHF 500."],
   "Lower the deposit for small cars from CHF 300 to CHF 250, and for all other cars from CHF 500 to CHF 450; keep everything else unchanged.",
   [3, 4], 0,
   {3: 'if car == "small": return 250', 4: "return 450", 0: "if age < 23: return 1000"},
   {3: "Otherwise, small cars require a deposit of CHF 250.", 4: "All other cars require a deposit of CHF 450.",
    0: "Drivers younger than 23 pay a deposit of CHF 1000."})

# ---------------- Checks ----------------
out = []
for s in S:
    changed = set(s["req"]) | ({s["bad"]} if s["bad"] is not None else set())
    assert set(s["new_code"]) == changed == set(s["new_text"]), s["id"]
    if s["kind"] == "correct":
        assert s["bad"] is None
    else:
        d = min(abs(s["bad"] - r) for r in s["req"])
        assert (d == 1) if s["kind"] == "adjacent" else (d >= 3), (s["id"], d)
    for k, v in s["new_code"].items():
        assert v != s["code"][k], (s["id"], k)
    for k, v in s["new_text"].items():
        assert v != s["text"][k], (s["id"], k)
    code_before = [s["header"]] + ["    " + l for l in s["code"]]
    code_after = [s["header"]] + ["    " + s["new_code"].get(i, l) for i, l in enumerate(s["code"])]
    text_before = list(s["text"])
    text_after = [s["new_text"].get(i, l) for i, l in enumerate(s["text"])]
    out.append(dict(id=s["id"], theme=s["theme"], set=s["set"], kind=s["kind"], request=s["request"],
                    nRequested=len(s["req"]), correct=s["bad"] is None,
                    code=dict(before=code_before, after=code_after, target=None if s["bad"] is None else s["bad"] + 1),
                    text=dict(before=text_before, after=text_after, target=s["bad"])))

for st in (1, 2):
    g = [o for o in out if o["set"] == st]
    kinds = [(o["kind"], o["nRequested"]) for o in g]
    assert sorted(kinds) == sorted([("correct", 1)] * 2 + [("correct", 2)] * 2 + [("adjacent", 1), ("adjacent", 2),
                                                                                    ("distant", 1), ("distant", 2)]), st

with open("scenarios.js", "w") as f:
    f.write("// Experiment scenarios: generated by build_scenarios.py. 2 practice + 16 measured tasks per track.\n")
    f.write("// target = index (0-based) of the line with the unintended change, null for correct modifications.\n")
    f.write("const SCENARIOS = " + json.dumps(out, indent=1) + ";\n")


def table(before, after, target):
    rows = []
    for i, (b, a) in enumerate(zip(before, after)):
        mark = "" if a == b else (" ⚠️ **unintended**" if i == target else " ✏️ requested")
        rows.append(f"| {i+1} | `{b}` | `{a}` |{mark} |" if a != b else f"| {i+1} | `{b}` | (same) | |")
    return "| # | Before | After | Change |\n|---|---|---|---|\n" + "\n".join(rows)


md = ["# Scenarios for review\n",
      "| ID | Theme | Set | Type | Requested changes | Correct answer |", "|---|---|---|---|---|---|"]
for o in out:
    md.append(f"| {o['id']} | {o['theme']} | {o['set'] or 'practice'} | {o['kind']} | {o['nRequested']} | "
              f"{'Yes' if o['correct'] else 'No'} |")
for o in out:
    md.append(f"\n## {o['id']} — {o['theme']} ({o['kind']}, set {o['set'] or 'practice'})\n")
    md.append(f"**Request:** {o['request']}\n")
    md.append("**Text track**\n\n" + table(o["text"]["before"], o["text"]["after"], o["text"]["target"]) + "\n")
    md.append("**Code track**\n\n" + table(o["code"]["before"], o["code"]["after"], o["code"]["target"]) + "\n")
open("scenarios_review.md", "w").write("\n".join(md))
print("OK", len(out), "scenarios")
