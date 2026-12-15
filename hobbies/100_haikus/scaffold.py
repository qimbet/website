"""Create a blank haikus.json with numEntries empty haikus (ids 1..numEntries).

Refuses to overwrite an existing haikus.json: the text-message bridge appends
real haikus to that file, and a rerun of this script would erase them.
Pass --force only if you really want to start over.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUTPUT = os.path.join(HERE, "haikus.json")


def generateScaffold(numEntries=100, force=False):
    if os.path.exists(OUTPUT) and not force:
        sys.exit(f"{OUTPUT} already exists; not overwriting (use --force to replace it)")

    defaultTheme = "default.css"
    entries = [
        {"id": i, "lines": ["", "", ""], "theme": defaultTheme}
        for i in range(1, numEntries + 1)
    ]

    with open(OUTPUT, "w") as f:
        json.dump(entries, f, indent=2)


if __name__ == "__main__":
    generateScaffold(force="--force" in sys.argv)
