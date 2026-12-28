"""Add the stage to the profile README or take it out.  python switch.py on|off|status

The stage takes the place of the old header (banner and typing text), which is kept as a hidden
comment. Off puts that header back exactly as it was and leaves the rest alone.
"""
import re
import sys
from pathlib import Path

README = Path(__file__).parent.parent / "README.md"
START, END = "<!-- THEATER:START -->", "<!-- THEATER:END -->"
HIDDEN = "<!-- THEATER:HIDDEN"
STAGE = """<a href="./theater"><img src="./assets/theater.gif" alt="Pixel-art animation of one engineer in six workshops. Network, Windows and Security show completed labs, Linux and AWS are planned, and Dev shows recent public commits." width="100%" /></a>"""
BANNER = re.compile(r"^<img [^>\n]*assets/banner\.jpg[^>\n]*>", re.M)
CREW = """<a href="./theater"><img src="./assets/crew-strip.png" alt="The six roles: Network, Windows, Security, Linux, AWS and Dev" width="100%" /></a>"""
BUTTON = re.compile(r'<a [^>]*href="([^"]+)"[^>]*>\s*<img [^>]*img\.shields\.io[^>]*>\s*</a>')
PICTURES = (("button-home.png", "홈페이지"), ("button-repos.png", "저장소"))


def turn_on(text, nl):
    """Show the link buttons, the stage and the characters. The old header stays in the file as a comment."""
    m = BANNER.search(text)
    end = text.find("</div>", m.end()) if m else -1
    if end < 0:                                                    # no header to replace: right above the first divider
        m = re.search(r"^---[ \t]*\r?$", text, re.M)
        at = m.start() if m else 0
        return text[:at] + nl.join((START, f'<p align="center">{STAGE}</p>', END, "", "")) + text[at:]
    header = text[m.start():end].rstrip()
    # the links come from the old buttons; the two halves touch, so nothing may stand between them
    buttons = "".join(f'<a href="{url}"><img src="./assets/{file}" alt="{name}" width="50%" /></a>'
                      for url, (file, name) in zip(BUTTON.findall(header), PICTURES))
    block = nl.join((START, buttons, "", STAGE, CREW, "", HIDDEN, header.replace("-->", "--&gt;"), "-->", END))
    return text[:m.start()] + block + text[m.start() + len(header):]


def turn_off(text):
    m = re.search(re.escape(START) + r"(.*?)" + re.escape(END), text, re.S)
    if not m:
        return text
    header = re.search(re.escape(HIDDEN) + r"\r?\n(.*?)\r?\n-->", m.group(1), re.S)
    if header:
        return text[:m.start()] + header.group(1).replace("--&gt;", "-->") + text[m.end():]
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
