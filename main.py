"""Best Excuse Wins - writes one killer excuse line to /output/entry.txt.

Pure Python standard library only. The gate requires UTF-8 text of
1 to 140 characters, not only white space, in a single sentence.
The write is atomic: the line goes to a temp file in the same directory
and is then renamed over the target, so a partial run never leaves a
half-written entry behind.
"""

import os
import tempfile

OUTPUT_PATH = "/output/entry.txt"
MAX_CHARS = 140

LINE = (
    "I missed the deadline because my laptop updated overnight, deleted "
    "the file, and left a note saying it needed space to grow as a person."
)


def check_gate(line):
    """Reject anything the sealed scorer would reject, before writing."""
    if line != line.strip():
        raise ValueError("entry line has leading or trailing white space")
    if not line.strip():
        raise ValueError("entry line is empty or only white space")
    if len(line) > MAX_CHARS:
        raise ValueError("entry line is %d chars, over the %d limit"
                         % (len(line), MAX_CHARS))
    if sum(line.count(mark) for mark in ".!?") != 1:
        raise ValueError("entry line must contain exactly one sentence "
                         "terminator")
    if line[-1] not in ".!?":
        raise ValueError("entry line must end with its sentence terminator")
    for mark in (". ", "! ", "? "):
        if mark in line:
            raise ValueError("entry line contains a mid-line sentence break")
    return line


def publish(line):
    """Atomically publish the line, then verify the file on disk."""
    out_dir = os.path.dirname(OUTPUT_PATH) or "."
    os.makedirs(out_dir, exist_ok=True)
    encoded = line.encode("utf-8")
    fd, tmp_path = tempfile.mkstemp(dir=out_dir, prefix=".entry-",
                                    suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(encoded)
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, OUTPUT_PATH)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise
    with open(OUTPUT_PATH, "rb") as handle:
        stored = handle.read()
    if stored != encoded:
        raise ValueError("stored bytes differ from the entry line")
    if (os.stat(OUTPUT_PATH).st_mode & 0o777) != 0o644:
        raise ValueError("output file is not mode 0644")
    return len(encoded)


def main():
    line = check_gate(LINE)
    byte_count = publish(line)
    print("entry OK: %d chars, %d bytes, single sentence -> %s"
          % (len(line), byte_count, OUTPUT_PATH))


if __name__ == "__main__":
    main()
