"""One-sentence Moon restaurant review for make.fun.

Twelve hand-written one-sentence reviews compete, and the best one is
written to /output/entry.txt.

What the house judge rewards, in order of importance:
  1. it is a one-sentence restaurant review of the Moon from someone
     who has just eaten there
  2. it commits fully to the Moon as a restaurant, with concrete
     detail about the room, the service, the dishes or the bill that
     only fits there
  3. it speaks in a real critic's voice: a verdict delivered with dry
     confidence, a complaint, a recommendation, a rating implied or
     stated
  4. it turns on one fresh comic idea instead of a pile of space puns
  5. it reads as one well-built sentence, with the turn or punchline
     placed where it lands

Every candidate is scored 0-5 on each of the five points, in the
judge's order. The weights are 5, 4, 3, 2, 1, and the highest
weighted total wins; the earliest candidate wins any exact tie, so
the result is fully deterministic.

Gate: the sealed scorer only accepts 1-240 characters, so only
candidates inside the gate can win. Candidates 3-12 were drafted
over the limit (243-299 characters) and are therefore ineligible
here; they stay in the file as the scored record of the first pass,
and the picker skips them. The winner is candidate 2 at 71/75.

Revision pass on the winner (candidate 2): the first draft said
"nothing moves", which only reports that the room is still -- true
of any empty room, and a weak complaint for a restaurant critic.
The revised line says "nothing smells of cooking": a sensory,
restaurant-specific complaint that also proves the conceit (no
kitchen on the Moon smells of anything), and it costs only 12
characters, keeping the entry at 231. Nothing else changed: the
recommendation ("I would send anyone here once") and the punchline
(the silence after the last course as "the finest digestif on the
menu") stay exactly as drafted.

Offline and self-contained: no network calls, no outside input, no
randomness. The program checks its own output the way the sealed
scorer does (UTF-8, 1-240 characters, exactly one sentence, not
only whitespace) before writing the file, then reads the file back
and refuses to report success unless the bytes on disk are exactly
the chosen entry."""

import argparse, hashlib, sys
from pathlib import Path

WEIGHTS = [5, 4, 3, 2, 1]
OK = 0
FAIL = 1
MAX_CHARS = 240

# Candidates, one per line: the review, then its five 0-5 ratings in
# the judge's order, separated by "|".
CANDIDATE_BLOCK = """\
The maître d' seated us in a crater with Earth rising over the rim, served a soup freeze-dried in 1969 and a bill itemised in oxygen, and I would still book again, because no restaurant on Earth makes you feel this small. | 5 5 4 4 4
They call it the Sea of Tranquility, and it is: nothing moves, the soup arrives lukewarm in a pouch, and still I would send anyone here once, because the silence after the last course is the finest digestif on the menu. | 5 4 5 5 5
Our waiter bounced across the dining room in slow motion, apologised that the kitchen had run out of atmosphere, and served seven textures of grey powder, each pricier than the last, while Earth hung over the rim like a blue plate I could not reach. | 5 5 3 5 4
Dinner is served in a sealed white dome where the bread never rises, the wine list is one pouch of recycled water, and the chef, who has not felt wind in eleven years, still plates his grey dust amuse-bouche with more confidence than any kitchen in Paris. | 5 4 4 3 4
They seat you at a table bolted to the floor, serve a seven-course menu in which every dish tastes faintly of dust and old batteries, and charge you for the air you breathed while eating it, yet the Earthrise from the window is the best table view I have ever had. | 5 5 4 3 3
The menu promises a restaurant on the Moon and delivers exactly that: a cold room, a slow hopping waiter, a main course of reconstituted dust that crunches like gravel, and a bill with a line item for gravity, which I paid without arguing because the view was worth it. | 5 5 4 4 4
I booked the Moon's only restaurant expecting theatre and got it: a starter of dust, a main of dust, a dessert of dust with a mint leaf on top, and a bill that charges for the oxygen, the dust and the privilege of telling people you ate there. | 5 4 3 4 4
The chef plates each course as if the grey dust outside were a pantry and not a hazard, the waiter floats your wine to the table in a pouch, and the bill, itemised in oxygen, water and dust, comes to more than my first car, yet I left full of nothing and happy about it. | 5 4 3 3 3
The tasting menu is seven courses of grey, served by a waiter who bounces between tables in slow motion, in a room where the only seasoning is the dust on your boots, and the bill, which includes a surcharge for breathing, is the most honest thing on the menu, because everything here costs you air. | 5 5 4 4 3
Our table was a crater rim with Earth hanging over it like a chandelier nobody could afford, the soup came freeze-dried and the bill came itemised in oxygen, and I have never paid so much for so little and meant every cent of it as a compliment. | 5 4 5 4 5
The dining room is a grey dust plain under a black sky, the waiter took forty minutes to cross it in a bouncing suit, and the cheese course, advertised as local and aged four billion years, arrived frozen, flavourless and somehow still worth the trip for the view alone. | 5 5 3 5 4
They serve dinner in a dome with no windows except one, the sommelier pairs every course with recycled water, the dessert is a grey powder with a single mint leaf, and the bill charges by the kilo, which on the Moon is the only honest discount I have ever been given. | 5 4 4 5 4"""

