"""Write data/entities.tsv and data/relationships.tsv from the reading (P1-P14).

Every fact below is taken from one page of data/reading.md; the page code is
stored on each node and explicit relationship. Run: python -m src.make_tsv
"""
import csv
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"

# id, class (most specific ontology class), name, alias, entry_year, quidditch_position, page
STUDENTS = [
    ("harry", "Harry Potter", "", 1991, "Seeker", "P1"),
    ("ron", "Ron Weasley", "", 1991, "Keeper", "P1"),
    ("hermione", "Hermione Granger", "", 1991, "", "P1"),
    ("neville", "Neville Longbottom", "", 1991, "", "P1"),
    ("fred", "Fred Weasley", "", 1989, "Beater", "P2"),
    ("george", "George Weasley", "", 1989, "Beater", "P2"),
    ("ginny", "Ginny Weasley", "", 1992, "Seeker", "P2"),
    ("percy", "Percy Weasley", "", 1987, "", "P2"),
    ("draco", "Draco Malfoy", "", 1991, "Seeker", "P3"),
    ("vincent", "Vincent Crabbe", "", 1991, "", "P3"),
    ("gregory", "Gregory Goyle", "", 1991, "", "P3"),
    ("cho", "Cho Chang", "", 1990, "Seeker", "P4"),
    ("luna", "Luna Lovegood", "", 1992, "", "P4"),
    ("cedric", "Cedric Diggory", "", 1989, "Seeker", "P5"),
    ("justin", "Justin Finch-Fletchley", "", 1991, "", "P5"),
    ("seamus", "Seamus Finnigan", "", 1991, "", "P9"),
    ("dean", "Dean Thomas", "", 1991, "", "P9"),
    ("parvati", "Parvati Patil", "", 1991, "", "P9"),
    ("padma", "Padma Patil", "", 1991, "", "P9"),
    ("terry", "Terry Boot", "", 1991, "", "P9"),
    ("oliver", "Oliver Wood", "", 1987, "Keeper", "P9"),
    ("lee", "Lee Jordan", "", 1989, "", "P9"),
    ("pansy", "Pansy Parkinson", "", 1991, "", "P9"),
    ("blaise", "Blaise Zabini", "", 1991, "", "P9"),
    ("ernie", "Ernie Macmillan", "", 1991, "", "P9"),
    ("hannah", "Hannah Abbott", "", 1991, "", "P9"),
    ("susan", "Susan Bones", "", 1991, "", "P9"),
]
OTHERS = [
    # Staff and headmasters
    ("dumbledore", "Headmaster", "Albus Dumbledore", "", "P7"),
    ("snape", "Headmaster", "Severus Snape", "", "P7"),
    ("umbridge", "Headmaster", "Dolores Umbridge", "", "P8"),
    ("mcgonagall", "Staff", "Minerva McGonagall", "", "P7"),
    ("flitwick", "Staff", "Filius Flitwick", "", "P7"),
    ("sprout", "Staff", "Pomona Sprout", "", "P7"),
    ("hagrid", "Staff", "Rubeus Hagrid", "", "P7"),
    ("slughorn", "Staff", "Horace Slughorn", "", "P7"),
    ("lupin", "Staff", "Remus Lupin", "", "P8"),
    ("quirrell", "Staff", "Quirinus Quirrell", "", "P8"),
    ("lockhart", "Staff", "Gilderoy Lockhart", "", "P8"),
    # Other persons
    ("james", "Person", "James Potter", "", "P11"),
    ("lily", "Person", "Lily Potter", "Lily Evans", "P11"),
    ("sirius", "Person", "Sirius Black", "", "P11"),
    ("peter", "Person", "Peter Pettigrew", "", "P11"),
    ("arthur", "Person", "Arthur Weasley", "", "P12"),
    ("molly", "Person", "Molly Weasley", "", "P12"),
    ("bill", "Person", "Bill Weasley", "", "P12"),
    ("charlie", "Person", "Charlie Weasley", "", "P12"),
    ("pollux", "Person", "Pollux Black", "", "P13"),
    ("walburga", "Person", "Walburga Black", "", "P13"),
    ("orion", "Person", "Orion Black", "", "P13"),
    ("cygnus", "Person", "Cygnus Black", "", "P13"),
    ("regulus", "Person", "Regulus Black", "", "P13"),
    ("bellatrix", "Person", "Bellatrix Lestrange", "", "P13"),
    ("andromeda", "Person", "Andromeda Tonks", "", "P13"),
    ("narcissa", "Person", "Narcissa Malfoy", "", "P13"),
    ("lucius", "Person", "Lucius Malfoy", "", "P13"),
    ("tonks", "Person", "Nymphadora Tonks", "", "P13"),
    ("teddy", "Person", "Teddy Lupin", "", "P13"),
    ("scorpius", "Person", "Scorpius Malfoy", "", "P13"),
    ("voldemort", "Person", "Lord Voldemort", "Tom Riddle", "P6"),
    # Founders and ghosts
    ("godric", "Founder", "Godric Gryffindor", "", "P6"),
    ("helga", "Founder", "Helga Hufflepuff", "", "P6"),
    ("rowena", "Founder", "Rowena Ravenclaw", "", "P6"),
    ("salazar", "Founder", "Salazar Slytherin", "", "P6"),
    ("nick", "Ghost", "Nearly Headless Nick", "", "P6"),
    ("baron", "Ghost", "Bloody Baron", "", "P6"),
    ("friar", "Ghost", "Fat Friar", "", "P6"),
    ("greylady", "Ghost", "Grey Lady", "Helena Ravenclaw", "P6"),
    # Groups and subjects
    ("hogwarts", "School", "Hogwarts", "Hogwarts School of Witchcraft and Wizardry", "P6"),
    ("gryffindor", "House", "Gryffindor", "", "P1"),
    ("slytherin", "House", "Slytherin", "", "P3"),
    ("ravenclaw", "House", "Ravenclaw", "", "P4"),
    ("hufflepuff", "House", "Hufflepuff", "", "P5"),
    ("order", "Organization", "Order of the Phoenix", "", "P11"),
    ("deatheaters", "Organization", "Death Eaters", "", "P11"),
    ("da", "Organization", "Dumbledore's Army", "", "P10"),
    ("potions", "Subject", "Potions", "", "P7"),
    ("transfiguration", "Subject", "Transfiguration", "", "P7"),
    ("charms", "Subject", "Charms", "", "P7"),
    ("herbology", "Subject", "Herbology", "", "P7"),
    ("dada", "Subject", "Defence Against the Dark Arts", "", "P8"),
    ("comc", "Subject", "Care of Magical Creatures", "", "P7"),
]

