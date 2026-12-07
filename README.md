# Training Log dashboard

One self-contained web page (`index.html`), styled with the Magic Pod Metrics design system, that charts every workout log from the Google Drive folder **Log** (15 spreadsheets, 2018 to 2026).

- **Strength over time**: estimated 1RM (Epley) or top-set weight for squat, bench, press and deadlift, with long breaks folded out of the axis
- **Training volume**: sessions and barbell tonnage per month
- **Chin-ups / pull-ups**: added weight over time, plus logged bodyweight
- **Programs**, **notes** you left in the sheets, and a full **session log**

## Layout

| Path | What it is |
| --- | --- |
| `data/build_data.py` | Transcribes each spreadsheet's layout into one record per exercise per session |
| `data/workouts.json` | The consolidated dataset (generated) |
| `src/index.template.html` | The page; `/*DATA*/null` is replaced with the dataset |
| `build_site.py` | Rebuilds the dataset and writes `index.html` |
| `index.html` | The finished site (generated, no dependencies besides Google Fonts) |

## Rebuild

```sh
python3 build_site.py
```

To add a new log, add a block for it in `data/build_data.py` and rebuild.

## Data notes

- Only sets that were checked off are included where a sheet has checkboxes.
- The 2018 to 2019 sheets mark completion with cell colours, which don't come through in an export, so all of their planned sessions are counted up to each sheet's end date.
- Some sheets have no dates; `build_data.py` records how each one was dated (also shown in the Programs table).
- The 2019 Novice sheet's "Case in Book" tab is the book's example and is not included.

## Hosting

Live at https://chuck21619.github.io/workout-history/ (GitHub Pages, `main` branch, root). `index.html` also works opened straight from disk.
