# Watts Up — Changelog

Changes that matter to people using the program, newest first. Version numbers are `MAJOR.MINOR.PATCH`:

- **MAJOR** — saved files or results change in a way older copies cannot follow.
- **MINOR** — new features; older files still open.
- **PATCH** — fixes only.

The "Revision NN" numbers are the internal development history (see `watts-up-unified-requirements.md`);
each release below lists the revisions it contains. How to publish a release is in `RELEASING.md`.

## 0.9.25 — 2026-11-30 (testing build)

- Report Settings no longer has the **Installed (Removed)** tick boxes. Installed and removed load values are shown in the units ticked for **Net Change** in every report, including the vertical Load Analysis Detail, which still used the removed boxes.
- With the VA or Vector preset, or the default settings, reports look the same as before. A custom setting that ticked different units for the two now follows Net Change.

## 0.9.24 — 2026-11-30 (testing build)

- In the **Print Report** and the Word summary tables (`wu-tables`, `wu-tables-pcm`), the "Installed (Removed)" column group is merged into **Net Change**, as in the horizontal Load Analysis Detail: an installed load's value shows under Net Change, a removed one in parentheses.
- The units shown for those loads are the ones ticked for Net Change in Report Settings.
- The browser's Load Analysis Summary and the Existing / Removed and Installed grids keep their load columns.

## 0.9.23 — 2026-11-30 (testing build)

Print Report, and the summary tables of the Word report (`wu-tables`, `wu-tables-pcm`).

- The table headings read **Analysis** instead of Summary (for example "115 VAC Analysis").
- The **Print Report** now lists each group's row notes right after the group (the Aircraft Total with its first item, then each following item with everything below it) instead of in one list at the end, and tries to break pages between groups.
- Fixed: when a section had a second top-level item, such as an inverter's AC output, the items under the Aircraft Total were no longer split into groups in Word, so their notes all landed at the end and the blank rows between them kept "Keep with next" on.
- Word: a solid line, heavier for a higher level, now marks each step back up to a higher level and precedes each new group.
- Note numbers run in the order the notes appear, also when the DC section comes first.
- The Power Distribution Summary is unchanged.

## 0.9.22 — 2026-11-16 (testing build)

- A reference that has a date now shows it as "Dated <date>" in the References list, on screen, in print and in Word (for example "Rev. B.  Dated 1998-09-08."). A reference without a date is unchanged.

## 0.9.21 — 2026-11-16 (testing build)

Vertical Load Analysis Detail: common loads on one line.

- Installed or removed loads that several sibling items have in common (same status, description, reference designator, notes and references) now share **one row**, with each
  sibling's own value under that sibling, instead of one row per sibling. A sibling that has several loads defined alike fills them in order. Loads that differ in any of those five
  ways keep their own rows. On screen, in print and in Word.

## 0.9.20 — 2026-11-08 (testing build)

A voltage change now keeps amps and power in step, or tells you when they are not.

- **A question after a voltage (or AC / DC) change.** When items beneath the changed item hold amps and power entered at the old voltage, you choose **Keep Power** (amps recalculated), **Keep Amps** (VA / watts
  recalculated), **Leave As Entered** or **Cancel**. Applies to the grid and the Edit Item dialog, and to a TRU output's voltage (its own values and the branch beneath it).
- **New warning W7: amps and power disagree.** Flags an item whose amps times voltage does not match its VA (AC) or watts (DC) in capacity, existing load, load value or net change override (1 % tolerance).
  It catches whatever was left as entered, and any hand-typed mismatch.

## 0.9.19 — 2026-11-05 (testing build)

The other two items of the November list: voltage and AC / DC changes reach the whole branch, and the TRU Input / Output fields behave.