# (from, TYPE, to, page). Symmetric relations are stored once, in the order chosen below.
R = []


def add(rel, page, *pairs):
    for a, b in pairs:
        R.append((a, rel, b, page))


# MEMBER_OF (Person -> House)
add("MEMBER_OF", "P1", *[(s, "gryffindor") for s in ("harry", "ron", "hermione", "neville")])
add("MEMBER_OF", "P2", *[(s, "gryffindor") for s in ("fred", "george", "ginny", "percy")])
add("MEMBER_OF", "P3", *[(s, "slytherin") for s in ("draco", "vincent", "gregory")])
add("MEMBER_OF", "P4", ("cho", "ravenclaw"), ("luna", "ravenclaw"))
add("MEMBER_OF", "P5", ("cedric", "hufflepuff"), ("justin", "hufflepuff"))
add("MEMBER_OF", "P9",
    ("seamus", "gryffindor"), ("dean", "gryffindor"), ("parvati", "gryffindor"),
    ("padma", "ravenclaw"), ("terry", "ravenclaw"),
    ("pansy", "slytherin"), ("blaise", "slytherin"),
    ("ernie", "hufflepuff"), ("hannah", "hufflepuff"), ("susan", "hufflepuff"),
    ("oliver", "gryffindor"))
add("MEMBER_OF", "P10", ("lee", "gryffindor"))
add("MEMBER_OF", "P6", ("voldemort", "slytherin"))
add("MEMBER_OF", "P7",
    ("mcgonagall", "gryffindor"), ("snape", "slytherin"), ("flitwick", "ravenclaw"),
    ("sprout", "hufflepuff"), ("hagrid", "gryffindor"), ("slughorn", "slytherin"),
    ("dumbledore", "gryffindor"))
