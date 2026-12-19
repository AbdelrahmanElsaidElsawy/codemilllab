# CodeCraftLab course site

Static site for CodeCraftLab classes. No build step and no framework: GitHub Pages serves the
files in this repository exactly as they are, so any page can be edited in a plain text editor
and pushed.

Live URL: <https://abdelrahmanelsaidelsawy.github.io/codemilllab/>
Repository: <https://github.com/AbdelrahmanElsaidElsawy/codemilllab> (public)

Pages source is `main` / root, so a push republishes the site in about a minute. Renaming the
repository changes that URL, so do it before the link is printed anywhere: `gh repo rename <name>`.

## Layout

| Path | What it is |
| --- | --- |
| `index.html`, `index_ar.html` | Landing page: what the lab teaches, parts list, this week's entry. |
| `arduino.html`, `arduino_ar.html` | The Arduino & Electronics course: syllabus, materials, screenshots. |
| `weekly.html`, `weekly_ar.html` | The weekly log, newest entry first. |
| `materials/slides.html` | The 70-slide deck (all three lectures in one self-contained file). |
| `materials/assignment-1.html` | Workbook 1: voltage, current, resistance, LED protection. |
| `materials/assignment-2a.html` | Workbook 2A: Arduino Uno board labeling and functions. |
| `materials/assignment-2b.html` | Workbook 2B: circuit symbols, battery terminals, breadboard. |
| `materials/previews/` | Screenshots of the workbooks, shown on the course page. |
| `assets/site.css` | One stylesheet for both languages. |
| `tools/weekly_check.py` | Reads the dates in the weekly pages; files a reminder issue when a week is skipped. |
| `.github/workflows/weekly-reminder.yml` | Runs that check every Sunday 18:00 UTC. |
| `sync_materials.ps1` | Refreshes `materials/` from the folder where the course files are authored. |

Language variants use a `_ar` suffix and `<html lang="ar" dir="rtl">`. Links between pages are
relative, so the site works on any host or domain without editing.

## The weekly entry

Each week, add one block to **both** `weekly.html` and `weekly_ar.html`, directly after the opening
`<div class="log">` (a ready-made block sits in the HTML comment at the top of each page):

```html
<section>
  <time datetime="2027-01-02">Week 2 &middot; 2027-01-02</time>
  <h3>Title of this week</h3>
  <ul class="tight">
    <li>What was added or changed in the material.</li>
    <li>What the students built.</li>
    <li>What to practise or bring next week.</li>
  </ul>
</section>
```

The `datetime` attribute is what the freshness check reads, so keep the `YYYY-MM-DD` form. Push the
change; Pages republishes it in under a minute.

If a week goes by with no entry, the scheduled workflow opens an issue labelled `weekly-update`
with the stale dates and the template above, and renews its comment each run instead of filing
duplicates. Closing it is just a matter of adding the entry.

Run the same check by hand (it needs no token; without one it only prints):

```
python tools/weekly_check.py --strict
```

## Refreshing the course material

The deck and workbooks are authored in `I:\Personal\Teaching courses\Arduino` and copied into
`materials/` with ASCII names. After editing them there, run:

```
powershell -ExecutionPolicy Bypass -File sync_materials.ps1
```

The script copies only the files listed in it, keeps the published filenames stable, and prints
what changed. Then commit and push.

## What is deliberately not here

`rukayyah/` (photographs of one student's worksheet) and `autodesk_backup_code.txt` stay out of
this repository: this site is public, and student images and account codes do not belong in it.
They remain in the private `CodeCraftLab` repository.

## Labels used by automation

`weekly-update` — open only while a week's entry is missing.
