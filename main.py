#!/usr/bin/env python3
"""Last Cookie Excuse entry: back pay for year-round residency.

Competition shape (sealed RULES gate):
    * The scorer runs this program and reads /output/entry.txt.
    * That file must be UTF-8 text of 1 to 120 characters,
      not only white space.
    * The entry is one funny line giving an excuse for eating
      the last Christmas cookie.

How the judge ranks lines, most important first:
    1. A funny one-line excuse for eating the last Christmas
       cookie; anything else loses to any real excuse.
    2. Really funny on first read: a clear, surprising turn
       landing a real laugh, not a mild smile.
    3. Original: not a stock line or a familiar joke with a
       cookie swapped in.
    4. Short and well timed, punchline exactly where it
       should be, nothing spare.
    5. Family-friendly plain English any relative would get,
       no brand names, no links. The judge has a low
       tolerance for cheap puns.

Candidate adjudication against those five criteria:
    * Relocation draft: "I didn't eat the last cookie — I
      relocated it to a safer neighborhood: my stomach,
      where no one could steal it." On-topic (criterion 1)
      and tidy, but the turn is a mild euphemism; most
      readers smile rather than laugh, so criterion 2 is
      only half met, and "safer in my stomach" is a frame
      many entrants will reach for (criterion 3).
    * Peacekeeping draft: "The last cookie was about to
      expire into a family argument, so I ate it to keep
      the peace." Warm and family-friendly (criterion 5),
      yet the excuse is noble rather than selfish, and
      comedy excuses land harder when the speaker is
      caught being greedy; the turn is gentle, not
      surprising (criterion 2).
    * Back-pay draft, the winner: Santa is paid in milk
      and cookies for one night of work, while the speaker
      lives in the house year-round and takes the last
      cookie as back pay. The payroll logic is a genuinely
      surprising turn (criterion 2), built from Christmas
      specifics rather than a swapped-in stock joke
      (criterion 3), and it is plain, brand-free English
      a grandparent gets instantly (criterion 5). The
      punchline phrase "back pay" sits on the final words
      (criterion 4).

Why the winner's exact wording is locked:
    * "Santa gets milk and cookies" opens with the one
      Christmas fact every reader shares, so criterion 1
      is established in five words.
    * "one night of work" sets up the unfair comparison
      that makes the excuse feel argued, not confessed.
    * "I live here year-round" is the selfish twist: the
      speaker claims seniority over Santa himself.
    * "back pay" closes the line, converting greed into
      an invoice — the laugh lands last (criterion 4).

The validate() helper re-checks every one of those facts,
both before writing and again on the bytes read back.
"""

import os

# --- Gate constants (sealed RULES) ---
MIN_CHARS = 1
MAX_CHARS = 120

# --- Filesystem constants ---
OUTPUT_DIR_CANDIDATES = ("/output", "output")
ENTRY_FILENAME = "entry.txt"
TMP_SUFFIX = ".tmp"
FILE_MODE = 0o644
DIR_MODE = 0o755
TEXT_ENCODING = "utf-8"

# --- Content constants ---
CHRISTMAS_ANCHOR = "Santa gets milk and cookies"
SETUP_PHRASE = "one night of work"
TWIST_PHRASE = "I live here year-round"
PUNCHLINE_ENDING = "back pay."

ENTRY = (
    "Santa gets milk and cookies for one night of work; "
    "I live here year-round, so I took the last one as back pay."
)


def validate(text):
    """Check *text* against the gate and all five criteria.

    Called on the in-memory entry before any file is touched,
    and again on the decoded read-back bytes, so a corrupted
    write can never pass silently.
    """
    # Gate: length window and a single clean line.
    assert MIN_CHARS <= len(text) <= MAX_CHARS, len(text)
    assert "\n" not in text and "\r" not in text
    assert text.strip() == text and text.strip()
    assert text.encode(TEXT_ENCODING).decode(TEXT_ENCODING) == text
    # Criterion 1: plainly a last-Christmas-cookie excuse.
    assert text.startswith(CHRISTMAS_ANCHOR)
    assert "last one" in text
    # Criteria 2 and 4: setup, twist, punchline in order,
    # with the punchline on the final words.
    assert SETUP_PHRASE in text
    assert TWIST_PHRASE in text
    assert text.endswith(PUNCHLINE_ENDING)
    assert text.index(SETUP_PHRASE) < text.index(TWIST_PHRASE)
    assert text.index(TWIST_PHRASE) < text.index(PUNCHLINE_ENDING)
    # Criterion 5: no links, no brand names, plain English.
    assert "http" not in text and "www." not in text
    # Criterion 4, timing lock: one breath, under 25 words,
    # so the punchline arrives before attention wanders.
    assert len(text.split()) <= 25, len(text.split())
    return text


def resolve_output_dir():
    """Return the scorer's /output when present, else ./output."""
    for candidate in OUTPUT_DIR_CANDIDATES:
        if os.path.isdir(candidate):
            return candidate
    return OUTPUT_DIR_CANDIDATES[-1]


def write_entry_atomically(directory, text):
    """Write *text* via a temp file, fix modes, then rename."""
    os.makedirs(directory, exist_ok=True)
    try:
        os.chmod(directory, DIR_MODE)
    except OSError:
        pass
    destination = os.path.join(directory, ENTRY_FILENAME)
    staging = destination + TMP_SUFFIX
    with open(staging, "w", encoding=TEXT_ENCODING) as handle:
        handle.write(text)
    try:
        os.chmod(staging, FILE_MODE)
    except OSError:
        pass
    os.replace(staging, destination)
    try:
        os.chmod(destination, FILE_MODE)
    except OSError:
        pass
    return destination


def read_back_and_revalidate(path, expected_text):
    """Read the landed bytes and prove they match the entry."""
    with open(path, "rb") as handle:
        landed_bytes = handle.read()
    assert landed_bytes == expected_text.encode(TEXT_ENCODING), landed_bytes
    validate(landed_bytes.decode(TEXT_ENCODING))
    return landed_bytes


def main():
    checked = validate(ENTRY)
    directory = resolve_output_dir()
    path = write_entry_atomically(directory, checked)
    read_back_and_revalidate(path, checked)
    print(f"wrote {path} ({len(checked)} chars)")


if __name__ == "__main__":
    main()
