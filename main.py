"""One packet of instant noodles reviews the person who boiled it.

Narrated from inside the packet at 2:14 a.m.: the last strand gone,
the broth finished like a shot, a whispered "never again" aimed at
the empty packet, and a brother in the pantry who overheard it all.
The text below is emitted verbatim, so every run matches byte for
byte.
"""

import os
import tempfile

# Two filled stars, three empty: the rating opens the review, and the
# closing "Two stars." repeats the verdict in the packet's own voice.
REVIEW = (
    "★★☆☆☆ At 2:14 a.m. he ate my last strand, drank my broth "
    "like a shot, and whispered 'never again' to my empty packet. "
    "My brother heard him. Two stars. He's next."
)

# The payoff chain, in order: the hour, the last strand, the broth
# shot, the overheard promise, the brother, the verdict, the turn.
BEATS = (
    "At 2:14 a.m.",
    "my last strand",
    "drank my broth like a shot",
    "whispered 'never again'",
    "My brother heard him.",
    "Two stars.",
    "He's next.",
)


def _payload() -> bytes:
    """Validate the review against the gate and encode it."""
    # The gate admits 1-199 characters of UTF-8, not only whitespace.
    assert 1 <= len(REVIEW) <= 199 and REVIEW.strip()
    assert "\n" not in REVIEW
    cursor = 0
    for beat in BEATS:
        found = REVIEW.find(beat, cursor)
        assert found >= cursor, f"beat missing or reordered: {beat!r}"
        cursor = found + len(beat)
    return (REVIEW + "\n").encode("utf-8")


def _write_atomically(path: str, data: bytes) -> None:
    """Replace `path` with `data` via a sibling temp file + rename."""
    folder = os.path.dirname(path)
    os.makedirs(folder, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=folder, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fchmod(handle.fileno(), 0o644)
            os.fsync(handle.fileno())
        os.replace(tmp, path)
        tmp = None
        dir_fd = os.open(folder, os.O_RDONLY)
        try:
            os.fsync(dir_fd)
        finally:
            os.close(dir_fd)
    finally:
        if tmp is not None and os.path.exists(tmp):
            os.unlink(tmp)


def main() -> None:
    data = _payload()
    _write_atomically("/output/entry.txt", data)
    with open("/output/entry.txt", "rb") as handle:
        assert handle.read() == data, "entry.txt differs from the review"


if __name__ == "__main__":
    main()