- **Voltage and AC / DC now pass all the way down.** Changing a top-level item's voltage or AC / DC (in the grid or the Edit Item dialog), or a TRU / converter output's voltage,
  changes every item beneath it, not just the display of the first level. It stops at a converter input (which takes the voltage only), since the output side has its own voltage.
  If the change would be invalid for something below (AC to DC with a TRU or other converter underneath, or phase-labeled items going to DC), a message lists those items and nothing is changed.
- **Files saved earlier are repaired when opened.** Items whose stored voltage / AC-DC does not follow their parent's (what the old behavior left behind) are corrected,
  with the usual "This file was repaired as it opened" notice.
- **TRU Calculate:** the side you changed is the source; the other side is cleared and recalculated from it after the usual question (it used to rewrite the value the other side already held).
- **TRU OK:** if only one of Input / Output was changed and the other no longer matches, a question offers **Recalculate**, **Keep As Entered** (a deliberate difference) or **Cancel**.

## 0.9.18 — 2026-11-05 (testing build)

Five of the seven items in the November request list (the voltage cascade and the TRU Calculate/OK fixes follow in 0.9.19).

- **Button names:** the **Save** buttons are now **OK** (Edit Item dialog and the grids) and **Add** (Add Item(s) dialog), since they apply changes to the project and do not write a file.
- **Switching siblings in the Edit Item dialog:** if the current item has changes, you are asked "Accept changes to X before editing Y?" (Yes applies them, No discards them, Cancel
  stays). A refused save (for example a validation message) keeps you on the current item.
