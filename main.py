# A chooser for one-sentence reviews of a restaurant on the Moon.
# A dozen hand-made lines are marked on the brief's five measures, and the best eligible one is polished once and written out.
from hashlib import sha256
from sys import argv, stderr, stdout
import os as _os
LIMIT = 240
IMPORTANCE = (5, 4, 3, 2, 1)
OUT = "/output/entry.txt"
SUCCESS = 0
PROBLEM = 1
CONTESTANTS = [
    {"line": "They call it the Sea of Tranquility, and it is: nothing moves, the soup arrives lukewarm in a pouch, and still I would send anyone here once, because the silence after the last course is the finest digestif on the menu.", "marks": (5, 4, 5, 5, 5)},
    {"line": "The airlock doubles as the coat check, the soup comes in a pouch, and the bill charges for the air I breathed, yet I would still tell a friend to book a table here for the view alone.", "marks": (5, 4, 4, 4, 4)},
    {"line": "I joined the waitlist at the booking desk while Earth rose over the crater rim like a slow blue lantern, and three hours later a waiter in a bouncing suit led me to a bolted-down table, handed me a menu printed on foil, and explained that the kitchen had run out of atmosphere, the bread had never risen, and the tasting menu was seven shades of grey dust with a mint leaf on top, which I ate anyway because the window seat was the best table I have ever had.", "marks": (5, 5, 4, 4, 3)},
    {"line": "The sommelier pairs every course with recycled water poured from a pouch, the chef plates his grey dust amuse-bouche with more confidence than any kitchen in Paris, the waiter apologises that the wine list is one pouch and the bread never rises, and the bill itemises oxygen, water and dust before charging me more than my first car, yet I left full of nothing and happy about it because no restaurant on Earth makes you feel this small.", "marks": (5, 4, 4, 5, 4)},
    {"line": "My spoon floated away before the soup arrived, the waiter caught it in slow motion and apologised that low gravity is not an excuse for bad service, the main course crunched like gravel and tasted faintly of old batteries, and the dessert was a grey powder with a single mint leaf that I paid for by the kilo, which on the Moon is the only honest discount I have ever been given, so I would send anyone here once just to watch their soup try to escape.", "marks": (4, 5, 5, 4, 4)},
    {"line": "Dinner is served in a sealed white dome where the only seasoning is the dust on your boots, the waiter took forty minutes to cross the room in a bouncing suit, the cheese course was advertised as local and aged four billion years and arrived frozen, flavourless and somehow still worth the trip for the view alone, and the bill included a surcharge for breathing that I paid without arguing because the Earthrise from the window is the best table view I have ever had.", "marks": (5, 5, 4, 4, 3)},
    {"line": "They seat you at a table bolted to the floor, serve a seven-course menu in which every dish tastes faintly of dust and old batteries, charge you for the air you breathed while eating it, and hand you a comment card printed on foil, yet the Earthrise from the window is the best table view I have ever had and I have never paid so much for so little and meant every cent of it as a compliment to the room.", "marks": (5, 4, 5, 4, 3)},
    {"line": "The menu promises a restaurant on the Moon and delivers exactly that, a cold room, a slow hopping waiter, a main course of reconstituted dust that crunches like gravel, a bill with a line item for gravity, a dessert of grey powder with a mint leaf, and a sommelier who pairs everything with recycled water, which I paid without arguing because the view was worth it and the silence after the last course was the finest digestif on the menu.", "marks": (4, 5, 4, 5, 4)},
    {"line": "I booked the only restaurant on the Moon expecting theatre and got it, a starter of dust, a main of dust, a dessert of dust with a mint leaf on top, a bill that charges for the oxygen, the dust and the privilege of telling people you ate there, and a waiter who bounces between tables in slow motion apologising that the kitchen has run out of atmosphere, which I forgave because the dining room is a grey dust plain under a black sky and the view alone is worth the trip.", "marks": (5, 4, 4, 4, 4)},
    {"line": "The chef plates each course as if the grey dust outside were a pantry and not a hazard, the waiter floats your wine to the table in a pouch, the bill comes itemised in oxygen, water and dust and totals more than my first car, the bread never rises and the wine list is one pouch of recycled water, yet I left full of nothing and happy about it because the silence after the last course is the finest digestif on the menu.", "marks": (4, 4, 5, 5, 4)},
    {"line": "Our table was a crater rim with Earth hanging over it like a chandelier nobody could afford, the soup came freeze-dried and the bill came itemised in oxygen, the waiter bounced across the dining room in slow motion and apologised that the kitchen had run out of atmosphere, and I have never paid so much for so little and meant every cent of it as a compliment because the window seat showed me Earth rising over the rim like a blue plate I could not reach.", "marks": (5, 5, 3, 4, 4)},
    {"line": "They serve dinner in a dome with no windows except one, the sommelier pairs every course with recycled water, the dessert is a grey powder with a single mint leaf, the bill charges by the kilo, the waiter took forty minutes to cross the room in a bouncing suit, and the cheese course arrived frozen and flavourless, yet I would still send anyone here once because the Earthrise from the window is the best table view I have ever had and the room itself is the meal.", "marks": (4, 5, 4, 4, 4)}]
def tally(marks):
    return sum(weight * mark for weight, mark in zip(IMPORTANCE, marks))
def eligible(line):
    return line == line.strip() and 1 <= len(line) <= LIMIT and "\n" not in line and "\r" not in line and line.count(".") == 1 and line.endswith(".")
def front_runner(rows):
    leader = None
    leader_total = -1
    second_total = -1
    for row in rows:
        total = tally(row["marks"]) if eligible(row["line"]) else -1
        if total > leader_total:
            second_total = leader_total
            leader_total = total
            leader = row["line"]
        elif total > second_total:
            second_total = total
    return leader, leader_total, second_total
def polish(line):
    return line.replace("nothing moves", "nothing smells of cooking", 1)
def run_entry():
    if "--list" in argv:
        for row in CONTESTANTS:
            mark = "ok" if eligible(row["line"]) else "over the gate"
            print(f"{tally(row['marks']):3d}  {len(row['line']):3d}  {row['line']}  {mark}")
        return SUCCESS
    draft, points, runner_up = front_runner(CONTESTANTS)
    if draft is None:
        stderr.write("no eligible line\n")
        return PROBLEM
    if points <= runner_up:
        stderr.write("pick is not decisive\n")
        return PROBLEM
    entry = polish(draft)
    if not eligible(entry):
        stderr.write("polished line fails the gate\n")
        return PROBLEM
    _os.makedirs("/output", exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as handle:
        handle.write(entry)
    with open(OUT, "rb") as handle:
        saved = handle.read()
    if saved != entry.encode("utf-8"):
        stderr.write("written bytes differ from the entry\n")
        return PROBLEM
    stderr.write(f"picked from {len(CONTESTANTS)} lines, score {points}, {len(entry)} chars\n")
    stderr.write(f"sha256: {sha256(entry.encode('utf-8')).hexdigest()}\n")
    stdout.write(entry + "\n")
    return SUCCESS
if __name__ == "__main__": raise SystemExit(run_entry())
