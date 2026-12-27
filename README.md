# Science lectures and events

An agenda of public science lectures in and around Amsterdam, Utrecht, Leiden and The Hague, with a filter by subject. Served by GitHub Pages from `docs/`.

## How it updates

A scheduled Claude task runs every week in the night from Saturday to Sunday. It reads the sources, updates `data/lectures.json`, runs `build.py` and pushes.

## What goes in

- **Where:** Amsterdam, Utrecht, Leiden, Den Haag and places around them (e.g. Haarlem, Amersfoort, Castricum, Delft, Alphen aan den Rijn). Not Rotterdam or the rest of the country. Not online-only events, except free HOVO lectures; a livestream of an event in the region goes in `note`.
- **What:** single lectures, lecture series (also if sold as a whole, like Govert Schilling's), debates, book presentations, stargazing evenings and museum activities for adults. From HOVO only what is free. Not courses (HOVO, Sonnenborgh), study days, symposia, PhD defences or children's events.
- **Subjects:** all sciences, including medicine, social sciences and history. Not art or literature.
- **When:** everything announced, however far ahead. Past events stay in the data; the page hides them.

## Data

`data/sources.toml` – the sources, edited by hand. Set `active = false` to skip one. The scheduled task has the same addresses in its own instructions, each with a web search: at night it can only be sure to open pages that a search in the same run returned. When you add a source or change an address, have that task updated too.

`data/lectures.json` – `updated` (date of the last run) and `lectures`, one block per event, all fields always present, `null` = not stated by the source (never guess):

| field | meaning |
| --- | --- |
| `id` | `<source>-<date>`, plus `-2`, `-3` for more on one day. Never changes, even if the event moves |
| `source` | block name in `sources.toml` |
| `type` | `lecture`, `series`, `debate`, `book`, `stargazing`, `activity` |
| `title`, `speaker` | title in its original language |
| `start`, `end` | Amsterdam time, `2027-01-25T20:00`, or only the date if no time is given |
| `sessions` | only for a `series`: list of all start times, the first equal to `start`; `end` is the end of the last one. If each lecture can be visited separately, enter them as separate lectures instead |
| `venue`, `city` | |
| `topics` | one or more of the ids in `TOPICS` in `build.py`, main one first |
| `language` | `nl`, `en` or `null` |
| `price`, `registration`, `note` | short text in English |
| `status` | `confirmed`, `tentative`, `full`, `cancelled` |
| `url` | the event's own page if there is one. Open every new address before adding it, and each week those of the coming six weeks as far as this week's agendas link to them; replace a dead one (404 or empty page) by a page that works, if need be the organiser's agenda. An address from a search result or another agenda does not count as tested |
| `first_seen`, `last_checked` | dates |

`online` in the same file – free lectures to watch at any time (now HOVO's short videos), shown at the bottom of the page: `source`, `title`, `speaker`, `topics`, `language`, `url`, `first_seen`. Add new ones; remove one only if the video is gone.

`docs/veil-nebula.jpg` – background photo: [Veil Nebula, segment 3](https://science.nasa.gov/asset/hubble/veil-nebula-segment-3/) (Hubble, 2007). Keep the credit in the footer.

## By hand

    python build.py --check   # validate the data
    python build.py           # write docs/index.html