- **Vertical Load Analysis Detail** gives every Existing item without children its own table (it used to be only those with a Net Change Override), on screen and in Word.
- **Duplicating a branch that contains a TRU** now gives the copied TRU its own transfer note (it used to cite the original's note).
- **Grids:** the **↳** (add child) button is hidden for an Existing item with a Net Change Override entered, as it already was for an Installed one. A blanked-out override no longer counts as entered.

## 0.9.17 — 2026-10-29 (testing build)

Word report tables: a fine vertical line between the unit columns of a column group.

- In every Word table with power and load groups (Load Analysis Summary, Power Distribution Summary, both Load Analysis Detail layouts, and the Previous & Concurrent
  Modifications versions), the unit columns inside one group (for example VA and W) are now separated by a fine vertical line, the same weight and
  color as the horizontal row lines. The heavier lines on the outer edges and between column groups are unchanged.
- No line is drawn between the description and rating columns.

## 0.9.16 — 2026-10-29 (testing build)

The file dialogs open where you last were.

- **Open, Export JSON, Word Report (Create New) and Connect Existing** now start in the folder of the last file you opened or saved, even after the browser was
  closed. The browser's own "remember the last folder" did not work in every setup (pages opened from a file address), so Watts Up keeps a reference to the last
  picked file (no contents) in the browser's IndexedDB and starts the next dialog beside it. If nothing is stored, the folder is gone or the browser refuses the
  starting folder, the dialog opens in Downloads as before.
- User guide §6.4 (new) describes it; the IT summary now lists IndexedDB and what it holds.

## 0.9.15 — 2026-10-29 (testing build)

User guide only: running `watts-up.html` from a network drive can stop Word sync (found on a second computer, where the browser refused the write-permission
request; from a local drive the same computer read and wrote Word files on the network drive without trouble).

- **§1.1 What you need:** keep `watts-up.html` in a local folder; Word reports and project files can stay on the network.
- **§8 Troubleshooting:** a new first row for sync permission / "third-party context" errors says to run the program from a local drive and connect the report again.

## 0.9.14 — 2026-10-29 (testing build)

Fix: Word sync refused with "Not allowed to request permissions in a third-party context".

- **Connect Existing…** now asks the file picker itself for edit access, so syncing never has to ask for it afterwards.
- If a browser setup still refuses the permission request, Watts Up offers **Choose the File…**: pick the same Word file again (with edit access) and the sync
  continues; picking a different file asks before switching to it.
- User guide: the Word sync troubleshooting row covers this.

## 0.9.13 — 2026-10-27 (testing build)

Fix: Word sync that read a file but did not write it, with no message.

- **Write permission is asked for first.** The browser only grants the permission request shortly after a click. The request used to come after the
  "This will update … Continue?" confirmation, so pausing there (or a slow machine, antivirus or OneDrive delay) made the browser refuse it — and the refusal was
  not caught, so nothing happened and nothing was shown. The program now asks right after you choose **Sync to Report**, before the confirmation, and never asks again
  once the permission is granted.
- **Failures are explained:** a refused permission, a failed write or a failed read now show a message that names the cause (error name and wording) and what to
  check, and the detail is written to the browser console (F12).
- **User guide:** a troubleshooting row for a Word sync that does nothing or fails.

## 0.9.12 — 2026-10-25 (testing build)

Word content controls.

- **Four unavailable controls are switched off:** `wu-preparedby`, `wu-intro`, `wu-general-notes` and `wu-compliance` (their fields are hidden in the program) are no longer
  filled at sync, not reported as missing, and not read back at Load. A document that still has them is left as it is.
- **New message after a sync that finds controls missing:** "Synced, but some content controls were not found in this document.  See Help file for a list of
  available content controls, or use the "Create New Report…" option to create a file with all the available content controls."
- **User guide:** new §7.4 "Content controls" lists every available tag and what it holds (and how to add one to your own document); §7.4–7.5 became §7.5–7.6.

## 0.9.11 — 2026-10-24 (testing build)

Fix.

- **Moving an item that has split (multi-phase) items below it:** moving an item that isn't itself split — for example a generator whose bus is
  split into phases — to the top level or under another unlabeled item used to erase the phase structure of everything beneath it, in
  both analyses when the item is shared. The phases are now kept. (An item that does carry a phase label still loses it, and its branch's
  labels, when it is moved out from under its split.)

## 0.9.10 — 2026-10-24 (testing build)

User guide / Help only (plus one wording change in a dialog):
- §3.2: the ↻ button note (required to change AC value groups, optional for DC); a new "Adding items from a grid" passage explaining the ↳ row
  button, the **+ Item** button and — for a TRU — the **+ TRU (opens Add Item)** entry at the bottom of a row's Item Type drop-down.
- §4.1: the sentence about older converter types removed. §4.2: Net Change Override note about items with children. §4.3 is now "The Add Item(s)
  dialog", in parallel with §4.2. §4.4: new opening sentence. §7.3: the sentence about introduction / compliance / general notes removed. §9: references
  to general notes removed (and the same words in the Reject All confirmation).

## 0.9.9 — 2026-10-24 (testing build)

- **Power Distribution Summary:** no row notes (no Notes column and no notes under the tables), on screen and in Word.
- **TRU transfer note:** the formula now reads "VA = Wdc / (0.85 eff. x 0.95 pf x 3 Ø)", and for a TRU with a single input phase the
  number of phases is left out: "VA = Wdc / (0.85 eff. x 0.95 pf)".
- **Notes column heading** in the Load Analysis Summary, both Load Analysis Detail layouts and Print (screen and Word): "Notes" over "[Ref.]".
- **Change tracking:** when a reference is changed, a row note that only cites it (with a comment) is no longer underlined; it is underlined
  only when the citation comment itself is new or changed. The change still shows in the References list.

## 0.9.8 — 2026-10-23 (testing build)

Revision 84, item 7 (change tracking), final stage.

- **Reject All** (Changes dialog): puts items, values, names, statuses, row notes and references in both analyses back to the baseline.
  The confirmation counts what it will remove, restore and reset and lists what it does not revert (document properties, Settings
  and the VA method, general notes, the Word connection).
- **Per item:** the Edit dialog has **Accept Change** and **Reject Change** for an item that differs from the baseline (a new item
  has Accept only).
- **Tracked Changes** section in the Document tab: items deleted since the baseline (**Restore** or **Accept deletion**) and notes and
  references removed from items.

## 0.9.7 — 2026-10-23 (testing build)

Revision 84, item 7 (change tracking), second stage.

- **More reports show the marks:** the vertical Load Analysis Detail (screen and Word) and the Power Distribution Summary (screen).
- **Row notes and references are tracked:** a note or reference that is new or whose text changed is underlined in the notes and
  references lists (Word, on-screen reports and Print), and a note marker is underlined on an item that newly has that note or
  reference.
- **Hover tooltips** on screen: an underlined number shows "Baseline: …" (the value it had), an underlined name shows what it was,
  and a new item says "New item".
- Still to come in 0.9.8: Reject All, the list of deleted items, per-item accept and reject.

## 0.9.6 — 2026-10-23 (testing build)

Revision 84, item 7 (change tracking), first stage.

- **Changes** button (toolbar) with **Tracking On / Off** and **Accept All**; a **Tracking On / Tracking Off** chip beside the version
  number; a legend line above the on-screen reports.
- **Underlines for what changed since the baseline** in the Load Analysis Summary tab, the horizontal Load Analysis Detail, the Print
  Report and the Word report: any number whose displayed value differs from the baseline (including recalculated totals), and the
  name of any item that is new, renamed, moved, or changed in status or type.
- While Tracking is Off, edits are accepted as you make them (no marks); overwriting a marked entry clears its mark and the marks on
  values recalculated from it. Tracking On resumes and keeps the earlier marks. Accept All clears all marks.
- The baseline is saved in project files and Word reports (it roughly doubles the item data); damaged tracking data in a file is dropped
  with a message.
- Coming next: the vertical detail and Power Distribution Summary, marks for row notes and references, a pop-up with each baseline value
  (0.9.7); Reject All and per-item accept/reject (0.9.8).

## 0.9.5 — 2026-10-22 (testing build)

Revision 84 (items 1–6 of the next round of requests).

- **Word row notes** use a hanging indent (0.15 inch): the number at the margin, a tab, and wrapped lines under the text.
- **Horizontal Load Analysis Detail** (screen and Word): the "Installed (Removed)" column group is gone; a Load's value shows under
  **Net Change** (a removed load in parentheses). The Summary tables and the vertical report are unchanged.
- **DC rows in the Existing / Removed and Installed grids:** a square accent bar at the left edge, the indent space tinted a step
  brighter and ending at the item-type badge; the identity columns are no longer tinted.
- **Report presets** in Settings: **VA** (VA only, algebraic sums) is now the default for new projects and for Reset to Defaults;
  **Vector** is the previous AC default (VA, W, VAR, pf with vector sums); **Custom** shows when you change either by hand. Existing
  projects keep their settings.
- **Report rounding:** "Significant digits" is now **Dynamic**, with a lower limit (0.001 / 0.01 / 0.1) and an upper limit
  (1 / 10 / 100). New projects use 0.001 and 1; projects saved earlier keep their old result (upper limit 10).
- **TRU transfer note:** adding a TRU creates a row note on its inputs and output — "[TRU out] DC loads transferred to [TRU in]
  using the formula VA = Wdc / (efficiency x pf x number of input phases)" — that updates with the TRU's names, efficiency, pf and
  phases; editing its text makes it an ordinary note. Shared and duplicated TRUs get their own copy.

## 0.9.4 — 2026-10-19 (testing build)

Fixes.

- **Shared TRU, adding or removing input phases:** in the Edit dialog, adding an input phase to a TRU that is shared with the
  other analysis now adds the matching phase there too (and removing one removes it there too), after a confirmation. Before, only
  the side being edited changed, which left the TRU "partly shared" and made the saved file impossible to reopen.
- **Opening a file with a partly shared TRU (or other phase group):** instead of refusing, the program links the unlinked phases to
  their matching phases (same label, same bus) in the other analysis, or — when they don't match up — un-shares that item, and says
  what it did. Save the file again to keep the repair.
- **Vertical Load Analysis Detail:** a breaker under the phase C feeder no longer appears in the table headed by the phase B feeder's
  path. Items under different phases' parents now get a table of their own (with their own path); true phase groups still sit side
  by side in one table.

## 0.9.3 — 2026-10-18 (testing build)

- **Vertical Load Analysis Detail, Word:** the label column is now 30 % of the table when the section's widest table has 6 or
  fewer value columns (20 % for 7–10, 12 % above 10).
- **Vertical report headers (Word):** each sibling's header shows the item name on the first line and, only when there is
  more to say, the reference designator, CB rating and "Installed" on a second line.

## 0.9.2 — 2026-10-18 (testing build)

Revision 83 follow-up.

- **Vertical Load Analysis Detail, Word column widths:** the label column is now 20 % of the table by default and 12 % when
  the section's widest table has more than 10 value columns (AC sections usually do; DC sections usually don't, so their item
  names wrap less). The CB rating column is 6.5 % and the Notes column 5 %, so "(7.5 A)", "(999 A)" and the Notes heading
  no longer wrap on a portrait page; the Notes heading is 7 pt.

