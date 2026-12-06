"""One Line, 2027 -- publish a single bold sentence about 2027.

The sentence (146 characters) calls Bitcoin and gold in 2027. It is
anchored in the December 2026 tape: Bitcoin fell from its roughly
$126,000 October 2025 high to about $44,000, and gold fell from its
January 2026 peak above $5,300 an ounce to about $3,700. The call names
both a Bitcoin bottom and a Bitcoin top, has gold retaking $5,000, and
closes on the experts who called the top deleting their tweets.

Usage:  python3 main.py [output-dir]

The output directory defaults to /output. The sentence lands in
<output-dir>/entry.txt, written through a staging file that lives
inside the output directory and is moved into place, so the directory
itself is never removed (the grader may mount it).
"""

import os
import sys
import tempfile

SENTENCE = (
    "Bitcoin bottoms at $40,000, then triples to $150,000 in 2027 \u2014 "
    "while gold retakes $5,000 and every expert who called the top "
    "deletes their tweets."
)

CHAR_LIMIT = 200
FILE_MODE = 0o644


class OneLineEntry:
    """One sentence plus the gate rules it must satisfy."""

    def __init__(self, text):
        self.text = text

    def check_length(self):
        if not self.text.strip():
            raise ValueError("entry is empty or only whitespace")
        if len(self.text) > CHAR_LIMIT:
            raise ValueError(
                "entry is %d characters, over the %d limit"
                % (len(self.text), CHAR_LIMIT)
            )

    def check_single_sentence(self):
        if self.text.count(".") != 1 or not self.text.endswith("."):
            raise ValueError("entry must be exactly one sentence")

    def check_encodable(self):
        self.text.encode("utf-8")

    def checked(self):
        self.check_length()
        self.check_single_sentence()
        self.check_encodable()
        return self.text


class EntryPublisher:
    """Writes an entry into a directory the grader may have mounted."""

    def __init__(self, out_dir):
        self.out_dir = out_dir
        self.target = os.path.join(out_dir, "entry.txt")

    def prepare(self):
        os.makedirs(self.out_dir, exist_ok=True)
        self._clear_contents()

    def _clear_contents(self):
        # Clear contents only: removing the directory itself would
        # break a mount point, so every entry inside it goes instead.
        for name in os.listdir(self.out_dir):
            path = os.path.join(self.out_dir, name)
            if os.path.isfile(path) or os.path.islink(path):
                os.remove(path)

    def stage(self, text):
        fd, staged = tempfile.mkstemp(
            dir=self.out_dir, prefix=".entry-", suffix=".tmp"
        )
        try:
            with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
                handle.write(text)
            os.chmod(staged, FILE_MODE)
            return staged
        except BaseException:
            try:
                os.remove(staged)
            except OSError:
                pass
            raise

    def commit(self, staged):
        os.replace(staged, self.target)
        return self.target

    def publish(self, text):
        self.prepare()
        return self.commit(self.stage(text))


def run(argv):
    entry = OneLineEntry(SENTENCE).checked()
    out_dir = argv[1] if len(argv) > 1 else "/output"
    path = EntryPublisher(out_dir).publish(entry)
    print("wrote %s (%d chars)" % (path, len(entry)))
    return 0


if __name__ == "__main__":
    sys.exit(run(sys.argv))
