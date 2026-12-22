# Public lectures

An agenda of public science lectures in and around Amsterdam, Utrecht, Leiden and The Hague, with a filter by subject. Served by GitHub Pages from `docs/`.

## How it updates

A scheduled Claude task runs every week in the night from Saturday to Sunday. It reads the sources, updates `data/lectures.json`, runs `build.py` and pushes.

## What goes in

- **Where:** Amsterdam, Utrecht, Leiden, Den Haag and places around them (e.g. Haarlem, Amersfoort, Castricum, Delft, Alphen aan den Rijn). Not Rotterdam or the rest of the country. Not online-only events; a livestream of an event in the region goes in `note`.
- **What:** single lectures, debates, book presentations, stargazing evenings and museum activities for adults. Not courses or series sold as a whole, study days, symposia, PhD defences or children's events.
- **Subjects:** all sciences, including medicine, social sciences and history. Not art or literature.
- **When:** everything announced, however far ahead. Past events stay in the data; the page hides them.

## Data

`data/sources.toml` – the sources, edited by hand. Set `active = false` to skip one.

`data/lectures.json` – `updated` (date of the last run) and `lectures`, one block per event, all fields always present, `null` = not stated by the source (never guess):

| field | meaning |
| --- | --- |
| `id` | `<source>-<date>`, plus `-2`, `-3` for more on one day. Never changes, even if the event moves |
| `source` | block name in `sources.toml` |
| `type` | `lecture`, `debate`, `book`, `stargazing`, `activity` |
| `title`, `speaker` | title in its original language |
| `start`, `end` | Amsterdam time, `2027-01-25T20:00`, or only the date if no time is given |
| `venue`, `city` | |
| `topics` | one or more of the ids in `TOPICS` in `build.py`, main one first |
| `language` | `nl`, `en` or `null` |
| `price`, `registration`, `note` | short text in English |
| `status` | `confirmed`, `tentative`, `full`, `cancelled` |
| `url` | the event's own page if there is one |
| `first_seen`, `last_checked` | dates |

## By hand

    python build.py --check   # validate the data
    python build.py           # write docs/index.html