add("MEMBER_OF", "P8", ("lupin", "gryffindor"))
add("MEMBER_OF", "P11", ("james", "gryffindor"), ("lily", "gryffindor"),
    ("sirius", "gryffindor"), ("peter", "gryffindor"))
add("MEMBER_OF", "P12", ("arthur", "gryffindor"), ("molly", "gryffindor"),
    ("bill", "gryffindor"), ("charlie", "gryffindor"))
add("MEMBER_OF", "P13", ("regulus", "slytherin"), ("bellatrix", "slytherin"),
    ("narcissa", "slytherin"), ("lucius", "slytherin"), ("tonks", "hufflepuff"))

# Friendships and siblings from Assignment 4 (P1, P2)
add("FRIEND_OF", "P1", ("harry", "hermione"), ("harry", "ron"), ("hermione", "ron"))
WEASLEY5 = ["fred", "george", "ginny", "percy", "ron"]
add("SIBLING_OF", "P2", *[(a, b) for i, a in enumerate(WEASLEY5) for b in WEASLEY5[i + 1:]])

# P6 founders, ghosts, heir
add("FOUNDED", "P6", ("godric", "gryffindor"), ("helga", "hufflepuff"),
    ("rowena", "ravenclaw"), ("salazar", "slytherin"))
add("PART_OF", "P6", *[(h, "hogwarts") for h in ("gryffindor", "slytherin", "ravenclaw", "hufflepuff")])
add("GHOST_OF", "P6", ("nick", "gryffindor"), ("baron", "slytherin"),
    ("friar", "hufflepuff"), ("greylady", "ravenclaw"))
add("CHILD_OF", "P6", ("greylady", "rowena"))
add("HEIR_OF", "P6", ("voldemort", "salazar"))

# P7 heads of house, subjects, Hagrid
add("HEAD_OF_HOUSE", "P7", ("mcgonagall", "gryffindor"), ("snape", "slytherin"),
    ("flitwick", "ravenclaw"), ("sprout", "hufflepuff"), ("slughorn", "slytherin"))
add("TEACHES", "P7", ("mcgonagall", "transfiguration"), ("snape", "potions"),
    ("flitwick", "charms"), ("sprout", "herbology"), ("hagrid", "comc"),
    ("slughorn", "potions"), ("dumbledore", "transfiguration"))
add("FRIEND_OF", "P7", ("hagrid", "harry"))

# P8 Defence Against the Dark Arts and headmasters
add("TEACHES", "P8", ("quirrell", "dada"), ("lockhart", "dada"), ("lupin", "dada"),
    ("umbridge", "dada"), ("snape", "dada"))
add("HEADMASTER_OF", "P8", ("dumbledore", "hogwarts"), ("umbridge", "hogwarts"),
    ("snape", "hogwarts"))

# P9 friendships and twins
add("FRIEND_OF", "P9", ("dean", "seamus"), ("fred", "lee"), ("george", "lee"))
add("SIBLING_OF", "P9", ("padma", "parvati"))

# P10 Dumbledore's Army, rivalry, friends
add("LEADS", "P10", ("harry", "da"), ("neville", "da"), ("ginny", "da"), ("luna", "da"))
DA = ["harry", "ron", "hermione", "neville", "ginny", "fred", "george", "lee", "dean",
      "seamus", "parvati", "luna", "cho", "padma", "terry", "ernie", "hannah", "susan", "justin"]