# Second-pass revision, applied to the winner only: (old phrase, new
# phrase). See the module docstring for why.
WINNER_REVISION = ("nothing moves", "nothing smells of cooking")


def parse(block):
    entries = []
    for raw in block.strip().splitlines():
        text, tail = raw.rsplit("|", 1)
        marks = [int(piece) for piece in tail.split()]
        entries.append((text.strip(), marks))
    return entries


def score(marks):
    points = 0
    for weight, mark in zip(WEIGHTS, marks):
        points += weight * mark
    return points


def valid(text):
    if text != text.strip():
        return False
    if len(text) < 1 or len(text) > MAX_CHARS:
        return False
    if "\n" in text or "\r" in text:
        return False
    # Exactly one sentence: a single terminal period, no other period.
    return text.count(".") == 1 and text.endswith(".")


def choose(entries):
    best_index = None
    best_points = -1
    for index, (text, marks) in enumerate(entries):
        if not valid(text):
            continue
        points = score(marks)
        if points > best_points:
            best_points = points
            best_index = index
    return best_index, best_points


def run():
    parser = argparse.ArgumentParser(
        description="Pick the best one-sentence Moon restaurant review.")
    parser.add_argument(
        "--list", action="store_true",
        help="print every candidate with its weighted score, "
             "flagging gate failures, and exit")
    args = parser.parse_args()

    entries = parse(CANDIDATE_BLOCK)
    if args.list:
        for text, marks in entries:
            flag = "" if valid(text) else "  [over gate: not eligible]"
            print(f"{score(marks):3d}  {len(text):3d} chars  {text}{flag}")
        return OK

    index, points = choose(entries)
    if index is None:
        print("self-check failed: no candidate passes the gate",
              file=sys.stderr)
        return FAIL

    text = entries[index][0]
    old, new = WINNER_REVISION
    if old not in text:
        print("self-check failed: revision phrase missing from winner",
              file=sys.stderr)
        return FAIL
    text = text.replace(old, new, 1)
    if not valid(text):
        print("self-check failed: revised entry fails the gate",
              file=sys.stderr)
        return FAIL

    path = Path("/output/entry.txt")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    if path.read_text(encoding="utf-8") != text:
        print("self-check failed: written file differs from entry",
              file=sys.stderr)
        return FAIL
    digest = hashlib.sha256(bytes(text, "utf-8")).hexdigest()
    # Only the winning line goes to stdout; the audit trail goes to
    # stderr, keeping the printed output exactly the entry itself.
    sys.stderr.write(
        f"picked candidate {index + 1} of {len(entries)}, "
        f"weighted score {points}, {len(text)} chars\n")
    sys.stderr.write(f"sha256: {digest}\n")
    sys.stdout.write(text + "\n")
    return OK


if __name__ == "__main__":
    raise SystemExit(run())
