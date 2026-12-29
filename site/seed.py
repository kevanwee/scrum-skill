"""Seed the tool library database with 20 tools.

Run: python seed.py

Connects to the database at the DATABASE env var or 'library.db'.
Calls init_db to ensure tables exist, then inserts tools only when
the tools table is empty (COUNT(*) == 0).
"""
import os
from db import init_db, get_db

TOOLS = [
    ("Power Drill",           "Cordless 18V drill/driver",          "Power"),
    ("Circular Saw",          "7\u00bc\" blade, with guard",         "Power"),
    ("Jigsaw",                "Variable speed, includes blades",     "Power"),
    ("Angle Grinder",         "4\u00bd\" disc, 850W",               "Power"),
    ("Random Orbital Sander", "125mm pad, with dust bag",           "Power"),
    ("Hammer",                "16oz claw hammer",                   "Hand"),
    ("Screwdriver Set",       "Flathead and Phillips, 6 piece",     "Hand"),
    ("Hand Saw",              "General-purpose crosscut",           "Hand"),
    ("Chisel Set",            "4 sizes, with mallet",               "Hand"),
    ("Mallet",                "Rubber, 450g",                       "Hand"),
    ("Spade",                 "Full-length D-handle",               "Garden"),
    ("Garden Fork",           "4-tine, full-length",                "Garden"),
    ("Trowel",                "Pointed, stainless steel",           "Garden"),
    ("Rake",                  "12-tine lawn rake",                  "Garden"),
    ("Hoe",                   "Dutch hoe, 150cm handle",            "Garden"),
    ("Pruning Shears",        "Bypass, with safety lock",           "Garden"),
    ("Spirit Level",          "60cm, 3 vials",                      "Measuring"),
    ("Tape Measure",          "8m self-locking",                    "Measuring"),
    ("Combination Square",    "300mm, with spirit level",           "Measuring"),
    ("Step Ladder",           "Aluminium, 6 steps, 150kg rated",    "Ladder"),
]


def main():
    db_path = os.environ.get("DATABASE", "library.db")
    init_db(db_path)
    conn = get_db(db_path)
    try:
        count = conn.execute("SELECT COUNT(*) FROM tools").fetchone()[0]
        if count > 0:
            print(f"Database already has {count} tool(s). Skipping seed.")
            return
        conn.executemany(
            "INSERT INTO tools (name, description, category) VALUES (?, ?, ?)",
            TOOLS,
        )
        conn.commit()
        print(f"Inserted {len(TOOLS)} tools into '{db_path}'.")
    finally:
        if db_path != ":memory:":
            conn.close()


if __name__ == "__main__":
    main()