## 0.9.1 — 2026-10-18 (testing build)

Revision 83.

- **Vertical Load Analysis Detail:** row labels (CAPACITY, EXISTING LOAD, NET CHANGE, NEW LOAD, RESERVE) are all capitals,
  and flush left in Word. In Word the label column is a fixed 12 % of the table, the CB rating column 5.5 % and the Notes
  column 4.5 %, with the value columns sharing the rest. "Auto" siblings per table is never below 3 (4 for up to 3 value
  columns, otherwise 3). Empty cells no longer inflate the rows. An Existing item with a net change override but no children now
  gets its own table, so its New Load and Reserve are reported.
- **Word Summary tables** (Load Analysis Summary and Power Distribution Summary): each section is one table instead of
  one per group of siblings. Word keeps a group together where it can and breaks between groups; notes follow their group
  inside the table; the column headings repeat on each page. One empty paragraph (not two) between the AC and DC sections.
- **Existing / Removed grid:** after toggling a row's status badge the keyboard focus stays on the badge, so Tab / Shift+Tab move
  to the next / previous cell in that row.
- **Word Report dialog (when connected):** new **Connect Different…** and **Disconnect** choices, so you can switch reports or
  stop syncing without starting or loading an analysis.

## 0.9.0 — 2026-10-18 (testing build)

