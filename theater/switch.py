"""Add the stage to the profile README or take it out.  python switch.py on|off|status

Only the stage block is touched, so off brings back exactly what was there before.
"""
import re
import sys
from pathlib import Path

README = Path(__file__).parent.parent / "README.md"
START, END = "<!-- THEATER:START -->", "<!-- THEATER:END -->"
BLOCK = f"""{START}
<p align="center">
  <a href="./theater">
    <img src="./assets/theater.gif" alt="Pixel-art animation of one engineer in six workshops. Network, Windows and Security show completed labs, Linux and AWS are planned, and Dev shows recent public commits." width="100%" />
  </a>
</p>
{END}

"""


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "status"
    text = README.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in text else "\n"
    block = BLOCK.replace("\n", nl)
    has = START in text
    if mode == "on" and not has:
        m = re.search(r"^---[ \t]*\r?$", text, re.M)     # right above the first divider
        at = m.start() if m else 0
        README.write_bytes((text[:at] + block + text[at:]).encode("utf-8"))
    elif mode == "off" and has:
        cut = re.sub(re.escape(START) + r".*?" + re.escape(END) + r"(?:\r?\n){0,2}", "", text, flags=re.S)
        README.write_bytes(cut.encode("utf-8"))
    elif mode not in ("on", "off", "status"):
        sys.exit("usage: python switch.py on|off|status")
    print("stage:", "on" if START in README.read_text("utf-8") else "off")


if __name__ == "__main__":
    main()
