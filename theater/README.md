# Engineer Workshops

A pixel-art profile stage that shows the roles in my portfolio as workshops.

![Stage](../assets/theater.gif)

## Roles

![Characters](../assets/crew.png)

| Workshop | Outfit and gear | Status |
|---|---|---|
| Network | Headlamp, LAN cable coil, work vest, tool belt | Completed lab |
| Windows | Shirt, ID badge, radio, glasses | Completed lab |
| Security | Dark glasses, earpiece, inspection tablet | Done in the Windows lab |
| Linux | Beanie, work jacket, tool belt | Planned |
| AWS | Hard hat, hi-vis jacket, blueprint | Planned |
| Dev | Black hoodie, headphones | Public repo commits |

Completed labs have real equipment, and planned roles are drawn as blue blueprints. The speech bubbles use only what is written in the [UNSEEN portfolio](https://hjunsfield.github.io/Portfolio-Site/). The Dev room shows recent commits from public repositories.

## Go back to the previous profile

Open **Actions → Switch profile → Run workflow** and pick `Previous profile`. The stage leaves the README, the old banner and typing text come back, and everything else stays as it is. Pick `Show stage` to bring it back.

The README from before the stage is kept in [README.original.md](README.original.md).

## Make changes

Edit `config.json`, then run **Actions → Refresh stage → Run workflow**.

- When a planned role is finished, change its `status` from `planned` to `lab` and its `note` to `Completed lab`. The blueprint turns into real equipment.
- `text` under `tasks` is the speech bubble. Each role takes up to three, and `at` is the left spot (`a`) or the right spot (`b`). Linux and AWS only have `a`.
- The two link buttons are `assets/button-home.svg` and `assets/button-repos.svg`. Their lettering is stored as outlines, so it stays sharp at any size.
- `exclude` lists repositories whose commits should not appear.

The stage is redrawn at 06:17 KST each day, and only when there is something new. GitHub pauses scheduled runs after 60 days without repository activity. If that happens, turn the workflow back on in the Actions tab.

To draw it yourself, run `pip install pillow` and then `python theater/render.py`.

## Credits

The idea of showing work on a pixel stage comes from [Agent Theater](https://github.com/tarqmamdouh/agent-theater). No code or artwork was taken from it. The font is [Galmuri](https://github.com/quiple/galmuri) (SIL OFL 1.1).
