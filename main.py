"""Entry program for make.fun's "One Star, Five Stars for the Food".

An alien tourist gives planet Earth a one-star review while admitting
the food was excellent. This module validates that single sentence
against the bounty gate and publishes it to ``entry.txt`` inside the
directory named by ``$MAKEFUN_OUTPUT_DIR`` (``/output`` when unset).

Publishing is atomic and self-checking:

* the text is staged in a temporary file *inside* the output
  directory, so the rename never crosses filesystems (``/tmp`` can be
  a different mount and the rename would fail with ``EXDEV``);
* the staging file is flushed and fsynced before the rename;
* ``os.replace`` swaps it into place in one step;
* the result is chmodded ``0644``, read back from disk, and validated
  a second time before success is reported.
"""

import os
import sys
import unicodedata

ENTRY_TEXT = (
    "One star. The gravity was broken, the locals were loud, and the "
    "queue for the bathroom never moved \u2014 but the noodles alone "
    "were worth the invasion."
)

MAX_CHARS = 200
DEFAULT_OUTPUT_DIR = "/output"

# Code-point ranges that must never appear in a valid entry.
DISALLOWED_RANGES = (
    (0x0080, 0x009F),  # C1 control characters
    (0x2028, 0x2029),  # line and paragraph separators
    (0xFEFF, 0xFEFF),  # byte order mark
)

DISALLOWED_CATEGORIES = ("Cc", "Cf", "Cs", "Zl", "Zp")


def _is_hidden_character(char):
    """True for control, format, separator or surrogate code points.

    A plain space (U+0020) is the only separator allowed; every other
    Unicode space separator is invisible formatting and is rejected.
    """
    code = ord(char)
    if 0xD800 <= code <= 0xDFFF:
        return True
    if any(low <= code <= high for low, high in DISALLOWED_RANGES):
        return True
    category = unicodedata.category(char)
    if category in DISALLOWED_CATEGORIES:
        return True
    return category == "Zs" and char != " "


def _check_shape(text):
    """Gate violations about the text as a whole (length, lines, blank)."""
    problems = []
    if text == "" or text.strip() == "":
        problems.append("entry is empty or whitespace-only")
    if len(text) > MAX_CHARS:
        problems.append(
            "entry is %d characters, over the %d limit" % (len(text), MAX_CHARS)
        )
    if "\n" in text or "\r" in text:
        problems.append("entry must be a single line")
    return problems


def _check_characters(text):
    """Gate violations about individual characters (hidden formatting)."""
    for char in text:
        if _is_hidden_character(char):
            return ["forbidden character U+%04X" % ord(char)]
    return []


def validate_entry(text):
    """Return the list of gate violations for *text* (empty means valid)."""
    if not isinstance(text, str):
        return ["entry is not text"]
    return _check_shape(text) + _check_characters(text)


def _sweep_output_dir(output_dir):
    """Delete stale files inside *output_dir*; the directory itself stays."""
    for name in os.listdir(output_dir):
        path = os.path.join(output_dir, name)
        if os.path.isfile(path) or os.path.islink(path):
            os.unlink(path)


def _stage_and_swap(data, target, staging):
    """Write *data* to *staging*, fsync it, then atomically rename it."""
    with open(staging, "wb") as handle:
        handle.write(data)
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(staging, target)
    os.chmod(target, 0o644)


def publish_entry_atomically(text, output_dir):
    """Validate *text* and atomically publish it as entry.txt."""
    problems = validate_entry(text)
    if problems:
        raise ValueError("invalid entry: " + "; ".join(problems))
    os.makedirs(output_dir, exist_ok=True)
    _sweep_output_dir(output_dir)
    target = os.path.join(output_dir, "entry.txt")
    staging = os.path.join(output_dir, ".entry.txt.tmp")
    data = text.encode("utf-8")
    _stage_and_swap(data, target, staging)
    with open(target, "rb") as handle:
        written = handle.read()
    if written != data:
        raise IOError("entry.txt on disk differs from the staged bytes")
    if validate_entry(written.decode("utf-8")):
        raise IOError("entry.txt on disk failed validation after publish")
    return target


def _resolve_output_dir():
    """Output directory from the environment, defaulting to /output."""
    value = os.environ.get("MAKEFUN_OUTPUT_DIR", DEFAULT_OUTPUT_DIR)
    if value.endswith("entry.txt"):
        value = os.path.dirname(value) or DEFAULT_OUTPUT_DIR
    return value


def main():
    try:
        target = publish_entry_atomically(ENTRY_TEXT, _resolve_output_dir())
    except (ValueError, OSError) as error:
        print("error: %s" % error, file=sys.stderr)
        return 1
    print("wrote %s (%d characters)" % (target, len(ENTRY_TEXT)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