First numbered version. Everything built through Revision 78, plus formal versioning. This is the build
being tested before `1.0.0` is declared.

**New in this build**
- **Help** button on the toolbar opens the user guide in a new tab. The guide is built into the program, so it always
  matches the version you are running; it can be printed or saved as PDF from the browser.
- The version number is shown in the program header (hover for the release date), on the printed report, and
  in Word reports (document property `WattsUpVersion`).
- Saved project files (`.json`) and Word reports now carry the version of the program that made them. Opening a
  file made by a *newer* version asks for confirmation first; files made before versioning open as before.

**What the program does (Revisions 1–78)**
- Load-analysis tree with Existing / Installed / Removed items, Net Change, New Load and Reserve at every level.
- Previous & Concurrent Modifications analysis, with item, reference and note sharing.
- Three-phase support (phase-mates, TRU phase-mates, whole-group sharing) and the phase-unbalance warning (W6).
- TRUs with multi-phase inputs; conversion pairs.
- Reports on screen, as Print/PDF and as Word: Load Analysis Summary, Power Distribution Summary, Load Analysis Detail
  (vertical with sibling tables, and horizontal). Revision 78: distribution path above each detail table, algebraic
  VA option, report rounding options.
- Word integration: create/connect/sync/load a Word report in place (Chrome/Edge); project data embedded in the file.
- Security review and hardening of file loading and the print report (2026-10-17); IT summary document.
