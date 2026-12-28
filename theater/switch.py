"""Add the stage to the profile README or take it out.  python switch.py on|off|status

The stage takes the place of the top banner, which is kept as a hidden comment.
Off puts the banner back exactly as it was and leaves the rest alone.
"""
import re
import sys
from pathlib import Path

README = Path(__file__).parent.parent / "README.md"
START, END = "<!-- THEATER:START -->", "<!-- THEATER:END -->"
HIDDEN = "<!-- THEATER:BANNER "
STAGE = """<a href="./theater"><img src="./assets/theater.gif" alt="Pixel-art animation of one engineer in six workshops. Network, Windows and Security show completed labs, Linux and AWS are planned, and Dev shows recent public commits." width="100%" /></a>"""
BANNER = re.compile(r"^<img [^>\n]*assets/banner\.jpg[^>\n]*>", re.M)


def turn_on(text, nl):
    """Put the stage where the banner was. The banner line stays in the file as a comment."""
    m = BANNER.search(text)
    if m:
        block = nl.join((START, STAGE, f"{HIDDEN}{m.group(0)} -->", END))
        return text[:m.start()] + block + text[m.end():]
    m = re.search(r"^---[ \t]*\r?$", text, re.M)               # no banner: right above the first divider
    at = m.start() if m else 0
    return text[:at] + nl.join((START, f'<p align="center">{STAGE}</p>', END, "", "")) + text[at:]


def turn_off(text):
    m = re.search(re.escape(START) + r"(.*?)" + re.escape(END), text, re.S)
    if not m:
        return text
    banner = re.search(re.escape(HIDDEN) + r"(.*?) -->", m.group(1), re.S)
    if banner:
        return text[:m.start()] + banner.group(1) + text[m.end():]
    return text[:m.start()] + re.sub(r"\A(?:\r?\n){0,2}", "", text[m.end():])


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "status"
    text = README.read_bytes().decode("utf-8")
    if mode == "on" and START not in text:
        README.write_bytes(turn_on(text, "\r\n" if "\r\n" in text else "\n").encode("utf-8"))
    elif mode == "off":
        README.write_bytes(turn_off(text).encode("utf-8"))
    elif mode not in ("on", "off", "status"):
        sys.exit("usage: python switch.py on|off|status")
    print("stage:", "on" if START in README.read_text("utf-8") else "off")


if __name__ == "__main__":
    main()
