# Aarav Parakh, personal site

My portfolio: a galaxy made of dots that turns into a pen and then a portrait as you scroll, plus my notes, projects and contact links.

The whole site is one file, `index.html`. Open it in a browser and it works, with nothing to install and nothing loaded from other sites.

## What each file does

| File | What it is |
|---|---|
| `index.html` | The finished site. Made by `build.py`, so don't edit it by hand. |
| `src.html` | The page itself: layout, styles, animations and the dot portrait code. |
| `content.json` | Notes and projects: titles, summaries, links and images. |
| `posts/` | The full text of longer notes. |
| `images/` | Project screenshots and the photo in the top left corner. |
| `palettes.json` | Color schemes. `"use"` picks the one the site shows. |
| `scroll.js` | Makes scrolling settle on a section and the menu links glide. |
| `portrait.bin` | The portrait's dots. |
| `collar.py` | Labels the dots as skin, shirt or jacket. Only needed if the portrait changes. |
| `glasses.py` | Fits the glasses to the nose. Already applied, kept for reference. |
| `vercel.json` | Tells Vercel to rebuild the site after every change. |
| `build.py` | Puts everything together into `index.html`. |

## How to change something

1. Edit `content.json`, `posts/` or `palettes.json` (or `src.html` for the design).
2. Run `python3 build.py`. It needs Python 3 and nothing else.
3. Open `index.html` to check it.
4. Save the change with a short, plain message:

```
git add -A
git commit -m "Add note about ..."
```

To try the other color schemes, run `python3 build.py --colors` and open `colors.html`.

## Editing on GitHub

You can also edit `posts/`, `content.json` or `palettes.json` right on GitHub, even from a phone. Every change to `main` makes Vercel rebuild the site (see `vercel.json`), and it is live a minute or so later. If a change has a mistake that breaks the build, the site stays as it was.

## Looking back

[CHANGELOG.md](CHANGELOG.md) explains every version in plain words. Each one has a tag, `v0` to `v31`.

```
git log --oneline              list every change
git show v16 --stat            see what changed in one version
git show v5:index.html > old.html    get an old version of the site to open
```