add("BELONGS_TO", "P10", *[(s, "da") for s in DA])
add("RIVAL_OF", "P10", ("draco", "harry"))
add("FRIEND_OF", "P10", ("draco", "vincent"), ("draco", "gregory"), ("ginny", "luna"))

# P11 Potters and Marauders
add("MARRIED_TO", "P11", ("james", "lily"))
add("CHILD_OF", "P11", ("harry", "james"), ("harry", "lily"))
MARAUDERS = ["james", "sirius", "lupin", "peter"]
add("FRIEND_OF", "P11", *[(a, b) for i, a in enumerate(MARAUDERS) for b in MARAUDERS[i + 1:]])
add("FRIEND_OF", "P11", ("lily", "snape"))
add("GODFATHER_OF", "P11", ("sirius", "harry"))
add("BELONGS_TO", "P11", *[(p, "order") for p in ("james", "lily", "sirius", "lupin", "peter")])
add("BELONGS_TO", "P11", ("peter", "deatheaters"))
add("ENEMY_OF", "P11", ("harry", "voldemort"))

# P12 Weasleys
add("MARRIED_TO", "P12", ("arthur", "molly"), ("ron", "hermione"), ("harry", "ginny"))
WEASLEY7 = ["bill", "charlie", "percy", "fred", "george", "ron", "ginny"]
add("CHILD_OF", "P12", *[(c, p) for c in WEASLEY7 for p in ("arthur", "molly")])
add("BELONGS_TO", "P12", *[(p, "order") for p in ("arthur", "molly", "bill", "charlie")])

# P13 House of Black
add("CHILD_OF", "P13", ("walburga", "pollux"), ("cygnus", "pollux"),
    ("sirius", "orion"), ("sirius", "walburga"), ("regulus", "orion"), ("regulus", "walburga"),
    ("bellatrix", "cygnus"), ("andromeda", "cygnus"), ("narcissa", "cygnus"),
    ("draco", "lucius"), ("draco", "narcissa"), ("scorpius", "draco"),
    ("tonks", "andromeda"), ("teddy", "tonks"), ("teddy", "lupin"))
add("MARRIED_TO", "P13", ("orion", "walburga"), ("lucius", "narcissa"), ("lupin", "tonks"))
add("BELONGS_TO", "P13", ("regulus", "deatheaters"), ("bellatrix", "deatheaters"),
    ("lucius", "deatheaters"), ("draco", "deatheaters"), ("tonks", "order"))
add("GODFATHER_OF", "P13", ("harry", "teddy"))

# P14 Order and Death Eaters
add("LEADS", "P14", ("dumbledore", "order"), ("voldemort", "deatheaters"))
add("BELONGS_TO", "P14", *[(p, "order") for p in ("mcgonagall", "hagrid", "snape")])
add("BELONGS_TO", "P14", ("snape", "deatheaters"))


def main():
    with (DATA / "entities.tsv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["id", "class", "name", "alias", "entry_year", "quidditch_position", "source", "entry_year_source"])
        for i, n, a, y, q, p in STUDENTS:
            w.writerow([i, "Student", n, a, y, q, p, "P9"])
        for i, c, n, a, p in OTHERS:
            w.writerow([i, c, n, a, "", "", p, ""])
    ids = {s[0] for s in STUDENTS} | {o[0] for o in OTHERS}
    seen = set()
    with (DATA / "relationships.tsv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["from", "type", "to", "source", "period"])
        for a, t, b, p in R:
            assert a in ids and b in ids, (a, b)
            key = (t, a, b) if t not in SYMMETRIC else (t, *sorted((a, b)))
            assert key not in seen, key
            seen.add(key)
            period = ("original group" if a == "harry" else "Harry’s seventh year") if t == "LEADS" and b == "da" else ""
            w.writerow([a, t, b, p, period])
    print(len(ids), "nodes,", len(R), "explicit relationships")


SYMMETRIC = {"FRIEND_OF", "SIBLING_OF", "MARRIED_TO", "RIVAL_OF", "ENEMY_OF"}

if __name__ == "__main__":
    main()
