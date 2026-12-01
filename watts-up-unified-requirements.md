# Watts Up — Unified Requirements
Supersedes: watts-up-requirements.txt, watts-up-revision-1- through revision-9-requirements.txt
Last updated: 2026-07-12 (through Revision 24 + column-layout follow-up fixes)

---

## 1. Program Overview

Single-file browser application for aircraft electrical load analysis. Organizes the aircraft
power distribution system as a hierarchical tree. Documents load changes associated with an
aircraft modification and calculates net changes, new loads, and remaining capacity for each
affected item.

---

## 2. Aircraft Metadata

Fields collected at startup and editable thereafter:
- Aircraft Make
- Aircraft Model
- Marketing Designation
- Serial Number
- Flight Phase / Scenario — free text, default: **Cruise**

---

## 3. Item Types

### 3.1 Root
- **Aircraft Total** — available only when Parent = "No Parent (New Root)"

### 3.2 Generation
- Generator
- Alternator
- Battery

### 3.3 Conversion (Paired IN/OUT)
Each conversion device is added as two linked nodes: the **IN** node (input side) is the parent;
the **OUT** node (output side) is its child. Labels are suffixed "(IN)" and "(OUT)".

Efficiency factor: default **0.85**; input = output / efficiency; output = input × efficiency.

| Type | IN side | OUT side | Default convPf |
|---|---|---|---|
| TRU | AC | DC | **0.95** |
| Inverter | DC | AC | 1.0 |
| Transformer | AC | AC | 1.0 |
| DC-DC Converter | DC | DC | 1.0 |
| Frequency Converter | AC | AC | 1.0 |

Power conversion input formulas:
- W(IN) = (V(OUT) × A(OUT)) / efficiency
- For AC input: VA(IN) = W(OUT) / (efficiency × convPf)

convPf applies to **all** AC conv-item calculations (capacity, existing load, load, net change,
new load). convPf field is visible in the dialog for TRU, Inverter, and Frequency Converter.

**Multi-phase TRU input (Revision 57):** the formulas above, and the New Load/Reserve formulas in
§4, describe the TRU as a whole — they always resolve to a single **total** input-side value
first. When a TRU has more than one input phase, that total is then divided evenly by the number
of input phases, and the resulting per-phase value is applied to every input node identically. See
§61 for the full correction and how it's implemented.

**Only TRU is offered for new items** *(2026-07-24)* — the other four conversion types are rare
enough in practice that they're no longer actively supported for new item creation. This is a
dropdown-level filter only (`SELECTABLE_CONVERSION_TYPES`): the table above, the IN/OUT AC-DC
lookups, `convPfDefault()`, and every conversion calculation remain fully generic and
type-agnostic — a node of a non-TRU conversion type already present in loaded data (an older
save, a JSON import) still calculates, renders, and exports correctly, and opening Edit on it
keeps its own type selectable in the dropdown (it just won't appear when creating a *new*
item). Restoring a type for new-item use is a one-line change to
`SELECTABLE_CONVERSION_TYPES`.

### 3.4 Distribution / Protection
- Feeder
- Bus
- Circuit Breaker
- Fuse

### 3.5 Load
Terminal node; has a Load Value field; no children allowed.

---

## 4. Power Units and Formulas

### 4.1 AC Items
**Capacity and Reserve:** Amps (A), Volt-Amps (VA)
**All load columns (Existing Load, Load, Net Change, New Load):** A, VA, W, VAR, pf

Formulas:
- VA = V × A = W / pf = √(W² + VAR²)
- W  = VA × pf = √(VA² − VAR²)
- pf = W / VA; valid range 0 ≤ pf ≤ 1
- VAR = √(VA² − W²) = √(VA² − (VA × pf)²)

Default on save (if user did not provide sufficient info): VAR = 0, pf = 1.
*(Applied only at save time; fields are left blank during entry.)*

**AC vector-sum aggregation:**
1. Add W and VAR algebraically across children
2. Recalculate VA = √(W² + VAR²)
3. Recalculate A = VA / V
4. Recalculate pf = W / VA

### 4.2 DC Items
**All columns (Capacity, Existing Load, Load, Net Change, New Load, Reserve):** Amps (A), Watts (W)

Formulas: A = W / V; W = V × A

**DC scalar-sum aggregation:** add amps; W = V × A.

---

## 5. Tree Display (Left-Hand Pane)

- Pre-order traversal; branches grouped under their parent node
- "Root" label suppressed from display
- Node label format: Description `[RefDes]` — RefDes in square brackets appended to description,
  rendered in subdued (secondary) text; RefDes omitted if blank
- Net change badge displayed per node:
  - AC items: VA value
  - DC items: A value
  - Positive NC: orange; Negative NC: green
- Collapse / expand toggle per node
- **Edit** button on each node
- **Add Child** button on each node — **hidden** for terminal nodes (Load type or Removed status)

---

## 6. Summary Table (Right-Hand Pane)

- Pre-order traversal matching the left-hand pane order
- Description column: same `Description [RefDes]` format; no separate RefDes column
- Column header units in parentheses, e.g., "Capacity (VA)"
- Rows color-coded for warnings (yellow) and overload (red)

### 6.1 DC Summary columns
| Capacity | Existing Load | Load | Net Change | New Load | Reserve |
|---|---|---|---|---|---|
| A, W | A, W | A, W | A, W | A, W | A, W |

### 6.2 AC Summary columns
| Capacity | Existing Load | Load | Net Change | New Load | Reserve |
|---|---|---|---|---|---|
| A, VA | A, VA, W, VAR, pf | A, VA, W, VAR, pf | A, VA, W, VAR, pf | A, VA, W, VAR, pf | A, VA |

### 6.3 Section ordering and labels
- Labels: **"DC Summary"** and **"AC Summary"**
- If the first root node is AC: AC Summary first, then DC Summary
- If the first root node is DC: DC Summary first, then AC Summary

---

## 7. Edit Item Dialog

*(Previously named "Edit Item(s)"; renamed to "Edit Item" in Revision 7.)*

### 7.1 Field layout
1. **Parent Item** dropdown (top of dialog)
   - Excludes children and descendants of the current item
   - Includes "No Parent (New Root)" option
2. **Item Type** dropdown
   - "Aircraft Total" visible only when Parent = "No Parent (New Root)"
3. **Status**: Existing / New / Removed
4. **Volts** and **AC / DC** (see §7.2 for locking rules)
5. Description (free text)
6. RefDes (optional)
7. Context-sensitive sections below (§7.3–7.9)

### 7.2 Volts and AC/DC locking rules
| Scenario | Volts | AC/DC |
|---|---|---|
| Parent exists; regular (non-conv) node | Locked to parent value | Locked to parent value |
| Conv IN node; parent exists | Locked to parent value | Locked to device type |
| Conv IN node; no parent | Editable | Locked to device type |
| Conv OUT node | Editable | Locked to device type |
| No parent (new root); regular node | Editable | Editable |

*Revised 2026-07-19 (Round 3):* this table still governs each node's own underlying voltage/
AC-DC values, but the top-level Volts/AC-DC row is now **hidden entirely** for any conversion
IN or OUT node — showing it made the dialog behave differently depending on which side of the
pair you opened Edit on (locked when editing IN, editable when editing OUT), which read as
inconsistent. Conversion items now show and edit both sides' voltage consistently via the
Conversion Parameters section's own Identity row instead — see §7.9.

### 7.3 Capacity section (non-load items)
- DC: A, W
- AC: A, VA
- **Reset button**: Clears all fields in this section (A and W for DC; A and VA for AC)

### 7.4 Existing Load section
- DC: A, W
- AC: Row 1 — A, VA; Row 2 — W, VAR, pf
- For **new** non-load items: replaced by a **Load** field; Load field hidden if item has children
- **Reset button**: Clears all fields in this section (A and W for DC; A, VA, W, VAR, pf for AC)

### 7.5 Load section (Load-type items only)
- DC: A, W
- AC: Row 1 — A, VA; Row 2 — W, VAR, pf
- **Reset button**: Clears all fields in this section (A and W for DC; A, VA, W, VAR, pf for AC)

### 7.6 Net Change Override section
- DC: W field + A field (A and W auto-derive from each other)
- AC: W field + VAR field (VAR defaults to 0 on save if left blank)
- **Hidden** when the item has children
- **Reset button**: Clears all fields in this section

### 7.7 AC field derivation formulas

*Revised in the Revision 27 Calculate & Save modification (2026-07-19).* Implemented once, in
`calcAcPowerGroup()`, and shared by every AC entry point in the app — the Edit Item dialog's
Save button, its Calculate button, the Add Item(s) modal's Save, and the grid's Calc and Save
buttons all apply these exact rules, instead of Save using a separate, more limited function
that could drift out of sync with Calculate (as it had before this revision). Never overwrites
a field the user already entered — only blank fields are filled in.

**Single field entered** (unity power factor assumed):

| Field(s) entered | Fields derived | Comments |
|---|---|---|
| A | VA, W | VAR = 0; pf = 1 |
| VA | A, W | VAR = 0; pf = 1 |
| W | A, VA | VAR = 0; pf = 1 |

**Two fields entered:**

| Field(s) entered | Fields derived | Comments |
|---|---|---|
| A, W | VA, VAR, pf | VA is derived from A first (VA = V×A); VAR and pf are then calculated from that derived VA and the given W |
| VA, W | A, VAR, pf | |
| A, VAR | VA, W, pf | |
| VA, VAR | A, W, pf | |
| W, VAR | A, VA, pf | VA = √(W²+VAR²), sign following W's sign |
| W, pf | A, VA, VAR | VA is derived from W and pf first (VA = W/pf); A and VAR are then calculated from that derived VA |

**Combinations not listed above** (A+VA, A+pf, VA+pf, VAR+pf alone) fall through to the same
general derivation logic rather than a special-cased rule: A+pf and VA+pf resolve completely
(both give a real answer), A+VA leaves W/VAR/pf blank (redundant inputs, no new information),
and VAR+pf alone stays entirely a no-op — there is no anchor value (A, VA, or W) to establish a
magnitude from, so nothing can be derived. If nothing at all is entered, the historical default
(VAR = 0, pf = 1, all magnitudes zero) still applies.

### 7.8 Auto-clear on first entry (Revision 9)
When the user types into any field in a section (Capacity, Existing Load, Load, Net Change Override)
for the first time after opening the dialog, all other fields in that section are automatically
cleared. This fires once per section per dialog open session, enabling a clean Calculate workflow
without requiring a manual Reset first.

### 7.9 Conversion parameters section (conversion items only)
- **Efficiency** input (default 0.85)
- **convPf** input — visible for TRU, Inverter, and Frequency Converter
  (default: TRU = 0.95, Inverter = 1.0, FC = 1.0)
- Four-row layout with Reset button per row (Identity row has no Reset — nothing there is
  cleared to blank, only edited):

| Row | DC-side fields | AC-side fields |
|---|---|---|
| Identity | IN Volts (read-only), IN AC/DC (read-only), OUT Volts (editable), OUT AC/DC (read-only) | same |
| Row 1 — Capacity | Input Cap (A), Input Cap (W) | Input Cap (A), Input Cap (VA) |
| Row 2 — Existing Load | Input Exist. Load (A), Input Exist. Load (W) | Input Exist. Load (A), Input Exist. Load (VA) |
| Row 3 — Efficiency/PF | Efficiency, Conv. Power Factor (Reset) | — |

Each row's Reset button clears all fields in that row.

**Identity row and dialog unification** *(added 2026-07-19, Round 3)*: this section — and now
the whole conversion-pair editing experience — is identical regardless of whether Edit was
opened on the IN node or the OUT node. IN Volts, IN AC/DC, and OUT AC/DC are read-only displays
(IN's voltage is governed by §7.2's normal rules; both AC/DC types are fixed by the conversion
Type per §3.3, never a free choice); OUT Volts is the one editable field here, since it's the
one voltage previously unreachable when Edit was opened from the IN side. The dialog's ordinary
top-level Volts/AC-DC row (§7.2) is hidden for conversion items entirely, avoiding two editable
fields for the same OUT voltage. Efficiency and Conv. Power Factor are now **always editable**
regardless of which side you opened Edit on (previously disabled when viewing OUT, which made
the dialog behave inconsistently depending on role) — both are validated (Efficiency: 0.01–1.0)
and persisted to the IN node's own stored fields regardless of which side's dialog you saved
from.

**Row 1 (Capacity) and Row 2 (Existing Load) cross-derivation** *(revised 2026-07-19)*, applied
identically by the Calculate button and by Save (Edit Item dialog and Add Item(s) modal alike):
- If the user enters values for **both** the IN and OUT side of a row (e.g. IN Cap (A) and OUT
  Cap (A)), each side is calculated independently — no cross-derivation, since both are already
  known.
- If the user enters a value for **only one side** and leaves the entire other side blank, that
  entered side's own missing unit is filled first (e.g. OUT Cap (A) → OUT Cap (W) using
  W = V×A), then the **opposite side's** values are derived from it via efficiency (and convPf,
  for whichever side happens to be AC) — matching §3.3's formulas (input = output / efficiency;
  output = input × efficiency). Previously the opposite side was simply left blank/zeroed
  instead of derived.

### 7.10 Duplicate button
- Copies the current node; appends "(copy)" to the description
- For Conv IN nodes: also copies the paired OUT child node (child of the copy)

### 7.11 Formula entry
All numeric fields accept Excel-style expressions starting with `=` (e.g., `=28*2` → `56`).

### 7.12 Calculate button
Fills blank fields from entered values using power formulas. Applies on button press; also
applies automatically on Save (the Edit Item dialog's Save, the Add Item(s) modal's Save, and
the grid's own Save button all run the identical derivation, not just a "remaining blanks"
pass — see §7.7).
- **AC sections**: derives per the field table in §7.7 (`calcAcPowerGroup()`, shared everywhere)
- **DC sections**: derives missing A or W using A = W/V or W = V×A
- **Conversion items**: Capacity and Existing Load cross-derive between the IN and OUT sides via
  efficiency and convPf when only one side was entered; both sides calculate independently when
  entered separately — see §7.9

---

## 8. Add Item(s) Dialog

### 8.1 Field layout

*Revised 2026-07-23 (Round 4).*
1. **Parent Item** dropdown (top)
   - Excludes children/descendants of any selected item
   - Includes "No Parent (New Root)" option
2. **Item Type** dropdown — "Aircraft Total" only when Parent = "No Parent"
3. **Volts** — a single shared, read-only field (one value for every row, since they all share
   the same Parent), positioned between Item Type and AC/DC. Locked to the parent's voltage
   whenever a parent is selected (same rule as Edit Item §7.2, for both regular and
   conversion-IN nodes); editable only when adding new root-level items. No longer a per-row
   column.
4. **AC / DC** selector — locked to parent's AC/DC when parent is selected
5. **Status**: Existing / New / Removed — now also determines which numeric column group the
   table shows (§8.3), not just node metadata
6. "Items to Add" table (§8.3)
7. **Duplicate row button** per row — copies the row and appends "(copy)" to the description
8. Modal width auto-adjusts to fit however many columns the current Type/AC-DC/Status
   combination needs (a simple non-conversion row fits around 1000px; a conversion row with
   its fuller field set can reach ~1250px), instead of a single fixed width.

### 8.2 State memory
- On open: fully reset the table (clear DOM and row data) and display one blank row
- Remember last-used Item Type and Status; restore on next open

### 8.3 Table columns (context-sensitive)

*Revised 2026-07-23 (Round 4):* the column set, order, and units-of-measure now match
whichever grid corresponds to the row's Status — Existing/Removed grid's columns for
existing/removed status, Installed grid's columns for installed status — with inapplicable
columns omitted entirely rather than shown disabled, since every row here is a distinct new item,
not a shared editing form. All row types still include Description and Ref Des first.

| Item / Status | Columns (in order) |
|---|---|
| Non-load, existing/removed | Capacity (A, VA or A, W) + **Existing Load** (A, VA, W, VAR, pf or A, W) |
| Non-load, installed | Capacity (A, VA or A, W) + **Net Change** (A, VA, W, VAR, pf or A, W) — every row is childless at creation, so this is always available for a new non-load item |
| Load, any status | **Load** (A, VA, W, VAR, pf or A, W) |
| Conversion item, any status | Eff., OUT Volts, then **IN Cap**, **IN Load**, **OUT Cap**, **OUT Load** in that order, each group showing (A) first followed by (VA) for an AC side or (W) for a DC side |

Existing Load and Net Change are mutually exclusive on the same row — matching how the
Existing/Removed and Installed grids never show both groups either.

**Calculation** *(added 2026-07-23, Round 4)*: every AC group that includes W/VAR/pf
(Existing Load, Load, Net Change) and every conversion Cap/Load pair no longer auto-calculates
on entry — the same `calcAcPowerGroup()`/`calcConvPairRow()` functions used everywhere else in
the app (§7.7, §7.9) now drive a per-row **Calc** button, and run automatically on Save for any
fields still blank. Capacity (a simple 2-key A/VA-or-W group with no VAR/pf) is unaffected and
keeps auto-deriving freely, same as it always has. Every column group — including Capacity —
gets its own **Reset** button, matching the grids' one-reset-per-group convention.

Formula entry applies to all numeric columns.

### 8.4 Volts and AC/DC locking
Same rules as Edit Item §7.2. Volts is now a single field shared by every row (§8.1); AC/DC
remains a single shared selector as before.

### 8.5 Root creation shortcut
**"+ Root" button** in the tree panel header opens the Add Item(s) dialog with
Parent pre-set to "No Parent (New Root)".

---

## 9. Multiple Root Nodes

- Any number of independent root nodes allowed
- Default root: type "Aircraft Total", Volts 115, AC
- Last remaining root node cannot be deleted
- Changing a node's parent to "No Parent (New Root)" promotes it to a root node
- "+ Root" button (§8.5) and Duplicate button (§7.10) are additional creation paths

---

## 10. Calculations

### 10.1 Net Change (bottom-up propagation)
| Node condition | Net Change value |
|---|---|
| Load, status = New | loadValue |
| Load, status = Removed | −loadValue |
| Load, status = Existing | zero |
| Non-load, status = Removed | −existingLoad |
| Non-load with netChangeOverride | override value |
| Non-load, standard | sum of children NCs (passing through efficiency for conv children) |
| Conv IN node | derived from conv OUT NC via efficiency and convPf |

### 10.2 Derived totals
- **New Load** = existingLoad + netChange
- **Reserve** (formerly "Remaining Capacity") = capacity − newLoad

---

## 11. Warnings

| Condition | Warning |
|---|---|
| Negative load value entered | Warn on entry |
| New load is negative after net changes applied | Warn |
| New load exceeds item capacity (a blank/never-entered capacity counts as zero for this comparison — a positive new load against no capacity at all warns exactly as it would against an explicit 0) | Warn |
| User adds children to a Load or Removed item | Warn |
| User adds children after manually entering a net change override | Warn |
| Non-load Removed item | Existing load entered as negative net change |
| Non-load Existing or Removed item has no existing load entered (existing load reads as zero — the data model can't distinguish "never entered" from an explicit 0, so 0 is treated as blank, same convention as the blank-capacity case above) | Warn |
| An Existing-status item's immediate Existing/Removed children's existing loads (existing load for non-load children, load value for Load children) sum to more than the item's own existing load — **W (real power) only.** The VAR half of this check (comparing summed children VAR against the parent's own VAR, AC items only) is **disabled** as of the Revision 36 cleanup round: rounding/derivation noise accumulated through the calculation chain produced too many spurious near-miss warnings in practice. A rounding-and-tolerance formula would be the better long-term fix; until then, only W is compared. | Warn |

---

## 12. Data Persistence

- **Export JSON**: metadata + full node tree → file named `WattsUp_{make}_{model}_{serial}_{date}.json`
- **Import JSON**: restores a previously exported analysis
- **Auto-save to localStorage**: state persisted across page refreshes

---

## 13. Print / Export Report (Revisions 10–13)

### 13.1 Print Settings Dialog
Clicking "Print Report" opens a settings dialog before printing. The dialog contains:
- **AC Summary — Columns to Include**: checkboxes for each sub-unit under each group (§13.2)
- **DC Summary — Columns to Include**: checkboxes for each sub-unit under each group (§13.3)
- **Options**: Conv IN NC-only toggle
- Buttons: Reset to Defaults | Cancel | Print

### 13.2 AC Report Column Groups and Defaults
All AC groups offer A, VA, W, VAR, pf for selection.

| Group | Default units selected |
|---|---|
| Capacity | VA |
| Existing Load | VA, W, VAR, pf |
| Installed (Removed) | W, VAR |
| Net Change | W, VAR |
| New Load | VA, W, VAR, pf |
| Reserve | VA |

### 13.3 DC Report Column Groups and Defaults
A and W selected by default for all groups: Capacity, Existing Load, Installed (Removed),
Net Change, New Load, Reserve.

### 13.4 Ampere Rating in Name (Protection Devices)
If the user deselects "A" from Capacity, Circuit Breakers and Fuses still show their
ampere rating right-justified within the description cell: `FWD UPPER CB [581CB1]  (7.5 A)`.
The amp text floats to the right side of the cell.

### 13.5 Conversion Input (IN) Nodes — Net Change Only
By default, Conv IN nodes (TRU input side, etc.) display values only in the Net Change columns;
all other columns show "—". This reflects that the input side change is driven by output loading.
Togglable via the "Conv IN NC-only" option in the Print Settings dialog.

### 13.6 Negative Values and Removed Loads
Negative values and removed-load entries are shown in parentheses instead of with a minus sign.
For example, a removed 2.5 A load displays as `(2.5)`.

### 13.7 Adaptive Number Rounding
| Range | Format |
|---|---|
| pf | X.XX (exactly 2 decimals) |
| \|n\| < 10 | X.XXX (trailing zeros suppressed) |
| 10 ≤ \|n\| < 100 | XX.XX |
| 100 ≤ \|n\| < 1,000 | XXX.X |
| 1,000 ≤ \|n\| < 10,000 | X,XXX |
| 10,000 ≤ \|n\| < 100,000 | round to nearest 10 |

Zero-valued cells (< 0.0005 absolute) display as "—".

### 13.8 Report Header
Includes: Make, Model, Marketing Designation, Serial #, Flight Phase, and print date.

### 13.9 Section Ordering and Labels
AC section first if the first root node is AC; DC section first otherwise. Warnings section
follows. Section labels include voltage: e.g., "115 VAC Summary" or "28 VDC Summary" (derived
from the root node voltage; falls back to "AC Summary" / "DC Summary" if no root voltage).

### 13.10 Tree Grouping, Layout, and Visual Hierarchy

Within each parent's children, items are ordered: existing first, then a "Removed" label row
followed by removed items, then an "Installed" label row followed by new items. Label rows span
the full table width at the same indentation as the items they introduce.

**Label suppression**: once a "Removed" or "Installed" label has been emitted for a given parent,
all descendants in that branch inherit the label context — no additional labels are inserted
for their children.

**Depth-based font sizes**: row font size = max(6.5, 8.5 − depth × 0.5) pt. Depth 0 rows
render at 8.5 pt; each additional level reduces by 0.5 pt, with a floor of 6.5 pt (reached at
depth ≥ 4). The font size applies to the entire row — description and all numeric cells.

**Branch-transition spacer rows**: when the tree traversal returns to a shallower depth (a new
sibling branch starts), a blank spacer row is inserted before the first node at the shallower
level. Spacer height = max(1.5, 7 − depth × 1.5) pt; bottom border weight =
max(0.75, 3 − depth × 0.5) pt solid. Spacer rows are not inserted before "Removed" or "Installed"
label rows.

**Parent-child separator border**: when a parent node and its first child both have non-zero
net changes (the child contributes to the parent's net change), a 0.75 pt top border is drawn
on the child's row to visually separate the parent-child boundary.

**Header**: the top-left header cell (description column) is blank — no "Component" label.

### 13.11 Status Formatting and Column Suppression

**Row text formatting:**
- Removed items: description in italic, black font
- New items: description in bold
- No strikethrough

**Column suppression by status** (live summary table and print report):

| Item status | Existing Load | New Load | Reserve |
|---|---|---|---|
| Existing | shown | shown | shown |
| New | — | shown | shown |
| Removed | shown | — | — |

New items have no pre-modification load to display; removed items have no post-modification
state to display.

---

## 14. Revision 14 — Document Metadata, References, and Notes

### 14.1 New `meta` fields

**Document identity:**
- `documentNumber` — e.g., "RPT1234"
- `revisionLevel` — e.g., "A", "B", "1"
- `preparedBy` — free text
- `approvedBy` — free text
- `revisionDate` — free text (e.g., "Jun-20-2026"; not a date picker)

**Document section prose** (editable in Watts Up; later round-tripped via Word content controls):
- `introText` — multi-line free text. Default: blank.
- `generalNotes` — ordered array of strings (numbered in report). Default: `[]`.
- `complianceText` — multi-line free text. Default: blank.

**Reference list:**
- `references` — ordered array of reference objects (see §14.2). Default: `[]`.

### 14.2 Reference object schema

```json
{
  "key": "<uuid>",
  "organization": "Gulfstream",
  "docNumber": "GC514696308",
  "title": "Supplementary Electrical Load Analysis",
  "revision": "–",
  "date": "September 20, 2006"
}
```
- `key` — internal stable UUID; used by per-node `rowRefs` to survive reordering
- `organization`, `docNumber`, `title` — required
- `revision`, `date` — optional; omit or blank if not applicable
- Display number (1, 2, 3…) is derived from list order at render time, not stored

### 14.3 New per-node fields

Added to every node:
- `rowNotes` — ordered array of `{ key: "<uuid>", group: "<group id>"|null }` objects (0–N note
  associations tied to this row). `key` references an entry in `meta.rowNoteDefs` — the shared
  note-text bank (Revision 36, §39) — rather than storing text inline, so the same note can be
  associated with multiple items/groups without duplicating its text. `group` is `null` when the
  note is scoped to the item itself, or one of `cap`/`exload`/`nc`/`newload`/`rem` when scoped to
  a specific value-group (Revision 33 Phase 2, §34 — see there for the legal-group rules).
- `rowRefs` — ordered array of `{ key: "<uuid>", comment: "<string>", group: "<group id>"|null }`
  objects
  - `key` references an entry in `meta.references`
  - `comment` is optional; blank = no comment
  - `group` follows the same rules as `rowNotes.group` (Revision 33 Phase 2, §34)

`meta.rowNoteDefs` — ordered array of `{ key: "<uuid>", text: "<string>" }`, the shared note-text
bank (Revision 36, §39). Managed in the Document tab (§14.5) and via the Edit Item dialog's
Notes & References checklist (§14.6).

### 14.4 Top-level tab layout

The app gains two top-level tabs replacing the current single-panel layout:

- **Analysis** tab — the current tree + summary table view (unchanged)
- **Document** tab — all document metadata, references, notes, and section prose

The aircraft metadata bar (Make, Model, Designation, Serial #, Flight Phase) moves into the
Document tab. The toolbar (New, Import, Export JSON, Print Report) remains always visible.

### 14.5 Document tab layout

Five sub-sections within the Document tab:

**A. Aircraft & Document Identity** — compact inline fields:
`Make` | `Model` | `Designation` | `Serial #` | `Flight Phase` | `Doc #` | `Rev` | `Prepared by` | `Approved by` | `Rev Date`

**B. References** — managed ordered list. Each entry shows:
```
[1]  Organization  [Gulfstream              ]
     Doc Number    [GC514696308             ]
     Title         [Supplementary Electrical Load Analysis     ]
     Revision      [–        ]   Date  [September 20, 2006]
     [↑] [↓] [✕]
```
- `+ Add Reference` button appends a blank entry
- Numbers are display-only, derived from list position
- Revision and Date fields are visually de-emphasized (optional)

**C. General Notes** — managed ordered list of text inputs with `[↑] [↓] [✕]` controls.
`+ Add Note` button. Notes are numbered in the report (Revision 42 cleanup — was bulleted).

**D. Row Notes** (Revision 36, §39) — managed ordered list of `meta.rowNoteDefs`, structurally
identical to General Notes (`[↑] [↓] [✕]`, `+ Add Row Note`), but semantically distinct: these
are the shared bank of *per-item* notes attachable from the Edit Item dialog (§14.6), not
document-wide narrative text. Editing/reordering/removing here is immediate (matches References
and General Notes) — the same live-commit convention the Edit modal's own checklist uses for
editing a note's text. Removing an entry here doesn't check whether any item still references its
key; a dangling reference just stops rendering, same as removing a Reference.

**E. Section Text** — two labeled textareas:
- `Introduction` (maps to `introText`)
- `Compliance Statement` (maps to `complianceText`)

### 14.6 Per-row Notes & References in Edit Item dialog

New collapsible section **"Notes & References"** added below numeric fields:

**Row Notes** (Revision 36, §39 — redesigned from the original per-item text list): checklist of
all entries in `meta.rowNoteDefs` (the shared note-text bank), shown as:
```
☑  [Shared note text...................................]  Applies to: [Item ▾]
☐  [Brand new note.....................................]
```
- Check to associate this note with the item; the "Applies to" group `<select>` (same rules as
  before — see §34 — present only when the item's type/status allows group-scoped notes at all)
  appears only once checked.
- The note *text* itself is a live-editable field, not deferred to this dialog's own Save/Cancel —
  editing it here updates the shared bank entry immediately (persisted right away), exactly like
  editing a note in the Document tab's Row Notes list (§14.5), since it's shared document-level
  data rather than a per-item field.
- `+ Add New Note` appends a new, blank bank entry, checks it for the current item, and focuses
  its text field — satisfying the "select an existing note or add a new one" requirement from a
  single control, without needing a separate dialog.
- A ✕ button deletes the entry from the shared bank entirely (not just this item's own
  association) — warns with the count of *other* items still using it if any (e.g. "This note is
  also used by 2 other items. Delete it for all of them?"), or a plain "Delete this row note?"
  otherwise. Added same round as the cleanup items below (§40).
- If no row notes exist yet in `meta.rowNoteDefs`, shows dimmed message:
  *"No notes defined yet — use '+ Add New Note' below."*

**Row References:** checklist of all entries in `meta.references`, shown as:
```
☑  [1] Gulfstream GC514696308 — Supplementary Electrical Load Analysis
        Comment: [Load calculated using values from Table 3-2          ]  Applies to: [Item ▾]
☐  [2] Nextant NT0078-ELA0-0200 — ELA Supplement for SpaceX Starlink
```
- Comment field (and, when applicable, the group picker) appears only when the checkbox is checked
- If no references exist in `meta`, shows dimmed message:
  *"No references defined — add them in the Document tab."*

Same section added to the Add Item(s) dialog; comment/note fields are shared across all rows
in a batch-add session (per-row differentiation deferred).

### 14.7 Print report additions

**Notes column:** if any node has `rowNotes` or `rowRefs`, a narrow rightmost column is added
to the load table showing superscript-style markers (e.g., `¹` or `¹·³`).

**Note numbering:** assigned by DFS tree-walk order across the entire report. Row notes are
numbered sequentially (1, 2, 3…). Reference citations use the reference's display number from
`meta.references`.

**Sections added to the report** (between the report header and the load tables):

1. **General Notes** — numbered list from `meta.generalNotes`
2. **References** — numbered list, each entry rendered as:
   `N. Organization. DocNumber. Title. Revision. Date.`
   (Revision and Date omitted if blank)

**Notes section** appended after load tables — two parts:
- Numbered list of row notes, number matching the superscript
- Row reference comments, cited as: `¹ Ref. [1]: comment text.`

### 14.8 Migration / backward compatibility

Existing JSON files load normally. Missing fields default:
- All new `meta` string fields → `''`
- `generalNotes`, `references` → `[]`
- Per-node `rowNotes` → `[]`, `rowRefs` → `[]`

---

## 15. Revision 15 — Word (.docx) Export (Phase 1)

*Last updated: 2026-06-20*

### 15.1 Overview

Add a **"Word Report"** button to the toolbar that generates and downloads a `.docx` file
containing a complete ELAA-format report. One-way export only; no JSON state is embedded and
the file cannot be re-imported in this revision. (Round-trip import deferred to Revision 16.)

The `.docx` is assembled in the browser using JSZip (loaded from CDN at runtime) by
constructing OOXML XML parts and packaging them into a ZIP archive — no server required.
JSZip requires an internet connection; the button shows an alert if JSZip is unavailable.

### 15.2 Document structure

Two sections with different page orientations:

**Section 1 — Portrait** (Letter, 1-inch margins, 9360 DXA usable width):

| Element | Content |
|---|---|
| Title | "Aircraft Electrical Load Analysis" — Heading 1 style, centered |
| Identity table | 4-column, 3-row table; each field is an inline plain-text content control |
| §1.0 Introduction | Heading 1 + block content control `wu-intro` |
| §2.0 General Notes | Heading 1 + block content control `wu-general-notes` |
| §3.0 References | Heading 1 + block content control `wu-references` |
| §4.0 Compliance Statement | Heading 1 + block content control `wu-compliance` |

**Section 2 — Landscape** (Letter, 0.75-inch margins, 13680 DXA usable width):

| Element | Content |
|---|---|
| Appendix A heading | Heading 1 |
| AC Summary (if present) | Heading 2 + load table |
| DC Summary (if present) | Heading 2 + load table |
| Notes (if any annotations) | Heading 2 + numbered list |

A continuous section break between §4 and Appendix A triggers the orientation change.

### 15.3 Identity header (content controls for field round-trip)

A 4-column table (4 × 2340 DXA columns) with three rows:

| Row | Fields |
|---|---|
| 1 | Make · Model · Designation · Serial # |
| 2 | Doc # · Rev · Prepared By · Approved By |
| 3 | Flight Phase · Rev Date · Report Date (spanning cols 3–4) |

Each field is an inline plain-text content control (`<w:sdt><w:text/>`), tagged:
`wu-make`, `wu-model`, `wu-designation`, `wu-serial`, `wu-docnumber`, `wu-revision`,
`wu-preparedby`, `wu-approvedby`, `wu-flightphase`, `wu-revdate`, `wu-reportdate`.

### 15.4 Prose sections (block content controls)

Each prose section is wrapped in a block-level `<w:sdt>` content control tagged with a stable
identifier. The tag enables Phase 2 (round-trip import) to locate and read back edits made
in Word.

| Section | Tag | Source data | When empty |
|---|---|---|---|
| Introduction | `wu-intro` | `meta.introText` | Empty paragraph placeholder |
| General Notes | `wu-general-notes` | `meta.generalNotes[]` | Empty paragraph placeholder |
| References | `wu-references` | `meta.references[]` | Empty paragraph placeholder |
| Compliance | `wu-compliance` | `meta.complianceText` | Empty paragraph placeholder |

Content controls are always present even when the source data is blank, so the document
structure is consistent regardless of fill state.

**References formatting:** each entry renders as:

```
N. Organization.  DocNumber.  Title (italic).  Rev. X.  Date.
```

Title is a separate italic run (`<w:i/>`); other fields are plain weight.

### 15.5 Load table format

Tables use `defaultPrintCfg()` column defaults (independent of the Print Settings dialog).

**Column widths** (landscape section, 13680 DXA total usable):

| Column | DXA |
|---|---|
| Description | 2880 |
| Notes (if any annotations exist) | 480 |
| Each numeric sub-column | (13680 − 2880 − 480*) ÷ column count |

*Notes column only present when at least one node has `rowNotes` or `rowRefs`.

**Row formatting** (identical rules to print report):
- New items: bold description
- Removed items: italic description
- Depth-based font size: `max(6.5, 8.5 − depth × 0.5)` pt, applied per run
- Removed / Added label rows: italic / bold text, single cell spanning full width
- Branch-transition spacer rows: 56 DXA (≈ 4 pt) exact-height empty row
- Parent-child separator: thin top border when both parent and first child have non-zero NC

**Table header:** two-row header with vertical merge on Description and Notes columns;
group labels span sub-columns horizontally; left border on first sub-column of each group.

### 15.6 Word styles defined

| Style ID | Name | Appearance |
|---|---|---|
| `Normal` | Normal | Calibri 10 pt, 0 pt before/after |
| `Heading1` | heading 1 | Calibri 13 pt bold, #2E4057, bottom border rule, keep-with-next |
| `Heading2` | heading 2 | Calibri 11 pt bold, #2E4057, keep-with-next |
| `TableGrid` | Table Grid | Standard grid borders (used by load tables) |

### 15.7 File naming

`WattsUp_{make}_{model}_{serial}_{YYYY-MM-DD}.docx`
(spaces replaced with underscores; special characters stripped)

### 15.8 OOXML parts

```
[Content_Types].xml
_rels/.rels
word/document.xml
word/_rels/document.xml.rels
word/styles.xml
word/settings.xml
```

### 15.9 Deferred to Revision 16

- Embedding JSON state as a Custom XML Part for round-trip project save/open
- "Open .docx Project" import
- Round-trip reading of prose content controls on import
- User-designed template support (base64-embedded template replacing generated structure)
- Cover page, Log of Revisions table, Table of Contents

---

## 16. Revision 16 — Word Round-Trip (Phase 2)

### 16.1 Overview

Make the `.docx` file the primary project save format by embedding the full Watts Up JSON
state as a Word Custom XML Part inside the ZIP. The existing **Open** button now also accepts
`.docx` files. On import, prose sections edited directly in Word (Introduction, General Notes,
Compliance) override the JSON-embedded values, so Word edits survive the round-trip.
References are not read back from Word; they are regenerated from JSON state.

### 16.2 Custom XML Part (JSON state)

Three new parts are added to the `.docx` ZIP at the **package root** (not inside `word/`):

```
customXml/item1.xml           — JSON state wrapped in a CDATA root element
customXml/itemProps1.xml      — declares the part's URI/namespace
customXml/_rels/item1.xml.rels — relationship from item1.xml to itemProps1.xml
word/_rels/document.xml.rels  — rId3 relationship to ../customXml/item1.xml
[Content_Types].xml           — overrides for item1.xml and itemProps1.xml
```

Format of `item1.xml` (as-built — XML entity encoding, not CDATA; CDATA was found to
truncate JSON containing `]]>` sequences and was replaced in the Revision 16 bugfix):
```xml
<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<wuData xmlns="urn:watts-up:v1">
  <json>{ ... full JSON state, &amp;/&lt;/&gt; entity-escaped ... }</json>
</wuData>
```

### 16.3 Export flow (updated)

1. Build document XML (same as Revision 15)
2. Serialize current `state` to JSON, escaping `&`, `<`, `>` as XML entities
3. Write JSON into `customXml/item1.xml` (package root, not `word/customXml/`)
4. Assemble ZIP and download

### 16.4 Import flow ("Open .docx Project")

1. User selects a `.docx` file via file picker
2. JSZip opens the ZIP
3. Read `customXml/item1.xml` → extract text between `<json>...</json>` → decode XML
   entities → parse JSON → restore `state`
4. Read each prose content control by tag from `word/document.xml`:
   - `wu-intro` → `state.meta.introText`
   - `wu-general-notes` → `state.meta.generalNotes[]` (split on paragraph boundaries)
   - `wu-references` → ignored (references are authoritative in JSON state)
   - `wu-compliance` → `state.meta.complianceText`
5. Call `recalc()` and `renderAll()`

Step 4 means prose edits made in Word override the JSON-embedded values on import.
References are not read back from Word (the numbered list is regenerated from JSON state).

### 16.5 UI changes

- Existing **"Open"** button and hidden file picker updated to accept both `.json` and `.docx`
- File type detected by extension on change: `.docx` → Word import path; `.json` → existing path
- No new toolbar button required

### 16.6 Constraints and edge cases

- If `customXml/item1.xml` is missing (file was created externally or is a plain Word doc),
  import fails gracefully with a clear error message
- JSON schema version mismatch handled by `migrateLegacy()` (same as JSON import)
- Prose content-control extraction uses a lightweight XML text scan (not a full DOM parser);
  handles single-paragraph and multi-paragraph controls; ignores nested SDTs

---

## 17. Revision 17 — Template-Based Word Export

*Last updated: 2026-06-22*

### 17.1 Overview

Replace the generated-from-scratch document XML (Revisions 15–16) with a user-designed
Word template. `generateDocx()` no longer builds OOXML structure, styles, headers, footers,
TOC, or page numbering programmatically — it loads a template `.docx` (embedded in
`watts-up.html` as a base64 constant, `DOCX_TEMPLATE_B64`) and fills tagged content
controls with data from `state`. The template, not Watts Up code, controls layout,
typography, headers/footers, table of contents, and page numbering.

The template file is `Watts Up ELA Template.docx`, designed by the user in Word and
committed to the project root. It is expected to be revised iteratively; each new
template version must be re-embedded as the base64 constant.

### 17.2 Template structure

Three document sections, each its own page setup:

| Section | Orientation | Page size | Contents |
|---|---|---|---|
| Cover page | Portrait | Letter | Title block, identity fields, vertically centered |
| Body | Portrait | Letter | Header (`header2.xml`), intro/notes/references/compliance prose, log of revisions |
| Appendix | Landscape | Ledger/Tabloid (24480 × 15840 DXA) | Load tables, 22032 DXA usable width |

Footers use Word native field codes (`{ PAGE }`, `{ PAGEREF end }`) and are never modified
by Watts Up — page numbering is managed entirely in Word.

### 17.3 Content control tags

| Tag | Fill method | Source | Notes |
|---|---|---|---|
| `wu-docnumber` | inline | `meta.documentNumber` | Appears multiple times (cover + log of revisions) |
| `wu-revision` | inline | `meta.revisionNumber` / `revisionLevel` | Appears multiple times |
| `wu-make` | inline | `meta.make` | |
| `wu-model` | inline | `meta.model` | |
| `wu-designation` | inline | `meta.marketingDesignation` / `designation` | |
| `wu-serial` | inline | `meta.serialNumber` | |
| `wu-flightphase` | inline | `meta.flightPhase` | Nested SDT (inner SDT inside an untagged outer SDT) |
| `wu-preparedby` | inline | `meta.preparedBy` | |
| `wu-revdate` | block | `meta.revisionDate` | Multi-run paragraph (Word spellcheck splits text); filled via explicit replacement paragraph, not inline text substitution |
| `wu-intro` | block | `meta.introText` | One paragraph per newline |
| `wu-general-notes` | block | `meta.generalNotes[]` | Bulleted |
| `wu-references` | block | `meta.references[]` | Numbered, italic titles — added by user, not in original Revision 15/16 tag list |
| `wu-compliance` | block | `meta.complianceText` | One paragraph per newline |
| `wu-tables` | block | node tree | Ledger-width OOXML tables |

`wu-approvedby` and `wu-reportdate` are defined in the tag vocabulary but unused in the
current template.

`header2.xml` (body section header) independently carries `wu-docnumber`, `wu-revision`,
`wu-make`, `wu-model`, `wu-serial` and is filled separately from `word/document.xml`.

### 17.4 Fill mechanics

- `fillSdtText(xml, tag, value)` — locates `<w:tag w:val="...">`, walks back to the
  enclosing `<w:sdt>`, and replaces the first `<w:t>` run inside `<w:sdtContent>`.
  **Loops over every occurrence of the tag in the XML** (fixed in 17.1 — see below),
  so a tag repeated on the cover page and in the log of revisions is filled consistently.
- `fillSdtBlock(xml, tag, contentXml)` — same lookup, but replaces the entire
  `<w:sdtContent>...</w:sdtContent>` with caller-supplied XML. Also loops over every
  occurrence.
- `updateDocProp(xml, name, value)` — updates `docProps/custom.xml` custom document
  properties (`ReportNo`, `ReportRev`, `Make`, `Model`, `S/N`, `Flight Phase`) by name.

### 17.5 Export flow

1. Decode `DOCX_TEMPLATE_B64` into a JSZip instance
2. Fill identity fields and prose blocks in `word/document.xml`
3. Fill identity fields in `word/header2.xml`
4. Write `customXml/item1.xml` with full JSON state (same format as Revision 16)
5. Update `docProps/custom.xml` custom properties
6. Assemble ZIP and download as `WattsUp_{make}_{model}_{serial}_{YYYY-MM-DD}.docx`

### 17.6 Revision 17.1 — fill-all-occurrences fix

**Bug:** `fillSdtText` and `fillSdtBlock` used `indexOf`, which finds only the first
match. Tags appearing more than once in the same XML part (e.g. `wu-docnumber` on both
the cover page and the log of revisions) were only filled at their first occurrence;
later occurrences were left as template placeholder text.

**Fix:** both functions now loop, advancing a `searchFrom` cursor past each replaced
`<w:sdtContent>` block, until no further instances of the tag's `<w:tag w:val="...">`
marker remain in the XML string.

### 17.7 Superseded from Revisions 15–16

- Programmatic OOXML assembly (`buildDocumentXml` and related per-section builders) is
  replaced by template loading; helper functions retained are `buildBodyTextParas`,
  `buildGeneralNotesParas`, `buildRefsParas`, `buildTablesContent`, now used to produce
  *content* for `fillSdtBlock` rather than full document XML
- Letter landscape (13680 DXA usable) superseded by Ledger landscape (22032 DXA usable)
  for the Appendix, per the user's template design
- Generated cover page / log of revisions / TOC (deferred items from §15.9) are now
  provided by the template itself, not generated by Watts Up

### 17.8 Open items

- Template is expected to undergo further iteration; each revision requires
  re-embedding `DOCX_TEMPLATE_B64`
- Content-control locking (see §18) not yet implemented — currently nothing prevents a
  user from manually editing or deleting Watts-Up-managed content controls in Word

---

## 18. Revision 18 — Template Rev 1, Heading8 Table Titles, Word Export Settings

*Last updated: 2026-06-29*

### 18.1 Template Rev 1

The embedded template was replaced with `Watts Up ELA Template Rev 1.docx`
(`DOCX_TEMPLATE_B64`). Two changes from the original Revision 17 template:

- **Appendix orientation/size:** changed from Ledger/Tabloid landscape (24480×15840 DXA,
  22032 DXA usable) back to **Letter landscape** (15840×12240 DXA, margins L=1440 R=1008,
  **13392 DXA usable**). `buildTablesContent()`'s `TOTAL_W` constant updated accordingly.
- **New paragraph style `Heading8`** added to the template for use as the load-table
  title style (see §18.2).

All content control tags are unchanged from Revision 17 (§17.3) — confirmed identical
between the two template files.

### 18.2 Table title style

Load table titles generated by `buildTablesContent()` — e.g. "115 VAC Summary",
"28 VDC Summary" — now use the template's `Heading8` paragraph style instead of
`Heading2`. Only the table-title paragraphs changed; the "Notes" sub-heading inside
the tables block still uses `Heading2`.

### 18.3 Word Export Settings (column selection)

The Print/Export Settings dialog (`#print-opts`) is now mode-aware and shared between
the on-screen Print Report and the Word export, with **independent column-selection
state** for each:

- `printCfg` — column selection for `window.print()` / `buildPrintR10()` (unchanged
  from prior revisions)
- `wordCfg` — column selection for `buildTablesContent()` / the Appendix load tables
  in `generateDocx()`

`openPrintOpts(mode)` takes `'print'` or `'word'`, sets module-level `printOptsMode`,
retitles the dialog (`#print-opts-title`) and the action button (`#print-opts-go`)
accordingly ("Print / Export Settings" / "Print" vs. "Word Export Settings" /
"Export Word"), and populates checkboxes from the matching config object.
`applyPrintOpts()` and the "Reset to Defaults" button likewise operate on whichever
config matches the current mode.

Clicking **"Word Report"** now opens this dialog (mode `'word'`) instead of calling
`generateDocx()` directly; `generateDocx()` runs only after the user clicks
"Export Word" in the dialog.

**Rounding** is not separately configurable per export target — `fmtRpt()` /
`fmtPfRpt()` are shared by `buildRptRow` (print), `buildWordSectionRows`, and
`buildWordRptTable` (Word). A user-configurable rounding schedule remains a future
enhancement (Appendix A).

---

## 19. Revision 19 — Word Export Fixes (pf rounding, header wrap, Notes column)

*Last updated: 2026-06-30*

Four defects reported after Revision 18 testing, all fixed:

### 19.1 Power factor rounding

`buildWordDataRow()`'s numeric-cell loop previously called `fmtRpt(val, isPf)` —
`fmtRpt()` takes a single argument and silently ignored `isPf`, so pf values got
generic magnitude-based rounding instead of the fixed 2-decimal pf format. Fixed by
branching explicitly: `isPf ? fmtPfRpt(val) : fmtRpt(val)`, matching the print path's
`rptTxt()`. pf values now render as e.g. `0.87`, `0.93`.

### 19.2 Column header word-wrap

Replaced the single uniform `numW` (one width applied to every numeric column) with a
**per-column `colWidths` array**, threaded through `buildWordTblHeader`,
`buildWordDataRow`, `buildWordSectionRows`, and `buildWordRptTable` in place of `numW`.

`computeColWidths(groups, cols, avail, pt)`:
1. Computes an even-share baseline width: `Math.floor(avail / cols.length)`.
2. For each column group present in `cols`, estimates the DXA width needed for the
   group label's **longest single unbreakable word** (split on whitespace only — e.g.
   "Rating / Capacity" → "Capacity", "Added (Removed)" → "(Removed)", "Remaining" →
   "Remaining" itself) at the header font size (7.5pt bold), divided across however many
   sub-columns that group has selected.
3. Each column's width is `Math.max(baseline, thatGroup'sMinPerCol)`.

Only groups whose selected-column count is too small to absorb their longest word get
widened; other columns stay at the even-share baseline. This avoids the bloat of
widening *every* column to satisfy the narrowest one (an earlier draft of this fix did
that and pushed total table width well past the page's usable width — rejected).
Multi-word labels may still wrap between words/hyphens (acceptable per spec); only a
hard mid-word break is treated as a defect.

The word-width heuristic (`Math.ceil(longestWordChars * pt * 9.5) + 160`) is an
approximation (~9.5 DXA per character per point for bold text, plus ~160 DXA for cell
padding) — not exact font metrics. Verified against a default-config AC table: total
width came to 13520 DXA (target usable width 13392), with only the `cap` (Rating /
Capacity, 1 selected column) and `rem` (Remaining, 1 selected column) groups widened
above the 699 DXA baseline, to 730 and 802 DXA respectively.

### 19.3 Notes column left divider

`buildWordTblHeader()`'s Notes header cells (row 1 and row 2) and
`buildWordDataRow()`'s Notes data cell now pass `leftBdr:true` to `wxTc()`, matching the
left border (`<w:left w:val="single" w:sz="12" w:color="777777"/>`) already used between
numeric column groups.

### 19.4 "Notes" sub-heading style

`buildTablesContent()`'s annotation-list heading (distinct from the per-column Notes
header in §19.3 and from the `wu-general-notes` content control) no longer sets
`style:'Heading2'`. It now renders as a Normal paragraph with a bold, 11pt run
(`wxRun('Notes',{b:true,sz:11})`), with no `w:pStyle` element.

---

## 20. Revision 20 — Sibling Reordering, Status Grouping, and New Report Tabs

*Last updated: 2026-07-08*

### 20.1 Sibling ordering and status grouping

Each node now carries an explicit ordered list of its children, rather than relying on
whatever order the nodes happened to be saved in. Within a given parent, siblings are
grouped in a fixed macro order — **Existing, then Removed, then New** — while preserving
the user's own custom order within each status group.

Up/down reorder controls appear on each tree row, letting the user move an item earlier
or later among its same-status siblings. The controls are disabled at the top/bottom of
that status group (an item cannot be reordered past a sibling with a different status).

This ordering is the single source of truth for sibling sequence everywhere in the
app — the tree, the Load Analysis Summary table (§6), Print Report (§13), and Word
export (§15–19) all reflect the same order and the same Existing → Removed → New
grouping.

Legacy save files (predating this revision) have their sibling order backfilled on load
from whatever order the nodes were previously stored in, so existing projects open with
their visual order unchanged.

### 20.2 AC/DC visual differentiation in the tree

DC-flagged tree rows are visually distinguished from AC rows with a background tint and
a left accent bar. This is a styling-only change — the tree is **not** structurally split
by AC/DC, since a conversion item's DC output can sit several levels beneath an AC
ancestor (e.g. a TRU's DC side under an AC bus); splitting the tree would break that
parent/child nesting and the "+ Child" workflow.

### 20.3 Power Distribution Summary (new tab)

A new read-only report, filtered to **Total Aircraft Load, Generation, Conversion, and
Distribution** items only — Circuit Breakers, Fuses, and terminal Loads are excluded.

Columns: **Capacity, Net Change, New Load, Remaining** (Existing Load and Load are
dropped from this report, since those columns are specific to Load-status rows).
Otherwise organized the same way as the Load Analysis Summary table (§6): AC/DC split
into separate sections, same indentation and section ordering rules.

### 20.4 Load Analysis Detail (new tab)

A new read-only report: one small table per non-Load item that has children, showing
just that item plus its immediate children, in the same column format as the current
Print Report configuration (§13).

Each table is preceded by a breadcrumb line showing the distribution path from the top
of that item's AC/DC system down to its immediate parent — e.g. `RH Main > Galley AC >`
for an item two levels under an AC bus, or `RH Main TRU > RH ACC #1 >` for an item past
a TRU conversion boundary onto a DC bus. The breadcrumb is omitted for root items, for items
whose immediate parent is the Aircraft Total Load (Root-type) item, and for the entry point
of each AC/DC system (an item whose immediate parent is on the other side of a conversion
boundary), since there is no useful same-system path to show for those. A root-level item of
any other type (e.g. a standalone Generator entered as its own top-level item, not under the
Aircraft Total Load) still gets a breadcrumb for its own descendants, including that item's
own name at the top of the chain (Revision 42 cleanup — previously any structurally root-level
parent suppressed the breadcrumb, which wrongly hid it for non-Root-type top-level items too).

Tables are presented in the same order the items appear in the Load Analysis Summary
table, grouped AC then DC (or DC then AC, matching whichever comes first at the root).

---

## 21. Revision 21 — Inline-Editable Existing/Removed and New Grids

*Last updated: 2026-07-09*

### 21.1 Overview

Two new tabs provide spreadsheet-style inline editing as an alternative to the Edit Item
(§7) and Add Item(s) (§8) dialogs for routine data entry — adding, editing, reordering,
duplicating, and deleting items without opening a modal for every change.

### 21.2 Existing/Removed tab

One row per item with status Existing or Removed, in the same hierarchical order as the
tree (§20.1).

**Editable columns:** Item Type, Description, Ref Des, Status, Efficiency, Power Factor,
then Capacity / Existing Load / Load column groups (same units per AC/DC as §6.1/§6.2).

Item Type changes are restricted to **same-shape swaps** — e.g. Bus ↔ Feeder, Generator
↔ Alternator ↔ Battery, Circuit Breaker ↔ Fuse. Type changes that would require
restructuring an item's capacity/load fields (switching into or out of a Load type or a
conversion role) are not offered in the grid.

Cells that don't apply to a given row (e.g. VA/VAR/pf for a DC item, or the Load columns
for a non-Load item) are shown disabled/dashed rather than hidden, so the column layout
stays consistent across rows.

**Row actions:** reorder (same up/down mechanism as the tree), **Duplicate**, **Delete**,
**+ Child** (opens the Add Item(s) dialog), and **Edit** (opens the full Edit Item
dialog, for Net Change Override and Notes/References — the two things this grid doesn't
expose inline). Duplicate and Delete prompt for confirmation when the item has children,
since both actions then apply to the entire branch — Duplicate deep-copies the item and
every descendant (with fresh internal identities); declining the prompt cancels the
action rather than falling back to a shallow copy.

### 21.3 New tab

Shows both **Existing**-status items (read-only, for context — so the user can see where
in the tree to attach a new item) and **New**-status items (fully editable). Status
cannot be changed from this grid in either direction.

**Editable columns for New rows:** Item Type (same restriction as §21.2), Description,
Ref Des, Efficiency, Power Factor, then Capacity / Load / Net Change column groups. Net
Change is a read-only computed display here (matching how it's shown in the Load
Analysis Summary table, §6), not a directly editable field.

### 21.4 Editing model

Edits commit immediately — changing a cell recalculates and re-renders right away, using
the same underlying calculation logic as the dialogs (no separate "apply"/"calculate"
step). A **Cancel** button reverts every change made since the tab was last opened (a
snapshot is taken each time the tab is entered); a **Save** button re-baselines that
snapshot.

### 21.5 AC/DC visual differentiation

Same tint/accent-bar treatment as the tree (§20.2), applied per grid row.

---

## 22. Revision 22 — Tab Reorganization, Voltage/AC-DC Grid Columns, DC Tint Intensity

*Last updated: 2026-07-11*

### 22.1 Tab reorganization

- **Power Distribution Summary** and **Load Analysis Detail** (§20.3–20.4) moved from
  top-level tabs to sub-tabs of the right-hand pane, positioned after Load Analysis
  Summary — alongside the Power Distribution Tree, which stays visible while viewing
  either report.
- **Existing/Removed** and **New** (§21) moved from right-hand-pane sub-tabs to
  top-level tabs, positioned next to Document. Full width; the Power Distribution Tree
  is hidden while either is active, matching the Document tab's existing layout.

### 22.2 Voltage and AC/DC columns in the Existing/Removed and New grids

Added immediately after the Status column, matching the Load Analysis Summary table's
column order (§6). Editability follows the same locking rules as the Edit Item and Add
Item(s) dialogs (§7.2/§8.4) exactly:

| Scenario | Volts | AC/DC |
|---|---|---|
| Parent exists; regular (non-conv) node | Locked to parent value | Locked to parent value |
| Conv IN node; parent exists | Locked to parent value | Locked to device type |
| Conv IN node; no parent | Editable | Locked to device type |
| Conv OUT node | Editable | Locked to device type |
| No parent (root); regular node | Editable | Editable |

In the New tab, Existing-status context rows force both columns read-only regardless of
the table above, consistent with every other column on those rows (§21.3).

### 22.3 DC row highlight intensity

Background tint opacity and accent-bar width increased in the Existing/Removed and New
grids specifically, to improve AC/DC differentiation. The tree's DC-row styling (§20.2)
is unchanged.

---

## 23. Revision 23 — Grid Editing Fix, Layout Polish, "+ Child" Rework, Report Polish

*Last updated: 2026-07-12*

### 23.1 Grid editing bug fix

The Existing/Removed and New grids (§21) had a real defect, not just a rough edge:
editing a cell in a multi-key value group (Capacity, Existing Load, Load) could silently
revert to its previous value. Cause: the underlying derivation helpers recompute a whole
group from a **fixed priority order** among its sub-fields (roughly W/VAR > VA+W > VA+PF
> W > VA > A last for AC; A before W for DC) — once a higher-priority field had any
value, editing a lower-priority one (commonly A) got discarded on the next recompute.

Fixed by making whichever key the user just edited authoritative: a legitimate two-field
pair (e.g. W+VAR entered together) is still honored if the edited key's pair partner also
has a value; otherwise the edited key alone drives the derivation. A **Reset** button was
also added per column-group per row, clearing that group back to blank — the simpler
alternative to auto-clear-on-edit that the original request had flagged as needing
careful one-time-per-session logic to avoid continually wiping re-entered values.

### 23.2 Grid layout and interaction changes (Existing/Removed and New)

- Description/Ref Des/Status columns widened (superseded by §26 — the widths chosen here
  still weren't sufficient; see below).
- Capacity's combined column split into two always-present columns, "VA (AC)" and
  "W (DC)", each inhibited (disabled, dashed) for the wrong AC/DC type — matching how the
  5-key groups already inhibit inapplicable sub-columns.
- Item and Status columns made sticky/frozen with horizontal scroll for the rest
  (**superseded by §26** — frozen columns were removed entirely after causing two rounds
  of layout bugs; see §26).
- Existing/Removed: status shown as a click-to-toggle badge (existing ↔ removed),
  matching Load Analysis Summary's badge style, replacing the dropdown. New: matching
  badge styling, display-only (status isn't editable there).
- New grid's existing-status context rows now genuinely hide (not just disable)
  Efficiency/PF/Capacity/Load/Net Change values, and lose the Edit button — both had
  previously only been disabled while still showing/offering their values.

### 23.3 "+ Child" behavior

Clicking **+ Child** in either grid now inserts a blank, immediately-editable child row
directly (status defaults to Existing for the Existing/Removed grid, New for the New
grid) instead of opening the Add Item(s) dialog. New child defaults to type **Load**.
**+ Child** is hidden entirely for Conversion-IN nodes, in both grids and the LH tree —
adding a child there is invalid since a conversion item's only valid child is its own
paired OUT node, which is created automatically as part of the conversion pair itself.

### 23.4 Power Distribution Summary and Load Analysis Detail polish

- Section headings include voltage ("115 VAC Summary"/"28 VDC Summary" for Power
  Distribution Summary; "115 VAC Detail"/"28 VDC Detail" for Load Analysis Detail).
- Conversion-IN items excluded from both reports as report *subjects* (Power Distribution
  Summary rows and Load Analysis Detail's own per-item tables) — the OUT side still shows,
  and an IN node still correctly appears as a child row within its actual parent's table
  in Load Analysis Detail.
- Load Analysis Detail: column widths made consistent across every table within a section
  (shared colgroup, computed once per AC/DC section); Removed/Added pseudo-label rows now
  appear per table (mirroring Print Report's convention), including the case where the
  table's own subject item is itself New (an "Added" label is inserted above that first
  row); the breadcrumb path moved from a line above the table into the table's own empty
  header cell; notes/references renumbered locally in this report's own top-to-bottom
  order and shown directly below each table, rather than collected globally at the end.
- **Zero vs. "not applicable" fixed at the shared formatter level** (`fmtRpt`/`fmtPfRpt`):
  previously any near-zero real value was collapsed to null and rendered as an em-dash,
  indistinguishable from a genuinely inapplicable cell. A real zero now renders as "0"/
  "0.00"; a true N/A cell (value never existed) still renders as "—". This fix is shared
  with Print Report and Word export, not just Load Analysis Detail.

---

## 24. Revision 24 — Grid Item Type & Column Overhaul, Live Refresh, Report Column Settings

*Last updated: 2026-07-12*

### 24.1 Item Type dropdown

Expanded from a "same-shape swaps only" restriction to the full Generation/Distribution/
Protection/Load type menu for any node that isn't Root and doesn't have a conversion role.
Conversion-role rows (TRU/Inverter/etc., IN or OUT) keep a fixed, single-option dropdown —
a conversion item is a paired IN/OUT structure, not a single-node type change, so free
switching isn't offered for those rows. Switching a node's type initializes whatever
fields the new type requires (capacity/existing load for capacity-bearing types, load
value for Load) if missing, without touching whatever the old type left behind.

### 24.2 Grid numeric-value display and editing

- Numeric cells display **rounded** values at rest, matching Load Analysis Summary's
  rounding tiers, while the full-precision value is retained in the underlying data and
  swapped in automatically while the cell is focused, so editing is always exact. The
  rounded display returns on blur if the value wasn't changed.
- Every numeric column within the Capacity/Existing Load/Load/Net Change groups given a
  uniform width, sized for the widest plausible value, instead of relying on the
  browser's default column-sizing (which let whichever column had the widest content that
  render pass squeeze its neighbors). Horizontal scrolling picks up the rest.
- Reset buttons (§23.1) now clear the affected group fully to blank, not to zero — the
  Existing Load reset had been zeroing the group instead of blanking it, inconsistent
  with the Load reset, which already blanked correctly.
- Cells that aren't available for editing (wrong AC/DC type, wrong item type, read-only
  context row) get a subtle fill so they read as visually distinct, not just faded.

### 24.3 Live refresh on every grid edit

Every grid edit (not just Save) now refreshes the Power Distribution Tree and every
report tab immediately — previously, ordinary cell edits only re-rendered the active
grid itself, leaving the tree and other reports stale until some unrelated action
happened to trigger a fuller refresh. Since grid edits already apply live, that staleness
was misleading regardless of which specific action triggered the refresh.

### 24.4 Power Distribution Summary — Print/Export column settings

Power Distribution Summary's columns (Capacity, Net Change, New Load, Remaining) are now
driven by the same Print/Export column-selection settings (§13.1) used elsewhere, instead
of a fixed, hardcoded column set — toggling a column checkbox in that dialog changes what
Power Distribution Summary shows, the same as it already did for Print Report.

### 24.5 Load Analysis Detail — two small fixes

- Group header labels (e.g. "Rating / Capacity") now wrap instead of clipping.
- The redundant "Added" pseudo-label is no longer repeated for an all-new item's already-
  new children — if the table's own subject row is itself New (and already labeled), its
  New-status children don't get a second, repeated label. Print Report and Word Report
  already handled this correctly via their own recursive tracking; Load Analysis Detail's
  simpler per-table logic just needed to match.

---

## 25. Revision 24 Follow-Up — Grid Column Layout Corrections

*Last updated: 2026-07-12*

Two rounds of user feedback after Revision 24 traced the Existing/Removed and New grids'
column-width problems to real bugs in the layout mechanics themselves — not to the tab
placement, the VA/W column split, or the frozen-column concept as such. Both fixes were
verified by measuring actual rendered pixel widths in-browser, not by re-reading the CSS.

### 25.1 First fix: two CSS bugs in the column-width mechanism

1. **Sticky-column selectors matched the wrong cells.** The frozen Item/Status columns
   were styled via `:nth-child(1)`/`:nth-child(2)`. The grid header is two physical
   table rows (group labels, then A/VA/W sub-labels) — `nth-child` is relative to each
   row's own children, so in the second row it matched the first two Capacity
   sub-header cells instead of Item/Status, forcing the frozen-column width and position
   onto them and corrupting that row's widths. Fixed with explicit CSS classes instead of
   positional selectors.
2. **The table wasn't sized to its own columns.** `table-layout:fixed` combined with
   `width:auto`/`min-width:100%` let the browser shrink the whole table to fit the visible
   pane and compress every column proportionally, instead of holding each to its declared
   width — `table-layout:fixed` only holds columns to their declared widths if the table's
   own width is at least the sum of them. Fixed by giving the table an explicit width
   equal to the exact sum of its declared column widths.

### 25.2 Second fix: Item Type / Description / Ref Des still not viewable

After 25.1, the numeric columns (Capacity, Existing Load, Net Change, Load) were
correctly and evenly sized, but Item Type, Description, and Ref Des still weren't usable.
Root cause: the frozen Item column crammed a badge, the Item Type dropdown, the
description, and the ref des into a single ~300px flex row — measured directly, the Item
Type dropdown was rendering at under 12px wide, with description and ref des stuck at
their bare minimum widths. 300px was never enough for all four.

Per the user's own stated fallback (prefer unrestricted horizontal scrolling over
obscuring these columns), **sticky/frozen columns were removed entirely** — the second
layout bug the mechanism had caused in as many rounds — rather than patched further.
Item Type, Description, and Ref Des are now three separate columns (240px/260px/100px)
instead of one cramped cell; the whole table scrolls horizontally together, including
what used to be the frozen columns. The DC-row blue tint and left accent bar now span all
the identity columns (Item Type through AC/DC) using explicit CSS classes rather than
column-position selectors, avoiding the same class of bug going forward.

---

## 26. Revision 24 Follow-Up (Round 2) — Grid Column Balance, Contrast, Density, Tab Navigation

*Last updated: 2026-07-14*

Four more usability items on the Existing/Removed and New grids, raised after §25's fixes
had settled. Verified live via `getBoundingClientRect()`/`scrollWidth` measurements on a
seeded 6-level-deep tree across both grid tabs, per the user's concern about repeated
regressions in this area — including the Tab-key fix's edit-then-rerender race condition.

### 26.1 Item Type vs. Description column balance

At depth 5-6 in the tree, the Item Type column's fixed width combined with per-level
indentation left too little room for longer type names (e.g. "Circuit Breaker" clipped in
its dropdown), while Description had far more width than any real description text needs.
Item Type widened (240→270px) and Description narrowed (260→170px); per-level indent
reduced (14→10px). Confirmed at depth 6: type dropdown now renders at 126px vs. a 125px
`scrollWidth` need, no clipping.

### 26.2 Disabled-cell fill contrast

The gray fill marking inapplicable/disabled cells (§24.2) was too subtle to read as
distinct from editable cells at a glance. Background raised from
`rgba(255,255,255,.06)` to `rgba(255,255,255,.16)`.

### 26.3 Grid density scaled for 100% zoom

Both grids had been designed at pixel/font values that read best at ~90% browser zoom.
Rather than only fix that at one zoom level again, grid font-sizes, cell padding, and all
column widths were scaled down by ~0.9 together in one pass, so 100% zoom now gives the
same density the user had been achieving manually at 90%. The column-width /
`table-layout:fixed` mechanism from §25.1 is unchanged — only the declared values were
scaled, not the mechanism.

### 26.4 Tab key advances to the next editable cell

Tab (Shift+Tab reverses) now moves focus to the next editable cell within the same row,
skipping disabled cells and the status-toggle button, rather than falling through to the
browser's default tab order. The tricky part: a value-changing edit's `change` handler
(`gridFieldChanged`) runs `recalc()`/`persist()`/`renderAll()` on blur, which rebuilds the
row's DOM and refocuses the *same* field — a race that would otherwise undo any Tab
navigation attempted through it. The new `keydown` handler captures the row's `data-nid`
and the field's position index before blurring, then resolves the actual next element
after a `setTimeout(0)`, so it runs after any synchronous rerender instead of before it.

---

## 27. Revision 27 — AC Sign Fix, Edit Modal Sections, Tab Reorg, Document Tab Restructure, Grid Polish, Calc-on-Demand, Net Change Override Entry

*Last updated: 2026-07-18*

Largest single wish-list round to date (14 top-level items across calculation logic, the Edit
Item dialog, the Analysis tab, the Document tab, and both data-entry grids), implemented and
verified in-browser across 7 phases, each confirmed before moving to the next.

### 27.1 AC sign-preservation fix

`deriveAcFromWVar(w,var_,v)` — the function nearly every AC derivation path funnels through —
computed `VA = √(W²+VAR²)`, always non-negative, discarding W's sign. A removed AC child
correctly produced a negative W in Net Change rollups, but VA and A (derived from it) came out
positive — a real sign-consistency bug, not just a display quirk. Fixed by making VA's sign
follow W's sign; `pf = W/VA` still resolves correctly since a matching sign pair divides to the
same positive ratio as before. The Edit Item modal's "Calculate" button (`doEditCalculate`'s
`calcAcGroup`, the `VAR → W` direction) had the same defect and received the same fix. Verified
against the exact reported scenario: an AC bus with a removed 200 W / 40 VAR load produces Net
Change W=-200, VA=-204, A=-1.77 at both the load and its parent, visible correctly in the tree
badge and Load Analysis Summary — not just in raw state.

### 27.2 Edit Item dialog: status-conditional sections

`efShowSections()` now also hides "Net Change Override" when Status = Removed, and "Existing
Load" (newly wrapped in its own `#ef-sec-exload` container) when Status = New — in addition to
the pre-existing hide conditions (has children, conversion pair), which remain unaffected.

### 27.3 Analysis tab position and LH pane column alignment

Analysis moved to the last tab position (after New) — a pure markup reorder; no CSS in the tab
bar depends on button order.

The "align status badges" / "align load change value" requests turned out not to be a
per-row vertical-centering problem (flexbox already centered everything correctly) but a
column-alignment-down-the-page problem: `.node-desc`'s `flex:1` absorbs whatever space isn't
used by the row's other elements, so any row that omitted an element — Load rows never showed
a net-change badge; Load/Removed/conversion-IN rows hid "+ Child"; the three status labels
("existing"/"new"/"removed") have different natural widths — let its description grow into
the freed space, shifting the status badge and net-change value to a different X position
depending on that row's particular combination. Fixed with three coordinated, tree-scoped
changes: the net-change value and "+ Child" button are now always rendered (`visibility:hidden`
reserving their layout space when not applicable, the same technique already used for leaf
nodes' toggle button) instead of omitted, and the status badge got a fixed width with centered
text instead of sizing to its own text length. Verified across 9 rows spanning 5 depth levels,
all three statuses, and a Load-type row: badge and net-change value land at the exact same X
position on every row.

### 27.4 Document tab restructuring

"Aircraft & Document Identity" split into **Document Properties** (Doc #, Rev, Prepared by, Rev
Date, new Revision Description) and **Aircraft Information** (Make, Model, Designation, Serial
#, Flight Phase, new Interval) — both inside one `<form>` so the existing name-keyed sync/
persistence wiring needed no changes. "Approved by" removed (it was never wired into the Word
export template anyway).

Rev Date is now a native date picker, stored internally as ISO (`YYYY-MM-DD`) and formatted to
**MMM-DD-YYYY** everywhere it is displayed or exported via a new shared `fmtRevDate()` helper —
the picker's own on-screen display follows the browser's locale, but the Word export's
`wu-revdate` content control always renders the requested format (verified by JSZip-decoding a
generated `.docx`). `migrateLegacy()` converts any pre-existing free-text date (e.g.
"Jun-20-2026") to ISO so older saves still populate the picker instead of appearing blank.

New meta fields: `revisionDescription` (multiline, default "Initial Release.") and `interval`
(default "Continuous") — document-tracking fields only; distinct from the full per-item
multi-interval load analysis still listed under Future Enhancements (Appendix A).

General Notes are now numbered ("1.", "2.", …) and multiline (textarea instead of a single-line
input); editing, reordering, and persistence all continue to work unchanged.

### 27.5 Grid shared polish (Existing/Removed and New)

- Root row's Type cell now shows "Total Aircraft Load" (matching the Edit modal and reports)
  instead of the literal internal type string "Root".
- Del/Dup hidden on conversion-**output** rows — structurally paired with their IN parent, so
  duplicating/deleting independently doesn't make sense (both already happen via the IN row).
- Duplicate's confirmation is now a real 3-way choice (Item Only / Entire Branch / Cancel) via
  a new small reusable `showChoiceDialog()` overlay, replacing the old two-outcome
  `confirm()` (which could only offer "duplicate the whole branch" or abort entirely).
- `duplicateBranch()` now appends " (copy)" to every descendant, not just the top node.
- The DC row's left accent bar moved from the `<td>` onto the inner (already depth-indented)
  flex div and gained `border-radius`, so it starts at the badge's position and reads as
  rounded — matching the LH tree pane's treatment — instead of starting at the cell's outer
  edge with square corners. (The bar renders slightly shorter than the full row height, a minor
  cosmetic side effect of table cells not reliably honoring percentage heights; judged not
  worth a riskier fixed-row-height change to close entirely.)
- Footer message gained a second line: "Use Analysis tab to add TRUs." — an interim stopgap,
  not a new TRU-creation capability in the grids themselves. (Resolved in §41 — the grids gained
  their own "+ Item" button and an in-row TRU trigger, and this footer line was removed.)

### 27.6 Grid AC groups: Calc-on-demand instead of calc-on-every-edit

AC Existing Load / Load Value groups (both grids) no longer auto-derive the other 4 fields the
instant one cell is edited — `gridCommitPowerGroup` now stores just the edited key for AC rows,
leaving the rest of the group untouched, so entering several fields in sequence (A, then VA,
then pf) no longer has an earlier entry silently overwritten by the derivation that used to
fire on every blur. DC groups are unaffected (simple A↔W conversion, never reported as fighting
entry).

A new per-row **Calc** button (before Dup, shown on any AC row with an applicable group) fills
in whatever can be derived from what's present — reusing the exact same cascading fill logic as
the Edit modal's own "Calculate" button (`calcAcPowerGroup`, mirroring `calcAcGroup`) — without
ever overwriting a value already entered. The grid tab's **Save** button now also runs this
derivation across every AC row before re-baselining the Cancel snapshot, so a later Cancel
reverts to the calculated values, not the pre-save partial ones.

### 27.7 New grid: direct Net Change override entry

New-status, non-load, childless rows can now enter a Net Change override directly in the New
grid's Net Change column group — the same `netChangeOverride` field the Edit modal already
supported, just exposed for grid entry in this specific case. AC keys follow §27.6's pattern
(raw storage, Calc/Save-driven derivation); DC keys (A and W only) auto-derive as before. "+
Child" hides once an override becomes active (clearing it via the new reset button — which
resets to `null`, not a blank object, since `calcNC` treats any non-null override as active even
when every key inside it is blank — restores "+ Child"). Rows with children, or existing-status
context rows, are unaffected and keep the original read-only computed display.

---

## 28. Revision 27 Follow-Up — Calculate & Save Unification

*Last updated: 2026-07-19*

Follow-up request after Revision 27 landed: revise the AC field-derivation rules (§7.7) and,
critically, make the Edit Item dialog's **Save** button, its **Calculate** button, the **Add
Item(s)** modal's Save, and the grid's **Calc**/**Save** buttons all apply the identical rules —
previously Save (in both the Edit and Add modals) used a separate, simpler function (`autoAc()`)
that had drifted out of sync with Calculate's own cascading logic, even though §7.12 already
documented that "Calculate... applies automatically on save."

Tracing the requested table against the existing cascade found it was **already correct** for
six of the nine specified rows (all three single-field cases, and A+W / VA+W / A+VAR / VA+VAR)
— the real defect was that `autoAc()`, not the cascade, was missing an A+W case entirely (it
silently discarded A whenever W was also present). Two genuine gaps existed in the cascade
itself, both explicitly flagged in the request as "(change from current function)":
- **W+VAR** with neither A nor VA given: no path derived VA from these two at all.
- **W+pf** with neither A nor VA given: no path derived VA = W/pf.

Fixed by extending the shared `calcAcPowerGroup()` (introduced in Revision 27, §27.6) with an
explicit VA-establishment priority order — A directly; else W+VAR (Pythagorean); else W+pf
(division); else W alone (unity pf assumed) — and retiring `autoAc()` entirely in favor of this
one function, now called from all five entry points. See §7.7 for the full revised table.

Verified with 14 cases run directly against the function (all 9 specified rows, the 4 unlisted
combinations, and the fully-blank case) — every result matched hand-derived expectations exactly
— then confirmed live through each of the five real UI paths (Edit Calculate, Edit Save without
Calculate, Add Item(s) Save, grid Calc, grid Save), each producing identical, correct results for
the same inputs.

---

## 29. Revision 27 Follow-Up (Round 2) — Conversion Pair Cross-Derivation, Conv PF Fix, Capacity Warning Fix

*Last updated: 2026-07-19*

Three requests: extend the Edit Item dialog's Calculate/Save cross-derivation to conversion
(especially TRU) items' Capacity and Existing Load rows; fix a Conv. Power Factor field that
looked editable from the OUT node's dialog but silently discarded any change; and fix a warning
that failed to fire when capacity was blank rather than an explicit 0.

An initially-requested fourth item — adding editable "OUT Volts"/"OUT AC-DC" fields to the
Conversion Parameters section — was cancelled after live testing showed the OUT node's own
top-level Volts field is *already* editable when opening Edit directly on the OUT node (per
§7.2); the only gap was that this wasn't visually obvious, since the Conversion Parameters
section itself looks identical regardless of which side of the pair you opened Edit on.

**Conv. Power Factor fix**: the field lacked the `disabled` state and reset-on-view behavior
Efficiency already had when editing the OUT node — it looked editable, but `doEditSave`'s OUT
branch never read it into anything, so a change made there silently reverted on next open
without ever reaching the IN node's stored `convPf`. Now disabled identically to Efficiency; see
§7.9.

**Conversion pair row cross-derivation** (§7.7, §7.9, §7.12): traced the actual behavior first
rather than assuming — the Edit modal's Calculate button was a complete no-op for the
Conversion Parameters section's Capacity/Existing Load rows, and Save's `mkCap`/`mkLd`
processed each side fully independently, leaving a blank side blank (capacity) or defaulted to
zero (existing load) instead of deriving it. Implemented via new shared functions
(`calcConvPairRow` and its helpers `convSideRealPower`/`convSideFromRealPower`/
`convSideFillOwn`) used identically by both Calculate and Save: compute the entered side's real
power (W = V×A for DC; W = VA×convPf for AC), scale by efficiency in the appropriate direction,
then re-expand into the other side's own A/VA(W). Verified against §3.3's formulas with a TRU
(AC-in/DC-out) in both directions, then again with an Inverter (DC-in/AC-out, testing the
reversed AC/DC arrangement to confirm the logic isn't TRU-specific), and confirmed editing from
either the IN or OUT node's own dialog produces identical results. Existing Load still
zero-defaults (never `null`) when both sides are left entirely blank, unchanged from before.

**Capacity warning fix** (§11): `warnNode`'s overload check (W3) was gated behind
`if(node.capacity)`, so a node with no capacity entered at all never warned regardless of how
large the new load was — only an explicit capacity of `0` triggered it. A blank capacity is now
treated as zero for this comparison, matching the explicit-0 case. Verified 5 scenarios (blank
capacity + positive load now warns; blank capacity + zero load doesn't; explicit-0 and
real-capacity cases unchanged) with no regressions.

---

## 30. Revision 27 Follow-Up (Round 3) — Conversion Dialog Unification, Grid In-Field Prompt, Grid Scroll Fix

*Last updated: 2026-07-19*

Three requests: fully unify the conversion-pair Edit dialog regardless of which side it's
opened from (§7.2, §7.9); an in-field placeholder for the New grid's overridable Net Change
cells; and a grid scroll-position bug affecting nearly every in-row button.

**Conversion dialog unification** — see §7.2 and §7.9 for the resulting behavior. Implemented
by adding the Identity row (IN Volts/AC-DC read-only, OUT Volts editable, OUT AC/DC read-only)
to the Conversion Parameters section, hiding the dialog's ordinary top-level Volts/AC-DC row
for conversion items, making Efficiency/Conv. Power Factor always editable, and updating both
`doEditSave` and `doEditCalculate` to read IN Volts from the actual IN node (never user-edited)
and OUT Volts from the new field (rather than the old top-level field, now hidden), persisting
Efficiency/Conv. PF to the IN node's own stored fields regardless of which side's dialog was
used to save. Also fixed a related gap the change surfaced: Efficiency's range validation
(0.01–1.0) previously only ran when editing the IN node — since it's now editable from either
side, the validation now runs for both. Verified opening Edit on the IN and OUT nodes of a TRU
pair produces byte-for-byte identical field states, and confirmed persistence in every
direction (OUT Volts edited from either side; Efficiency/Conv PF edited from OUT correctly
reaching the IN node's stored fields, previously silently discarded; the validation blocking an
out-of-range Efficiency entered from OUT).

**New grid in-field prompt**: eligible Net Change cells (New status, non-load, childless, no
override yet entered — see §27.7) now show a subdued "auto" placeholder, matching the intent of
the Edit modal's "Leave blank to auto-calculate" and the Add Item(s) modal's "blank if children"
prompts. "auto-calc" was considered but doesn't fit the grid's actual cell width (~40px usable
after padding, measured directly rather than assumed).

**Grid scroll-position fix**: every grid render rebuilds its `.grid-scroll` container via
`innerHTML`, producing a brand-new element with no scroll history — confirmed directly (the
element reference changes and `scrollTop` resets to 0) as the cause of the reported
disorientation on nearly every in-row button (status toggle, up/down, Dup, Edit, Del, Calc).
The type-dropdown case read as less disruptive only by coincidence: changing it refocuses the
same field afterward (existing behavior, unrelated to scrolling), and the browser's native
focus-scrolls-into-view behavior happened to land roughly back where the user was. Fixed by
having both grid render functions capture and restore `.grid-scroll`'s scroll position by
default around the rebuild. "+ Child" is the sole exception, by design — it now explicitly
scrolls the newly-added row into view (centered) and focuses its Description field afterward,
overriding the default scroll-preservation since that's the one action that should move the
viewport. Verified scroll position holds across toggle/up/duplicate from a mid-list row, and
that "+ Child" correctly centers and focuses a new row added far down a 30-row list.

---

## 31. Revision 27 Follow-Up (Round 4) — Add Item(s) Dialog Restructuring

*Last updated: 2026-07-23*

Requested as "tonight's entertainment": reorganize the Add Item(s) dialog's "Items to Add"
table to match the Existing/Removed and New grids' own field sets, order, and calculation
behavior, rather than the dialog's own separately-evolved (and in places incomplete) column
set. See §8 for the resulting field layout and column rules.

**Volts promoted to a shared field** (§8.1, §8.4): since every row in the table shares the same
Parent, and Volts for a regular or conversion-IN node is either locked to that parent or free
only when there's no parent (§7.2), repeating it as a per-row column added nothing — one shared
read-only field (editable only for new root-level items) replaces it, positioned between Item
Type and AC/DC per the request.

**Column sets now mirror the grids exactly** (§8.3): previously the same fixed column set
showed regardless of Status, with Existing Load and the (mislabeled) "Load" net-change-override
columns always shown together — neither matches how the Existing/Removed and New grids actually
work, where a row shows one or the other, never both. Existing Load also had genuine gaps (no A
or pf field for AC), and Load-type's own value was missing its A field. All fixed by threading
`status` into `afCols()` and expanding every AC group to the grids' full A/VA/W/VAR/pf set.
Conversion items' Cap/Load fields, previously a single VA-or-W field per group, now split into
A + VA/W pairs (matching the Edit modal's conversion-pair section), reordered to group by side
first (IN Cap, IN Load, OUT Cap, OUT Load) rather than by group first — verified against a
worked TRU example matching exactly.

**Calc-on-demand extended to the Add dialog** (§8.3): the old per-row `oninput`/`blur` handlers
(auto-deriving VAR/pf on every keystroke, and conversion Cap/Load via simple efficiency
multiplication on every keystroke) are gone, replaced by the same `calcAcPowerGroup()`/
`calcConvPairRow()` functions the rest of the app already uses (§7.7, §7.9), driven by a new
per-row Calc button and an automatic pass on Save for any fields still blank. Every column group
(including Capacity, which doesn't need Calc since it has no VAR/pf) now has its own Reset
button, matching the grids' one-reset-per-group convention.

**Modal width** (§8.1): auto-computed from the current column count instead of the dialog's
normal fixed width, so a conversion item's fuller field set doesn't cramp — reverts to the
normal width when the dialog closes.

**Incidental fix caught along the way**: `doAddSave`'s conversion power-factor default
incorrectly gave Inverter the same 0.95 as TRU (`['TRU','Inverter'].includes(type)?0.95:1.0`);
§3.3 specifies Inverter should default to 1.0. Consolidated into one shared `convPfDefault()`
helper (also used by `makeNode()`) so the three call sites can't drift apart again.

Verified thoroughly given the scope: field order/set for every Type × AC/DC × Status
combination (including the exact TRU field order requested), the shared Volts field's lock
behavior with and without a parent, the Calc button's cross-derivation for both AC groups and
conversion pairs, Reset buttons, calc-on-save filling blanks left after a Calc + Reset cycle,
modal width scaling, header/row column-count parity (18=18 for the widest conversion case), and
Duplicate/Delete still working unchanged.

---

## 32. Revision 27 Follow-Up (Round 5) — Non-TRU Conversion Types Hidden from New-Item Creation

*Last updated: 2026-07-24*

Prompted by an unrelated warning-block hit while testing an Inverter in Round 4, which led to
reconsidering whether the other four conversion types (Inverter, Transformer, DC-DC Converter,
Frequency Converter) are worth actively supporting at all, given TRU is by far the most common
in practice. Decided to hide them from new-item creation rather than remove them, since an
inverter-type device (standby/emergency AC off a DC battery bus) is still a real aircraft
component that might matter for some fleets — see §3.3 for the resulting behavior.

Investigated the actual code shape before implementing: the conversion-pair machinery
(`calcConvPairRow`, the Edit modal's conversion-pair section, `doEditSave`/`doAddSave`'s
conversion branches, `convPfDefault()`) is entirely generic, driven by two small lookup tables
(`CONV_IN_ACDC`/`CONV_OUT_ACDC`) rather than per-type branches — there was never a distinct
"Inverter-specific" chunk of code to sequester. This made the right implementation obvious:
leave `NT.CONVERSION`, the lookup tables, and every calculation untouched (so any non-TRU
conversion node already present in loaded data keeps working exactly as before), and filter
only `fillTypeSelect()`'s dropdown-building via a new `SELECTABLE_CONVERSION_TYPES = ['TRU']`
list. `fillTypeSelect()` gained an optional `extraType` parameter so opening Edit on an existing
non-TRU conversion node still shows its own type as a selectable (and selected) option — only
the Add modal, and Edit's dropdown for *other* items, are filtered.

Verified: the Add modal's Conversion optgroup now shows only TRU; the Edit modal's dropdown
shows only TRU when editing a regular item; a simulated pre-existing Inverter node still shows
"Inverter" as its own selected option when Edit is opened on it directly; and that same node's
`isConv()`, `convRole`, `acDc`, `_newLoad` calculation, and the §11 capacity-warning check all
continue to work identically to before this change. Reverting (making a type selectable again)
is a one-line addition to `SELECTABLE_CONVERSION_TYPES`.

---

## 33. Revision 33 (Phase 1) — Existing Load and Child-Sum Warnings

*Last updated: 2026-07-27*

First phase of a larger request (an alternate, row-oriented Load Analysis Detail format, plus
group-scoped notes) — see §34 for Phase 2 (group-scoped notes) and §35 for Phase 3 (the Alternate
report itself). This phase adds two warnings to §11's table, referenced there as the "existing
load not entered" and "child sum
exceeds parent" rows.

The "existing load not entered" warning (2.1 in the source request) could not be implemented as
literally specified: `calcAcPowerGroup`/`autoDc`, the functions that populate `existingLoad` from
the Edit modal, deliberately collapse an all-blank entry to an explicit zero rather than leaving
it `null` — there is no stored "never entered" state to distinguish from a genuine zero. Resolved
by treating an existing-load reading of exactly zero as the blank signal, for non-load Existing
or Removed status items — the same convention already used for the blank-capacity/W3 check.
Confirmed with the user before implementing.

The child-sum warning (2.2) required `warnNode()` to gain access to the node map (it previously
only ever inspected the node passed to it), since it needs to walk immediate children via the
existing `children(id, nodes)` helper. Only one call site exists (`recalc()`), updated to pass
`state.nodes`. For an Existing-status item, sums each immediate Existing/Removed child's
contribution — `existingLoad` for non-load children, `loadValue` for Load children — and warns if
that sum exceeds the item's own `existingLoad`.

Both warnings surface through the existing generic warning plumbing (`allWarnings()`,
`renderWarnings()`, the Print Report/Word warnings list) with no changes needed there — they
were already message-list-agnostic to warning code.

Verified live: created an Existing-status Bus with no existing load entered → W4 fired; gave it
an explicit existing load → W4 cleared; added two Existing-status child breakers whose existing
loads summed to more than the bus's own existing load → W5 fired alongside the (separately
triggered, expected) W3 overload warning from the test setup's unset capacity.

---

## 34. Revision 33 (Phase 2) — Group-Scoped Notes and References

*Last updated: 2026-07-27*

Second phase of the Revision 33 request (see §33 for Phase 1, and §35 for Phase 3 — the Alternate
Load Analysis Detail report itself, which consumes this phase's group scoping for its own Notes
column).

**Data model:** `rowNotes` entries changed from bare strings to `{text, group}`; `rowRefs` entries
gained a `group` field alongside the existing `key`/`comment`. `group` is `null` (the item itself)
by default — existing saves migrate automatically (`migrateLegacy`), converting bare-string notes
to `{text, group:null}` and defaulting `group:null` on any ref missing it, satisfying the source
request's explicit backward-compatibility requirement.

**Legal groups** (`noteGroupsFor(node)`), mirroring the restrictions from the Revision 33 source
document exactly:
- Load-type items, and any Removed-status item — item-only (no group picker shown at all).
- New-status non-load items — item itself, or Capacity / New Load / Remaining.
- Existing-status non-load items — item itself, or Capacity / Existing Load / Net Change / New
  Load / Remaining.

These are the same six ids as the report column-groups (`AC_GROUPS`/`DC_GROUPS`: `cap`, `exload`,
`added`, `nc`, `newload`, `rem`) minus `added` (the Load-value group) — since Load items are
always restricted to item-only notes, there's never a case where `added` would be a legal note
group.

**Edit modal UI:** each note/reference row gained an "Applies to" `<select>` (omitted entirely
when the item has no legal groups beyond "Item"), defaulting to whatever the entry's stored
`group` is. A save-time clamp (`doEditSave`, just before `updateNode`) re-validates every note's
and reference's `group` against the *final* type/status being saved and resets any now-illegal
selection back to `null` — this covers the case where a user changes Status or Item Type in the
same edit session after the group pickers were rendered, without needing to wire a live refresh
into every Status/Type change handler (which would risk discarding in-progress, unsaved note
edits if implemented as a full re-render).

**Backward compatibility for the existing reports:** the old Load Analysis Detail report, the
Print Report, and Word export all continue to attach every note/reference to the item's own row
regardless of `group` — `annotateNode()` (both the copy local to `renderLoadAnalysisDetail` and
the shared `buildAnnotationMap()`) simply reads `.text` instead of the old bare string and ignores
`.group` entirely. Only the future Alternate report (Phase 3) will actually split notes out by
group.

Verified live: group picker renders with the correct 5 options for an Existing-status Bus, hides
entirely for a Load item and for a Removed-status item, shows the New-status subset (Capacity/New
Load/Remaining) for a New-status Bus; a note saved with `group:'nc'` persists correctly and still
surfaces under the item's own row via `buildAnnotationMap()`; a simulated legacy save (bare-string
notes, ref missing `group`) migrates correctly via `migrateLegacy()`.

## 35. Revision 33 (Phase 3) — Analysis Detail – Alternate Report

*Last updated: 2026-07-27*

Final phase of the Revision 33 request (§33 Phase 1: warnings; §34 Phase 2: group-scoped notes).
Adds a new RH sub-tab, "Analysis Detail – Alternate" (`rh-subtab-ladalt`/`ladalt-container`,
`renderLoadAnalysisDetailAlt()`), alongside the existing Load Analysis Detail tab rather than
replacing it — screen-only for now, not wired into Print Report or Word export, confirmed with
the user upfront.

**Shape:** one table per eligible parent (same eligibility as the existing report: non-Load,
not a Conversion-IN node, has children), transposing that report's column-groups into rows:
Parent Item → CAPACITY → EXISTING LOAD (existing-status parent only) → immediate children
(existing first, then an italic "Removed" divider + removed children, then a bold "Added"
divider + new children) → Net Change (existing-status parent only) → New Load → Remaining.
"Not applicable for new items" (source §1.2.1.2.3.1/.2.5.1) is implemented as: skip the Existing
Load and Net Change rows entirely when the parent's own status is `new` — a new-status parent's
Existing Load is always 0 by construction, which would make Net Change and New Load identical
and the Existing Load row a row of zeros, so skipping both is a simplification of "not
applicable" rather than a literal blank/N/A row.

**Columns:** description (no CB rating inline) → dedicated CB/fuse rating column, shown
unconditionally for Protection-type rows regardless of whether Amps is a selected value column
(§1.2.2.2.1) → a modifier column → Notes (present only when at least one node anywhere has a
note/ref) → the union of whichever unit keys (A/VA/W/VAR/pf) are active for *any* of the six
value-groups in Print/Export settings, each row populating only the columns its own group has
active (`activeKeySet(groupId, cfgSide)`) and leaving the rest blank. Verified this union matches
the source document's own worked example exactly: default AC settings produce VA/W/VAR/pf.

The modifier column carries two distinct labels, confirmed with the user: "Added" on the table
subject's own row when the subject's status is `new` (there's no banner row above the subject
itself in this transposed layout, so this is where that indicator lives instead — see below); and
"(Net Change)" on an existing-status *non-load* child row only — a Load child never gets this
label, since a Load's own net change is always 0 while existing and the value actually shown for
it is a Load value, not a net-change figure, so the label would misdescribe what's displayed.

**Child row values:** non-load children use their own Net Change (`_netChange`); Load children
use their own Load value (`loadValue`) — applied uniformly regardless of the child's own status,
per source §1.2.5.2/.2.5.3. Removed values render negative, in parens. Font size 1pt smaller than
parent/group rows (7.5pt vs 8.5pt); indented one level deeper than the CAPACITY/EXISTING LOAD
labels.

**Notes (built on §34's group scoping):** the table subject's own notes/refs are split out by
`group` across its own rows — item-level (`group:null`) on the Parent Item row, `cap`-scoped on
the CAPACITY row, and so on. A child's notes all attach to its single collapsed row regardless of
`group` — a child only ever gets one row in someone else's table (it gets its own full per-group
breakdown only in its *own* table, if it's independently eligible). Local note/reference
numbering restarts per this report, same convention as the existing Load Analysis Detail report;
the same note can be renumbered differently in two different tables if a node appears both as a
child in its parent's table and as its own table's subject — this matches the existing report's
established (not new) behavior, not a regression.

**No "Removed" indicator on a Removed-status parent's own row anywhere** (not a banner, not in
the modifier column) — matches the existing Load Analysis Detail report, which likewise never
labels a Removed subject's own row beyond its italic styling. Confirmed with the user.

**Overload warning highlighting**, added as a same-day follow-up refinement: the New Load row
gets the existing report's `rpt-over`/`rpt-warn` row tint (from the table subject's own
`_warnings`, specifically whether `W3` — new load exceeds capacity — is present) plus
`rpt-over-val` emphasis on that row's own value cells when overloaded. Confirmed with the user
this is the one row it logically belongs to in this transposed layout, since Capacity/Existing
Load/Net Change/Remaining aren't themselves what "new load exceeds capacity" is about. Not
extended to child rows (children only ever get a single collapsed row here, and this wasn't asked
for) or to any other group row.

Verified live with a seeded DC tree (Existing bus, an Existing/Removed/New child each, a
grandchild Load under both the Removed and New children; a separate New-status overloaded bus
with an existing non-load child, an existing Load child, and a new Load child pushing New Load
over capacity) and a seeded AC bus: every row's values, the CB rating column, the per-status
modifier/styling (including the Load-vs-non-load "(Net Change)" distinction and the New-status
"Added" modifier), the New Load row's overload tint and cell emphasis, per-group column activation
on both AC and DC defaults, group-scoped note placement and footnote numbering, and the
empty-state message all checked out against hand-computed expected values. Confirmed no
regression in the existing Load Analysis Detail / Load Analysis Summary / Power Distribution
Summary tabs.

## 36. Revision 36 (Phase 1) — Quick Wins

*Last updated: 2026-07-28*

First phase of an 8-item request ("Watts Up Revision 36 (+).txt"). This phase covers the five
smaller, independent items (§3-5, §7-8 of the source document); the larger notes/references
rework (§1), the "New"/"Added" → "Installed" terminology sweep (§2), and the two warning fixes
(§6) are deferred to later phases.

**+Child default item type by parent type** (source §3): new `defaultChildTypeFor(parent)` —
Total Aircraft Load/Generation/Conversion parents default to Bus, Distribution parents to Circuit
Breaker, Protection parents to Load. Wired into both `gridAddChildRow` (previously always
defaulted to Load) and the LH tree's `openAdd` (previously always defaulted to `afLastType`,
initially "Generator") — but only when `openAdd` is opening for a genuine child (a real parent
id); adding a brand-new root still uses the remembered last-used type, since no parent-type rule
applies there. Supersedes the "New child defaults to type Load" line in §23.3 for the grids' own
+Child button specifically (the Add Item(s) modal opened via the LH tree's +Child is a separate
code path, also updated here).

**Dup button focuses the new item's description** (source §4): `gridDuplicateRow` previously left
focus wherever it was after duplicating; now matches `gridAddChildRow`'s existing convention —
scrolls the new row into view and focuses+selects its description input (still defaulting to
"<original> (copy)").

**Existing/Removed grid +Child no longer zero-fills Existing Load** (source §5): `makeNode()`
seeds `existingLoad:mkPow(0,0,0,0,1)` (explicit zero, pf=1) for every hasCap node regardless of
status — shared by the Add Item(s) modal and `ensureTypeFields()`, so changing `makeNode()` itself
would have affected those too, which wasn't requested. Fixed narrowly: `gridAddChildRow` resets
`existingLoad` back to fully blank (`mkPow()`) immediately after creation, but only when the
grid's `defaultStatus` is `'existing'` (the Existing/Removed grid specifically, not the New grid).
W4 (§33, "existing load reads as zero") already treats `null` the same as an explicit `0`, so this
doesn't change when that warning fires — a truly-blank field and a zero-value field both still
warn.

**"Rating / Capacity" → "Capacity"** (source §7): reverted the `cap` group's `label` in
`AC_GROUPS`/`DC_GROUPS` (§13.2/§13.3), plus three hardcoded copies of the old text in the Print /
Export Settings dialog markup and one in the §13.4 Ampere-Rating-in-Name description. Flows
through automatically to Print Report, Word export, the original Load Analysis Detail report, and
Power Distribution Summary — confirmed via each rendering "Capacity" live. `renderLoadAnalysisDetailAlt`
already hardcodes "CAPACITY" as its own row label (never read `AC_GROUPS`'s label), so it was
already correct and untouched.

**Analysis Detail – Alternate: breadcrumb moved into the header row** (source §8): `detailBlockAlt`
already built `pathHtml` and its local `headerHtml(cols,hasAnnot,leftCellContent)` already accepted
a `leftCellContent` param — it was just being called with `''` while `pathHtml` was separately (and
incorrectly, per this clarification) prepended inline to the Parent Item row's own description
cell. Now passed into `headerHtml` instead, matching the original Load Analysis Detail report's
convention exactly.

Verified live: default child types for Root/Generator/TRU/Bus/Circuit-Breaker parents; Dup on a
childless node focuses+selects "X (copy)"; a fresh Existing/Removed +Child row shows genuinely
blank Existing Load cells (not "0.00"/pf "1.00"); "Capacity" renders correctly in Load Analysis
Detail and Power Distribution Summary headers; the Alternate report's breadcrumb now appears in
the header row instead of inline in the Parent Item row.

## 37. Revision 36 (Phase 2) — Warning Fixes

*Last updated: 2026-07-28*

Second phase of the Revision 36 request (§6 of the source document). Items 1, 2 remain deferred
(see §36 for the overall phase breakdown).

**W5 (§11, §33): AC children now compared on W and VAR, not VA.** The original implementation
summed each child's own `.va` (a vector magnitude, `sqrt(w²+var²)`) for AC nodes, and compared
that arithmetic sum against the parent's own `.va`. Since VA isn't additive the way real (W) and
reactive (VAR) power are, this comparison could miss genuine overages whenever the parent's own
existing load had a non-trivial VAR component inflating its VA figure relative to its W — a
parent at W=100/VAR=200 (VA≈223.6) would never trigger even if children summed to W=120,
because 120 < 223.6. `warnNode()`'s W5 block now sums children's W and (for AC only) VAR
separately and warns if *either* algebraic sum exceeds the parent's corresponding value — both
quantities are genuinely additive across parallel loads, unlike VA. DC is unaffected (was already
comparing `.w`).

**LAD-Alt (§35): warning highlights moved back to the items themselves.** Reverses the Revision
33 Phase 3 follow-up decision to highlight the New Load row specifically. New shared
`warnRowCls(node)` helper (`rpt-over`/`rpt-warn`, same convention as the original Load Analysis
Detail report) is now applied to the Parent Item row and to each child row, based on that node's
own `_warnings` — not to any of the six value-group rows (Capacity/Existing Load/Net
Change/New Load/Remaining), which stay unstyled regardless of warnings. The `overloaded` param
on `valueCellsForGroup` (added for the prior New-Load-row approach) was removed since nothing
calls it anymore.

Verified live: an AC parent with W=100/VAR=200 (VA≈223.6) and two existing children summing to
W=120 correctly triggers W5 (a case the old VA-based comparison would have missed); reducing
children back under both W and VAR thresholds clears the warning; pushing VAR alone over 200
(with W held under 100) triggers W5 independently of W. A W3-overloaded parent with two
also-overloaded children (no capacity entered, so blank-as-zero) showed `rpt-over` on the Parent
Item row and both child rows, with the CAPACITY/Net Change/New Load/Remaining rows unstyled.
Confirmed no regression in Load Analysis Detail, Load Analysis Summary, and Power Distribution
Summary.

## 38. Revision 36 (Phase 3) — "New"/"Added" → "Installed" Terminology

*Last updated: 2026-07-28*

Third phase of the Revision 36 request (§2 of the source document). Item 1 (the notes/
references rework) remains deferred.

**Display text only — the internal `status` value stays `'new'`.** Renaming the actual code
value would touch dozens of comparisons, saved-file compatibility, and every status-ordering
helper for no user-visible benefit; instead, a new shared `STATUS_LABEL`/`statusLabel(status)`
(`existing`→"Existing", `removed`→"Removed", `new`→"Installed") is the single source of truth for
how a status is *displayed*, and every rendering site now goes through it instead of using the
raw status string or a naive capitalize-first-letter transform.

**"New Load" is unchanged.** It's the computed value-group name (`existingLoad + netChange`,
shown regardless of an item's own status), not the item-status label — a different meaning
entirely, confirmed with the user before implementing.

**Everywhere the rename applies:**
- Status badges/dropdowns: the LH tree row badge, both Load Analysis Summary table variants
  (AC/DC), the Existing/Removed and Installed grids' status cells (`gridStatusToggleCell`/
  `gridStatusDisplayCell`, previously a naive `status[0].toUpperCase()+status.slice(1)`), the
  Edit Item modal's sibling list, and the Edit/Add modal's own Status `<select>` (option `value`
  stays `"new"`, visible text becomes "Installed"). The tree's up/down sibling-reorder button
  tooltips ("Move up within *installed* siblings") also go through `statusLabel(...).toLowerCase()`.
- The "New" grid tab is now labeled "Installed" (`#tab-new`'s button text — the internal id/CSS
  class/render-function names are unchanged).
- Report "Added" pseudo-header rows/banners → "Installed": the original Load Analysis Detail
  report, the Analysis Detail – Alternate report (both its child pseudo-header and its modifier-
  column label on a New-status parent's own row), Print Report, and Word export.
- The `added` value-group's label (`AC_GROUPS`/`DC_GROUPS`, §13.2/§13.3) → "Installed (Removed)",
  including its three hardcoded copies in the Print/Export Settings dialog markup.
- Print Report's dead, never-called `buildPrint()`/`printRows()` (the real Print Report button
  flow is `buildPrintR10()`/`buildSectionRows()` — see the Revision 20 note on this) was updated
  for text consistency too, even though it isn't reachable.

Verified live across every surface above with a seeded tree containing an Existing bus, a Removed
child, an Installed (new-status) child with its own Installed (new-status) grandchild load:
tree badge + tooltip, both Summary table variants, both grids, the Edit modal's Status dropdown
and sibling list, the original Load Analysis Detail report (group header label and pseudo-header),
the Alternate report (modifier-column label and child pseudo-header), and Print Report (group
header label and pseudo-header/bolding) all read "Installed" where "New"/"Added" used to appear.
Word export's equivalent line was confirmed by direct source inspection (the same JSZip-based
round-trip check used in earlier revisions wasn't run this time, since it needs the JSZip CDN and
this was a single, simple, directly-verified text-literal change).

## 39. Revision 36 (Phase 4) — Shared Note Bank and Reference Dedup

*Last updated: 2026-07-28*

Final phase of the Revision 36 request (§1 of the source document) — the one flagged upfront as
the largest change. Confirmed with the user before starting: the Edit modal's Notes section
becomes an in-place checklist (not a separate dialog).

**Problem:** the same note or reference cited by multiple items (or item value-groups) generated
a completely separate footnote instance every time, with no dedup anywhere — `buildAnnotationMap`
(Print/Word), the local annotator in Load Analysis Detail, and the `annotateGroup`/`annotateAll`
pair in Analysis Detail – Alternate each did a bare `++counter` per instance.

**Data model:** new `meta.rowNoteDefs` — `[{key,text}]`, a shared note-text bank structured
exactly like `meta.references` (§14.3). `rowNotes` entries change from `{text,group}` to
`{key,group}`, referencing the bank instead of storing text inline — mirroring how `rowRefs`
already references `meta.references` by key. Existing saves migrate by creating one bank entry
per existing note (no attempt to merge identical-looking text across different items — safer
default; the user can consolidate manually via the new Document tab section, §14.5).

**References (source §1.1.1):** a citation with no per-item comment now renders as a plain
`[N]` directly in the Notes column — pointing straight at the reference's own number in the
References list — and consumes no footnote number at all. A citation *with* a comment keeps
generating a footnote (`ref [N] docNo: comment`), unchanged from before. This alone doesn't fully
solve the duplication problem (per the source document's own caveat), but meaningfully reduces it
for the common case, at effectively no added complexity.

**Dedup (all three footnote builders now share one `makeAnnotator()` factory):** within a given
scope — the whole document for `buildAnnotationMap`, or each individual table for the two Load
Analysis Detail reports — the same note key, or the same reference key **and** comment together,
resolves to one footnote number and one printed line; every citing row's marker reuses that same
number. Two citations of the same reference with *different* comments still get separate numbers,
since the printed text genuinely differs. Numbering itself is unchanged from before (one counter
per report/whole-document, not reset per table) — only *reuse* of an already-assigned number for
a repeated key is new; a table's own footer list is sorted by number before rendering, since a
reused (lower) number can be encountered after a freshly-created (higher) one within that table.

**Edit Item dialog (§14.6):** the Notes section is now a checklist against `meta.rowNoteDefs`,
mirroring the References checklist exactly (check to associate, plus a group picker once
checked). Note text itself is live-editable and commits immediately (like Document-tab meta
edits), not deferred to this dialog's Save/Cancel — editing a note's text from any item that uses
it updates the shared bank everywhere. `+ Add New Note` creates a blank bank entry, auto-checks it
for the current item, and focuses its text field.

**Document tab (§14.5):** new "Row Notes" management section, structurally identical to General
Notes (ordered list, `[↑][↓][✕]`, `+ Add Row Note`) but managing the per-item note bank instead of
document-wide narrative text.

Verified live: the same note key cited by two different items in one table produces exactly one
footnote entry, with both items' markers showing the same number (confirmed in Load Analysis
Detail, Analysis Detail – Alternate, and `buildAnnotationMap` independently); a no-comment
reference citation renders as a bare `[N]` with zero footnote entries created; the same
reference+comment cited twice dedupes to one footnote, while the same reference with two
*different* comments correctly gets two; the Edit modal's checklist correctly shows existing
associations checked, toggling the checkbox shows/hides the group picker, "+ Add New Note"
creates-and-focuses a new bank entry end-to-end through the actual UI (not just direct state
manipulation), and a second item can then check that same new note and dedupe against it; the
Document tab's Row Notes section adds/edits/reorders/deletes correctly with live persistence; a
full JSON export→migrateLegacy→import round-trip preserves the new shape unchanged. Confirmed no
regression across Load Analysis Summary, Power Distribution Summary, both Load Analysis Detail
reports, both grids, and the Document tab.

## 40. Revision 36 Cleanup Round — W5 VAR Disabled, Load+Existing Inhibited, TRU VAR Sign, LAD Column Offset, "Remaining"→"Reserve"

*Last updated: 2026-07-29*

Five clean-up items reported after using the Revision 36 build.

**1. W5's VAR check disabled (§11).** See §11's table — noted there rather than repeated here.

**2. Load item-type + Existing status inhibited.** A Load can no longer be Existing status
anywhere in the app:
- Existing/Removed grid's `+Child` under a Circuit Breaker (or any parent that resolves to a
  Load default via `defaultChildTypeFor`) now defaults the new child to Removed instead of
  Existing, since Existing is no longer a legal status for a Load.
- Add Item(s) and Edit Item dialogs: selecting Load as the item type disables the "Existing"
  `<option>` in the Status dropdown; if Existing was already selected, the dropdown switches to
  Removed. This only touches the form controls — no node data changes until the dialog is saved.
  Opening Edit on a legacy item saved before this rule existed (Load + Existing) shows the
  corrected "Removed" value in the dropdown immediately, but doesn't touch the saved node data
  unless the dialog is actually saved.
- Existing/Removed grid's own inline Item Type dropdown: switching a row's type to Load forces
  its status to Removed if it was Existing. The inline status toggle button (Existing↔Removed)
  is replaced with a plain, non-interactive badge for Load rows, since Existing is never a valid
  toggle target for them.
- The Installed grid needed no changes — its editable rows are always New status already, so
  Load+Existing was never reachable there.

**3. TRU conversion-IN VAR sign fixed.** `calcNC()`'s conversion-IN branch derived `inVAR` via a
bare `Math.sqrt(Math.max(0,...))`, which is always non-negative regardless of the sign of
`inW`/`inVA` — so a negative net change flowing through a converter (something removed on the
output side) correctly produced negative A/VA/W on the input side, but VAR stayed positive. Fixed
to match `deriveAcFromWVar`'s existing convention (VA's sign follows W's sign): `inVAR`'s sign now
follows `inW`'s sign.

**4. Load Analysis Detail column offset fixed.** `detailBlock()`'s local annotation map `am` was
always a truthy object (`{}`) regardless of whether the report had any notes at all
(`hasAnyAnnot`), so `buildRptRow()` always rendered an empty Notes `<td>` on every row — while
`buildRptHeader()` correctly omitted the Notes `<th>` whenever `hasAnyAnnot` was false. Result:
every value column was shifted one column right relative to the header, whenever the report had
no notes anywhere. Fixed by passing `null` instead of `am` when `hasAnyAnnot` is false, matching
the header exactly. (The Alternate report and `buildAnnotationMap`/Print/Word were unaffected —
each already conditioned its own notes-column presence on the same flag consistently.)

**5. "Remaining" → "Reserve" (user-facing).** The `rem` group's `label` in `AC_GROUPS`/`DC_GROUPS`
(§4, §6, §13) — flows through to Load Analysis Summary, Power Distribution Summary, the original
Load Analysis Detail report, Print Report, and Word export automatically. Plus its own hardcoded
copies: the Analysis Detail – Alternate report's row label, `NOTE_GROUP_LABELS`, the dead
`buildPrint()`/`printRows()` header, and the Print/Export Settings dialog's two checkbox-row
labels. The internal `rem` group id and the `_remainingCapacity` field name are unchanged
(neither is user-visible). Historical Revision-narrative sections describing what was true at the
time keep the old "Remaining"/"Added (Removed)" wording, per this doc's established convention.

Verified live: a parent at W=100/VAR=200 with a child summing VAR past 200 (but W under 100) no
longer triggers W5; `+Child` from a Circuit Breaker in the Existing/Removed grid produces a
Load+Removed row; selecting Load in the Add modal disables/switches away from Existing, and
switching back to a non-Load type re-enables it; the grid's inline type-to-Load switch
auto-flips an Existing row to Removed and replaces its toggle button with a plain badge; opening
Edit on a simulated legacy Load+Existing node shows "Removed" in the dropdown and commits it on
Save without having touched status directly; a TRU with a removed DC load on its output produced
W=-105.3/VAR=-34.6/VA=-110.8/A=-0.96 — all consistently negative; a Load Analysis Detail table
with zero notes anywhere now has matching header/data column counts (13/13), and still matches
with one note added (14/14); "Reserve" confirmed rendering in Load Analysis Summary, Power
Distribution Summary, both Load Analysis Detail reports, and Print Report. Confirmed no
regression across every tab.

**Follow-up (same round): delete a row note from the Edit Item dialog (§14.6).** The Notes
checklist (added in §39/Revision 36 Phase 4) had no way to remove a bank entry — only the
Document tab's Row Notes section (§14.5) could. Added a ✕ button per entry, mirroring the
Document tab's own delete button, but with a sharper warning: since deleting removes the note
from the shared bank entirely (not just this item's association with it), the confirm message
counts how many *other* items (excluding the one currently open in this dialog) still reference
the note's key and names that count specifically — e.g. "This note is also used by 2 other items.
Delete it for all of them?" — versus a plain "Delete this row note?" when no other item uses it.
Deleting removes the entry from `meta.rowNoteDefs` and re-renders the checklist; any other item's
now-dangling `rowNotes` reference simply stops rendering any text/marker, same as removing a
Reference or deleting via the Document tab.

Verified live: two items both referencing the same note — deleting from one item's Edit dialog
correctly warns "used by 1 other item," declining leaves the bank entry untouched, confirming
removes it from the bank and the checklist empties to the "no notes defined yet" hint; a note
used by only the current item shows the plain warning instead.

**Follow-up bug fix (same day): a newly-added note leaked into every other item's checklist as
pre-checked.** Reported after using the checklist: adding a note via "+ Add New Note" while
editing one item, then opening a *different* item and expanding Notes & References, showed the
new note pre-selected there too — a real bug dating back to the original Phase 4 checklist
(§39), not something the delete-button follow-up introduced. Root cause: `renderEfNotesRefs()`'s
"newly added this session" tracker (`notesEl._newlyAdded`) is stored on `#ef-row-notes`, the
persistent DOM element reused across every modal open (never recreated) — it was only lazily
created if missing (`notesEl._newlyAdded=notesEl._newlyAdded||new Set()`), so a key added while
editing one item stayed flagged and carried straight into the next item's render. Fixed by always
resetting it to a fresh `Set()` once per `renderEfNotesRefs()` call (i.e. once per modal open),
while still *not* resetting it inside `redrawNotes()` itself (called repeatedly within the same
modal session — e.g. after toggling a checkbox or adding a second note — where the earlier
newly-added key must stay flagged as checked until Save).

Verified live: adding a note in one item, saving, then opening a second item shows it correctly
unchecked; within the same modal session, adding a second new note and triggering an intervening
redraw (toggling an unrelated checkbox) still leaves the first newly-added note checked.

## 41. Add TRUs (and Any Item) Directly From the Grids

*Last updated: 2026-07-31*

Resolves the "Use Analysis tab to add TRUs" stopgap noted when the grids' footer first gained
that message (§27) — TRUs (and any other item) can now be added directly from either grid.

**"+ Item" button** added to both grids' shared footer (`gridFooter()`), next to Cancel/Save —
opens the Add Item(s) modal with no parent preselected, identical to the tree toolbar's existing
"+ Root" button. This is the first entry point into Add Item(s) from inside either grid; the
now-redundant "Use Analysis tab to add TRUs" footer hint was removed.

**In-row "+ TRU (opens Add Item)" trigger:** the inline Item Type `<select>` (`gridTypeCell`)
gains one extra option, `GRID_ADD_TRU_SENTINEL` (`'__add_tru__'`) — offered only on rows with a
real switchable-type list (not the already-fixed/disabled Root/conversion-role rows, which have
their own "+Child" for adding children). Selecting it is never treated as an actual type change:
`gridFieldChanged`'s `'type'` branch intercepts the sentinel value before any node mutation,
snaps the dropdown back to the row's real current type, opens the Add Item(s) modal with that
row preselected as parent, sets the modal's own Item Type to TRU, and dispatches a real `change`
event on it (so it goes through the exact same `afRecheck()`/`afRenderTable()` path a manual
selection would) — the row itself never changes, no `recalc`/`persist`/`renderAll` runs for this
branch.

Scope is deliberately narrow: only TRU (matching `SELECTABLE_CONVERSION_TYPES`, §32) is offered
via the sentinel — this is a new *UI path* to the existing Add Item(s) conversion-pair creation
logic, not a new capability or a change to what's creatable.

Verified live: "+ Item" button present in both grids, opens the modal with a blank parent;
selecting the in-row TRU trigger on an existing row opens the modal with that row's id as parent
and "TRU" as the preselected type, while the row's own dropdown and underlying node type are left
completely unchanged; the sentinel option is confirmed absent from Root/conversion-role rows
(their dropdown stays disabled, as before). Confirmed no regression across every tab.

## 42. Revision 42 (Phase 1) — Power Distribution Summary Row Notes

*Last updated: 2026-07-31*

First phase of a small multi-item request ("Watts Up Revision 42 (+).txt"). Remaining items
(merging Load Analysis Detail into Vertical/Horizontal layout options) are deferred to later
phases — see that plan for details. Confirmed with the user upfront: the CB/fuse rating column
change (a later phase) applies to Print Report and Word export too, since the on-screen
Horizontal layout shares `buildRptRow` with Print Report; the Vertical/Horizontal choice is
presented as two small toggle buttons in the tab's own panel header, not persisted across
reloads (matching how Print/Export column settings already behave) — not sub-tabs.

Power Distribution Summary had no notes/annotation support at all until now — the only report
that hadn't gotten it. Reuses the shared `makeAnnotator()` factory directly (the same one
`buildAnnotationMap`, Load Analysis Detail, and Analysis Detail – Alternate already use), scoped
item-level only — no group-scoping, since PDS rows are one-per-node, the same shape as the
original Load Analysis Detail report, not the Alternate report's per-group rows. One combined
footnote list at the end of the whole report (not per-table), since PDS only ever renders two
tables total (AC/DC summary), not one per node the way Load Analysis Detail does.

`pdsThead(cols,hasAnnot)` and `pdsRows(ids,cols,dm,annotator,hasAnyAnnot)` both gained a new
param; the "has any notes" check is scoped to only the nodes PDS actually displays (Root/
Generation/Conversion/Distribution via `PDS_TYPES`), not the whole document, so the Notes column
doesn't appear based on a note that lives on some Protection/Load item PDS never shows anyway.
Reuses the existing `.rpt-notes-col`/`.rpt-note-marker`/`.rpt-detail-notes` CSS classes directly
(PDS's container already carries the `rpt-onscreen` scoping class those rules are written
against) rather than introducing new styling.

Verified live: with no notes anywhere, header and data row cell counts match exactly (5/9, no
Notes column) — confirmed no header/row column-count mismatch the way the original Load Analysis
Detail report had before its own fix; adding one note brings both counts up by exactly one (6/10),
the marker appears on the correct row in the correct (DC, in this case) section's table, and the
footnote list at the end of the report shows the right numbered text. Confirmed no regression
across every other tab.

## 43. Revision 42 (Phase 2) — Merge Load Analysis Detail into a Vertical/Horizontal Toggle

*Last updated: 2026-07-31*

Second phase of the Revision 42 request. Remaining items (the Vertical/Horizontal layout-specific
content changes — removing the Vertical layout's modifier column, adding its Installed-status
parent banner, and the Horizontal layout's new Rating column) are deferred to later phases.

The separate "Analysis Detail – Alternate" RH sub-tab (§35) is removed. "Load Analysis Detail"
is now the only RH sub-tab for this content, with a small "Vertical | Horizontal" toggle
(`#lad-layout-toggle`, two buttons) in the tab's own panel header — Vertical (default) shows
today's transposed/grouped-as-rows report (`ladalt-container`); Horizontal shows today's original
column-oriented report (`lad-container`). The toggle only appears while the Load Analysis Detail
sub-tab is active; switching to a different main sub-tab hides it and both LAD-family panels.

Both `renderLoadAnalysisDetail()` and `renderLoadAnalysisDetailAlt()` continue to run
unconditionally on every state change via `renderAll()`, same as every other report — the merge
only changes which container is *visible*, never which is rendered, so toggling layout is a pure
show/hide operation with no re-render needed. The layout choice (`ladLayout`, module-level,
`'vertical'` default) is session-only, reset on page reload — not persisted to `localStorage`,
matching how Print/Export column settings already behave — but *is* remembered for the rest of
the session if the user switches to a different main tab and back to Load Analysis Detail.

Verified live: only 3 RH sub-tab buttons remain (no more "Analysis Detail – Alternate"); opening
Load Analysis Detail shows the toggle and defaults to Vertical; switching to Horizontal shows the
original report's real content and updates the toggle's active state; switching to a different
main sub-tab hides the toggle and both panels; returning to Load Analysis Detail restores
whichever layout was last selected. (Verifying the "resets to Vertical on a fresh page load"
behavior specifically required tracing the code rather than an actual browser reload — this
session's browser tooling doesn't reset the JS execution context across `navigate`/`location.
reload()` calls to this local file, confirmed via a `window` marker that survived several
reload attempts; the code itself is a plain `let ladLayout='vertical'` module-level
initialization, unconditionally correct on any genuine fresh script execution.) Confirmed no
regression across every other tab.

## 44. Revision 42 (Phase 3) — Vertical Layout Content Changes

*Last updated: 2026-07-31*

Third phase of the Revision 42 request. Only the Horizontal layout's Rating-column change (source
§2.4, propagating to Print Report and Word export) remains deferred.

Four changes to the Vertical layout (`detailBlockAlt`), all in `renderLoadAnalysisDetailAlt()`:

1. **Modifier column removed.** `ncols` drops from `3+cols.length+...` to `2+cols.length+...`;
   `colgroupHtmlFor`/`headerHtml` each lose one column (the 9%-width `modPct` column and its
   `<th></th>`/`<td></td>` pair on every row).
2. **"(Net Change)" moved onto the child's own description.** Previously a separate modifier-
   column cell for existing-status non-load children; now appended directly (`' (Net Change)'`)
   onto the description/RefDes text before it's wrapped in `<em>`/`<strong>` — so it inherits the
   same italic/bold styling as the rest of the description rather than sitting in its own column.
3. **Installed-status parent banner restored.** A `<tr class="rpt-lbl-added">` row is now pushed
   above the Parent Item row when `n.status==='new'`, identical to the original Load Analysis
   Detail report's own convention (`if (n.status==='new') rows.push(...)`) — this reverses the
   Revision 33 Phase 3 follow-up decision to show "Installed" in the modifier column instead,
   since that column no longer exists. Still no banner for a Removed-status parent's own row
   either way (only italic styling), matching the original report exactly.
4. **Redundant "Installed" child-divider suppressed when the parent's already Installed.**
   `shownAdded` now seeds from `(n.status==='new')` instead of always `false` — matching the
   original report's identical `seenAdded=(n.status==='new')` initialization. This is a genuine
   gap-fill: the Alternate report never actually had this suppression before (unlike the original
   report, which has always had it) — not a re-revert of anything previously working.

Verified live with a New-status Bus (as a child of Root, and as its own table's subject) with an
Existing non-load child and a New non-load child: Root's own table correctly shows an "Installed"
divider before the Bus as a child row; the Bus's own table shows the "Installed" banner above its
own Parent Item row, "Vert Existing CB [CB1] (Net Change)" with the suffix inline (no separate
column), and *no* repeated "Installed" divider before its New-status child (since the Bus itself
is already Installed) — header and data row cell counts match exactly in both cases (4/4, 6/6).
Flipping the same Bus to Removed-status confirmed no banner appears for it, while its New-status
child now correctly *does* get its own "Installed" divider again (parent no longer Installed).
Confirmed no regression across every other tab.

## 45. Revision 42 (Phase 4) — Horizontal Layout Rating Column

*Last updated: 2026-08-01*

Fourth and final phase of the Revision 42 request (source §2.4). Completes the Rating-column
change deferred at the end of §44.

Adds a dedicated, unlabeled Rating column to the Horizontal layout (the original Load Analysis
Detail report), inserted before the Notes column — matching the column the Vertical layout
(`renderLoadAnalysisDetailAlt`) has had since Revision 33. For Circuit Breaker/Fuse item types with
a capacity amp value set, the column shows `(N A)`; all other rows leave it blank. The CB/fuse
rating is no longer appended inline inside the description cell (source §2.4.1.2).

Per the "Apply everywhere" decision (confirmed via AskUserQuestion during planning), the change was
made in the three places that render this report, since Print Report and the on-screen tab share
code but Word export duplicates it:

1. **On-screen Horizontal report / Print Report** (shared `buildRptHeader`/`buildRptRow`/
   `buildSectionRows`/`buildColgroup` — the live, second-declared copies, since these functions are
   each declared twice and the later declaration wins via hoisting): `buildRptHeader` gained an
   unlabeled `rowspan="2"` `<th>` between the left header and the Notes header; `buildRptRow`
   dropped the old `ampInline`/`ampSpan` inline-text logic in favor of a `ratingCell` inserted
   between the description cell and the notes-annotation cell; the three `ncols` colspan
   calculations that size divider/banner rows went from `+1` to `+2`; `buildColgroup` gained a 6%-
   width Rating `<col>` (description width trimmed from 22% to 20% to make room). Print Report
   picks this up automatically since `buildPrintR10()` calls the same live functions.
2. **Word export** (`buildWordDataRow`/`buildWordTblHeader`/`buildWordSectionRows`/
   `buildWordRptTable`/`buildTablesContent` — this logic is NOT shared with the HTML report and
   needed its own parallel edit): added an `800`-DXA `ratingW` column (trimming `DESC_W` from 3600
   to 2800 to compensate), threaded through the header's two vertically-merged blank cells, the
   data row's own `ratingCell` (right-justified, same `(N A)` text, replacing the old inline
   `ampInline`/`ampRun` run appended to the description), the `<w:tblGrid>` column list, and the
   `totalCols`/`totalW` figures used for divider/banner spacer rows (now `2+...` instead of
   `1+...`).

The dead/shadowed first-declared copies of `buildRptHeader`/`buildRptRow` (~lines 4013-4052) were
**not** updated to match — unlike previous phases' simple text renames, replicating a whole new
column there would be nontrivial unreachable-code work for no behavioral benefit, and this pair is
already flagged as safe-to-delete cruft.

Verified live: seeded an AC Bus → Circuit Breaker (capacity.a=5) → Load test tree. Horizontal
on-screen report showed `(5 A)` in the new column for the CB row only, blank elsewhere, and the
description cell had no inline rating text; header/data cell counts matched exactly (16/16) once
rowspan-covered header cells are accounted for. `buildPrintR10()` produced the same single
continuous table with matching 16-cell rows throughout and the same `(5 A)` placement. Called
`buildTablesContent()` directly to inspect the Word `document.xml` fragment: `<w:tblGrid>` showed
the new `2800`/`800` leading column widths, and the CB row's dedicated Rating cell contained
`(5 A)` with the description cell clean. No console errors at any point; full tab sweep (Document,
Existing/Removed, Installed, Load Analysis Summary, PDS, LAD Vertical, LAD Horizontal) confirmed no
regressions. Test data removed after verification.

This completes Revision 42.

## 46. Revision 42 Cleanup Round — Breadcrumb Root-Type Check, Numbered General Notes

*Last updated: 2026-08-02*

Two small clean-up items requested ahead of a larger upcoming scope change.

**1. Breadcrumb path omission now keys off item TYPE, not tree structure** (both the Vertical
and Horizontal Load Analysis Detail layouts, source §20.4/§44): `pathFor(n)` (declared once per
layout, in `renderLoadAnalysisDetail()` and `renderLoadAnalysisDetailAlt()`) previously suppressed
the breadcrumb whenever an ancestor was structurally root-level (`parentId===null`), regardless of
that ancestor's item type. Since a root-level item need not be the Aircraft Total Load (a
standalone Generator, Bus, etc. can be added as its own top-level item via "+ Root" with a
different Item Type), this wrongly hid the breadcrumb — and silently dropped that ancestor's name
from deeper chains — for any such non-Root-type top-level item. Both the initial suppression
check and the chain-building loop's stop condition now test `NT.ROOT.includes(type)` instead of
`parentId===null`; the Aircraft Total Load item itself behaves exactly as before (it's always
root-level AND Root-type), but a root-level item of any other type now correctly gets a breadcrumb
for its own descendants, including its own name at the top of the chain.

Verified live: seeded Root → Bus1 → Bus2 → CB (existing case, regression check) alongside a
second, independent top-level item — a standalone Generator (not Root-type) → BusG → CB. In both
the Horizontal and Vertical layouts: Bus1's own table still shows no breadcrumb (parent is the
Root-type Aircraft Total Load); Bus2's table shows "Bus1 >" (unchanged); the standalone
Generator's own table shows no breadcrumb (it has no parent); and BusG's table now correctly shows
"Standalone Generator >" (new behavior — previously blank, since Generator's `parentId` is null).
No console errors; full tab sweep clean. Test data removed after verification.

*(Editing note: this fix has two near-identical function bodies, one per layout — `renderLoadAnalysisDetail()`'s
own `pathFor` and `renderLoadAnalysisDetailAlt()`'s own `pathFor`, each a local function in its own
scope, not a live/dead hoisting-shadow pair like `buildRptRow`. A `replace_all` edit across the file
only caught one of the two — the file has mixed CRLF/LF line endings from different tools across
this session's history, which silently breaks an exact-string-match replace across two
otherwise-identical-looking blocks. Caught by testing the Vertical layout specifically after the
first edit, rather than assuming both copies updated together; applied a second, explicit edit to
the missed copy. Worth remembering for any future fix that touches both of these two reports'
duplicated local helpers.)*

**2. General Notes numbered instead of bulleted, in Print Report and Word export** (source: user
request, no prior spec citation — General Notes previously had no numbering in either output,
unlike References which was always numbered): Print Report's `gnSec` now wraps entries in `<ol>`
instead of `<ul>` (matching References' own `<ol>` immediately below it); the matching
`.rpt-gen-notes-sec` print CSS selector updated from `ul` to `ol` to match. Word export's
`buildGeneralNotesParas` now prefixes each paragraph with `${i+1}. ` (mirroring `buildRefsParas`'s
own `${i+1}. ` numbering exactly) instead of a `•  ` bullet character. The Document tab's own
General Notes editor already numbered its list items (`${i+1}.` next to each textarea, added
alongside multiline support per §40) — this item only affects the two *report* outputs, which had
drifted from the editor's own numbered presentation.

Verified live: added two general notes, confirmed Print Report's General Notes section renders as
an `<ol>` with default browser numbering (1., 2.) instead of bullets; called
`buildGeneralNotesParas()` directly and confirmed the Word XML fragment produces "1. First general
note" / "2. Second general note" paragraphs with the same hanging-indent style References uses. No
console errors. Test data removed after verification.

## 47. Revision 47 (Phase 1) — Previous and Concurrent Modifications: Data Model Foundation

*Last updated: 2026-08-02*

First phase of a much larger request (source: "Watts Up Revision 47 (+) – Previous and Concurrent
Modifications Analysis.txt"). The full request adds a second, parallel analysis — "Previous and
Concurrent Modifications" (PCM) — documenting load changes made outside the current project, with
eventual bidirectional item/reference/note sharing between it and today's single tree (now labeled
the "Active Project") and a Word Report appendix. This phase lays the foundation only: two
independent analyses that can be created, switched between, and persisted — no sharing/linking
between them yet (that's Phase 2+).

**Data model.** `state.meta` now holds only genuinely shared fields (document properties, aircraft
info) — `introText`, `generalNotes`, `references`, and `rowNoteDefs` moved to live per-analysis.
`state.analyses = {ap, pcm}` holds the two analyses; each is shaped like the old single-tree state
(`label`, `introText`, `generalNotes`, `references`, `rowNoteDefs`, `nodes`, `rootIds`). `pcm` is
`null` until the user explicitly creates it. `state.currentAnalysis` (`'ap'`|`'pcm'`) tracks which
one is active.

**Alias mechanism** (`installAnalysisView`/`curAn`): rather than rewriting the ~200 existing call
sites across the file that read/write `state.nodes`, `state.rootIds`, and `state.meta.{introText,
generalNotes,references,rowNoteDefs}` directly, these became `Object.defineProperty` accessors that
transparently resolve to `state.analyses[state.currentAnalysis]` on every read/write. Every existing
render/calc/grid/report function keeps working completely unchanged, regardless of which analysis
is active — `state.analyses` is the real, authoritative multi-analysis data; the top-level fields
are just a live convenience view onto whichever analysis is current. This must be (re-)installed on
any plain object about to become the live `state` (`freshState`, `migrateLegacy`, the grid's Cancel-
button snapshot restore) since accessor properties don't survive `JSON.stringify`/`JSON.parse`.

**Migration** (`migrateLegacy`): detects a pre-Revision-47 save (bare `p.nodes`/`p.rootIds`, with
`introText`/`generalNotes`/`references`/`rowNoteDefs` living directly on `p.meta`) and wraps it into
`p.analyses.ap`, defaulting `pcm` to `null` and `currentAnalysis` to `'ap'` — a save already in the
new shape skips this. The existing per-node/per-save normalization logic (childIds backfill, row
notes/refs bank migration, capacity/load shape coercion, etc.) now runs once per existing analysis
(`ap` always, `pcm` too if present) instead of once against a single tree.

**Persistence** (`persist`/`doExport`): both now go through a new `snapshotState()` helper that
explicitly saves `state.meta` plus both analyses (each stripped of computed per-node fields via the
existing `strip()`), plus `currentAnalysis`. `state.meta` still carries the getter-derived
`introText`/etc. for whichever analysis is current, so it also appears (redundantly) in the saved
JSON — harmless, since `migrateLegacy` always rebuilds the live accessors from `state.analyses` on
load and never trusts that redundant top-level snapshot. `doImport`/`importDocx` needed no changes
at all: they already funnel through `migrateLegacy`+`validateImport` before assigning `state=p`, and
docx-import's post-migration `parsed.meta.introText=...`/`generalNotes=...` writes now correctly
land in the Active Project (or whichever analysis is current) via the setters, unchanged.
`validateImport` now checks node/rootIds integrity for both analyses when `pcm` exists, not just
whichever is currently active.

**UI**: a small "Active Project | Previous & Concurrent Modifications" toggle above the existing
tab bar (`#analysis-switch`), visible regardless of which of the four tabs (Document/
Existing-Removed/Installed/Analysis) is open. The PCM side shows "+ Create Previous & Concurrent
Modifications" until `state.analyses.pcm` exists; clicking it creates a fresh PCM analysis
(`freshAnalysis()` — a single default Root node, same as a brand-new file) and switches to it.
Clicking either pill once both exist just flips `state.currentAnalysis` and re-renders — no other
tab code needed to change, since it all already reads through the aliased fields.

Verified live: fresh load regression (full tab sweep, no console errors) confirmed unchanged
behavior before any PCM exists. Seeded distinct data in each analysis (an "AP Bus" node in Active
Project, a "PCM Generator" node in PCM) and confirmed full isolation switching back and forth
(including in the actual rendered tree/grid DOM, not just `state`). Verified the grid's Cancel
button correctly reverts only within the analysis it was invoked in. Verified a full save/reload
round-trip three ways: `persist()`'s localStorage payload re-parsed through `migrateLegacy`
correctly reconstructs both analyses and the alias still resolves correctly after flipping
`currentAnalysis`; a hand-built legacy-shaped (pre-Revision-47) object correctly wraps into
`analyses.ap` with `pcm: null`; and `snapshotState()`'s JSON round-tripped through
`migrateLegacy`+`validateImport` (the same path `doImport` uses) reconstructs both analyses exactly.
Confirmed Print Report and Word export both run cleanly against whichever analysis is active. Test
data removed after verification.

**Deferred to later phases**: item/reference/note sharing between the two analyses (Phase 2+), and
including PCM's own analysis as a Word Report appendix (Phase 5).

## 48. Revision 47 (Phase 2a) — Item Sharing: the Share Action

*Last updated: 2026-08-02*

First step of item sharing (source §3.2/§3.3/§3.3.3). Establishes the link mechanism itself —
creating and breaking shares, with ancestors auto-shared as required. Field sync between linked
pairs (§3.3.1) is Phase 2b; the Active-Project-existing-load-from-PCM-new-load calculation
(§3.3.2) is Phase 2c.

Reviewed and advised before implementing; three genuine judgment calls not settled by the wish-list
text, asked via AskUserQuestion, all answered with the recommended option:

1. **PCM's root auto-links to the Active Project's root the instant PCM is created** (not a manual
   share like everything else) — the two are definitionally the same aircraft, and this gives every
   later ancestor-share-walk a guaranteed, already-shared place to terminate rather than needing to
   decide which of possibly several top-level items to attach to.
2. **Un-sharing is supported in this phase**, not deferred — a mis-shared item with no undo path
   seemed like a rough edge worth avoiding from day one.
3. **Deleting a shared item (or a shared ancestor) is blocked with a warning**, rather than
   auto-unsharing and proceeding — the safer default.

**Data model**: every node gains `sharedPeerId` (`null` by default) — the id of its linked twin in
the *other* analysis. `migrateLegacy()` defaults it to `null` for any node missing it (legacy saves,
and anything else predating this phase).

**Root auto-link** (`createPcmAnalysis`): the moment PCM is created, its root and the Active
Project's root are cross-linked via `sharedPeerId`. If either analysis ever has more than one
top-level item, only the first is auto-linked — a documented simplification, not a general
multi-root mechanism.

**`shareWithOther(nodeId)`**: walks up from the target node to the nearest already-shared ancestor
(always terminates, since roots are shared by construction) collecting any un-shared ones along the
way; if there's more than one link to create, confirms first, naming everything that will also get
shared. Creates the twin chain top-down in the other analysis by temporarily flipping
`state.currentAnalysis` — this lets the existing `addNode`/`attachChild` helpers (which always
operate on whichever analysis is currently aliased) create the twins unchanged, rather than needing
a parallel "other analysis" version of every node-creation helper. Each twin copies description/ref
des/capacity (non-load) or load value (load items) from its source at creation time, and always
defaults to **Existing** status regardless of the source's own status — an auto-created twin is
structural scaffolding, not something the user is actively documenting as new/removed (verified:
sharing a Removed-status Active Project item creates an Existing-status PCM twin, not a Removed
one). Already-shared nodes are a no-op if re-shared (no duplicate twin, no confirmation prompt);
sharing a node whose immediate parent is already shared skips the ancestor-confirmation entirely
(only one link to create).

**`unshareNode(id)`**: confirms, then clears `sharedPeerId` on both the node and its peer — no data
is deleted, the two nodes just stop being linked.

**Share/Unshare button** (`gridShareInfo`, wired into `gridActionsCell`): appears in exactly one
grid per analysis, matching each analysis's own share-eligible status set so a shareable node never
gets two different Share buttons across its two grids — the Existing/Removed grid when the Active
Project is current (Existing/Removed rows, per §3.3), or the Installed grid when PCM is current
(Existing/New rows, per §3.2, including PCM's own read-only Existing-status rows there — the one
action offered on an otherwise read-only context row). Shows "Share" or "Unshare" depending on
whether `sharedPeerId` is already set; hidden entirely in the Active Project's Existing/Removed
grid until PCM has been created.

**Delete guard** (`delNode`): refuses to delete a node if it or any descendant in its subtree has a
live `sharedPeerId`, naming the shared item(s) and directing the user to unshare first. Covers both
the grid's Delete button and the Edit modal's Delete button, since both funnel through this one
function.

Verified live: creating PCM correctly cross-links both roots. Built a PCM chain (Bus1→Bus2→CB, plus
a sibling Load) and shared the deepest item — confirmed the exact ancestor-confirmation message,
that declining creates nothing, and that accepting materializes the whole chain top-down in the
Active Project with correct parenting, copied capacity, and Existing status throughout. Confirmed
re-sharing an already-shared node is a silent no-op, and sharing a new sibling under an
already-shared ancestor skips the confirmation (single hop only). Verified Unshare clears both
sides while preserving both nodes, and that delete is blocked (naming every shared descendant) until
unshared. Verified the Active-Project→PCM direction with a Removed-status source, confirming the
PCM twin still defaults to Existing. Verified the Share/Unshare buttons render correctly in the
actual grid DOM (including PCM's read-only Existing rows in the Installed grid) and that a real
click through the DOM (not just calling the function directly) works end-to-end. Verified a full
save/reload round-trip preserves `sharedPeerId` consistently on both sides. Full tab sweep, no
console errors. Test data removed after verification.

**Not yet built**: field sync between linked pairs (Phase 2b) and the cross-analysis existing-load
calculation (Phase 2c) — for now, a shared pair's fields can drift independently after the initial
copy, and Active Project's Existing Load remains freely editable even for shared non-load items.

## 49. Revision 47 (Phase 2b) — Item Sharing: Field Sync Between Linked Pairs

*Last updated: 2026-08-02*

Second step of item sharing (source §3.3.1's "a change in any of these in one analysis should
change the value in the other analysis"). Keeps a shared pair's description, ref des, capacity
(non-load)/load value (load items), and parent item all in sync going forward — Phase 2a only
handled the initial copy at share time. §3.3.2's existing-load-from-PCM's-new-load calculation is
still Phase 2c, not part of this sync.

**`syncSharedFields(n)`**: if `n.sharedPeerId` is set, copies description/ref des and
capacity-or-loadValue onto the peer, then recomputes the *other* analysis (temporarily flipping
`state.currentAnalysis`, recalc-ing, and flipping back — the same technique Phase 2a's twin
creation uses) so the peer's own `_netChange`/`_newLoad`/`_remainingCapacity` reflect the new value
immediately rather than staying stale until the user happens to switch analyses. Deliberately does
**not** sync status, Existing Load, or Net Change Override — those stay independent per analysis
(Phase 2a's twins already default to Existing regardless of the source's status; a shared pair can
legitimately end up with different statuses on each side, e.g. PCM's copy later toggled to Removed
while Active Project's stays Existing). Called from the two places a node's fields actually get
committed: `updateNode()` (the Edit modal's Save path) and `gridFieldChanged()` (inline grid edits)
— both already-established single choke points, so no other code needed to change.

**Parent Item sync** (`doEditSave`'s existing reparent block): reparenting a shared node now
requires the new parent to also be shared (or the node becoming a new top-level root) — anything
else is blocked with an alert naming what's missing, rather than silently letting the shared
structure diverge. When the move is allowed, the same move is mirrored onto the peer in the other
analysis (via the same temporary-flip technique), keeping both sides' tree structure — not just
field values — consistent.

**Share/Unshare button visibility fixed** (`gridShareInfo`, found while testing this phase): Unshare
was gated behind the same share-eligible status set as Share, so an already-shared item that later
drifted to a non-eligible status on one side (e.g. a shared PCM item toggled to Removed, which
isn't in PCM's own share-eligible set) lost its Unshare button entirely — no way back out via the
grid. Fixed: Unshare is now offered unconditionally on any node with a live `sharedPeerId`,
regardless of grid/analysis/status; only the "not yet shared → offer Share" branch stays gated by
the per-analysis eligible-status set from Phase 2a.

Verified live: built a shared Bus→CB→Load chain and edited description, capacity, and load value
through real grid inline edits — confirmed each propagates to the peer and the peer's own
`_remainingCapacity` recomputes correctly. Confirmed toggling status and editing Existing Load on
one side leaves the peer's status/Existing Load untouched. Confirmed the status-drift bug above:
toggling a shared PCM item to Removed then checking the grid found the Unshare button had vanished
before the fix, present after. Tested reparenting a shared item to an unshared parent (blocked,
correct alert message, parent unchanged, modal stays open) and to a different already-shared parent
(mirrored correctly — peer's `parentId` and both sides' `childIds` verified structurally consistent,
not just the field). Tested reparenting a shared item to "No Parent (New Root)" — mirrored into a
new root-level item on both sides correctly. Full tab sweep, no console errors. Test data removed
after verification.

**Not yet built**: the Active-Project-existing-load-from-PCM-new-load calculation (Phase 2c) —
Active Project's Existing Load remains freely editable for shared non-load items until then.

## 50. Revision 47 (Phase 2c) — Item Sharing: Existing Load Computed From PCM's New Load

*Last updated: 2026-08-02*

Third and final step of item sharing (source §3.3.2). For a shared, non-load item, Active
Project's Existing Load is no longer independently entered — it's computed from PCM's own
new-load result for that same item, and the field becomes read-only. This completes item sharing;
reference sharing and notes sharing are separate, later phases.

**Calc engine restructured for cross-analysis dependency** (`recalc()`/`recalcAnalysis()`): the
body of the old single-analysis `recalc()` became `recalcAnalysis(an)`, parameterized over an
explicit analysis object instead of the aliased `state.nodes`/`state.rootIds`. `recalc()` itself now
always computes PCM first (if it exists), then — for every shared non-load Active Project node —
overwrites `existingLoad` with PCM's peer's freshly-computed `_newLoad`, then computes Active
Project. This runs in the same fixed order regardless of `state.currentAnalysis`, since Active
Project can depend on PCM but never the reverse. A useful side effect: Phase 2a/2b's `shareWithOther`
and `syncSharedFields` no longer need their own temporary `state.currentAnalysis`-flip-and-recalc
dance to keep the *other* analysis's computed fields fresh — a single `recalc()` call now always
handles both sides correctly, so those workarounds were simplified away.

**Read-only Existing Load UI** (`apExistingLoadLocked`): true only for a shared, non-load item
viewed from the Active Project side (PCM's own Existing Load — the source of truth this rule reads
from — stays freely editable). In the Existing/Removed grid, a locked row's Existing Load renders
via `gridDisplayCells` (read-only, but showing the actual computed value) instead of the normal
editable `gridPowerGroupCells`, and its Reset button is hidden. In the Edit Item modal
(`efReshow`), the five Existing Load inputs (DC and AC variants) are disabled and the section's
Reset button hidden, checked against the form's live Type selection (not the stored node type) so
it reacts correctly if Type is changed mid-edit, consistent with every other section this function
already toggles. `doEditSave` needed no changes: even though the disabled fields still submit
their last-displayed values, `updateNode`'s subsequent `recalc()` immediately overwrites
`existingLoad` with the correct PCM-derived value regardless.

Verified live: built a shared Bus (capacity 20A) with an Existing Load entered on the PCM side;
confirmed Active Project's peer's `existingLoad` and `_newLoad` exactly match PCM's Bus's computed
`_newLoad`, including through the actual grid DOM (five disabled cells showing the right values, no
Reset button) and the Edit modal (same five fields disabled with matching values, Reset hidden).
Confirmed PCM's own Existing Load stays fully editable throughout. Confirmed a shared *Load* item
is unaffected by this rule entirely (Load items have no capacity/Existing-Load split to compute —
governed only by Phase 2b's loadValue sync). Confirmed unsharing restores independent editability,
preserving the last-computed value as a starting point rather than resetting it. Confirmed Print
Report and Word export still run cleanly with a PCM analysis present. Full tab sweep, no console
errors. Test data removed after verification.

**This completes item sharing (Revision 47 Phase 2).** Remaining Revision 47 work: reference
sharing (Phase 3), notes sharing (Phase 4), and the Word Report appendix (Phase 5).

## 51. Revision 47 (Phase 3) — Reference Sharing

*Last updated: 2026-08-02*

Adds reference sharing between the Active Project and PCM analyses (source §3.4/§3.4.1/§3.4.2).
Deliberately mirrors the item-sharing design from Phase 2a/2b rather than inventing a new pattern,
but for the flatter Reference type instead of a tree: a shared reference is a linked twin object
(not one record both analyses point at), joined by `sharedPeerKey` instead of `sharedPeerId`. Each
analysis keeps its own independently-ordered `references` array exactly as before, so §3.4.2's
"order references independently" falls out for free — there's no separate shared-order concept to
build. There's also no ancestor-walk equivalent (references aren't a tree), so sharing one is
always a single, immediate link with no cascading confirmation.

**`shareReference(key)`**: finds the reference in the current analysis, requires the other analysis
to exist, creates a twin (copying organization/doc number/title/revision/date) and appends it to
the other analysis's own `references` array — the user can then reorder it independently there like
any other reference. **`unshareReference(key)`**: confirms, then clears `sharedPeerKey` on both
sides — no data deleted. **`syncSharedReferenceFields(ref)`**: propagates organization/doc
number/title/revision/date to the peer; called from the Document tab's existing per-field `input`
listener (the single choke point for reference edits), so no other code needed to change.

**Document tab UI** (`renderRefList`): a Share/Unshare button per reference row, next to the
existing Move Up/Down/Remove controls. Unshare always shows on an already-shared reference
regardless of anything else (the same Phase-2b lesson about not gating Unshare behind other
conditions); Share only shows once the other analysis exists. Removing a shared reference is
blocked with an alert directing the user to unshare first — the same policy already established
for shared tree items (Phase 2a's `delNode` guard).

Citations are unaffected: `rowRefs` on nodes already cite references by key within their own
analysis's bank (established in Revision 36), and sharing doesn't change that — a shared
reference is simply a bank entry that happens to exist (linked) in both analyses' banks, cited
independently by whichever nodes in each analysis reference it.

Verified live: created a reference in Active Project via the real Document tab UI, shared it, and
confirmed the twin appeared correctly in PCM's own list with all fields copied. Edited a field on
the Active Project side and confirmed it propagated to the PCM twin (and the reverse direction).
Added a second, unrelated PCM reference and reordered PCM's list — confirmed Active Project's own
array and order were completely unaffected. Confirmed removing the shared reference is blocked
with the correct message, and that Unsharing first clears the link on both sides (not deleting
either entry) after which removal succeeds normally. Confirmed a full save/reload round-trip
(`snapshotState()` through `migrateLegacy`/`validateImport`, the same path real save/load uses)
preserves `sharedPeerKey` correctly on both sides. Confirmed Print Report and Word export still run
cleanly with shared references present. Full tab sweep, no console errors. Test data removed after
verification.

**Not yet built**: notes sharing (Phase 4) and the Word Report appendix (Phase 5).

## 52. Revision 47 (Phase 4) — Notes Sharing

*Last updated: 2026-08-02*

Adds sharing for both General Notes and Row Notes between the Active Project and PCM analyses
(source §3.5/§3.5.1). Per the user's own confirmed design decision (made before Phase 1 even
started), notes sharing is a **per-list** action — "Share All" / "Copy All" for the whole General
Notes list, and separately for the whole Row Notes bank — rather than the per-entry Share/Unshare
items and references use; per-entry Unshare still exists as the escape hatch for a single entry.

**General Notes converted to keyed objects**: previously bare strings, now `{key, text,
sharedPeerKey}` — matching Row Notes' existing shape (`rowNoteDefs`, established in Revision 36)
— since a note needs stable identity to link a shared twin to, and independent per-analysis
ordering (§3.5.1) requires more than array position. `migrateLegacy()` converts old bare-string
saves; `importDocx`'s General Notes re-import (parsed from the Word doc's own `wu-general-notes`
content control) constructs the new shape too. Every consumer updated: the Document tab's
`renderNoteList()`, Print Report's `gnSec`, and Word export's `buildGeneralNotesParas()` all now
read `.text` instead of treating the array element as the string directly.

**Shared implementation** (`linkNoteEntry`/`unshareNoteEntry`/`syncSharedNoteEntryFields`/
`shareAllNotes`/`copyAllNotes`): one set of functions parameterized by which list
(`'generalNotes'` or `'rowNoteDefs'`) backs both General Notes and Row Notes sharing, since the two
are otherwise identical — a flat list of keyed entries with no ancestor/tree structure to walk
(same reasoning as reference sharing, Phase 3). "Share All" links every not-yet-shared entry in the
current analysis to a new twin in the other analysis (confirming first, naming the count).
"Copy All" instead makes a one-time, fully independent duplicate of every entry in the current list
— no link, no ongoing sync — into the other analysis. Editing a shared entry's text (Document tab
textarea, or — for Row Notes — the Edit Item modal's Notes checklist text input) propagates to its
twin via `syncSharedNoteEntryFields`.

**Delete guards**: removing a shared General Note or Row Note is blocked (alert directing to
unshare first), matching the policy already established for shared items (Phase 2a) and references
(Phase 3). Row Notes have two delete entry points — the Document tab's list and the Edit Item
modal's Notes checklist — both now check `sharedPeerKey` before their existing "used by N other
items" warning.

**UI**: two new buttons per section ("Share All with Other Analysis" / "Copy All to Other
Analysis"), disabled until the other analysis exists; a per-entry Share/Unshare button next to the
existing Move Up/Down/Remove controls, showing "Unshare" unconditionally on an already-shared entry
regardless of anything else (the Phase 2b lesson about not gating Unshare).

Verified live through the real Document tab UI: added General Notes, shared one individually and
the rest via "Share All," confirmed both propagate text edits correctly and that PCM's own
independent reordering (including an unrelated third, unshared PCM-only note) leaves Active
Project's list/order completely untouched. Verified the same for Row Notes, including text-sync
through both the Document tab and the Edit Item modal's checklist. Confirmed both delete guards
(Document tab and Edit modal) block removal while shared. Confirmed Print Report and Word export
render the new keyed shape correctly (not `[object Object]`). Confirmed a full save/reload
round-trip preserves everything, and that a hand-built legacy save with bare-string General Notes
correctly converts to the new keyed shape on migration. Full tab sweep, no console errors. Test
data removed after verification.

**This concludes this round of Revision 47 work.** The Word Report appendix (Phase 5) is deferred
to a future session — the user has additional, unrelated Word template updates planned and wants
all Word-interface work (including the PCM appendix) handled together in that dedicated session
rather than split across two rounds.

## 53. Revision 52 (Phase 1) — Sharing/Duplicate/Status-Change Bug Fixes

*Last updated: 2026-08-15*

First phase of a wish-list request ("Watts Up Revision 52 (+) – Miscellaneous Clean-up and Wish
List Items.txt", items 1–7 and their sub-items). Reviewed and advised before implementing — traced
two of the reported bugs to their exact root cause in the code before proposing anything, and asked
two clarifying questions: whether to include item 13 (a large standalone TRU multi-phase input +
dual-pane Edit dialog redesign) in this round — deferred to its own future session, since it's
roughly as large as everything else on the list combined — and what "filter by branch" (item 12)
should mean — confirmed as "a selected item plus its descendants."

**Item 1 — fresh analysis starts with a blank root Existing Load.** `freshAnalysis()`'s Root node
now passes `existingLoad:mkPow()` (all null) explicitly, instead of `makeNode`'s usual all-zero
default — matching how `loadValue` already defaults blank. Since `freshState()` delegates root
creation to `freshAnalysis()`, this fixes both "New" (a fresh file) and "Create PCM" in one place.
A blank root now correctly triggers the W4 "existing load not entered" warning instead of silently
looking like a real zero was already entered.

**Items 2/3 — status-transition values displayed as cleared but still feeding calculations.**
Root cause: `recalc()`'s `_newLoad` formula reads `existingLoad` unconditionally regardless of
status, and `calcNC`'s override branch reads `netChangeOverride` unconditionally too (checked
*before* the removed-status branch) — so `efShowSections` hiding the Existing Load / Net Change
Override sections in the Edit modal never actually cleared the underlying stored value, letting
stale data silently keep feeding calculations after a status change. Fixed in `doEditSave`: a
Removed→Installed transition (non-load, capacity-bearing, non-conversion-pair items only — Load
items have no such split, and conversion-pair items already recompute both fields unconditionally
every save) warns via `confirm()` that Existing Load will clear; an Installed→Removed transition
warns that Net Change will clear. Declining aborts the whole save (matching the existing efficiency-
validation pattern of an early `return`, no partial changes). Accepting sets a flag applied as a
final override immediately before `updateNode()` — *after* the function's own field-reading logic
runs, since that logic unconditionally recomputes both fields from the (now-hidden but still
populated) form fields and would otherwise silently undo an early clear.

**Items 4/5 — duplicating a shared item corrupted the original's link.** Root cause:
`duplicateNodeById`/`duplicateBranch` deep-clone via `JSON.parse(JSON.stringify(n))`, which copies
`sharedPeerId` verbatim onto the copy — the copy then believes it's linked to the original's peer,
but the peer's own `sharedPeerId` still points back at the original only. Editing the copy's fields
afterward fires the sync and overwrites the *original's* peer, exactly matching item 5's reported
symptom. Fixed: every clone (including the paired OUT clone inside `duplicateNodeById`) explicitly
sets `sharedPeerId=null` — a duplicate is always a new, independent item, never inheriting sharing.

**Item 4.1 — copy Existing Load into a newly-shared twin.** `shareWithOther`'s twin-creation
overrides now include `existingLoad` (copied from the source) for non-load capacity-bearing items,
in addition to capacity. Harmless when sharing PCM→Active Project (§3.3.2's `recalc()`
substitution immediately overrides the new Active Project twin's value anyway, since it's now
shared and non-load), and gives a newly-shared PCM twin a sensible non-zero starting point instead
of the `addNode` zero default when sharing Active Project→PCM.

**Items 6/7 — TRU sharing fundamentally broken.** Root cause: `shareWithOther`'s twin-creation
never set `convRole` on the twin at all (leaving it an unpaired, non-functional node despite being
type `'TRU'`), and never created a twin for the paired OUT node when sharing the IN node directly —
the upward-only ancestor walk never visits a node's children, so OUT (IN's child) was simply never
visited unless the actual share target happened to be somewhere *below* OUT. Fixed:
`shareWithOther` now copies `convRole` onto every twin, and — specifically when the share target
itself is a `convRole==='in'` node — creates and links a twin for its paired OUT node as a final
step, parented under the new IN twin (if OUT was already naturally part of the ancestor chain
because the real target was below it, it was already handled correctly by the normal loop and this
step is a no-op). `unshareNode` symmetrically unshares the paired OUT node when unsharing an IN
node, so a TRU pair never ends up half-shared either direction. The Share/Unshare button is now
hidden entirely on conversion-output rows (`gridShareInfo`) — matching the existing convention that
Dup/Del are already OUT-row-hidden, managed via the IN row instead.

Verified live: fresh analysis creation correctly blanks the root and triggers W4. Both status
transitions tested via the real Edit modal, decline and accept paths: declining leaves status,
values, and the modal itself untouched; accepting shows the exact warning text, correctly clears
the stored value, and confirms the *computed* `_newLoad`/`_netChange` no longer reflects the stale
data (not just the display). Duplicating a shared item produces an independent, unshared copy, and
editing the copy no longer corrupts the original's real peer link. Sharing a non-load item with a
populated Existing Load correctly copies that value into the new twin. Built and shared a real TRU
(IN parented under the already-shared root, not a disconnected top-level item) — confirmed the PCM
twin's OUT side correctly shows `type:'TRU', convRole:'out', acDc:'dc'` (previously the exact
reported bug: coming over as an unpaired, AC-only item) and that `findPairedNode` recognizes the
twins as a real functioning pair. Confirmed the Share/Unshare button is absent on the OUT row's
actual grid DOM, and that clicking Unshare on the IN row through the real UI unshares both sides
together. Confirmed a full save/reload round-trip preserves everything. Full tab sweep, no console
errors. Test data removed after verification.

**Not yet built**: items 8–12 (tab order/positioning, icon buttons, grid filters) and the deferred
item 13 (TRU multi-phase input + dual-pane Edit dialog).

## 54. Revision 52 (Phase 2) — Tab Order and Grid Button Positioning

*Last updated: 2026-08-15*

Items 8, 9, and 10 of the Revision 52 wish list — pure tab-order and button-position rearrangement,
no new capability.

**Item 8 — reference row buttons moved after Date.** `renderRefList`'s reference row template
previously placed the row buttons (Up/Down/Share-Unshare/Remove) at the end of the *first* visual
row, between the Doc # and Title fields in DOM order — so tabbing through a reference detoured
through the buttons before reaching Title. The `.doc-list-btns` block now sits at the end of the
*second* row, after Date, so the natural (unmodified) DOM tab order runs straight through every
real field — Org → Doc # → Title → Rev → Date — before landing on the row buttons last.

**Item 9 — status toggle included in the grid's Tab sequence.** The Existing/Removed grid's own
Tab-key handler (`wireGridEvents`) builds its own field list independent of native tab order, via
a selector that only matched `input[data-field]`/`select[data-field]` — the status toggle is a
`<button data-act="toggle-status">`, so it silently fell out of this custom sequence even though it
sits visually between Ref Des and the value columns. New shared constant `GRID_TAB_FIELDS_SEL`
widens the selector (used consistently everywhere the handler builds or re-queries its field list)
to also include `button[data-act="toggle-status"]:not(:disabled)`. Load rows are unaffected — their
status cell is a plain, non-interactive badge (`gridStatusToggleCell` only renders a real button
for non-Load rows), and the read-only Installed-grid context rows use a different, still-plain
badge (`gridStatusDisplayCell`) untouched by this change.

**Item 10 — grid Share/Unshare moved to the right margin.** `gridActionsCell` previously placed
Share/Unshare mid-sequence (ahead of Edit, or first of all in the read-only row). It's now the last
button in both the full row (`... Edit, Del, Share/Unshare`) and the read-only row
(`+Child, Share/Unshare`).

Verified live: confirmed the reference row's actual DOM order (Org/Doc # on row one only; Title/
Rev/Date/buttons on row two). Confirmed the field list computed for a root row includes the status
toggle in its correct position (after Ref Des, before Voltage) via the widened selector, then
confirmed it with a real dispatched Tab keydown: focus starting on Ref Des lands on the status
toggle, and a second Tab from there correctly continues to Voltage — not skipping it, not getting
stuck. Confirmed Share/Unshare renders last in both the full grid-actions row (after Del) and the
read-only row (after +Child), for an already-shared root node. Full tab sweep, no console errors.
Test data removed after verification.

**Not yet built**: item 11 (icon buttons) and item 12 (grid filters); item 13 (TRU multi-phase
input + dual-pane Edit dialog) remains deferred to its own future session.

## 55. Revision 52 (Phase 3) — Icon Buttons for Grid Row Actions

*Last updated: 2026-08-15*

Item 11 (and 11.1) of the Revision 52 wish list. Dup, Del, and Edit in the grid's row-action
column (`gridActionsCell`) are now icons instead of text labels, matching existing conventions
rather than inventing new ones: Dup uses `⧉`, the exact glyph the Add Item(s) dialog's own
per-row Duplicate button (`af-dup`) already uses; Del uses `×`, the exact glyph the Add modal's
own Delete button (`af-del`) already uses, now styled red (`var(--accent-red)`) to match the
red-delete convention already established in the References/Notes lists — the Add modal's own
`af-del` was never red, a pre-existing minor inconsistency fixed in passing while touching this
area, along with adding its own missing `title="Delete"` tooltip. Edit uses `✎` (pencil), per the
user's own suggestion (11.1). Up/Down and the group Reset buttons were already icons before this
phase; tooltips on all three changed buttons are unchanged (already present) from their previous
text-label versions.

**Deferred pending the user's input** (11.2 explicitly asked "suggestions for the others?" —
treated as an open question, not a directive, so nothing beyond Dup/Del/Edit was changed without
confirming first): Calc, +Child, and Share/Unshare remain text-labeled for now, pending the user's
choice of icon for each.

Verified live: confirmed the three buttons render with the correct glyphs, tooltips, and (for Del)
red color. Confirmed each still functions correctly through a real click — Edit opens the modal,
Duplicate creates the expected "(copy)" node, Delete removes it. Confirmed the Add modal's own
`af-del` now shows its tooltip. Full tab sweep, no console errors. Test data removed after
verification.

**Follow-up (same day): Calc and +Child icons.** Suggested `∑` (summation) for Calc and `↳`
(down-then-right arrow, suggesting "branch downward from here") for +Child; user confirmed both.
Applied to the grid's `gridActionsCell` (both the full and read-only row variants) and, for
consistency, the Add Item(s) dialog's own per-row Calc button (`af-calc`) as well, so both
surfaces show the same glyph rather than one being an icon and the other staying text. Share/
Unshare remains text-labeled — not addressed in this follow-up. Verified live: correct glyph/
tooltip in both the grid and the Add modal; +Child still creates a real child node through a real
click; Calc still correctly derives VA/A/pf from a partially-filled AC row through a real click.
Full tab sweep, no console errors. Test data removed after verification.

**Not yet built**: item 12 (grid filters); Share/Unshare icon still undecided; item 13 remains
deferred to its own future session.

## 56. Revision 52 (Phase 4) — Grid Filters

*Last updated: 2026-08-15*

Item 12 of the Revision 52 wish list. Adds an AC/DC filter, a branch filter (a selected item plus
its descendants — confirmed with the user during planning), and a Clear Filters control to both
the Existing/Removed and Installed grids.

**Shared, session-only state** (`gridFilterAcDc`, `gridFilterBranchId`): not saved/persisted,
matching the precedent already set by the Vertical/Horizontal report-layout toggle (§43) — resets
on reload. Shared between both grids rather than independent per grid, so a filter set on one stays
applied when switching to the other (each grid's own render function reads the same module-level
values). Defensive against `gridFilterBranchId` referencing a node that doesn't exist in the
current analysis (e.g. right after switching Active Project↔PCM): `applyGridFilters()` simply
treats a dangling id as no branch filter rather than erroring, and the branch `<select>` naturally
shows "(All items)" again since it rebuilds its option list fresh from whichever analysis is
current on every render.

**Filtering behavior** (`applyGridFilters`): the AC/DC filter is a plain match on each candidate
row, not a hide-the-whole-subtree operation — a non-matching ancestor does *not* hide matching
descendants further down. This matters in practice: most of a typical aircraft tree above a TRU
conversion boundary is AC, so a "DC only" filter that hid whole subtrees under non-DC ancestors
would show almost nothing. A filtered row keeps its true tree depth for indentation, since depth is
computed from the *unfiltered* `preOrder` list before filtering runs. The branch filter uses the
existing `subtree()` helper to build an allow-set once, so combining both filters is a simple
two-step narrowing (AND logic) of the same id list already filtered by status (existing/removed,
or existing/new).

**UI** (`gridFilterBar`): rendered above each grid's scrollable table — an AC/DC `<select>`
(All/AC only/DC only), a Branch `<select>` listing every item in the current analysis indented to
match its tree depth (built the same way the Edit modal's own Parent dropdown already indents its
hierarchy), and a Clear Filters button that only appears while a filter is actually active. Wired
into the existing shared `wireGridEvents()` (used by both grids already) rather than duplicating
handler-attachment code.

Verified live: seeded a mixed AC/DC tree (an AC branch with an AC child, and a separate AC branch
holding one DC child). Confirmed "DC only" shows just the DC item at its correct original depth
despite every one of its ancestors being AC (proving the no-hide-whole-subtree design). Confirmed
the branch filter shows exactly a selected bus and its descendant, excluding everything else.
Confirmed Clear Filters restores every row and then removes itself. Confirmed the filter set on the
Existing/Removed grid is still applied after switching to the Installed tab (shared state).
Confirmed switching to a freshly-created PCM analysis with a stale Active-Project-only branch id
selected degrades gracefully — no crash, dropdown falls back to "(All items)", PCM's own items show
normally. Confirmed both filters combine correctly (AC-only within a specific branch). Confirmed
`snapshotState()`'s saved JSON contains no filter state at all (correctly session-only). Full tab
sweep, no console errors. Test data removed after verification.

**This completes the in-scope portion of Revision 52** (items 1–12). Item 13 (TRU multi-phase
input + dual-pane Edit dialog) remains deferred to its own future session; the Share/Unshare icon
choice from item 11.2 also remains open.

## 57. Revision 57 (Phase 1) — TRU Multi-Phase Input: Data Model

*Last updated: 2026-08-16*

First of several phases implementing TRU multi-phase input (up to three AC input phases feeding
one TRU, source spec "Watts Up Revision 57 (+) – TRU multi-phase input + dual-pane edit.txt",
itself an elaborated version of Revision 52's deferred item 13). This phase is pure data-model
groundwork — no UI changes — laying the foundation the later phases (Edit modal dual-pane
redesign, additional-parent management, Power Distribution Tree, Grids) will build on.

**Scope decisions confirmed with the user before starting:**
- The Add Item(s) dialog stays single-input at creation time; managing additional input phases (up
  to two more, three total) is exclusively an Edit-dialog operation in a later phase.
- Each additional input's parent dropdown will be constrained to AC siblings of the primary
  parent, at the primary's voltage, and distinct from every other input already chosen (not just
  the primary) — so by the third input, only one candidate sibling remains eligible.
- The TRU-sharing Share/Unshare reversal proposed in the source spec (§3.2: output-only, cascading
  to all inputs) is explicitly deferred — Revision 52 Phase 1's input-driven sharing stays as-is.
  The user may revisit Share/Unshare behavior in a future session to reduce user error.
- The output node's structural parent stays the *primary* input always (not the "last" input) —
  reparenting it on every phase reorder would ripple into every mechanism that already assumes a
  stable structural parent (`subtree()`, branch filters, duplicate/delete cascade, recalc). The
  spec's "pair output with the last input" is a visual-reference nicety the user authorized
  dropping if it proved complicated; a later phase (Power Distribution Tree) will assess whether a
  purely cosmetic render-time placement is cheap enough to add.

**Data model:** a TRU's up to three input-phase nodes and its one output node now share a
`convGroupId` (fresh `uid()`), replacing pure structural inference (which broke down once
additional inputs could live under a different parent bus than the primary). Each input also
carries a `phaseOrder` (0/1/2) for ordering and later Total/Phase division. `findConversionGroup(node, nodes)`
resolves `{inputs:[...sorted by phaseOrder], output}` for any group member; it takes an explicit
`nodes` dict (defaulting to the current analysis) so `calcNC` can resolve groups correctly while
recomputing whichever analysis isn't currently active. `findPairedNode` (the old single-pair
lookup) is left untouched for now — every existing UI call site still only deals with legacy
single-input pairs until the Edit modal is redesigned in a later phase.

**Migration** (`migrateLegacy`): every pre-existing conversion pair predates this model and was
always a simple IN-parents-OUT structural link, so that relationship alone safely assigns both
sides a fresh shared `convGroupId` the first time an old save loads. New TRUs created via
`doAddSave` and twins created via `shareWithOther`'s `makeTwin` both get their own fresh
`convGroupId` at creation time too (the latter needed a small fix — twins previously copied
`convRole` but not `convGroupId`, which would have silently broken calcNC for shared TRUs again,
similar in shape to the bug Revision 52 items 6/7 fixed for `convRole` itself).

**Calculation** (`calcNC`): the `convRole==='in'` branch now resolves the group's output via
`findConversionGroup` instead of via structural `children()` — additional input phases don't have
the output as a structural child, only the primary does — then divides the total computed input
demand by the number of input nodes in the group (source spec §2.3). Falls back to the old
children-based sum if no group is found (defensive only; shouldn't occur post-migration).

**Duplicate/Delete** (`duplicateNodeById`, `duplicateBranch`, `delNode`): a TRU's whole conversion
group is now treated as one indivisible unit regardless of which member an operation starts from.
`reconcileConvGroups(idMap)` completes and relinks a touched group under a fresh `convGroupId`
after either duplicate path's own clone pass, cloning any member the caller didn't already reach
(an additional input phase living on a separate, un-duplicated ancestor bus) and reparenting it
consistently — via the id map when its original parent was cloned too, otherwise unchanged, so
duplicated additional inputs stay attached to their real original buses while the duplicated output
reparents onto the duplicated primary. `convGroupExtraIds(ids)` does the equivalent job for
`delNode`, pulling in out-of-subtree group members before the shared-item delete guard runs and
before deletion, with an explicit `detachChild` for those extra members since (unlike the rest of
the subtree) their surviving parent isn't itself being deleted.

One bug caught and fixed during verification: `cloneNodeShallow` (and `duplicateBranch`'s own
inline clone) initially copied `convGroupId` verbatim from the source, same as every other field.
Since `reconcileConvGroups` scans `state.nodes` by `convGroupId` immediately after cloning, the
still-uncorrected copy transiently looked like an extra member of the *original* group and got
double-processed, silently producing a spurious extra duplicate (`"... (copy) (copy)"`). Fixed by
clearing `convGroupId` on every clone before `reconcileConvGroups` runs, same reasoning as clearing
`sharedPeerId`.

Verified live via direct console/state manipulation and the real UI: a manually-built 3-input group
(three AC 115V buses each feeding one input phase, one DC load under the output) divided the total
input demand evenly across all three inputs and rolled each phase's share up into its own parent
bus correctly. Duplicating the primary input cloned all three inputs plus the output under a fresh
`convGroupId`, additional inputs staying on their original buses and the output reparenting onto
the new primary. Deleting the duplicated primary removed all four group members with no dangling
child references on the surviving buses, leaving the original group untouched. Sharing a TRU
primary input between Active Project and PCM correctly linked the twin IN/OUT pair under its own
fresh `convGroupId` in the target analysis. A classic single-input TRU created and duplicated
through the real Add Item(s)/Edit dialogs behaved identically to before — zero regression. Full tab
sweep, no console errors. Test data removed after verification.

## 58. Revision 57 (Phase 2) — TRU Multi-Phase Input: Edit Dialog

*Last updated: 2026-08-16*

Second phase of Revision 57 — builds the user-facing dual-pane Edit Item dialog on top of Phase
1's `convGroupId` data model. Only the Edit dialog changes this phase; the Power Distribution Tree
and Grids (Phases 3–4) still show a TRU as the old single IN/OUT pair.

**Scope confirmed with the user during Phase 1 planning, applied here:**
- The Add Item(s) dialog is untouched — a TRU is still created single-input; "+ Parent" (up to 2
  additional input phases, 3 total) is available only from this new Edit-dialog UI.
- TRU Share/Unshare stays exactly as Revision 52 Phase 1 left it (input-driven, on the primary
  row) — the source spec's output-driven reversal proposal remains explicitly deferred.
- Gated specifically on Item Type TRU (`isTru = isConvPair && type==='TRU'`) — every other
  conversion type (unreachable via the UI today, `SELECTABLE_CONVERSION_TYPES=['TRU']`, but still
  possible in an old save) keeps the pre-existing unified single-view `ef-sec-conv-pair` section
  completely unchanged, sitting alongside the new `ef-sec-tru` section in the same modal.

**Dialog structure** (`ef-sec-tru`): an Input/Output segmented-control toggle (`efConvView`
module state, styled like the existing Active Project/PCM switch) swaps between two panels whose
DOM persists regardless of which is showing, so switching tabs mid-edit never loses draft input.
The generic top-level Parent/Description/Ref Des fields are hidden for TRU specifically (superseded
by per-side fields inside the new section) — `efShowSections` gates this the same way it already
gates the old Volts/AC-DC row for every conversion pair.

- **Input panel**: primary Parent/Description/Ref Des, an "+ Parent" button revealing up to 2
  additional input-phase rows (parent dropdown constrained to AC siblings of the primary at the
  primary's voltage and distinct from every other already-chosen additional parent; description
  defaults to the primary's own description + " B"/" C", editable; "✕" to remove, primary
  un-removable), read-only IN Volts/AC-DC, Total/Phase Capacity and Existing Load (4 fields each,
  A + VA, cross-derived on blur — Total↔Phase via input count, A↔VA via voltage), Efficiency/Conv.
  PF (unchanged fields, still always editable regardless of which side is showing).
- **Output panel**: read-only Parent Item display (always the primary — see below), Description/
  Ref Des, editable OUT Volts, read-only OUT AC/DC, single-value OUT Capacity/Existing Load (no
  Total/Phase split — spec scopes that to the input side only). Delete/Duplicate hidden while this
  panel is showing (§1.1.4) — `efTruSwitchView` toggles the modal footer's buttons alongside the
  panel swap.

**Output stays structurally parented to the primary input, always** — the source spec's "pair
output with the last input" is a visual-reference nicety the user authorized dropping if
impractical; re-parenting on every reorder would ripple into `subtree()`, branch filters,
duplicate/delete cascade, and recalc, all of which assume a stable structural parent. Left for
Phase 3 (tree) to revisit as a purely cosmetic render-time placement if it turns out to be cheap.

**Reset/Calculate cross-side prompts** (§1.1.2.3.1/§1.1.2.4.1): Reset always blanks the side that
was clicked, then asks whether to also blank the other side (`efTruWireResetPrompts`, overriding
the dialog's generic blank-only Reset wiring for these 4 buttons specifically). Calculate always
fills blanks on the active side, then — only if there's actually something computed for the other
side — asks whether to overwrite it (force-write, not just fill-blanks) if confirmed, or leaves it
completely untouched if declined.

**Total/Phase → IN/OUT math, and a bug caught during verification**: capacity/existing load
resolve in two stages — first the Total/Phase mesh resolves to a single per-phase value
(`efResolveTruPhaseValue`: an entered Phase value wins over Total; Total only converts down when
no Phase value was given at all; A↔VA cross-derives via voltage within whichever pair is
authoritative), then that phase value must be scaled **up to the combined total across all
inputs** before running through the existing `calcConvPairRow` IN↔OUT efficiency derivation — the
initial implementation fed a single phase's value into `calcConvPairRow` directly, which
understated OUT's derived capacity/load by a factor of the input count whenever OUT was blank
(matches calcNC's own `outW/efficiency/nInputs` relationship from Phase 1 — the IN↔OUT
relationship is inherently total-input-to-output, not one-phase-to-output). Caught by hand-checking
a 2-input save (30A total → OUT should be double a 1-input result, wasn't) rather than assuming the
straightforward wiring was correct; fixed in both `doEditSaveTru` and `doEditCalculate`'s TRU
branch by scaling the resolved phase value up to total before the cross-derivation and back down to
phase afterward for storage on each input node.

**Save** (`doEditSaveTru`): bypasses `doEditSave`'s generic single-node logic entirely. Reconciles
`efTruAdditionalParents` (draft-only UI state — nothing touches `state.nodes` until Save) against
the real group: existing nodes get updated in place, slots without a `nodeId` yet get created
fresh, and real nodes whose slot was removed in this edit session get deleted directly (**not**
via Phase 1's `delNode` — that cascades the *whole* group via `convGroupExtraIds`, which is exactly
wrong for dropping one phase from an otherwise-intact group). Every kept input node gets the same
resolved phase capacity/existing load and the same efficiency/Conv. PF mirrored onto it (calcNC
reads these from whichever specific input node it's evaluating, so every input must carry identical
values). Status applies to the whole group uniformly on save (primary, every kept additional input,
and the output) — a deliberate scope decision, not yet present in the grid (Phase 4 will add the
"primary controls, others reflect" UI per source spec §3.4.1) but necessary here since there's now
only one Status field regardless of which pane is showing. Primary reparenting reuses the generic
path's shared-peer guard/mirror logic (blocks moving a shared item under an unshared parent, mirrors
the move onto its PCM peer) — additional inputs/output don't participate in cross-analysis reparent
mirroring in this first pass, consistent with TRU sharing being frozen as-is this round. Row
Notes/References stay scoped to whichever specific node the dialog happened to open on, unchanged
from every prior revision.

Verified live: single-input TRU regression (Add Item(s) → Edit → Duplicate, byte-identical to
pre-Phase-2 behavior, Delete/Duplicate visible only on the Input tab). Added a 2nd input phase via
"+ Parent" through the real UI (dropdown correctly offered only AC 115V siblings excluding the
primary), entered Total Cap 30A, confirmed live blur-derivation (→3450VA via voltage, →15A phase
via ÷2) and, after Save, confirmed both input nodes carry the identical 15A/1725VA phase capacity
and OUT correctly shows the *combined* two-phase result (2785.875W, matching hand-calculated
30A×115V×0.95cpf×0.85eff — not the halved 1392.9375W the pre-fix bug produced). Confirmed Calculate
fills the active side's blanks unconditionally and only touches the off-side after an explicit
confirm (both accept and decline paths tested). Confirmed removing an additional-parent row via "✕"
then Save deletes only that one node — primary and output survive, no dangling child reference on
the dropped node's former parent bus. Confirmed Status change via the dialog propagates to every
group member. Confirmed a single-input TRU's own net change math is unaffected (no spurious
division). Confirmed ordinary (non-conversion) items' Edit dialog fields are untouched by the new
gating. Full tab sweep, no console errors. Test data removed after verification.

**Not yet built**: Power Distribution Tree (Phase 3) and Grid (Phase 4) changes — a TRU with more
than one input phase currently has no way to be created or viewed as such outside the Edit dialog
itself (no tree node per phase, no grid row per phase yet).

## 59. Revision 57 (Phase 3) — TRU Multi-Phase Input: Power Distribution Tree

*Last updated: 2026-08-17*

Third phase of Revision 57. Turned out to be much smaller than originally scoped once actually
traced through: since Phase 1 and 2 already create/manage every input phase as a real, independent
tree node (its own real `parentId` under its own real bus), most of the source spec's tree
requirements (§2.1 "a node for each input phase under its associated parent," §2.1.1's up/down
reorder and Edit-to-Input-view, §2.2.1's Edit-to-Output-view on the output node) were **already
true by construction** — `children()`, `moveSibling()`, and `openEdit()` are all generic,
per-node mechanisms that don't distinguish a TRU input from any other node, and Phase 2 already
made a TRU's Edit button route to the correct Input/Output view regardless of which specific group
member was clicked. Verified this directly rather than assuming it, live, before concluding there
was nothing to build there.

**The one genuinely new piece** (§2.2, "display the output node as a child of the last phase
input"): a new `treeDisplayKids(node,nodes)` wraps `children()` specifically for tree rendering —
for a TRU with 2+ input phases, it hides the output from the primary input's rendered children
(even though the primary is still its real structural parent) and instead appends it to the
highest-`phaseOrder` input's rendered children. A single-input TRU is unaffected (falls straight
through to real `children()`, since "last input" already *is* the primary there — zero visual
change for the common case). This is **purely a rendering placement** — `buildTreeLi` is the only
call site changed (`children()` → `treeDisplayKids()`); `subtree()`, `preOrder`/`postOrder`,
branch filters, duplicate/delete cascade, and `recalc()` all keep reading the node's real
`parentId`/`childIds`, exactly the boundary the Phase 2 design decision drew when it kept output
structurally parented to the primary always.

Verified live: seeded a 3-phase TRU (3 AC 115V buses, one DC load under the output) and inspected
both `treeDisplayKids()`'s direct output and the actual rendered tree text — Bus 1/2/3 each show
their own input phase node; the primary (`TRU 1 (IN)`, under Bus 1) renders as a leaf (no toggle
arrow); the middle phase (`TRU 1 (IN) B`, under Bus 2) renders as a leaf too; the last phase
(`TRU 1 (IN) C`, under Bus 3) is the one that gets the toggle arrow and shows `TRU 1 (OUT)` nested
under it, with the OUT's own real child (the load) nested one level further. Net change values
confirmed the Phase 1 N-way division is unaffected by the display change (115.6 VA on each of the
3 phases, correctly rolling up into each phase's own real parent bus). Clicking the tree's Edit
button on the relocated (visually-under-phase-3) output node correctly opens the dialog straight to
the Output view. `moveSibling()` on the display-relocated-into node doesn't throw (a true no-op in
this seed, since it has no real siblings under its own actual bus). Reverted to a single-input TRU
and confirmed the tree renders byte-identical to pre-Phase-3 behavior — output back under the
primary, toggle arrow back on the primary, no `treeDisplayKids` divergence at all. Full tab sweep,
no console errors. Test data removed after verification.

**Not yet built**: Grids (Phase 4) — no per-input-phase grid row yet; a TRU's additional input
phases remain invisible in both the Existing/Removed and Installed grids, reachable only via the
tree or the Edit dialog.

## 60. Revision 57 (Phase 4) — TRU Multi-Phase Input: Grids

*Last updated: 2026-08-17*

Fourth and final phase of Revision 57 — brings the Existing/Removed and Installed grids in line
with the tree and Edit dialog from Phases 2–3, completing multi-phase TRU support end to end.
Share/Unshare is untouched in every respect (still exactly Revision 52 Phase 1's input-driven
behavior) — the source spec's output-driven reversal (§3.2/§3.2.1) remains the one deliberately
deferred piece across all four phases.

**Row order matches the tree** (§3.1): `preOrderDisplayWithDepth(rootIds,nodes)` walks
`treeDisplayKids()` (Phase 3's tree-display relocation) instead of raw structural `children()`,
computing display depth in the same pass. Both grids' row-gathering swapped from `preOrder()`+a
separately-reconstructed depth map to this single function — a TRU's output row now follows its
last input phase, matching exactly what the Power Distribution Tree shows, instead of wherever
raw structural traversal would place it.

**Role classification** (`truGridRole(n)`): returns `'primary'`, `'additional'`, `'output'`, or
`null` (everything that isn't a TRU group member, untouched by any of this). Drives:
- **Duplicate/Delete restricted to the primary row** (§3.4.2) — both already cascade to the whole
  group via Phase 1's group-aware `duplicateNodeById`/`delNode`, so no separate "duplicate/delete
  the group" control was needed anywhere else.
- **Calc suppressed on additional-input rows** — their value cells are locked (see below), so an
  active Calc button there would silently write past that lock.
- **Status toggle inhibited for additional inputs and the output** (§3.4.1) — both now show a
  read-only badge (`gridStatusDisplayCell`) instead of the interactive toggle. Since the primary's
  toggle click (`data-act="toggle-status"`) is now the *only* place a TRU group's status can
  change from in the grid, it propagates to every other group member the same way
  `doEditSaveTru` already does from the Edit dialog — without this, additional inputs and the
  output would be stuck at whatever status they last had.
- **Additional-input value cells locked, description/Ref Des stay editable** (§3.5.1/§3.5.2):
  capacity, existing load, efficiency, and Conv. PF are forced read-only (extended slightly beyond
  the letter of §3.5.1, which only names capacity/existing-load/load/net-change — efficiency and
  Conv. PF are mirrored identically across every input by `doEditSaveTru` too, so leaving them
  independently editable via the grid would let them drift out of sync until the next Edit-dialog
  save silently overwrote the divergence back). The output row's own values stay independently
  editable, unchanged from before — they're a genuinely distinct DC rating, not a
  mirrored-across-phases value. Reorder arrows and the Edit button were already unaffected
  (generic, per-node mechanisms untouched by any of this).

**One adjacent bug fixed while touching this code**: the Installed grid's direct
Net-Change-Override entry point (`ncOverridable`) checked only status/load-type/childless, with no
`!n.convRole` exclusion — meaning a conversion output with no downstream loads yet (a
pre-existing, likely never-exercised gap, not something Revision 57 introduced) could have slipped
through and shown an override field a conversion item should never have (Net Change is always
computed from Capacity/Existing Load for conv items, matching the Edit dialog's own exclusion via
`isConvPair` hiding that section entirely). Made more reachable by additional TRU input phases
(which are also real childless nodes), so fixed alongside this phase's other changes rather than
left for later.

Verified live: a 3-input TRU's Existing/Removed grid rows render in the exact expected order
(root, Bus 1, primary, Bus 2, additional B, Bus 3, additional C, output — output correctly *after*
its display host, not structurally after the primary) with the correct role/lock/button state on
every row (primary: interactive status + Dup/Del; additional: read-only status + no Dup/Del +
locked values + editable description; output: read-only status + no Dup/Del + independently
editable values). Clicking the primary's status toggle propagated to all three other members.
Duplicate and Delete from the primary row correctly cascaded the whole group (verified counts and
survivors directly). The Installed grid showed the same role/lock pattern for a "new"-status
group, confirmed no row anywhere offered a Net Change Override field for a conversion item. AC/DC
grid filter continued to correctly narrow to just the matching rows against the new traversal.
Single-input TRU regression: primary/output show exactly the same full-control behavior as before
this phase existed. Full tab sweep, no console errors. Test data removed after verification.

**Revision 57 is now complete across all four phases** — TRU multi-phase input (up to 3 AC input
phases feeding one TRU) is fully supported from data model through Edit dialog, tree, and grids.

## 61. Revision 57 Corrections — Total-First Division, Sibling Constraint Removed

*Last updated: 2026-08-19*

Two corrections to Revision 57 (Phases 1–4), reported after the user's own post-Revision testing.

**Correction 1 — Capacity/Existing Load/Net Change/New Load/Reserve must all divide from a true
total.** §3.3/§4's formulas always describe the TRU's combined total (as if it had one input);
when there are multiple input phases, that total must be divided by the input count and the
result applied identically to every input. Net Change was already correct (Phase 1's
`calcNC`/`recalcAnalysis` compute New Load and Reserve *from* Net Change and Existing Load
per-node, so once those two are right, New Load/Reserve follow automatically — linear formulas
distribute over division cleanly). **Existing Load specifically was not** — traced to a genuine
bug, not just a documentation gap: Existing Load's Phase fields default to a real, stored `"0"`
(never blank, matching the rest of the app's Existing Load convention), so the Phase-vs-Total
resolution logic (`efResolveTruPhaseValue`) always saw Phase as "already given" and silently
ignored whatever the user typed into Total — confirmed live by entering Total Existing Load = 30A
on a 3-input TRU and finding every input's stored Existing Load stayed at 0. Capacity didn't show
this specific symptom (its fields start genuinely blank until entered), but the same class of bug
existed one level deeper: even after fixing Total-vs-Phase, a *sub-field* within the winning pair
(e.g. Total A entered but Total VA/W left at its own stale "0" pre-fill) still blocked the A↔VA
cross-derivation the same way.

**Fix** (`efTruFieldChanged`, `efTruPickPairValue`, `efTruResolvePhasePair`, all in
`watts-up.html`): a snapshot of all 8 Total/Phase Capacity+Existing-Load field values is taken the
moment the Edit dialog opens (`efTruInitialVals`); resolution now compares each field's *current*
value against that snapshot rather than checking for null, so "the user left this alone" and "the
user explicitly re-entered what was already there" are told apart correctly at both levels —
which pair (Total vs. Phase) is authoritative, and which sub-field (A vs. VA/W) within that pair.
Total wins by default (matching the "totals are the foundational quantity, phases are always
Total÷inputs" principle) unless the user edited Phase without also touching Total this session;
within the winning pair, an untouched sub-field is treated as blank so it correctly cross-derives
from its sibling via voltage instead of trusting a stale value. One direct, useful consequence:
adding an input phase to an existing TRU *without* touching any value fields now correctly
redistributes the *original* total across the new phase count (e.g. a 45A single-phase TRU
becomes three 15A phases when two more inputs are added), rather than silently tripling the total
by treating the old phase value as if it still applied to each new phase unchanged.

Both `doEditSaveTru` (Save) and `doEditCalculate`'s TRU branch now route through the same
`efTruResolvePhasePair` helper, so Save and Calculate resolve identically — consistent with every
other Calculate/Save unification already in this app (Revision 27 Follow-up).

**Correction 2 — sibling constraint removed for additional input parents.** §1.1.3.1.2's original
wording ("constrained to siblings of the first parent") doesn't hold once a TRU is fed by
lower-level three-phase buses that aren't structural siblings of each other — e.g. each phase's
bus sitting under a different intermediate distribution node. `fillAdditionalParentSelect` no
longer requires a candidate to share the primary parent's own structural parent; it now searches
every node in the analysis (`preOrder`, matching how the primary's own parent dropdown already
works), keeping only the AC + matching-voltage + not-already-chosen constraints, plus a new
exclusion for the TRU's own group members specifically (primary, output, and any already-existing
additional input — necessary now that the search isn't naturally scoped to a small sibling set
that would rarely include the TRU's own nodes anyway).

Verified live: a 3-input TRU built with Bus 2/Bus 3 nested under an intermediate Feeder (not
siblings of Bus 1, the primary's own parent) — the additional-parent dropdown correctly offered
both. Entering Total Existing Load = 30A on a 3-input TRU now correctly yields 10A/1150VA/
1092.5W/359.1VAR per phase (previously silently stayed at 0). New Load and Reserve confirmed
correct at every phase (hand-verified against Total÷3 for all five quantities: Capacity, Existing
Load, Net Change, New Load, Reserve). Directly editing a Phase field (not Total) still works and
leaves Total's *other*, untouched values alone. Adding a phase to an existing TRU without touching
any value field correctly redistributes the original total. Single-input TRU regression confirmed
unchanged. Full tab sweep, no console errors. Test data removed after verification.

## 62. Revision 57 Corrections (Round 2) — Grid Display, Auto-Calc, Filter Cascade, W5 Fix

*Last updated: 2026-08-19*

Four further corrections, reported after continued post-Revision-57 testing.

**1.1 — Additional-input capacity was hidden, not just locked.** `gridCapCells`'s `forceDisabled`
branch rendered a blank `<input disabled>` with no value at all — correct for the New grid's
existing-context rows (Revision 23's deliberate "no old values in context rows" behavior) but
wrong for a TRU additional-input row, whose locked value is still meaningful to see (it's the
mirrored per-phase share, not stale data). Added a `showLockedValue` parameter to
`gridCapCells`/`gridEffCell`/`gridPfCell`: when true, the disabled cell now shows its current
value (matching how `gridDisplayCells` already behaved for Existing Load's own locked case).
`buildExRemRow` passes `showLockedValue=truValueLocked` (locking only ever comes from the TRU
role there); `buildNewRow` passes `truValueLocked&&!isExistingCtx` — existing-context hiding still
wins when both apply, preserving Revision 23's behavior exactly.

**1.2 — Auto-Calculate before opening Edit from a grid row.** A row with partial AC entries (e.g.
only Existing Load A typed, VA/W/VAR/PF never resolved because Calc wasn't explicitly clicked)
opened the Edit dialog showing that same incomplete data. The grid's Edit button (`data-act="edit"`
in `wireGridEvents`) now calls `gridCalcRow(id)` immediately before `openEdit(id)` — safe
unconditionally since `gridCalcNodeAcGroups` only fills blanks and no-ops on DC rows.

**1.3 — AC/DC filter cascades into the Branch dropdown.** Previously the Branch filter listed
every item regardless of the AC/DC selection, so the two could combine into a selection guaranteed
to show nothing (or worse, silently keep a stale branch filter applied while the dropdown itself
no longer showed it as selected). `gridFilterBar()` now narrows the Branch dropdown's own option
list to items matching the active AC/DC filter (depth/indentation still computed from the full,
unfiltered tree). The AC/DC filter's own `change` handler additionally clears `gridFilterBranchId`
if the currently-selected branch no longer matches the newly-picked AC/DC value, so the filter
state and the UI never drift apart.

**2 — W5 ("children's existing/removed load exceeds this item's") false-fired for any multi-input
TRU.** A TRU input's own `existingLoad.w` is deliberately the *per-phase* share (total ÷ input
count, Phases 1–2) — comparing that directly against the primary's real structural child
(output's own existing load) meant W5 fired for nearly every multi-input TRU regardless of
whether anything was actually wrong. `warnNode`'s W5 check reconstructs the group's *total*
existing load (phase × input count) via `findConversionGroup` before comparing, for any node
that's a TRU input specifically — a no-op for single-input TRUs, where the phase value already
*is* the total.

**Follow-up (still 2026-08-19): this first pass was itself incomplete.** It fixed the "own"
(input) side of the comparison but left the "children" (output) side unconverted — output's
existing load sits on the *other* side of the efficiency boundary from the input side's declared
value, so comparing the two directly (without accounting for efficiency) still produced the wrong
threshold. Per the user's own worked example — output existing load 510 W at 85% efficiency across
3 inputs should be checked against (510/0.85) = 600 W total, or 200 W per phase — the children-side
sum now also converts a TRU output child's existing load through `/efficiency` before summing
(the same `outW/efficiency` relationship `calcNC` already uses for Net Change), so both sides of
the comparison are expressed in the same input-side terms.

Verified live: a 3-input TRU's additional-input row correctly shows its capacity value (disabled,
not blank); an ordinary bus with only Existing Load A entered opens the Edit dialog with VA/W
already resolved after clicking the grid's Edit button; selecting "DC only" narrows the Branch
dropdown to DC items only, and switching back to "AC only" after picking a DC branch correctly
clears the branch filter; New grid's existing-context rows still hide values entirely (Revision 23
behavior unchanged). For W5 specifically: an output existing load of 510 W at 85% efficiency
across 3 inputs, each phase declaring exactly 200 W (600 W total, matching 510/0.85), correctly
does *not* warn; the same setup with each phase under-declared at 150 W (450 W total, short of the
required 600 W) correctly *does* warn. Full tab sweep, no console errors. Test data removed after
verification.

## 63. Revision 57 Correction — Cross-Analysis Existing-Load Substitution for Multi-Input TRUs

*Last updated: 2026-08-19*

Reported from the user's own in-progress project: the W5 warning fired in Active Project (AP) for
several TRUs' primary input rows, but not in Previous & Concurrent Modifications (PCM), for TRUs
shared between the two analyses.

**Root cause, confirmed by direct reproduction** (not assumed): `recalc()`'s cross-analysis
substitution (spec §3.3.2 — a shared, non-load AP item's Existing Load is overwritten with its
PCM peer's own computed New Load) copies the peer's `_newLoad` **verbatim** onto the AP node. For
a shared TRU, only the *primary* input is ever twinned into PCM (additional input phases were
never twinned, per the sharing scope this round explicitly left frozen) — so PCM's twin
necessarily represents the TRU as a single node, and its `_newLoad` is that node's own total, not
a phase share. But AP's own primary `existingLoad` is deliberately a *per-phase* value
(Revision 57, Phases 1–2) — so copying PCM's twin's total straight across left AP's primary
holding its whole group's combined total instead of its own one-third (or one-half) share,
inflated by a factor of the input count. Reproduced directly: seeded a 3-input TRU, shared the
primary, set the PCM twin's Existing Load, and confirmed AP's primary ended up with the twin's
full total rather than that total divided by 3.

**Fix**: the substitution in `recalc()` now divides the peer's `_newLoad` by the AP node's own
real input count (via `findConversionGroup`) before applying it, whenever the shared node is a
TRU input — a no-op for a single-input TRU (division by 1) and completely untouched for any
ordinary (non-TRU) shared item.

Verified live: a 3-input TRU's shared primary now receives exactly total÷3 of its PCM peer's new
load (570 W peer total → 190 W on the AP primary, confirmed down to the full power object, not
just W). Single-input shared TRU regression confirmed unchanged (peer total applied directly, as
before). An ordinary shared Bus confirmed completely unaffected. Full tab sweep, no console
errors. Test data removed after verification.

**Issue 2 (also reported, still open)**: the user separately reported the "Overloaded: new load
exceeds capacity" warning firing incorrectly for two TRUs, describing the underlying cause as the
TRU's total Net Change being applied entirely to the primary input while the second and third
inputs showed 0 — which would matter for calcNC's `outW/efficiency/nInputs` division (Phase 1),
not the Existing-Load substitution above. This was **not reproduced** despite testing the most
likely mechanisms directly against the current code: a fresh multi-input TRU, the same TRU shared
with PCM (primary and its OUT twin both created), and the same TRU duplicated via both
`duplicateNodeById` and `duplicateBranch` — every one of these divided Net Change correctly (each
phase showing an equal one-third share). Since the live project has been edited across many
iterations of this feature, the specific data state that triggers this is likely something an
isolated repro can't reconstruct; needs a diagnostic dump from the actual project (e.g. each
affected TRU's members' `convGroupId`/`phaseOrder`/`efficiency`/`netChangeOverride`/`_netChange`)
to pin down before a fix can be written with confidence.

## 64. Revision 64 (Phase A) — Status-Transition Clearing, All Four Directions

*Last updated: 2026-08-19*

First phase of "Watts Up Revision 64 (+) – Miscellaneous Clean-up Items.txt". §53's status-
transition fix (items 2/3) only covered Removed→Installed (clears Existing Load) and
Installed→Removed (clears Net Change) — missing the other two transitions into/out of Installed
that have the exact same problem: Existing→Installed also needs Existing Load cleared, and
Installed→Existing also needs Net Change cleared.

**Fix** (`doEditSave`): generalized the two conditions from matching a *specific* prior status to
matching either Existing-Load-tracking status. `oldTracksExisting = status==='existing'||
status==='removed'` triggers the Existing-Load-clear warning when transitioning into Installed;
`newTracksExisting` (same shape, evaluated against the *new* status) triggers the Net-Change-clear
warning when transitioning *out of* Installed into either Existing or Removed. Existing↔Removed
itself still clears nothing — Existing Load stays meaningful across that transition, matching the
original design. The confirmation message's target-status wording is now dynamic
(`statusLabel(data.status)`) instead of hardcoded "Installed"/"Removed", since Net Change can now
clear on the way to *either* Existing or Removed.

Verified live: all four clearing transitions (Removed→Installed, Existing→Installed,
Installed→Removed, Installed→Existing) correctly clear the appropriate field on accept; both
non-clearing transitions (Existing→Removed, Removed→Existing) correctly leave existing values
untouched. Confirmed the dynamic confirmation message reads correctly for a New→Existing
transition ("Changing status to Existing will clear..."). Full tab sweep, no console errors. Test
data removed after verification.

## 65. Revision 64 (Phase B) — TRU Whole-Group Sharing

*Last updated: 2026-08-20*

Second phase of "Watts Up Revision 64 (+) – Miscellaneous Clean-up Items.txt" (item 3). Sharing a
multi-input TRU previously only ever created a twin for the specific node clicked plus its paired
output — the second and third inputs were left as ordinary, unshared nodes, so the other analysis
never had a real group to compute through. This is what caused both the W5 false-positives (the
comparator only ever saw one phase) and the "output net change only reaches the primary" symptom
from the two prior corrections (§62/§63) — those were both downstream consequences of sharing
never having created a complete group in the first place, not separate bugs in their own right.

**Design confirmed with the user**: Share/Unshare lives on the primary input's row only (matching
the existing Duplicate/Delete convention, Phase 4) rather than the alternative of moving it to the
output — keeps one consistent "primary controls the group" rule across every group-wide action.

**Fix, `shareWithOther`**: when the share target is a TRU input, the whole group (every input via
`findConversionGroup`, plus the output) is shared as one unit instead of just the clicked node.
Each input other than the output may sit under a *different* parent bus — the whole reason the
sibling constraint on additional inputs was removed — so each one gets its own independent
ancestor walk up to a shared ancestor, rather than the single combined chain the old (pre-multi-
input) design assumed. All the resulting "this will also share X, Y, Z" prompts are folded into
one combined confirmation instead of one prompt per input. The output is still always parented
under the primary's twin, unchanged from before. The new twins are grouped together on the target
side by matching each one back to its *source's* `convGroupId` — not by structural position,
since an additional-input twin isn't a structural child of the primary's twin the way it was in
the old single-pair model.

**Fix, `unshareNode`**: symmetric whole-group unsharing — unsharing the primary unshares every
input plus the output together, never leaving the group half-shared.

**Fix, `gridShareInfo`**: Share/Unshare hidden on additional-input rows (already hidden on output);
shown only on the primary row, per the confirmed design.

**Reverts §63's "divide PCM peer's New Load by input count" workaround.** That correction
compensated for the *old* sharing shape, where one PCM twin stood in for an entire multi-input AP
group — dividing its single total across AP's real input count was the only way to get a
per-phase value out of a fundamentally single-node representation. Now that every input has its
own real twin, each twin's own New Load already **is** the correct per-phase share (computed the
ordinary way, through a real multi-input group on the twin's own side) — dividing it again would
double the correction. `recalc()`'s substitution is back to a plain, unconditional
`n.existingLoad = peer._newLoad`, identical to how every other shared item already works.

Verified live, in both directions: built a 3-input TRU from scratch (three separate buses, no two
inputs sharing a parent) and shared the primary from PCM into Active Project — confirmed all three
buses were independently twinned, all three inputs plus the output ended up in one shared group in
AP (single matching `convGroupId` across all four), each twin correctly parented under its own
twinned bus, and each AP input's Existing Load exactly matched its own PCM twin's per-phase New
Load with no further division needed. Added a load under AP's own output twin and confirmed AP's
group divides Net Change correctly across its own three inputs, the same as PCM's. Repeated the
whole scenario in the other direction (built fresh in Active Project, shared into PCM) with
identical results. Confirmed the grid's Share/Unshare button appears only on the primary row.
Confirmed unsharing the primary correctly unshared all four members (twins remain in place,
un-linked, nothing deleted). Confirmed no W5 false-positives on the correctly-shared group.
Single-input TRU sharing and ordinary (non-TRU) item sharing both regression-tested unaffected.
Full tab sweep, no console errors. Test data removed after verification.

**Repair path for pre-existing, partially-shared TRUs** (like the user's real "TRU 1", shared under
the old shape before this fix): the simplest, safest fix is to Unshare then re-Share from the
primary using the new mechanism — that rebuilds every input's twin correctly rather than trying to
patch the old partial state in place. Not yet attempted against the user's actual project as of
this writing.

## 66. Revision 64 (Phase B follow-up) — Duplicate Shared Ancestor Bus

*Last updated: 2026-08-20*

Found by the user immediately after Phase B, while testing a TRU whose three input phases were
each parented under their own sub-bus, with all three sub-buses in turn nested under one common
top-level bus. Sharing the TRU's primary correctly shared the whole group, but the *top-level*
bus — the one ancestor all three inputs' chains had in common — ended up duplicated three times
in the other analysis, once per input, instead of created once and shared by all three.

**Root cause**: Phase B's `shareWithOther` computed every input's own ancestor chain *before*
creating any twins (`shareTargets.map(buildChain)`), so all three chains independently discovered
the same not-yet-shared top-level bus and each queued it for creation. By the time the actual
twin-creation loop ran, nothing had marked that bus as shared yet for any of the three passes, so
each one dutifully created its own copy.

**Fix**: split into two passes. The first (`previewChains`) still runs against the
pre-share state to build one combined, *deduped* (by node id) confirmation message. The second —
actual creation — rebuilds each target's chain fresh, immediately before processing that specific
target (`shareTargets.forEach(target=>{ ... buildChain(target) ... })`), so a common ancestor
already twinned by an earlier target in the same batch is correctly detected as already-shared
(via its now-set `sharedPeerId`) and reused, rather than recreated.

Verified live: reproduced the user's exact structure (one top-level bus, three sub-buses, one TRU
input under each) and confirmed the fix — exactly one twin created for the top-level bus and each
sub-bus, all three sub-bus twins correctly parented under the same top-bus twin, group of 3
correctly formed. Confirmed the user's own reported workaround (sharing the top-level bus first,
then the TRU) still works identically. Full Phase B regression suite re-run and passing:
three-separate-bus sharing (no common ancestor), whole-group unsharing, single-input TRU sharing,
ordinary item sharing. Full tab sweep, no console errors. Test data removed after verification.
Confirmed against the user's own saved test file
("WattsUp_Bombardier_Inc._BD-700-1A10_TEST63B_2026-08-31.json") that it exhibits precisely this
bug — the top-level bus description appears 4 times (1 original + 3 duplicates) — though the fix
only prevents new duplication going forward; the 2 stray copies already sitting in that saved
file's PCM analysis will need manual cleanup (or an unshare-everything-and-reshare pass) since
nothing retroactively merges already-created duplicates.

## 67. Word Document Integration — External-File Sync (Phase 1)

*Last updated: 2026-09-05*

The existing Word export/import (Revisions 15–19: `generateDocx`/`importDocx`, an internal
template embedded as `DOCX_TEMPLATE_B64`, content controls filled by tag) always regenerates a
fresh `.docx` from the bundled template and downloads it — one-way, discarding any structural
customization (added sections, letterhead, reordering) a user made to a previously-exported copy.
This phase adapts that machinery so the document can instead live *outside* the app as the user's
own evolving file, updated in place via the **File System Access API**, touching only the content
controls and embedded JSON the app owns and leaving everything else untouched.

**Design, decided across a review-and-advise discussion before any code was written**:
- Content controls (Structured Document Tags) remain the data-binding surface — same
  find-by-tag/replace-just-the-content mechanism already built, just now pointed at an external
  file instead of the internal template.
- The full JSON state stays embedded in `customXml/item1.xml` (a Custom XML Part — invisible,
  non-printing, survives normal Word editing) as the single source of truth, so the app always has
  access to raw/unrounded numbers regardless of what's displayed in the printed content controls.
- A missing content control (user deleted it, or their document predates it) is **non-fatal and
  reported**, never a blocking error — the app fills what it finds and lists what it didn't.
- Duplicate tags are intentional (e.g. aircraft make/model/serial on both the cover page and the
  header) — every matching control gets the same value written, not just the first.
- JSZip is inlined (not CDN-loaded) per explicit choice, to keep the app fully offline-capable —
  **not yet done**, see below.
- Reconciling with Word's native Track Changes, and detecting a manual edit made *inside* an
  app-managed control since the last sync, were both explicitly discussed and deferred — noted for
  a future round, not attempted here.

**Implementation**: `fillWattsUpDocx(zip, state)` extracted from `generateDocx` into a shared,
reusable function — now defensively guards parts that may not exist in a user-restructured
document (`word/header2.xml`, `docProps/custom.xml`), and returns `{missing, missingProps,
missingFiles}` instead of assuming every expected tag/property/file is present. `generateDocx()`
now calls this shared function; its own behavior (internal template, one-way download) is
otherwise unchanged and remains the fallback for browsers without File System Access API support.
New: `connectWordDoc()` (choice of Create New — writes a fresh copy of the internal template to a
user-picked location via `showSaveFilePicker` — or Open Existing — `showOpenFilePicker` +
`requestPermission({mode:'readwrite'})`), `syncToWordDoc(silent)` (reads the connected file's
current bytes, fills in place, writes back via `createWritable()`), `loadFromWordDoc()` (thin
wrapper reusing the existing `importDocx` unchanged, sourced from the live handle instead of a
picked file). `hasFileSystemAccess()` feature-detects, and the whole Connect/Sync/Load UI stays
hidden with no behavior change in unsupported browsers (Firefox, Safari) — the original "Word
Report" button is untouched.

Verified live: `generateDocx()`'s regression path (real internal template, realistic state) —
zero missing tags/files, correct values filled. Full round-trip through the real `importDocx`
function confirmed the embedded JSON correctly restores state after being wiped. Robustness-tested
by deliberately stripping `word/header2.xml` and the `wu-compliance` content control from a copy
of the template — no throw, both gaps correctly reported, everything else still filled correctly.
**The actual file-picker-driven Connect/Sync/Load flow could not be tested end-to-end this
session** — File System Access API requires a genuine user gesture and isn't available at all in
the sandboxed test browser used for verification — needs live confirmation in a real Chrome/Edge
session.

**Not yet done**: inline JSZip (still CDN-loaded as of this writing — the user's chosen approach,
not yet applied); an "insert missing content control at the end" or duplicate-and-retag helper UI
for filling gaps found during sync; the deferred manual-edit dirty-check and Track-Changes
discussion; persisting the connected file handle across page reloads (currently in-memory only).

**Live user verification, round 1**: the user tried the real Connect/Sync/Load flow and found two
things.

**1 — Sync fails with a cryptic error while the document is open in Word.** The exact message:
"An operation that depends on state cached in an interface object was made but the state had
changed since it was read from disk." This is Windows file locking, not a bug in this app's logic
— Word (like most desktop apps) takes an exclusive lock on a `.docx` while it's open, which blocks
any external process, including a File System Access API write, from touching the file at all
until Word releases it. There's no way to write past this from a sandboxed browser API — the fix
is entirely about the *message*, not the underlying constraint. `syncToWordDoc`'s catch block now
recognizes `NoModificationAllowedError`/`InvalidStateError` specifically and shows: `Sync failed —
"<filename>" is probably open in Word right now, which locks the file against outside changes.
Close it in Word ... and try again.` — instead of the raw browser error. This is a permanent,
inherent constraint of the whole external-file model, not something a future phase can remove:
**syncing only works while the connected document is closed in Word** (or at least not being
actively held open for editing).

**2 — "← Load" needed a confirmation.** It silently overwrote in-app state with no warning,
unlike "New" (which already confirms) — the user asked for one explicitly. Added, matching "New"'s
existing wording style: `Load from the connected Word document? Any changes made here since the
last sync will be lost.` Declining leaves state completely untouched.

Verified live (via a mocked `wordDocHandle`, since the real picker still can't be driven from this
session's sandboxed browser): Load's decline path leaves state unchanged; Load's accept path
correctly reloads from the connected file; a mocked `createWritable()` throwing
`NoModificationAllowedError` produces the new friendly message. Full tab sweep, no console errors.

**Live user verification, round 2**: the user then hit a real data-loss scenario — connected to one
Word document, then used the plain **"Open"** button to load a second, unrelated file into the
browser, then hit **"Sync →"**, which overwrote the *first* (still-connected) document with the
second file's content. Root cause: "Open" (`file-input`'s `change` handler, used for both `.json`
and `.docx`) and **"New"** both replace `state` with unrelated data but never touched
`wordDocHandle` — the live connection silently carried forward onto data it was never meant for,
so the next Sync targeted the wrong file with no warning.

Fixed by severing the connection whenever project data is loaded from anywhere other than the
connected document itself: new `disconnectWordDoc()` clears `wordDocHandle`/`wordDocFileName`,
refreshes the Connect/Sync/Load UI (Sync and Load disappear until reconnected), and alerts naming
the file that was disconnected. Wired into **both** "New" (after its existing confirm, before
`state=freshState()`) and the `file-input` `change` handler (before dispatching to `importDocx`/
`doImport`), so both ways of loading unrelated data into the app now cut the connection instead of
letting Sync silently retarget it. Deliberately **not** wired into `loadFromWordDoc()` — loading
*from* the connected document is the one case where the data genuinely still belongs to that file,
so the connection correctly survives a Load.

Considered inhibiting Open/New entirely while connected instead, but severing the connection was
judged less disruptive: the user can always reconnect (to the same or a different file) with one
click, whereas blocking Open/New would get in the way of legitimate uses (e.g., abandoning a
connected file's project and starting fresh, or comparing an unrelated saved project) for no benefit
once the connection itself can no longer be silently misused.

Also fixed in the same round: the "Connected: ‹filename›" indicator was barely legible (`--text-
muted`, `#484f58`, against the near-black `--bg-primary` background) — switched to `--accent-green`
(bold, slightly larger) so it reads clearly and doubles as a positive "connected" status color.

Verified live: mocked a connection, confirmed the indicator renders in the new color; simulated
declining and confirming "New" (decline leaves the connection untouched, confirm disconnects with
the expected alert before resetting state); dispatched a real `change` event on `file-input` with a
synthetic `.docx` `File` (via `DataTransfer`) against the actual registered listener — confirmed
`disconnectWordDoc()` runs and clears the handle *before* `importDocx` is invoked. Full console
sweep, no errors.

## 68. Launch, Connect, Save (Phase 1: Launch Dialog)

*Last updated: 2026-09-14*

Source: "Watts Up Revision 68 (+) – Launch, Connect, Save.txt", a 6-phase plan covering (1) a
launch-time dialog, (2)/(3) connection-aware toolbar wording for New/Open/Exit, (4) a unified
"Word Report" button collapsing today's 4 separate Word buttons into one context-aware prompt, (5)
a from-scratch "Create New Report" blank-document generator, and (6) making Open(.docx) establish a
live connection instead of just importing a snapshot. This section covers Phase 1 only.

**Before this phase**: `init()` silently auto-resumed from the last `localStorage` snapshot on
every page load with no prompt at all — there was no user-facing distinction between "starting
fresh" and "picking back up," and no way to instead open a different file at launch without first
letting the silent auto-resume run.

**One clarified constraint before implementation**: items 2.6/3.8 ask that closing the browser tab
via its native "X" (or Ctrl+W, navigating away) show the same custom-worded warning as the in-app
Exit button. Browsers block custom text in that native prompt for security — only a generic
browser-controlled "Leave site?" message is possible there, and it can't carry connection-aware
wording. Confirmed with the user: the native-close case gets the browser's generic warning (via
`beforeunload`, added in a later phase alongside the toolbar's own Exit button); the in-app "Exit"
button itself has no such limitation and gets the spec's exact custom wording.

**Shipped this phase**: `init()` now shows a launch-time modal (reusing the existing
`showChoiceDialog` mechanism, extended with a new `allowClose` option — default `true`, unchanged
for its two existing callers; `false` hides the header's ✕ so the user can't dismiss the launch
choice without picking one) offering:
- **New** — identical to the toolbar's own New button, literally sharing the same function
  (`doNewProject()`, factored out of the toolbar's click handler) so the confirm wording and
  behavior can never drift between the two entry points, per the spec's "no change from existing
  New button."
- **Resume Previous** — shown only when `loadLS()` finds a saved session. Warns first ("This will
  resume your previous session, which is not connected to a Word document. Use 'Open' instead if
  you want to connect one.") since a Word connection is a runtime-only handle that can never survive
  a reload regardless of phase; declining re-shows the launch dialog rather than leaving the user
  stuck, accepting proceeds with the same load/`migrateLegacy`/`validateImport`/fallback-to-fresh
  logic `init()` used to run unconditionally.
- **Open…** — shares `doOpenProject()` with the toolbar's Open button (just `file-input`'s
  `.click()`). Unlike the toolbar, there's no existing `state` yet at launch for a cancelled picker
  to safely fall back to, so this branch first sets a fresh baseline (`freshState()` +
  recalc/renderAll) *without* calling `persist()` — deliberately, so cancelling the native picker
  can never overwrite whatever the user actually had saved in `localStorage`. Verified explicitly:
  stubbing the picker to a no-op ("cancelled") leaves the pre-existing saved snapshot byte-for-byte
  unchanged.
- **Exit** — new `attemptExitApp()`: best-effort `window.close()` (only succeeds for a
  script-opened tab, which this app normally isn't) with a ~300ms-delayed fallback alert ("You can
  close this browser tab now.") in case the tab is still open to read it. No confirm at launch —
  there's nothing unsaved yet to warn about; a later phase's toolbar Exit button wraps this same
  function with its own confirm.

Primary-button choice: "Resume Previous" when a saved session exists, "New" otherwise — the more
likely action in each case.

Verified live (real `http://localhost` origin via the project's `.claude/launch.json` "watts-up"
static-server config, needed because `localStorage` is unavailable when this file is opened as a
bare `file://`/sandboxed-preview document): both the no-saved-session (New/Open/Exit, New primary)
and has-saved-session (all 4, Resume Previous primary) dialog states; New's confirm text and
resulting fresh state; Resume's decline (loops back, dialog still showing) and accept (loads the
saved state) paths; Open's baseline-then-picker sequence and its no-persist safety property; Exit's
best-effort close + fallback alert; and that the toolbar's own New/Open buttons still work
identically post-launch through the now-shared functions. Also confirmed the existing 2-way choice
dialogs (Duplicate, Connect Word Doc) are unaffected by the new `allowClose` parameter — still
closable by default. Full console sweep, no errors.

**Not yet done** (later phases in this same revision): connection-aware New/Open toolbar wording
when a Word doc is connected; the unified Word Report button; the blank-document "Create New
Report" generator; Open(.docx) establishing a live connection.

### Phase 2: Disconnected-project toolbar — Open warning, Export-JSON Save-As, Exit, native-close warning

*Shipped 2026-09-15.*

**Open warning (item 2.2.1).** The toolbar's "Open" button had no confirm at all before this phase
— only "New" did. New `doOpenProjectFromToolbar()` wraps the existing bare `doOpenProject()`
trigger with "Open a different file? Changes to the current analysis will be lost." (OK/Cancel);
declining never opens the picker. The launch dialog's own "Open" choice is unaffected — it still
calls the bare `doOpenProject()` directly, since at launch there's nothing yet to lose.

**Export JSON via Save-As (items 2.3/2.3.1/2.3.2).** `doExport()` now uses `showSaveFilePicker`
(new `WATTSUP_JSON_TYPE` file-type descriptor, alongside the existing `WORD_DOCX_TYPE`) when
`hasFileSystemAccess()` — a genuine user-chosen save location, with the OS's own native "replace
existing file?" prompt satisfying item 2.3.2 for free. Firefox/Safari (no File System Access API)
keep the exact original `<a download>` behavior unchanged. **A real constraint, not a design
choice**: item 2.3.2.1's "if not native to the file system, provide a 'Replace existing file' OK/
Cancel message box" isn't implementable for the fallback path — browsers give JS no way to detect
whether a same-named file already exists in the Downloads folder (they just silently auto-rename,
e.g. "file (1).json"), so a custom confirm there couldn't reflect anything real and would just be
misleading theater. Left as the one sub-item genuinely out of reach without the File System Access
API.

**Toolbar Exit button + native-close warning (items 2.5/2.5.1/2.6).** New "Exit" button
(`doExitFromToolbar()`): confirms "Exit Watts Up? Any unsaved changes will be lost.", then calls
Phase 1's `attemptExitApp()` on OK. Separately, a new `beforeunload` listener (gated on `state`
existing) covers the native tab-close/Ctrl+W/navigate-away case per the earlier clarified
constraint — browsers only allow a generic, non-custom-worded prompt there, which is identical
regardless of connection state, so this single listener fully satisfies item 3.8 as well; there's
nothing left for a later phase to add for the native-close case specifically.

Verified live (same real `http://localhost` static-server setup as Phase 1, needed for
`localStorage`): Open's decline (picker never opens) and accept (picker opens) paths; Export JSON's
three code paths — a mocked successful `showSaveFilePicker`/`createWritable` round-trip (correct
suggested filename, correct file-type filter, valid re-parseable JSON written, handle closed), a
mocked `AbortError` (silently ignored, matching a user-cancelled native picker), a mocked genuine
failure (alerted), and the fallback `<a download>` path with the API removed entirely; Exit's
decline (no `window.close()` call) and accept (calls `window.close()`, shows the fallback alert)
paths; a dispatched `beforeunload` event confirming `preventDefault()`/`returnValue` are set when
`state` exists and are not when it's `null`. One benign console line during that last test —
Chrome's own explanation that it won't show the *actual* native panel for a synthetic event fired
without a real user gesture — confirms the handler ran, not an app defect. Full sweep otherwise
clean.

**Not yet done** (later phases): the unified Word Report button; the blank-document "Create New
Report" generator; Open(.docx) establishing a live connection.

### Phase 3: Connected-project toolbar wording (items 3.3.1, 3.4/3.4.1, 3.7.1)

*Shipped 2026-09-15.*

**New (item 3.3.1).** When `wordDocHandle` is set, `doNewProject()`'s confirm switches to the
spec's own example wording: `Disconnect from "<filename>" and start new analysis? Any unsaved
changes will be lost.` On OK, `disconnectWordDoc(true)` — the new `silent` param added this phase —
severs the connection *without* its usual explanatory alert, since the confirm the user just read
already said exactly what was about to happen; showing that alert again right afterward would just
repeat it. Declining leaves the connection untouched, exactly as before.

**Open (items 3.4/3.4.1).** `doOpenProjectFromToolbar()` now branches the same way: connected shows
`Opening a different file will disconnect from "<filename>" and changes to the current analysis
will be lost. Continue?`. Per the spec's own literal ordering (3.4.1.1: disconnect, *then* allow
file selection — not "disconnect once a file is actually chosen"), disconnecting now happens
immediately on OK, before the native file picker even opens — silently, for the same reason as
New. This replaces the previous round's after-the-fact behavior, where `disconnectWordDoc()` fired
(non-silently) from inside the `file-input` `change` handler only once a file was actually picked;
that call is now removed entirely, since by the time it could fire the connection is already gone.
One consequence worth naming: cancelling the native picker after agreeing to this confirm still
leaves you disconnected — the confirm already told the user plainly that continuing would
disconnect, so that follows through regardless of whether a file ends up chosen, matching the
literal spec order rather than making the disconnect conditional on a completed file selection.

**Exit (item 3.7.1).** `doExitFromToolbar()` branches its wording too, but — unlike New/Open — the
spec doesn't ask this one to name the connected file: the whole app is closing either way, so
there's nothing left to reconnect to. Connected: `Exit Watts Up? Changes to the current project
will be lost.` Disconnected (unchanged from Phase 2): `Exit Watts Up? Any unsaved changes will be
lost.`

Verified live (same localhost server setup): New's decline (wording correct, connection untouched)
and accept (wording correct, `disconnectWordDoc(true)` fires with no alert, fresh state created);
Open's decline (wording correct, connection untouched, native picker never triggered) and accept
(wording correct, connection severed *immediately*, no alert, *then* the picker triggers); Open's
disconnected-case wording confirmed unchanged (regression check); Exit's disconnected vs. connected
wording. Full console sweep — only the same benign Chrome "no native beforeunload panel without a
user gesture" line as Phase 2, not a new issue.

### Phase 4: Unified "Word Report" button (items 2.4/3.6)

*Shipped 2026-09-15.*

Collapsed the previous four separate buttons — Word Report (download-only), Connect Word Doc…,
Sync →, ← Load — into the single existing "Word Report" button, now driven by a new
`doWordReportAction()` that prompts contextually:
- **No File System Access API support** (Firefox/Safari): falls straight through to the original
  `openPrintOpts('word')` download-only flow, completely unchanged — none of connect/sync/load is
  possible there at all, so nothing regresses, matching every other feature-gated piece of this app.
- **Supported, not connected** (item 2.4.1): "Create New Report…" / "Connect Existing…".
- **Supported, connected** (item 3.6.1): "Sync to Report" / "Load from Report" / "Create New
  Report…".

The old `connectWordDoc()` (which showed its own internal Create/Open choice) was split into two
standalone functions so the *new* outer prompt drives the choice instead of a second, nested one:
`createNewWordReport()` (item 2.4.2 — still template-based this phase; the blank-document generator
is Phase 5) and `connectExistingWordReport()` (item 2.4.3). Per item 2.4.3.2, connecting to an
existing file now immediately follows up with its own Sync/Load choice — right after the picker/
permission step, before returning control to the user — rather than leaving them to separately find
and click a next button. Both the "connected" top-level prompt's Sync branch and
`connectExistingWordReport`'s own Sync branch add the new upfront "This will update '‹file›' from
the current browser data. Continue?" confirm (items 2.4.3.2.1.1/3.6.1.1.1) — the old standalone
"Sync →" button never had one. "Load from Report" in both places just delegates straight to the
existing `loadFromWordDoc()`, which already carries its own confirm — no double-prompting.
`updateWordDocUI()` shrank accordingly, now only ever touching the "Connected: ‹file›" indicator's
visibility/text (item 3.1) since there's no longer a second/third/fourth button to show or hide.

Verified live (same localhost server setup): toolbar now shows exactly one Word-related button
(plus the indicator); the unsupported-browser fallback opens the untouched original print-opts
dialog; the disconnected prompt's exact wording and both choices; "Create New Report…" (mocked
`showSaveFilePicker`/`createWritable` — correct suggested name/type, connection established,
indicator updates); the connected prompt's exact wording and three choices; Sync's decline (no
write) and accept (write happens, success alert shown) against a mocked handle; "Load from Report"
delegating to `loadFromWordDoc()`'s own single confirm with no duplicate; "Connect Existing…"
(mocked `showOpenFilePicker`/`requestPermission`) immediately showing its Sync/Load follow-up right
after connecting; a denied-permission path correctly leaving `wordDocHandle` unset with an alert.
Full console sweep — same benign Chrome beforeunload-without-gesture line as prior phases from the
reloads between test groups, nothing new.

**Not yet done** (later phases): Open(.docx) establishing a live connection.

### Phase 5: Blank-document "Create New Report" generator (items 2.4.2.2-2.4.2.4)

*Shipped 2026-09-15.*

**Explicitly the exploratory piece of this revision** — the source spec itself flags it as
"try this as a blank document for now — may revert to a pre-loaded template later." Replaces
"Create New Report"'s previous template-fill (Phases 1/4) with a genuinely blank body: 14
content controls (every tag `fillWattsUpDocx` already knows — the 8 simple text fields, revdate,
intro, general notes, references, compliance, and the load-analysis tables), each measured by how
much real content it currently holds, sorted ascending (item 2.4.2.2.1 — least first), each its own
paragraph followed by an explicit blank-paragraph break (item 2.4.2.2.2), with a "‹tag› — no data"
placeholder standing in for anything currently empty (item 2.4.2.3).

**Design decision — "blank" reuses the template's *shell*, not a hand-built ZIP from scratch.**
Inspected the bundled template's actual `word/document.xml` (4 sections: cover-page portrait,
TOC/intro portrait, body portrait, and a final landscape section matching the load-tables' assumed
page width — confirmed by finding the exact `pgSz`/`pgMar` `buildTablesContent()`'s column-width
math already targets) rather than guessing. Hand-authoring a complete minimal `.docx` from raw
`[Content_Types].xml`/`_rels`/`docProps` string literals was considered and rejected — a single
malformed cross-reference in that raw XML could produce a file Word refuses to open at all, and
this environment has no way to open a real Word instance to catch such a mistake before it reached
the user. Instead: strip the template's body down to *only* its final section's `<w:sectPr>`
(confirmed by inspection to declare no header/footer reference of its own — with no earlier section
left for it to inherit one from once the rest of the body is gone, the result renders with no
header or footer at all) and inject the 14 generated controls in place of everything that used to
be there. Landscape was kept (rather than switching to portrait) specifically so the tables
control — already sized for that width — doesn't overflow a narrower page. `word/header2.xml` is
deliberately left unfilled in this path: with no section left that references it, filling it would
just write inert data nobody would ever see.

**Implementation**: `wuContentControlList(st)` builds the 14-entry list (reusing the *exact* same
building blocks `fillWattsUpDocx` itself uses — `buildBodyTextParas`, `buildGeneralNotesParas`,
`buildRefsParas`, `buildTablesContent`, and a revdate-paragraph builder now shared as
`wuRevDateParaXml` — so a generated control is byte-for-byte what a real sync would have written
anyway, empty ones aside). `fillBlankWattsUpDocx(zip,st)` assembles the new body from that list plus
the preserved final `sectPr`, then calls a new shared `writeWattsUpMetaParts(zip,st,found)` — the
embedded-JSON/`docProps` tail extracted out of `fillWattsUpDocx` so both functions write it
identically rather than duplicating it. `createNewWordReport()` now calls
`fillBlankWattsUpDocx` in place of `fillWattsUpDocx`; nothing else about it (Save-As picker,
establishing the connection) changed. `fillWattsUpDocx` itself, and everything that calls it
(Sync, Connect Existing, the legacy download-only fallback), is untouched — this phase only changes
what a *freshly created* report looks like.

**A control's generated markup remains fully syncable afterward** — each is a minimal
`<w:sdt><w:sdtPr><w:id/><w:alias/><w:tag w:val="...">…` matching exactly what `fillSdtText`/
`fillSdtBlock` (and `extractSdtText`, used on Load) already know how to find and replace, so a
"no data" placeholder is purely a first-generation cosmetic aid — the very next real Sync or Load
overwrites it through the ordinary, already-existing fill/extract logic with no special-casing.

Verified live (same localhost server setup): generated document is well-formed XML (parsed via
`DOMParser`, zero parser errors), exactly one `<w:sectPr>` (landscape, matching the tables' width
assumption), exactly 14 `<w:sdt>` controls each followed by a paragraph break. Seeded meta fields of
deliberately varying lengths (some left blank) and confirmed the generated order is ascending by
real content length with "no data" placeholders exactly on the fields left blank, ties preserving
original declaration order, and the tables control reliably sorting last (244 chars vs. the next
highest at 134 in the test data) without needing any special-casing to guarantee that. `customXml/
item1.xml` and `docProps/custom.xml` both correctly present and populated. Round-tripped the
generated document through a real `syncToWordDoc()` call after filling in some of the
previously-empty fields — confirmed the placeholders are correctly overwritten with real values,
and a field left genuinely still empty renders blank (not the placeholder text) exactly as a normal
sync already behaves, proving the placeholder truly is generation-only cosmetic, not a persistent
special case. Confirmed the legacy full-template path (`generateDocx()`, used by the download-only
fallback and untouched by this phase) still fills correctly post-refactor. Full console sweep, same
benign beforeunload line as prior phases.

**Known limitation, accepted**: the generated document's header/footer are absent rather than
matching the bundled template's cover-page branding — a direct consequence of choosing the
lower-risk "trim the shell" approach over hand-authoring page structure from scratch. Given the
user's own framing of this whole feature as something to try and possibly revisit, this is flagged
rather than engineered around further this round.

### Phase 6: Open(.docx) establishes a live connection (items 1.1.3.2, 2.2.1.2, 3.4.1.2)

*Shipped 2026-09-15. Final phase of Revision 68.*

Previously, picking a `.docx` via "Open" only ever imported a one-off snapshot of its embedded
data — connecting for future Sync/Load required separately using "Word Report" afterward, even
though you'd just picked the exact file you'd presumably want connected. `doOpenProject()` now
branches on `hasFileSystemAccess()`: supported browsers use `showOpenFilePicker` (with a combined
type filter accepting either `.json` or `.docx`, `WATTSUP_JSON_TYPE`/`WORD_DOCX_TYPE` together) in
place of the plain `<input type=file>`, since only a real `FileSystemFileHandle` from that API can
be kept around for a later write — a plain file input's `File` object can't. Unsupported browsers
(Firefox/Safari) fall straight through to the original plain-file-input, import-only behavior,
completely unchanged.

When the picked file is a `.docx`: requests `readwrite` permission and, if granted, establishes the
connection (`wordDocHandle`/`wordDocFileName`, indicator updated) *in addition to* importing it —
matching the spec's own framing of connecting as additive to opening, not a replacement for it. A
denied permission doesn't abort the open — reading never needed that permission in the first place
(the picker itself already grants read access on selection; `readwrite` only gates *writing* back
later) — it just means the file won't stay connected, noted with a brief alert, while the import
still proceeds normally. Cancelling the picker (`AbortError`) is silent, matching every other
picker-driven flow in this app. A picked `.json` file is imported exactly as before with no
connection concept at all — Watts-Up's "connection" is specifically a Word-document idea.

No new prompt was added here (unlike "Connect Existing…"'s immediate Sync/Load follow-up) —
opening a file already *is* the load action; the connection this phase adds is purely a
convenience for whatever Sync/Load happens next, not a second decision point.

This single function change automatically covers all three Open entry points from the spec (launch
dialog, disconnected toolbar, connected toolbar) since they already share `doOpenProject()` (Phases
1-3) — the launch dialog still sets its fresh, unpersisted baseline first and then triggers this;
the toolbar's gated wrapper still disconnects any existing connection upfront (Phase 3) before this
runs, so by the time a new `.docx` is picked here there's nothing stale left to conflict with a
freshly established one.

Verified live (same localhost server setup): the unsupported-browser fallback still triggers the
plain file input unchanged; picking a mocked `.docx` (built from a real generated report via
Phase 5's `createNewWordReport`, so `importDocx` had genuine content to parse) correctly
establishes the connection, requests `readwrite` permission, and imports the real embedded data;
a denied-permission mock still imports successfully while leaving the connection unset, with the
expected alert; a mocked `.json` handle imports without touching the connection; a mocked
`AbortError` (cancel) leaves state completely untouched; the full connected-toolbar path (existing
connection silently severed per Phase 3, new file picked, new connection established, data
imported) exercised end-to-end through the real button click; the launch dialog's "Open" choice
still sets its baseline and triggers the picker correctly. Full console sweep — same benign Chrome
beforeunload line as every prior phase, nothing new.

**Revision 68 (Launch, Connect, Save) is now complete — all 6 phases shipped and verified.**

## 69. Miscellaneous Clean-Up (Revision 68 real-world testing follow-up)

*Shipped 2026-09-20.*

Source: "Watts Up Revision 69 (+) – Miscellaneous clean up.txt" — a punch list from the user's own
live testing of Revision 68 in a real Chrome session (several of these could only surface that way;
this app's sandboxed test browser can't drive genuine File System Access gestures at all).

**1.1.1 — launch dialog's "New" left the app unusable if declined.** `doNewProject()`'s own confirm
("Start a new analysis? ...") could be declined, but `runLaunchDialog()` unconditionally returned
right after calling it regardless of outcome — declining left `state` never set at all, with the
launch dialog already closed. Fixed: `doNewProject()` now returns whether it actually went through;
`runLaunchDialog` loops back to the same dialog on a decline instead of abandoning the launch flow.
The toolbar's own "New" button ignores the return value (declining there is already fine — it just
leaves the current analysis as-is).

**1.2.1 / 2.1.1 — Open's native picker showed "Watts Up JSON" and "Word Document" as two separate
filter options** (defaulting to JSON, hiding .docx files until manually switched), instead of one
combined filter like the old plain `<input accept=".json,.docx">` picker. Root cause:
`showOpenFilePicker`'s `types` array had two separate descriptor objects (`WATTSUP_JSON_TYPE`,
`WORD_DOCX_TYPE`), each becoming its own dropdown entry. Fixed with a new `WATTSUP_OPEN_TYPE`
descriptor whose single `accept` map lists both extensions together, producing one combined filter
— confirmed the earlier-preferred behavior is achievable together with connect-on-open (the user's
own stated fallback condition), so nothing had to be given up.

**1.2.2 / 2.1.2 — opening or connecting to a Word document triggered an unexplained native
"Save changes to `<file>`?" panel.** This is Chrome's own permission prompt for
`handle.requestPermission({mode:'readwrite'})` — not anything this app renders — and both
`doOpenProject()`'s `.docx` branch and `connectExistingWordReport()` were calling it immediately
upon connecting, even though reading never needs that permission (a picker selection already
grants read access on its own; `readwrite` only gates writing back later). If the user's very next
action was "Load from Report" (a read), they'd still see a write-permission prompt for a write that
was never going to happen. Fixed by removing both eager calls and adding the request to
`syncToWordDoc()` itself, right before it actually attempts to write — the one place that
genuinely needs it, at the moment it's actually needed. This also explains the reported
"first time only, then not again for a different file" pattern: Chrome remembers a grant per file
per session, so it only prompts once per distinct file regardless of which code path asks — moving
the fix here doesn't need to reproduce that pattern to be correct.

**2.1.3 — intermittent "Failed to execute 'showOpenFilePicker' ... Must be handling a user
gesture."** This is a genuine Chrome transient-activation timing issue, not something reproducible
in this app's own sandboxed test browser (every File System Access flow here has always needed a
*mocked* picker function specifically because the real one refuses to run at all without a true
user gesture in automation — there is no way to manufacture the exact timing this bug depends on
from this environment). Reviewed every call site for unnecessary async hops between a click and the
native picker call: the toolbar Open/New/Exit paths call the picker synchronously after a blocking
native `confirm()` (the safest possible pattern); "Word Report"'s Create-New/Connect-Existing calls
the picker one microtask after our own custom choice dialog resolves (the standard, normally-safe
pattern for exactly this "confirm via custom dialog, then show a native picker" case). No further
structural change was identified beyond what 1.2.2 already removes — one fewer native permission
dialog in the Open flow is one fewer thing that can interact with activation timing, but this is a
reduction, not a guaranteed fix. Flagged plainly rather than claimed fixed; needs the user's own
live re-verification, and if it recurs, the exact button/sequence would help narrow it further.

**2.2.1 — "Create New Report" produced plain text, not actual content controls.** Real bug, found
by inspecting the OOXML schema for `<w:sdtPr>` against a genuine Word-authored one already in the
bundled template: `CT_SdtPr`'s children must appear in a specific order (confirmed directly:
`alias`, then `tag`, then `id`, for the template's own real controls). Phase 5's generator wrote
`id` first — well-formed XML, but schema-invalid — and Word's loader silently discarded the
malformed `<w:sdt>` wrapper on open while keeping the plain paragraph text inside it, exactly
matching what was reported. Fixed by reordering to `alias, tag, id`; nothing else about the
generated markup changed. This was a genuinely fixable, concrete bug — the fallback "build a
prepared template with the controls already in it instead" wasn't needed.

**2.3.1 — redundant "Exit Watts Up?" + native "Leave Site?".** Clicking the toolbar's Exit button
showed our own confirm, and then — since `attemptExitApp()` calls `window.close()`, which fires the
`beforeunload` listener even for a script-initiated close — the browser's own native "Leave Site?"
prompt right after, asking essentially the same question twice. Removed the custom confirm
entirely; the toolbar's Exit button now calls `attemptExitApp()` directly, exactly like the launch
dialog's Exit choice already did (which never had a redundant confirm in the first place).

**2.4.1 — the delayed "you can close this browser tab now" fallback fired even after Cancelling
"Leave Site?".** `attemptExitApp()`'s old fallback alert (added when the toolbar Exit button was
introduced, before "Leave Site?" was in the picture at all) couldn't tell "the user just declined
to leave" apart from "`window.close()` silently failed because this tab wasn't script-opened" — it
fired the same message either way, 300ms later, regardless of which had actually happened. Removed
entirely per the user's explicit ask: `attemptExitApp()` is now just `window.close()`, nothing
else. If it doesn't close (most tabs aren't script-opened), the user simply stays on the page with
no further message — they can see for themselves that the tab is still there.

Verified live (same `.claude/launch.json` "watts-up" localhost server as every prior File System
Access phase): New's decline now loops back to the launch dialog (state stays unset, dialog
re-shown) and accept still proceeds normally; the combined `WATTSUP_OPEN_TYPE` filter passed to
`showOpenFilePicker` as a single descriptor covering both extensions; `doOpenProject`'s `.docx`
branch connecting without ever calling `requestPermission`; `syncToWordDoc` calling
`requestPermission` and correctly aborting (denied, no write attempted) or proceeding (granted,
write happens) at exactly that point; `connectExistingWordReport` connecting without a permission
call, its Sync/Load follow-up still appearing; the regenerated blank document's first `<w:sdtPr>`
now reading `alias, tag, id` in that exact order; Exit showing no confirm at all and calling
`window.close()` directly, with no fallback alert even after waiting past the old 300ms timer.
Full console sweep, no errors.

**One item accepted as a known limitation of the sandboxed environment (2.1.3)**: cannot be
verified fixed from here — needs the user's own live retest.

## 70. Re-arrange Content and Update Content Controls

Source: "Watts Up Revision 70 (+) – Re-arrange tabs and update content controls.txt" — 7 top-level
items, phased as A (tabs/Document layout) through H (PCM-parallel Word content controls). One
judgment call resolved up front: item 5's new standalone "Settings" button (replacing the
dialog-opens-from-Print/Word-Report pattern) uses a single shared column-selection config for both
Print and Word export, rather than keeping `printCfg`/`wordCfg` independently switchable — the
user's own preference, simpler than a Print/Word picker in front of the dialog.

### Phase A: Tab reorder + Document tab restructuring (items 1, 2)

*Shipped 2026-09-20.*

**Tab order** (item 1.1/2.1): reordered from Document/Existing-Removed/Installed/Analysis to
**Analysis/Existing-Removed/Installed/Document** — a pure DOM-order change; `TAB_PANELS` and every
click handler reference elements by id, not position, so nothing else needed to change.

**Aircraft Information moved into the header** (item 2.2): the 6 fields (Make/Model/Designation/
Serial #/Flight Phase/Interval) move out of the Document tab entirely into a new
`header-aircraft-form`, placed in `#analysis-switch` (the bar holding the Active Project/PCM
buttons) via `margin-left:auto` so it sits at the bar's right edge — now visible on every tab, not
just Document. `#analysis-switch` gained `flex-wrap:wrap` so the row degrades gracefully on narrow
viewports (confirmed: wraps onto multiple lines at 412px, sits on one line at normal desktop
widths).

These fields live in `state.meta` directly (not per-analysis data, confirmed by reading
`installAnalysisView`/`freshState`), so they're correctly identical whether Active Project or PCM
is selected — verified live by switching analyses and confirming the header's Model field doesn't
change.

`DOC_IDENTITY_KEYS` (10 keys, one shared form) split into `DOC_IDENTITY_KEYS` (the 4 that stay in
`doc-identity-form`: documentNumber/revisionLevel/preparedBy/revisionDate) and
`HEADER_AIRCRAFT_KEYS` (the 6 that moved). `renderMeta()` now calls a shared
`renderIdentityFields(formId, keys)` for each form; the input-binding listener was factored into a
reusable `wireIdentityForm(formId)`, wired to both forms — same debounced name→`state.meta.<name>`
logic as before, just no longer duplicated.

**Hidden, not deleted** (item 2.3): Prepared by (just that one label+input inside
`doc-identity-form`), Revision Description, the whole General Notes section, and the whole Section
Text section (Introduction + Compliance Statement) — each wrapped in the existing `.hidden`
utility class. Underlying `state.meta` fields, ids, and all CRUD/render logic are completely
untouched — purely a visibility change, so re-showing any of these later (the user's own stated
possibility) is a one-line revert. References and Row Notes are unaffected, still visible.

Verified live: tab order; the header form's 6 fields present with correct names; typing into a
header field updates `state.meta` (debounced, persists); a direct `state.meta` mutation +
`renderAll()` correctly reflects back into the header field; the header stays visible and in sync
across Analysis/Existing-Removed tab switches; Aircraft Information section fully gone from the
Document tab's own markup; General Notes and Section Text confirmed actually hidden
(`display:none` on their wrapper, not just the title) while References/Row Notes/Document
Properties remain visible; Prepared by's label and the Revision Description block both hidden
within `doc-identity-form`; screenshot at a normal desktop width confirms the header row fits on
one line; a 412px-wide viewport confirms graceful wrapping instead of overflow. Clean console.

**Unrelated environment note, worth remembering**: mid-session, the project's `.claude/launch.json`
"watts-up" static-file-server setup became unresponsive (repeated connection timeouts, even to a
bare directory listing) in a way unrelated to any app code — traced to a stuck `python -m
http.server` process that `preview_stop`/`preview_start` alone didn't clear (each restart spun up
a new process without releasing the port cleanly). Fixed by `taskkill //F //IM python.exe` before
restarting. Phase A's live verification proceeded via the sandboxed `file://` preview instead,
which was sufficient here since none of this phase's checks needed real `localStorage`.

### Phase B: Inhibit 4 content controls, add wu-interval (items 3.1, 3.2.1)

*Shipped 2026-09-20.*

**Inhibited for new reports** (item 3.1): `wu-preparedby`, `wu-intro`, `wu-general-notes`,
`wu-compliance` are no longer generated by `wuContentControlList()` (Phase 5's blank-document
generator, driving "Create New Report") — 11 controls now instead of 14. Scoped exactly to "new
reports" as asked: `fillWattsUpDocx()` (used by Sync, Connect Existing, and the legacy download-
only fallback) is completely untouched — any existing document that already has one of these 4
controls (the old bundled template, or a user's own customized file) still gets it filled normally
on sync. The underlying `state.meta` fields aren't touched either; only whether a *freshly
generated* document includes a content control for them changed. `wu-approvedby` (also in the
spec's inhibit list) required no change — it was never in this generator to begin with; it's a
tag from the original template vocabulary (§17.3) that was never wired into the active fill list.

**New: `wu-interval`** (item 3.2.1): added to both `fillWattsUpDocx()` (so an existing document
that gains this control — most naturally a Phase-5-generated one — fills correctly on sync) and
`wuContentControlList()` (so newly generated documents include it). Reads `state.meta.interval`,
the field moved into the header in Phase A.

Verified live: a freshly generated document now has exactly 11 controls (confirmed by tag list),
none of the 4 inhibited ones present, `wu-interval` present and correctly filled ("Continuous");
the legacy full-template `generateDocx()` path still fills `wu-preparedby`/`wu-intro` exactly as
before (unchanged), correctly reports `wu-interval` as absent there (expected — the old template
predates this tag, non-fatally noted via the existing missing-tag mechanism, not a bug). Clean
console (aside from an unrelated `fetch('about:blank')` error from my own scratch test code, not
the app).

### Phase C: Print Report skips the settings dialog; General Notes removed from print (items 4.1, 4.2)

*Shipped 2026-09-20.*

**Print Report goes straight to print** (item 4.1): the toolbar button now calls
`buildPrintR10();window.print();` directly instead of `openPrintOpts('print')` — no dialog shown,
uses whatever's already saved in `printCfg` (lazily defaulted the same way it always was if never
touched). The settings dialog remains fully reachable — Phase D adds a standalone "Settings" button
for it, since this was its only trigger before.

**General Notes removed from the printed report** (item 4.2): `buildPrintR10()` no longer builds or
inserts a General Notes section (`gnSec`) — the now-unused CSS (`.rpt-gen-notes-sec` and its `ol`
rule) was removed too. References, Row Notes, and Warnings sections are unaffected. This only
touches the *print* report — the Word `wu-general-notes` content control (already inhibited from
new blank documents in Phase B, but still filled by `fillWattsUpDocx` for any existing document
that has one) is untouched by this change.

Verified live: clicking Print Report calls `window.print()` directly without ever opening
`openPrintOpts`/showing the dialog; the rendered `#print-region` HTML contains neither the General
Notes heading nor its text even with notes present in state; References still renders correctly
alongside it. Clean console.

### Phase D: Report Settings dialog rework (item 5)

*Shipped 2026-09-20.*

**`printCfg`/`wordCfg` merged into one `reportCfg`** — per the judgment call resolved before this
phase started, Print Report and Word Report's legacy download fallback now share a single column
selection instead of two independently configurable ones. Every reader (`renderPowerDistSummary`,
`renderLoadAnalysisDetail`, `renderLoadAnalysisDetailAlt`, `buildPrintR10`, `buildTablesContent`)
updated to the merged variable; `printOptsMode` is gone entirely — nothing left needs to know
which "mode" a settings session is for.

**Renamed and restructured** (items 5.1/5.2/5.3): dialog title is now the static "Report Settings"
(was mode-dependent "Print / Export Settings"/"Word Export Settings"). `openPrintOpts()` no longer
takes a mode argument. New standalone "Settings" toolbar button, positioned right before Exit —
the only way left to reach the dialog, since Print Report (Phase C) and Word Report's fallback
(this phase) both now act directly instead of opening it first. The dialog's own action button
("Print"/"Export Word") is gone, replaced with a plain "Done" that just calls `applyPrintOpts()`
and closes — no side effect. `doWordReportAction()`'s `!hasFileSystemAccess()` branch was updated
to match: it used to open the dialog (relying on that now-removed action button to eventually
trigger `generateDocx()`); it now calls `generateDocx()` directly, mirroring Print Report's own
direct-action pattern exactly. This wasn't explicit in the source spec's item 4 (which only named
Print Report) but follows necessarily from 5.3 — leaving the fallback opening a dialog whose action
button no longer exists would have made Word Report's fallback silently do nothing.

**Column select-all checkboxes** (items 5.4/5.4.1): a "Select All" row was added above each
existing row-group in both the AC (5 columns: A/VA/W/VAR/pf) and DC (2 columns: A/W) tables, using
the same `.po-chk` inline-checkbox pattern as every other row so they visually line up with the
columns below. New `wireColumnSelectAll(prefix, groups, cols)` wires each one: checking or
unchecking it sets every row-group's checkbox in that column to match. These are pure one-way
triggers, not a reflection of the individual boxes' own state — `openPrintOpts()` explicitly resets
all 7 to unchecked every time the dialog opens, and individual checkboxes remain fully independent
afterward (5.4.1), confirmed by manually toggling one against the grain of a subsequent select-all
action.

Verified live: dialog title "Report Settings", action button reads "Done"; both select-all table
rows present; checking a column's select-all correctly checks every row-group's checkbox in that
column and leaves the neighboring column untouched; unchecking it (even after one box was manually
set against it) correctly clears the whole column; "Done" applies the checked state into
`reportCfg` and closes with no print/export side effect; Print Report calls `window.print()`
directly with no dialog; Word Report's fallback (this sandboxed browser has no File System Access
API, so it always takes this branch) calls `generateDocx()` directly with no dialog either; the PDS/
LAD render functions still work correctly against the merged `reportCfg`; the new "Settings" button
sits immediately before "Exit" in the toolbar, exactly as asked. Screenshot confirms the select-all
row's checkboxes align well with the columns beneath it, set apart by a bottom border. Clean
console throughout.

### Phase E: File-picker default directory (item 6)

*Shipped 2026-09-20.*

Before Revision 68, file operations always opened the browser's plain download/upload dialog to
the Downloads folder by default. Switching to the File System Access API's own native pickers
(Revision 68) changed this as an unintended side effect — those pickers default to Documents
instead, with no memory of the last-used folder across separate calls.

New shared `WU_PICKER_OPTS = {id:'watts-up-files', startIn:'downloads'}`, spread into all 4 picker
calls (`doExport`'s Export JSON, `createNewWordReport`'s Create New Report, 
`connectExistingWordReport`'s Connect Existing, `doOpenProject`'s Open) via one `...WU_PICKER_OPTS`.
The shared `id` is a browser-native mechanism — Chrome remembers the last directory used under a
given id across picker calls (even across separate page loads, for the same origin), satisfying
"open to the last directory used." Deliberately the *same* id for all 4 operations (not a separate
id per operation type) since the ask was for one shared "wherever I was last working" memory, not
independent per-operation-type folders. `startIn:'downloads'` sets the correct default for the very
first use, before Chrome has anything remembered yet, restoring the pre-Revision-68 default.

Verified live (mocked pickers, since the real `startIn`/remembered-directory behavior is a Chrome-
internal mechanism this sandboxed environment can't observe directly): all 4 call sites pass
`id:'watts-up-files', startIn:'downloads'` through to their respective `showSaveFilePicker`/
`showOpenFilePicker` calls. Clean console.

### Phase F: General Notes import numbering bug (item 7)

*Shipped 2026-09-20.*

Root cause confirmed exactly as suspected: `buildGeneralNotesParas` numbers each note ("N. text")
when writing to Word, but `importDocx`'s general-notes extraction only ever stripped a leading
bullet character (`^[••]\s*`) — a real numeric "N. " prefix passed straight through into the
stored note text. The *next* export then numbered that already-numbered text again
("1. " + "1. The..." = "1. 1. The..."), compounding a little further every sync/reload cycle,
exactly matching the reported symptom.

Fixed with a `stripListPrefix` helper that repeats the strip (numeric prefix, then bullet
character) until nothing more comes off, rather than a single pass — this also repairs any
already-accumulated multi-layer corruption from before this fix existed, not just prevents new
corruption going forward.

**Confirmed JSON import/export is genuinely unaffected** (the user's own stated uncertainty):
`snapshotState()`/`doImport()` copy `generalNotes` objects verbatim — the numbering only ever
gets added at Word-export time by `buildGeneralNotesParas`, never written back into the stored
`text` field itself via the JSON path. Only the Word-import path needed a fix.

Verified live: seeded two notes, ran two full `generateDocx()` → `importDocx()` round-trips in
sequence — text came back exactly clean both times, no accumulation at all. Separately simulated
pre-existing corruption (a note already reading "1. 1. The quick brown fox.", three layers deep
after one more export cycle) and confirmed it fully repairs back to "The quick brown fox." on
import — proving the repeat-until-stable strip handles arbitrary pre-existing accumulation, not
just newly-introduced single-layer cases. Clean console.

### Phase G: New Word content controls for the Active Project (items 3.2.2-3.2.4)

*Shipped 2026-09-20.*

The largest piece of this revision so far: three genuinely new Word/OOXML report builders, since
Power Distribution Summary and both Load Analysis Detail layouts previously only existed as
on-screen HTML (Load Analysis Detail Vertical's own code comment said so explicitly: "Screen-only
for now, not wired into Print Report or Word export"). Each was built by reading the corresponding
on-screen renderer's full logic first, then reusing as much of the *existing* Word-table
infrastructure as legitimately fit, rather than inventing parallel logic wherever avoidable.

**`wu-pds` (Power Distribution Summary, item 3.2.2)**: new `buildPdsWordContent()`/
`buildPdsWordRows()`. Reuses `buildWordTblHeader`/`buildWordDataRow` — the exact per-cell logic the
Load Analysis Summary table (`wu-tables`) already uses, since PDS's value groups (Capacity/Net
Change/New Load/Reserve) are computed identically — only the row *selection* differs: a flat,
type-filtered list at real-tree depth (matching `renderPowerDistSummary`'s own on-screen logic
exactly, via `PDS_TYPES`/`PDS_GROUP_IDS`), not a full hierarchical traversal, and no Removed/
Installed banner rows (the on-screen report doesn't have them either). One deliberate, low-risk
simplification: reusing `buildWordDataRow` as-is means an always-blank Rating (CB/fuse) column
appears, since `PDS_TYPES` excludes Protection nodes entirely — harmless whitespace rather than
building a near-duplicate pair of functions just to drop one column.

**`wu-lad-horizontal` (Load Analysis Detail Horizontal, item 3.2.4 — the original column-oriented
layout, `lad-container`/`renderLoadAnalysisDetail`)**: new `buildLadHorizontalWordContent()`/
`buildLadWordBlock()`. One table per eligible node (has children, not a Load, not a conversion
input) showing that node + its immediate children — again reuses `buildWordDataRow`, with
`buildWordTblHeader` gaining a new optional `leftCellContentXml` parameter (default `''`, so the
two existing tables' calls are completely unaffected) to carry each block's breadcrumb path into
the header's left cell, mirroring the on-screen report's own `buildRptHeader(cols,hasAnnot,
leftCellContent)` convention exactly. New shared `pathForWord(n)` (a plain-text, de-HTML-escaped
port of the two on-screen renderers' identical local `pathFor` closures, hoisted to module level so
both new Word builders can share one implementation). Per-block Notes lists use one `annotator`
shared across every block in the whole report — matching the on-screen convention that note numbers
stay sequential across the report, not restarted per table — with each block showing only the
entries its own rows actually reference, sorted ascending.

**`wu-lad-vertical` (Load Analysis Detail Vertical, item 3.2.3 — the transposed "Analysis Detail –
Alternate" layout, `ladalt-container`/`renderLoadAnalysisDetailAlt`)**: the most novel piece — value
groups (Capacity/Existing Load/Net Change/New Load/Reserve) become *rows* instead of columns, with
one shared column per power unit rather than per group. No existing Word primitive assumes this
shape, so `buildLadVerticalWordContent()`/`buildLadAltWordBlock()` and its row-builders
(`ladAltWordSubjectRow`/`ladAltWordGroupRow`/`ladAltWordChildRow`) were built fresh, following the
on-screen renderer's logic line for line — reusing `rptTxt` (the shared value-formatting/negative-
parenthesizing helper already used by every other report) for every numeric cell, so formatting
stays identical everywhere.

**Real bug found and fixed during verification**: `fmtPfRpt(null)` returned `"0.00"` instead of
`null` — unlike its sibling `fmtRpt`, which explicitly guards `v===null||v===undefined` first,
`fmtPfRpt` only checked `isNaN(+v)`, and JavaScript's unary-plus coerces `null` to `0` (not `NaN`),
so a genuinely missing pf value silently rendered as "0.00". Every *existing* caller happened to
already check `val==null` itself before ever calling `fmtPfRpt`/`rptTxt` (both the on-screen
`valueCellsForGroup` and the existing `buildWordDataRow`), so the gap was latent until the new
`ladAltWordGroupRow`/`ladAltWordChildRow` called `rptTxt` directly the same way `fmtRpt`'s own
callers already safely can. Fixed at the root — `fmtPfRpt` now guards null/undefined first, matching
`fmtRpt` exactly — rather than adding a redundant explicit check at just the two new call sites,
since the gap could otherwise resurface for any future caller too. Caught by cross-checking the
Word output against the live on-screen render for identical seeded data, not by inspection alone.

Verified live (realistic seeded tree: Root → Generator → Bus → Circuit Breaker → 3 Loads
(existing/new/removed), a row note on the Bus, a commented reference on the Breaker, plus a
separate DC-side Bus → Load branch): all three builders produce well-formed XML (`DOMParser`, zero
errors) for both the AC-only and mixed AC+DC cases. Row-by-row, table-by-table comparison against
the *live on-screen renders* for the identical data — not just internal self-consistency — for all
three reports: PDS's 3 eligible rows (Root/Generator/Bus; Breaker and Loads correctly excluded);
LAD-Horizontal's 4 tables with correct breadcrumb paths, correct CB rating text, correct Removed/
Installed banners, and correct child-row routing (Load children use `loadValue`, non-Load children
use `_netChange`); LAD-Vertical's 4 tables with the same node coverage transposed into
Capacity/Existing Load/Net Change/New Load/Reserve rows, matching every value exactly (after the
`fmtPfRpt` fix). Annotation markers cross-checked too: the Bus's note and the Breaker's commented
reference both appear with stable, deduplicated numbers everywhere either node's row appears across
multiple tables, matching the shared-annotator-per-report convention exactly.

Full end-to-end wiring verified: a real `createNewWordReport()` call produces a 14-tag document
(11 from Phases 5-6 + these 3 new ones) with zero parse errors on the whole `document.xml`, correct
`<w:sdtPr>` element order (inherited automatically from the existing generator machinery); a
subsequent real `syncToWordDoc()` call against that same generated document correctly re-fills all
three new controls with fresh content. One real debugging pitfall from this session worth
remembering: an early test run appeared to show only 3-4 tables' worth of *duplicated* content
across "different" node subtrees — turned out to be stale application state (a second "New" click
landed on an already-resolved/settled choice dialog and silently no-op'd, so the second test tree's
nodes were added *on top of* the first's instead of replacing it) rather than a bug in the new code;
resolved by resetting state directly (`state=freshState();...`) instead of re-clicking a
possibly-stale dialog button.

### Phase H: PCM-parallel content controls (item 3.3) — Revision 70 complete

*Shipped 2026-09-20. Final phase of Revision 70.*

**Mechanism**: new `buildForAnalysis(id, builderFn)` temporarily points `state.currentAnalysis` at
a specific analysis, calls `builderFn()`, then restores whatever it was before — always inside a
`try/finally`. This works with **zero changes** to any of the five report builders
(`buildRefsParas`/`buildTablesContent`/`buildPdsWordContent`/`buildLadHorizontalWordContent`/
`buildLadVerticalWordContent`), because `state.nodes`/`state.rootIds` and
`state.meta.{references,rowNoteDefs,...}` are all live-view accessors (`installAnalysisView`) that
already resolve through `state.currentAnalysis` — redirecting that one property redirects every
read inside the builder automatically. This is the exact same technique this codebase already used
for cross-analysis work before `recalc()` started unconditionally computing both analyses every
time (so PCM's derived fields are always fresh regardless of which analysis is "current" — no
extra recalc needed inside the swap). Safe because the whole thing runs synchronously (no `await`
inside the swap), so nothing else can ever observe the temporarily-redirected value in between —
confirmed live: the on-screen UI (tree, active tab) was completely undisturbed by a full document
generation while Previous & Concurrent Modifications was the analysis on-screen.

`buildForPcm(tag, builderFn)` wraps this for the 5 new "-pcm" tags specifically, falling back to
the same `"<tag> — no data"` placeholder every other empty content control already uses when PCM
doesn't exist yet at all, rather than rendering a synthetic empty tree.

**A real correctness gap found while implementing this, fixed as part of this phase**: item 3.2's
own wording — "Create content controls for the following **from the active project analysis**" —
means `wu-tables`/`wu-pds`/`wu-lad-horizontal`/`wu-lad-vertical`/`wu-references` must always reflect
Active Project specifically, never whichever analysis the user happens to have open in the app.
Calling each builder bare (as Phase G's code, and `wu-tables`/`wu-references` since long before this
revision, both did) instead reflects *whatever's currently on-screen* — meaning syncing while
viewing Previous & Concurrent Modifications would have silently written PCM's numbers under
Active-Project-labeled Word sections. New `buildForActiveProject(builderFn)` (`buildForAnalysis`
pinned to `'ap'`) now wraps all 5 of these call sites in both `fillWattsUpDocx` and
`wuContentControlList`, so they're unconditionally forced to Active Project regardless of the
current UI state. `wu-general-notes`/`wu-intro`/`wu-compliance` were deliberately left as-is (still
implicitly "whichever analysis is active") — they're not part of the item 3.2/3.3 PCM-parallel set,
and General Notes specifically is already being phased out of active use (Phase B/Phase A), so
fixing their analysis-binding wasn't in scope for this phase.

**New tags**: `wu-references-pcm`, `wu-tables-pcm`, `wu-pds-pcm`, `wu-lad-horizontal-pcm`,
`wu-lad-vertical-pcm` — added to both `fillWattsUpDocx` (Sync/Connect Existing/legacy download) and
`wuContentControlList` (blank "Create New Report" generation), bringing the total content-control
count to 19.

Verified live: seeded genuinely distinguishable data in both analyses (Active Project's own bus
named "AP-BUS" with its own reference "AP-ORG"; a separate PCM bus "PCM-BUS" with its own reference
"PCM-ORG"), then deliberately left `state.currentAnalysis` pointed at `'pcm'` (simulating the exact
scenario the correctness fix targets — the user actively viewing PCM) before running the full
pipeline. Confirmed, both via direct builder calls and through a complete real
`createNewWordReport()` → `syncToWordDoc()` round-trip: `wu-tables`/`wu-references`/`wu-pds`/
`wu-lad-horizontal`/`wu-lad-vertical` contain *only* AP-BUS/AP-ORG content, never PCM's, in every
case; their "-pcm" counterparts contain *only* PCM-BUS/PCM-ORG content, never AP's; `state.
currentAnalysis` is correctly restored to `'pcm'` after every call (both in isolation and after the
full document round-trip); the on-screen UI (tree contents, active tab) was completely undisturbed
throughout; a fresh state with no PCM analysis correctly produces `"wu-tables-pcm — no data"`-style
placeholders for all 5 new controls instead of crashing. The generated/synced documents parsed with
zero errors and carried the expected 19 tags. Clean console.

**Revision 70 (Re-arrange Content and Update Content Controls) is now complete — all 8 phases (A
through H) shipped and verified.**

## 71. Word Document Formatting

Source: "Watts Up Revision 71 (+) – Word document formatting.txt" — 4 top-level items, all focused
on the Word output specifically (the source file's own title/framing). Confirmed with the user
upfront: only item 3.4.2 (Power Distribution Summary's Installed/Removed labels) has an explicit
on-screen counterpart; everything else in this revision is Word-only, including the label-size-
matching nuance in item 4.1 and the heading-style change in item 3.2 (a Word named-paragraph-style
concept with no on-screen equivalent).

### Phase A: Reference list indent (item 1)

*Shipped 2026-09-26.*

`buildRefsParas()`'s per-reference paragraph indent changed from `w:left="360" w:hanging="360"` to
`w:left="1080" w:hanging="360"` — shifts the whole reference list a half inch (720 twips) from the
page margin (the user's first offered option, over a tailorable "Reference List" Word style, which
would need restructuring how references are styled at the template level for comparatively little
benefit). The unchanged `hanging="360"` preserves the existing relationship between a reference's
number and its own wrapped text — the whole block moves right by exactly half an inch; the
numbered-hang formatting inside it is untouched.

Verified live: `buildRefsParas()` produces well-formed XML with the new indent value and none of the
old one, reference text/formatting (numbering, italic titles, revision/date) unaffected; a full
`createNewWordReport()` round-trip confirms `wu-references` carries the new indent in the actual
generated document. Clean console.

### Phase B: All tables — borders and pagination (item 2)

*Shipped 2026-09-26.*

**Borders** (items 2.1/2.2): `wxTableOpen`'s left/right table-edge borders changed from `none` to
`single` (matching the existing top/bottom rule weight and color exactly). `wxTc` gained a new
`bottomBdr` option (the table-level bottom border in `wxTableOpen` only ever reaches the table's
very last row, not the header specifically); `buildWordTblHeader`'s row 2 (the header's own last
row — description/rating/notes/sub-column cells) now sets it on every cell, drawing a solid rule
under the whole header. `buildLadAltWordHeader` (Load Analysis Detail Vertical's own separate
header builder, since it doesn't share `buildWordTblHeader` with the other three table shapes)
got the identical treatment.

**Keep with next** (item 2.3): every table-row paragraph across all four table types now sets
`keepNext` (already a supported `wxPar` option, just not applied at the row level before) —
`buildWordTblHeader`'s cells, `buildWordDataRow`'s cells (used by the Load Analysis Summary and
Power Distribution Summary tables), `buildWordSectionRows`'s Removed/Installed banner and spacer
rows, and both Load Analysis Detail builders' own banner rows, data rows, and header cells. Also
extended to each table's trailing "row notes" paragraphs (the numbered footnote lists) — both the
whole-document ones in `buildTablesContent`/`buildPdsWordContent` and the per-block ones in the two
Detail builders — matching item 2.3's "table rows *and row notes*" wording. The inter-table spacer
paragraphs (between the AC and DC tables, and between one Detail block and the next) were left
without `keepNext` deliberately — they sit *between* separate tables, not inside one, so keeping
them attached to whatever follows doesn't serve the "don't split a table across a page" goal.

**Also fixed while here, since it's the identical bug**: `buildWordSectionRows`'s Removed/Installed
labels (used by the Load Analysis Summary table) had the same fixed-6.5pt-regardless-of-context
issue items 3.4.1/4.1 describe for Power Distribution Summary/Detail Tables specifically — not
explicitly named in either item, but clearly the same underlying defect, so fixed here too for
consistency rather than left as the one remaining inconsistent spot: the label now uses
`Math.max(6.5, 8.5-depth*0.5)`, the exact same formula `buildWordDataRow` itself already uses for
the row it precedes.

Verified live: all four table builders (`buildTablesContent`/`buildPdsWordContent`/
`buildLadHorizontalWordContent`/`buildLadVerticalWordContent`) still produce well-formed XML; the
table shell's `<w:tblBorders>` shows `single` on all four edges; header cells confirmed carrying the
new bottom border; a broad, non-zero `keepNext` count throughout (150+ in the Load Analysis Summary
table alone, 250+ in Load Analysis Detail Vertical). Confirmed the Load Analysis Summary table's
Removed/Installed label size genuinely varies by depth, not coincidentally still fixed — a depth-4
label showed 6.5pt (identical to the old fixed value, since `Math.max` floors there) while a
shallower depth-1 label showed a distinctly larger 8pt, proving the formula is live rather than
accidentally still constant. A full `createNewWordReport()` round-trip produced a complete
document with zero parse errors. Clean console.

### Phase C: Power Distribution Summary specifics (item 3)

*Shipped 2026-09-26.*

**Rating column removed** (item 3.1): `buildWordTblHeader` and `buildWordDataRow` gained an
optional `hasRating` flag (default `true`, so the Load Analysis Summary table's own Rating column
is untouched); PDS now passes `hasRating:false` and omits `ratingW` from its own `wxTableOpen` grid
entirely — not just a zero-width column, the column doesn't exist at all. Its former width is
reclaimed into the value columns instead of sitting unused.

**Heading style** (items 3.2/3.2.1): PDS's own "115 VAC Summary"/"28 VDC Summary" heading changed
from `pStyle Heading8` to a plain paragraph with a bold, 11pt run — scoped to `buildPdsWordContent`'s
own `mkTbl` only. `buildTablesContent` (Load Analysis Summary, which happens to produce an
identically-worded heading) and both Detail table builders keep `Heading8` unchanged, per 3.2.1's
explicit carve-out.

**DC section restart** (item 3.3): new shared `pdsLocalDepthMap(ids)` computes depth restarted at 0
for each section's own top-level item(s), instead of real tree depth — a DC item whose nearest
qualifying PDS ancestor is a TRU (excluded from PDS's own filtered `dcIds`/`acIds`) now gets depth 0,
matching the AC root's own indentation. Since `buildWordDataRow` ties both indentation (`ind`) and
label text size (`sz`) to the same `depth` parameter, restarting the depth map fixes both at once —
confirmed live (see below) that a DC top-level item's Word row jumped from 7.0pt (its old real-depth-3
size) to 8.5pt (matching the AC root) purely from the depth-map change, no separate size-only fix
needed. `renderPowerDistSummary` gets the identical treatment on-screen — one restarted depth map per
section instead of one global map — for indentation there (the on-screen table has no depth-based
text sizing to restart in the first place, confirmed unchanged from before).

**Installed/Removed banners** (items 3.4/3.4.1/3.4.2): PDS had no banner logic at all before this
phase, in Word or on-screen. `buildPdsWordRows` gained the same per-parent-deduped banner pattern
`buildWordSectionRows` already uses (bold "Installed" / italic "Removed", shown once per parent, not
once per row), with label size following the same `Math.max(6.5, 8.5-depth*0.5)` formula as the row
it precedes — using the section's own restarted depth, so a banner at the DC section's own top level
matches the AC root's size too. Per 3.4.2's explicit note, the identical banner treatment (existence
*and* size-matching, not just existence) was added to `pdsRows()`'s on-screen rendering as well: a new
`.pds-lbl` CSS class overrides the existing `.rpt-lbl-removed`/`.rpt-lbl-added` classes' fixed
`.66rem` size to `.76rem` (`.summary-table`'s own body text size) scoped so it doesn't affect the
Load Analysis Summary table, which shares those same base classes and table shell but wasn't asked
for this treatment.

Verified live with a seeded tree (AC Root → AC Bus → TRU → DC Bus 1 [new] → DC Feeder 1 [removed] →
DC Bus 2): on-screen, DC Bus 1 rendered at 0px indentation (was 48px under the old global depth) with
an "Installed" banner directly above it also at 0px, and DC Feeder 1's "Removed" banner at 16px
(depth 1, restarted) rather than the old 32px; `buildPdsWordContent()` confirmed the same DC Bus 1 row
at `ind:0, sz:17` (8.5pt) and the "Removed" banner at `ind:200, sz:16` (8pt, italic), the "Installed"
banner at `ind:0, sz:17` (8.5pt, bold), and both PDS tables' `<w:tblGrid>` carrying exactly 9
`gridCol`s (1 description + 8 value columns, no rating, no notes since this tree has no row
notes/references) instead of 10. Cross-checked `buildTablesContent()` in the same session to confirm
zero regression: its own "115 VAC Summary" heading still carries `pStyle Heading8`, and its grid
still includes a Rating column. A full `createNewWordReport()`-equivalent round trip
(`fillWattsUpDocx` against the bundled template, all 15 content controls) produced a complete
`word/document.xml` with zero parse errors. Clean console.

### Phase D: Detail Tables (item 4)

*Shipped 2026-09-26.*

Items 4.1 (label size matching the following row) and 4.2 (bold, 8.5-9pt breadcrumb path) turned
out to already be implemented for both `buildLadWordBlock` (Load Analysis Detail Horizontal) and
`buildLadAltWordBlock` (Load Analysis Detail Vertical) as part of Phase B's broader "keep the whole
all-tables treatment consistent" pass — confirmed live rather than assumed, per the plan. Both
builders' `bannerRow` already computed the label's text size from the row it precedes (depth-based
for Horizontal, fixed 8.5/7.5 matching Vertical's own fixed subject/child row sizes) and both
already had the breadcrumb path at bold+italic+9pt.

**One real gap found and fixed while verifying**: both builders' `bannerRow` still hardcoded the
label's *indentation* to 200 twips regardless of which row it precedes — harmless for a child-level
banner (child rows are themselves indented 200 twips) but wrong for a subject-level "Installed"
banner (shown when the block's own subject node is New-status), which should sit at the subject
row's own zero indent, not 200. Not literally named by item 4.1's text (which only mentions text
size), but the same underlying defect Phase C fixed for Power Distribution Summary's banners, and
inconsistent with `buildWordSectionRows`'s own already-correct `ind:depth*200` banners — fixed here
too rather than left as the one remaining inconsistent spot. `buildLadWordBlock`'s `bannerRow` now
computes `ind:depth*200` from the same `depth` parameter already driving its text size;
`buildLadAltWordBlock`'s `bannerRow` gained an explicit `ind` parameter (default 200, matching every
existing child-level call site unchanged) with its one subject-level call site now passing `ind:0`.

Verified live with a seeded tree exercising both banner levels (Bus A → Bus B [existing, children:
Feeder 1 removed / Breaker 1 new] and Bus A → Bus C [new, child: Feeder 2 existing]): child-level
Installed/Removed banners in both builders confirmed at `ind:200`/depth-matched size (8.0pt
Horizontal, 7.5pt Vertical); the subject-level Installed banner (Bus C's own block) confirmed at
`ind:0` (was incorrectly 200 before this fix) and 8.5pt in both builders; the breadcrumb path ("Bus
A >") confirmed bold+italic+9pt (`sz:18`) in both. A full `fillWattsUpDocx`-against-the-bundled-
template round trip produced zero parse errors. Clean console.

Revision 71 is now complete — all 4 phases (A-D) shipped and verified.

## 72. Revision 72: More Word Document Formatting

Source: "Watts Up Revision 72 (+) – More Word document formatting.txt" — a follow-up round after
trying Revision 71 live. Three items: (1) the reference list's Revision 71 indent was itself the
user's own error (wanted a quarter inch, not a half); (2) an attempt to put the two Summary tables
(Load Analysis Summary, Power Distribution Summary) in a portrait section while keeping the two
Detail tables (Load Analysis Detail Horizontal/Vertical) in landscape wasn't working — both kept
rendering landscape; (3) long Summary tables still break awkwardly across pages, with a suggested
fix (split by highest-order sibling) that explicitly names Word as the priority, on-screen as
optional/lower-priority "depends on the difficulty and effects."

Investigated item 2 before touching any code: `fillWattsUpDocx` (the sync-into-existing-document
path) does pure per-content-control text replacement (`fillSdtBlock`) and never touches section
breaks or page setup at all — which page orientation a content control lands on is determined
entirely by how the user has structured sections in the Word document itself; the generator has no
way to detect or control that. So the literal "both come in as landscape" symptom is a document
section-setup issue outside this code's reach. What the code *can* fix is the reason manual column
re-adjustment was ever needed: every table builder computed column widths as fixed absolute
measurements sized for the landscape page specifically. Converting to percentage-based widths
answers the "can tables adapt to whichever margin/orientation they land on" question directly, and
was confirmed with the user (recommended: all 4 table types, not just the 2 Summary ones) before
implementing. Item 3's on-screen scope was also confirmed after explaining the concrete effects
(repeated sticky headers per split, visible gaps where there weren't any, no actual pagination bug
existing on-screen to justify it) — Word-only, with the added requirement that row notes move from
one combined list at the report's end to a local list attached to each split table.

### Phase A: Reference list indent correction (item 1)

*Shipped 2026-09-26.*

`buildRefsParas()`'s indent corrected from `w:left="1080"` (0.75", i.e. the original 0.25" plus
Revision 71's half-inch shift) to `w:left="720"` (0.5", i.e. the original 0.25" plus a quarter-inch
shift) — `hanging="360"` unchanged throughout, preserving the same number-to-wrapped-text
relationship established in Revision 71, just with the whole block's rightward shift halved.

### Phase B: Percentage-based table widths (item 2.1)

*Shipped 2026-09-26.*

All 4 Word table builders (`buildTablesContent`, `buildPdsWordContent`,
`buildLadHorizontalWordContent`, `buildLadVerticalWordContent`) converted from fixed absolute-dxa
column widths (sized for the landscape page specifically, via a `TOTAL_W=13392` reference) to
Word's percentage-of-table unit: `wxTableOpen` now declares `<w:tblW w:type="pct" w:w="5000"/>`
(100% of whatever the containing section actually provides) instead of `type="auto" w="0"`, and
`wxTc` emits `<w:tcW w:type="pct">` instead of `type="dxa"`. A new shared `pctW(dxa,totalDxa)`
helper converts each builder's existing dxa math (kept unchanged, including
`computeColWidths`'s per-column legibility-minimum check, which needs a real physical measurement
to stay meaningful) into the 0-5000 percentage range at the point each builder finishes computing
its own widths — every column-consuming function below that point (`buildWordDataRow`,
`buildWordTblHeader`, banner rows, etc.) is unit-agnostic and needed no changes at all. `<w:tblGrid>`
column hints keep using whatever numbers are threaded through (now the same percentage-scaled
values, rather than realistic twip measurements) — a deliberate simplification, since Word renders
from each cell's own `tcW` percentage when `tblW` is percentage-based regardless of `tblGrid`'s own
values, and this project has no legacy-reader compatibility requirement beyond real Word.

Net effect: every table now stretches to fill 100% of whatever page width its content control
actually lands on — portrait or landscape — with its columns keeping their existing relative
proportions, instead of assuming the landscape width it used to be sized for. This directly answers
item 2.1's question (yes, adaptive-width tables are possible) and makes item 2.2's landscape-
everywhere fallback unnecessary; setting up the actual portrait/landscape sections in the document
remains entirely the user's own task in Word, since the generator never touches section structure.

Verified live: all 4 builders confirmed well-formed with `<w:tblW w:type="pct" w:w="5000"/>` present
and zero remaining `dxa`-type `tcW` cells; per-row percentage sums checked across all 4 builders,
each landing within ±10 of 5000 (±0.2%, ordinary rounding slop, well within Word's tolerance); a
full `fillWattsUpDocx`-against-the-bundled-template round trip produced zero parse errors with 143
percentage-type width declarations present. Clean console.

### Phase C: Split long Summary tables by highest-order sibling (item 3)

*Shipped 2026-09-26.*

Word-only, per the confirmed scope (on-screen `renderTable`/`renderPowerDistSummary` untouched —
still one continuous table per AC/DC section). New shared `splitSectionGroups(secRoots,childrenOf)`:
if a section has multiple "section-root" ids (either a genuine multi-root tree, or — for a DC
section — its own topmost items past a conversion boundary, which aren't real tree roots but are
still each other's highest-order siblings), each root's own subtree becomes its own group; if there's
exactly one section-root, *its own children* become the split points instead, with the lone root
folding into the first child's group — matching the source spec's own worked example exactly (a
single "Aircraft Total" root with 4 bus children becomes 4 tables: the first carrying the root +
first bus + its descendants, the rest one bus each).

Replaces the old `buildWordSectionRows`/`buildWordRptTable` pair (Load Analysis Summary) with
`buildWordSectionTables`, and the old `buildPdsWordRows` (Power Distribution Summary) with
`buildPdsWordTables` — each now builds one complete `<w:tbl>...</w:tbl>` per split group instead of
one continuous table wrapped once by the caller, with a fresh banner-dedup state per group (matching
how separate tables would naturally reset these visually anyway) — real node depth is preserved
exactly as it was in the unsplit version (not restarted per group), so a sibling shown in its own
table still displays at the same indentation/text size it always did, rather than looking visually
promoted to root level. PDS's version reuses its already-restarted `pdsLocalDepthMap` values
directly (a PDS "section root" is simply any id whose own depth value is already 0) instead of
recomputing a separate root-detection pass.

**Row notes now travel with their table** (added requirement, confirmed with the user): each split
group collects its own local notes list by re-invoking the shared `annotator` per row (dedup-safe —
calling `.annotate()` again on an already-seen note/reference returns the same number without
creating a duplicate list entry) and renders it directly after that group's own `</w:tbl>`, instead
of the whole report collecting one combined list at the very end. The annotator instance is still
shared across every group in a section, so footnote numbers stay sequential across the whole report
even though they're now displayed piecemeal — the same convention the two Load Analysis Detail
builders already use for their own per-block notes.

Verified live with a seeded tree matching the source spec's own example almost exactly (a "Total
Aircraft Load" root with 4 AC bus children — one removed-child-with-a-note, one with a nested TRU
carrying a DC output bus, one New-status, one with another TRU/DC-bus carrying its own note — plus a
second TRU→DC-bus chain to exercise DC's own multi-root case): both Load Analysis Summary and Power
Distribution Summary produced 6 tables (4 AC groups matching the fold-first-child pattern exactly,
including the New-status bus correctly sorting last per the app's own existing sibling-ordering
convention; 2 DC groups, one per TRU-boundary local root, correctly NOT folded together since there
were 2 of them) — confirmed by checking exactly which nodes' text appeared in each table.
Cross-checked the depth-preservation claim directly: a TRU nested 2 levels deep within its own now-
separate table still rendered at `ind:400`/`sz:15` (7.5pt), matching its real, pre-split tree depth
exactly. Confirmed row notes land ONLY in the specific table whose own row referenced them (note "1"
in the first table, note "2" in the last table, every other table correctly showing no notes
paragraph at all), with sequential numbering preserved across the whole section rather than
restarting per table. Confirmed the on-screen Load Analysis Summary/Power Distribution Summary views
are completely unchanged (still exactly 2 tables total, one per AC/DC section, matching the
Word-only scope). A full `fillWattsUpDocx`-against-the-bundled-template round trip produced zero
parse errors (the bundled template predates several newer content control tags — `wu-pds`/
`wu-lad-horizontal`/`wu-lad-vertical`/`wu-interval`/every `-pcm` tag aren't present in it at all, so
this round trip only exercises `wu-tables` among the table-producing controls; PDS and both Detail
builders were verified directly via their own standalone output instead, as in every phase before
this one). Clean console.

Revision 72 is now complete — all 3 phases (A-C) shipped and verified.

## 72F. Revision 72 Follow-Up: Column Width Safety + reportCfg Persistence

*Shipped 2026-09-26.*

Two items raised after trying Revision 72's percentage-width tables live: (1) with the program's
default report column settings selected, the rightmost "Reserve" column was squeezing its header
label and larger numeric values onto two lines; (2) report column-selection settings (`reportCfg`)
should travel with the saved project (JSON file or the Word file's embedded data) instead of
resetting to defaults on every load.

**Column width safety.** Root-caused as two compounding issues, both in the shared width-computation
math the percentage-width conversion (§72 Phase B) sits on top of:

1. `computeColWidths`'s minimum-width enforcement only ever considered a group's own HEADER LABEL
   text (e.g., "Reserve," 7 characters) — it never accounted for how wide the NUMBER VALUES a
   column actually holds could get (a large signed total like "(45,000)" is comparably wide, and the
   original check had no equivalent for it at all). Fixed with a new `colMins(groups,cols,pt)`: each
   column's minimum is now whichever is larger of the header-word check (unchanged) or a worst-case
   value-width estimate (~7 characters for a regular numeric column, ~4 for a power-factor one, e.g.
   "0.85").
2. The percentage conversion's reference width (`pctW`'s `totalDxa`) was still the *landscape* page
   width (13392) even after §72 Phase B made tables percentage-based — a column's minimum, computed
   and converted against that generous reference, could still render below its own minimum once
   placed on a narrower (portrait) page, since the same percentage share is a smaller absolute width
   there. Changed to a portrait-sized reference (9360 — Letter portrait, 12240 wide, assuming
   standard 1" margins, since this document's actual portrait margins aren't known from here) in the
   three builders that compute column widths this way (`buildTablesContent`, `buildPdsWordContent`,
   `buildLadHorizontalWordContent`), so a column's guaranteed minimum holds even on the narrowest
   page it might land on; the same share simply renders wider on landscape, which is harmless.

A third, deeper issue surfaced while verifying the first two: the *previous* per-column formula
(`Math.max(naive, minimum)` per column independently) let minimum-enforced columns grab extra space
without any other column's share shrinking to compensate, so a wide column selection's widths could
collectively sum to well over the table's own declared 100% — depending on how Word happens to
handle an over-100% table (unverified behavior this project has no way to test directly, only
structural/XML validity). Replaced with `redistribute(mins,avail)`: every column gets at least its
own minimum, whatever's left over is split evenly across all of them, and if the minimums alone
already exceed `avail`, every column is shrunk proportionally so the set still sums to exactly
`avail` — guaranteed, rather than assumed. Layered underneath that, `layoutReportWidths(...)` also
lets the **description column** shrink (down to a 1800-twip floor, still comfortably wide for a
typical description) to make room for value columns under pressure, rather than making numeric
columns absorb a shortfall around an unyielding description width — matching the app's own existing,
accepted tradeoff that a description may wrap onto multiple lines, while a header or number must not.
`ladAltWordColWidths` (Load Analysis Detail Vertical, not directly reported but the same underlying
gap) got an analogous minimum floor for its own shared value column.

**Known remaining limit, by design, not a bug**: with the *full default* AC column set (14 value
columns) selected, the description column already at its floor still can't free up enough room for
every column to reach its own full ideal minimum on a portrait page — verified directly (a seeded
50,000 VA-scale tree): the Reserve column improved from roughly 428 to about 502 twips of actual
portrait width through this fix, but that's still short of the ~659-twip ideal for a 7-character
value. There simply isn't enough physical page width for 14 meaningfully-sized columns plus a
readable description on a portrait page — no width formula changes that. With a more modest column
selection (verified with a 4-column case: Capacity/Net Change/Reserve), Reserve comfortably exceeds
its minimum (about 1423 twips) with no tightness at all. Reducing the columns shown via Report
Settings remains the practical answer for a wide column selection specifically on a portrait page.

Verified live: all 4 Word table builders (`buildTablesContent`/`buildPdsWordContent`/
`buildLadHorizontalWordContent`/`buildLadVerticalWordContent`) still produce well-formed XML;
confirmed the 14-column default AC set's per-column gridCol/tcW values now sum to almost exactly
5000 (within ordinary rounding) instead of overshooting it by 30%+ as an intermediate version of
this fix did before the redistribute/description-shrink logic was added; confirmed the 4-column
modest case is unaffected (no shrinking needed, Reserve already comfortably wide). A full
`fillWattsUpDocx`-against-the-bundled-template round trip produced zero parse errors. Clean console.

**reportCfg persistence.** `reportCfg` was a standalone module-level variable (`let reportCfg=null`),
entirely outside `state` — never included in the JSON export (`snapshotState`/`doExport`), never
restored by JSON import (`doImport`), and never written into or read back from the Word file's
embedded project data (`writeWattsUpMetaParts`/`importDocx`), so it silently reset to
`defaultPrintCfg()` on every fresh load regardless of what the user had last selected.

Added explicitly at every save/load site rather than folding `reportCfg` onto `state` itself (which
would have required touching every one of its ~14 scattered read/write call sites for no real
benefit): `snapshotState()` now includes `reportCfg` as a top-level sibling of `meta`/`analyses`/etc.
(covers both `doExport()`'s JSON file save and `persist()`'s localStorage autosave in one change);
`writeWattsUpMetaParts` spreads `reportCfg` alongside the real `state` object before stringifying,
without mutating `state` itself, so it round-trips through the Word file's embedded JSON exactly
like every other field already does. On the read side: `doImport`, `importDocx`, and the launch
dialog's "resume" branch each now do `reportCfg = parsed.reportCfg || defaultPrintCfg()` right after
assigning the new `state` — falling back to defaults exactly when the field is missing, per the
"if that data is missing on load, set to the defaults" request, with no special-casing needed since
this is a brand new field with no legacy partial-format history to reconcile. `doNewProject()` and
the launch dialog's "open" fallback baseline both now also reset `reportCfg=null` alongside their
existing `collapsed=new Set()` reset, so starting fresh doesn't inherit whatever was last selected
in a previous project.

Verified live: a distinctive, non-default `reportCfg` (Reserve group's active keys changed,
`convInNcOnly` flipped) round-tripped byte-for-byte through both `snapshotState()`→`JSON.parse` and
`writeWattsUpMetaParts()`→`importDocx`'s own extraction logic; confirmed a `reportCfg`-free object
(simulating a pre-existing save from before this feature) correctly falls back to
`defaultPrintCfg()` instead of throwing or leaving it `undefined`. A full `fillWattsUpDocx` round
trip produced zero parse errors. Clean console.

Requirements doc: new §72F section (this one). **Committed, not pushed.**

**Follow-up (2), same day**: the percentage-width fix above was tried live and confirmed acceptable
as-is, including the known portrait/14-column limit — the user's own stated position is that if a
table genuinely doesn't fit a portrait page, reformatting that section to landscape is their own
call to make, not something the generator needs to solve for. Separately, the Rating (CB/fuse
amperage) column on the two Detail reports (`buildLadHorizontalWordContent`,
`ladAltWordColWidths`/Load Analysis Detail Vertical) was noticeably wider than needed — the cell
only ever holds a parenthesized amperage like "(999 A)" (7 characters including the parens) plus a
little padding. Narrowed both to match their own report's Notes column width exactly (the user's own
suggestion, confirmed sufficient by them in the live rendered document): LAD-Horizontal's
`RATING_W` changed from a fixed 800 to `NOTES_W` (600) directly; LAD-Vertical's `cbW` changed from
`TOTAL_W*0.08` to `TOTAL_W*0.04`, the same fraction its own `notesW` already uses when notes are
present (not written as a direct reference to `notesW`, since that value is conditionally 0 when a
report has no notes at all, while the Rating cell always renders). Deliberately scoped to the two
Detail reports only, per the user's own wording — Load Analysis Summary's identically-named
`RATING_W=800` constant is untouched, so its Rating column keeps its original width.

Verified live: both Detail builders still produce well-formed XML; confirmed Load Analysis Summary's
own Rating column width is unchanged (still 427 in its own pct terms) while LAD-Horizontal's dropped
from 427 to 321 (now matching its own Notes column) and LAD-Vertical's `cbW` dropped from 400 to 200
(now matching its own `notesW`). A full `fillWattsUpDocx` round trip produced zero parse errors.
Clean console.

## 73. Header/Footer Content Control Sync Fix

*Shipped 2026-09-27.*

User reported: content controls added to a Word document's header were not being detected or
updated by Sync. Root cause traced directly in `fillWattsUpDocx`: it only ever scanned
`word/document.xml` (the body) for the full set of Watts-Up tags, and `word/header2.xml`
specifically — hardcoded by name, matching only the bundled template's own header — for a small,
hardcoded 5-tag subset (`wu-docnumber`/`wu-revision`/`wu-make`/`wu-model`/`wu-serial`). A content
control the user added to a *different* header/footer part, or using *any other* tag (e.g.
`wu-interval`, `wu-flightphase`, or even a body-sized block like `wu-references`), was silently never
touched at all.

Extracted the full fill sequence (every tag, both plain-text and block replacement) into a new
`fillWattsUpXmlPart(xml,st,hitCounts)`, now run against the body *and* every `word/header*.xml`/
`word/footer*.xml` part the document actually has (`Object.keys(zip.files)` scanned by name pattern,
not a hardcoded filename) — a content control in any header or footer, using any of the known tags,
is now filled exactly like the body is. Absent header/footer parts are normal (most documents don't
need one) and are never reported as missing.

This required also reworking how a tag gets reported as "missing" in the post-sync summary: the old
per-call logic (`fillSdtText`/`fillSdtBlock` immediately deciding "not found in *this* XML string"
meant "missing") would have wrongly flagged every tag that lives only in a header, not the body, as
missing on every sync — the exact opposite of the fix's own goal. Changed the last parameter of both
functions from an immediate missing-list push to a cumulative tag→hit-count map (`hitCounts`),
shared across every part a sync pass touches; `fillWattsUpDocx` now makes the actual missing/present
call once, after the body and every header/footer part have all had a chance to contribute a hit.

Verified live against the bundled template: fabricated an extra `word/header3.xml` part (not part of
the real template) containing a `wu-interval` content control in proper CT_SdtPr child order, ran a
full sync, and confirmed it was correctly filled with a distinctive test value — proving a control
in an arbitrary header part, not just `header2.xml`, is now reached. Cross-checked the "missing"
aggregation both ways: with the fabricated header present, `wu-interval` correctly does *not* appear
in the missing list (a genuine hit, just not in the body); with it absent (a fresh template load),
`wu-interval` correctly *does* appear (this bundled template genuinely lacks it anywhere), confirming
the aggregation change didn't mask real gaps while fixing the false-positive ones. Both
`word/document.xml` and `word/header2.xml` remained well-formed after the fill. Clean console.

## 74. Three-Phase AC Support

Designed 2026-09-30 through 2026-10-05 in a structured design interview (every branch of the design
tree was walked and confirmed before any code was written). This section is the agreed design;
implementation proceeds in phases A-D, with the status of each recorded below.

### 74.1 Agreed design

**Problem.** Today a three-phase system can only be modeled as three unrelated single-phase
branches that happen to converge at a TRU. The pain point is the output reports and the logical
association between the phases of one real item (Revision 57's multi-phase TRU input is the only
phase-aware mechanism).

**Model.** An AC item can be split into *phase-mates*: separate nodes tied together by a shared
group, each carrying a phase label (default A, B, C). Below the split the tree stays sorted by
phase: at the **origin** the phase-mates are true siblings under one *unsplit* parent
(Generator → Bus 1 (A), Bus 1 (B), Bus 1 (C)); deeper, each phase-mate sits under the matching
phase-mate of its parent (Bus 1 (A) → Feeder 1 (A), Bus 1 (B) → Feeder 1 (B), ...), so each phase is
its own branch and deeper phase-mates are tied together by the group link plus the rule that their
parents are *distinct* phase-mates of one parent group. The unsplit items above the split (Total
Aircraft Load, generators) carry no label and sum the phase branches.

**No calculation-engine change.** Each phase-mate's Net Change is simply its own phase branch's
load; the unsplit parent above the split sums all of them (via the existing W/VAR roll-up).
Amps at an unsplit aggregate stay `VA ÷ node voltage` (the sum of the phase currents); aircraft AC
generators are normally rated in total VA, and a per-phase rating can be modeled with an ordinary
Bus acting as a "pseudo-bus" under the generator that divides the capacity by phase.

**Which nodes carry a label.** Any AC node inside a split branch, including a lone single-phase
breaker on phase B. Nodes outside a split branch (including the unsplit aggregates above it) carry
none, and the label is suppressed in display. Labels are AC-only: DC nodes and conversion outputs
never carry one. New items (grids, Add Item(s), +Child) inherit the parent's label the way they
inherit voltage and AC/DC.

**Enabling a split.** Nothing is split by default. A split begins only when the user turns on a
"Multi-phase" option on an eligible node (Edit Item): that node becomes the origin with the first
label (A) and its existing subtree is relabeled A. Eligible: any AC node that is not top-level,
not a Load, not a conversion type, and not already inside a split branch (so Total Aircraft Load,
and any parentless node of any type, can't be split in the first pass; Generators/Alternators can).
Items are always *created* single-phase through the grids/Add dialog; phase-mates are added
afterward through Edit Item, much like a TRU's additional inputs. Up to three phase-mates.

**Adding phase-mates.** At the origin: the existing item takes the first label, new phase-mates get
the next unused labels and share the same unsplit parent. Deeper: the new phase-mate's parent is
chosen from the *unused* phase-mates of the primary's parent group and its label follows that
parent. New phase-mates start as a single node (descendants are not cloned).

**Labels.** Default A, B, C; editable only at the origin (Edit dialog tab, or the Ø cell in the
grids for origin rows); descendants inherit; renaming cascades down that phase's branch. Up to 8
characters (e.g. `A - N`), unique within the group, any printable text. Display name =
description + ` (Ø` + label + `)` + ` [ref des]` everywhere a description appears (tree, grids,
reports, dialogs, warnings), e.g. `Bus 1 (ØA)`.

**Primary and synced fields.** The phase-mate with the lowest position in the group is the
*primary* (initially the item the split was started from; if it is deleted the next one is
promoted automatically). The primary owns these fields and the others mirror them: type,
description, ref des, status, and capacity (non-loads; capacity is per-phase and identical across
phases); voltage/AC-DC come from the parent. Independent per phase-mate: Existing Load, load
values, Net Change override, row notes and references.

**Edit dialog (Phase B).** Opening Edit on any phase-mate edits the whole group: shared fields once
(editable from any tab), plus a tab strip styled like the TRU's Input/Output toggle, labeled with
the phase labels, that switches the per-phase fields (label, Existing Load, Net Change Override or
Load Value, Notes & References). TRU-style draft: Save commits every tab, Cancel discards. A
"+ Phase" button adds a phase-mate. Removing a phase-mate is only through Delete. In the grids,
non-primary rows show the synced cells read-only; origin rows' labels are editable in a new Ø column
(shown only when the analysis contains a labeled node). Origin phase-mates stay adjacent in label
order; the up/down arrows move them as a block.

**Group operations (Phase C).**
- *Move:* multi-member groups keep their labels in every move; they attach by label to a labeled
  parent group (every label must exist there; nothing is created or relabeled) or all to one
  unsplit parent. Under a labeled parent a group becomes subservient (its labels follow the new
  branch's origin); a deeper group moved under an unsplit parent becomes an origin. A lone item
  takes on its destination: the label of the parent phase-mate it lands under, or unlabeled under
  an unsplit parent, its subtree following. A multi-member Load group can't move under an unsplit
  parent (loads can't be origins). Top-level destinations are not allowed for groups.
- *Duplicate:* for an item with phase-mates, scope choice *this phase only* (a new lone phase-mate
  beside it) or *all phases* (each copy under its own parent phase-mate, new shared group), crossed
  with the existing Item only / Entire branch. Relocate afterwards with Move.
- *Delete:* *this phase only* or *all phases*, each with its descendants (a phase-B subtree never
  survives its phase-B parent), counts shown in the confirmation. Deleting the primary promotes the
  next phase-mate; a group may shrink to any subset of its parent's phases. Existing refusals
  (shared items, TRU group cascade) are unchanged.

**Deferred, with interim behavior.**
- *Sharing with the other analysis (Phase D):* mutual exclusion for this pass — an item inside a
  split branch can't be shared, and a split can't be enabled on a node whose subtree contains a
  shared item. Later: whole-group sharing, controlled from the primary, as TRUs do.
  **Superseded 2026-10-11 by §76 (whole-group sharing), which removed this restriction.**
- *TRU / conversion:* a conversion input under a labeled bus inherits that bus's label; the TRU
  group logic is untouched and the inputs aren't linked as phase-mates; DC outputs carry no label;
  AC outputs of conversions start unlabeled and can't be split yet. Later: TRU inputs become
  phase-mates of one split node.
- *Reports:* unchanged apart from the display-name suffix. *Phase-imbalance warning:* deferred
  (only meaningful at the generator/highest split level; a standard spec needs to be looked up).
- *Persistence:* JSON and the Word-embedded data carry the new fields automatically; older files
  load fully unsplit. A file whose phase data breaks the structural rules above fails import with a
  clear message; harmless drift in a synced field is quietly re-synced from the primary on import.

### 74.2 Implementation status

**Phase A (shipped 2026-10-05): model, inheritance, display names, validation.** No UI yet creates
phase-mates (that is Phase B), so this phase is verified through direct data manipulation.
- *Model:* new node fields `phase` (label or null), `phaseGroupId`, `phaseSeq` (lowest = primary).
  The "origin" and "primary" are derived (`isPhaseOrigin`, `phasePrimary`), never stored, so they
  can't go stale; this stands in for the "multi-phase" boolean discussed in the design — a node is
  a split origin exactly when it has a label and its parent has none.
- *Inheritance:* every parent link in the app goes through `attachChild`, so the rule lives there:
  under a labeled parent an AC non-conversion-output node takes the parent's label (cascading down
  its subtree); DC nodes and conversion outputs are cleared; top-level nodes are cleared. Moving a
  node through Edit (and a TRU input through the TRU editor) to an unlabeled parent clears the
  moved branch (`phaseAfterReparent`). Under an unlabeled parent an existing label is left alone, so
  a duplicate beside its original stays a valid (lone) origin.
- *Helpers:* `dispName`/`phaseSuffix` (display name), `setPhaseLabel` (validated rename with
  cascade), `phaseGroupMembers`, `syncPhaseGroup`/`syncAllPhaseGroups` (mirror the primary's synced
  fields), `phaseViolations` (structural rules, used by `validateImport`).
- *Duplicates:* copies (`cloneNodeShallow`, `duplicateBranch`) get a fresh group of one, so a copy
  is never a second member of the original's group; interim behavior equals "this phase only".
- *Display:* the display name is applied in the tree, the Load Analysis Summary and Power
  Distribution Summary tables, both Load Analysis Detail layouts and their breadcrumbs, Print, all
  four Word builders, the parent/sibling selectors, the grid filter and read-only description
  cells, and the warning/confirmation messages.
- *Persistence:* `migrateLegacy` backfills the new fields on older files; `validateImport` now
  rejects a structurally invalid phase tree.

Verified live: (1) a regression fingerprint — an unlabeled seeded tree (generator, buses, breaker,
new/removed loads, a sub-bus, a TRU with a DC bus and load, a row note) was built in both the
committed version and the new one and 12 outputs hashed (the four Word builders, the references,
the on-screen tree/summary/PDS/both Detail layouts, Print, and every warning): all 12 identical, so
unlabeled projects behave exactly as before. (2) A phased tree (generator → three bus phase-mates →
feeder and load per phase): labels inherit per branch, the generator and Total Aircraft Load stay
unlabeled, each phase-mate's Net Change is its own branch's load (1000/2000/3000 VA) and the
generator and root show the combined 6000 VA. (3) Label rules (blank, over 8 characters,
duplicate, no label) are rejected with clear messages; `A - N` accepted; a rename cascades down only
that phase's branch. (4) Validator: every rule (duplicate label, top-level label, non-AC label,
child/parent label mismatch, unlabeled child of a labeled parent, load/Root origin, over-length
label, missing group, mixed origin/deeper levels, parents not phases of one item) reports a clear
message. (5) A TRU under a labeled bus: input inherits, output/DC bus/DC load none. (6) Duplicate
node and branch: new lone groups, original group untouched, valid. (7) Moves through the real Edit
dialog: a lone load adopts the destination phase (B, then back to C), clears under the unsplit
generator, and a feeder with a child load clears/restores together. (8) Deleting a phase-mate
shrinks the group and the next one becomes primary. (9) Editing the primary and syncing mirrors
description/ref des/status/capacity while loads stay independent. (10) Old-style files migrate to
unlabeled defaults; a tampered file fails import with a clear message; JSON and Word-embedded
round-trips preserve everything and the generated document parses cleanly. Clean console.

**Phase B (shipped 2026-10-06): Edit dialog phases, synced fields, grid Ø column.**
- *Edit dialog:* a Phases box sits between the shared Capacity fields and the per-phase fields. For
  an eligible item it offers a Multi-phase checkbox; once on, a tab strip (reusing the TRU
  Input/Output toggle styling) shows one tab per phase-mate plus "+ Phase" (up to 3). The dialog
  edits the whole group: the primary is the dialog's node, and the tab of the clicked mate starts
  active. Each tab keeps its own draft of Existing Load, Load Value, Net Change Override and Notes
  & References (headings gain " — Ø<label>"); type, description, ref des, status and capacity are
  shared and shown once (Capacity headed "(all phases)"). Save commits every tab at once
  (`doEditSaveGroup`); added tabs are pending until Save and can be discarded with ✕. The label
  field is editable only at the split origin; deeper phase-mates take their label from their
  parent and pick a free parent phase-mate when added.
- *Propagation:* `syncAllPhaseGroups` now runs at the start of every `recalcAnalysis`, so the
  mates' shared fields always mirror the primary's, including status-transition clearing
  (leaving New clears the mate's Existing Load; entering New clears its Net Change override).
- *Guards:* the parent select is disabled for multi-member groups (group moves arrive in Phase C);
  "+ Phase" is refused while the parent selection is unsaved; the Multi-phase checkbox is disabled
  with a hint when the item or anything under it is shared; un-checking on a lone origin removes
  the labels from it and its subtree; Delete and Duplicate in the dialog act on the active tab's
  phase-mate only (the interim "this phase only" behavior).
- *Grids:* when any item is labeled, both the Existing/Removed and New grids gain a narrow Ø
  column. Origin rows hold an editable label input (renames cascade); other rows show it read-only.
  Non-primary mates have type, description, ref des, status and capacity read-only. Loads can't be
  switched into an origin type (Load excluded), and labeled items show no Share button.

Verified live: Phase A regression fingerprints (17 outputs incl. both grids and saved state)
identical for unlabeled projects; split a bus into A/B/C through the dialog; per-tab values
preserved independently; shared-field propagation and status transitions; Delete/Duplicate on the
active tab; pending tab discard; re-adding a phase; the unsaved-parent guard; a lone labeled load
moved through the dialog to an unlabeled parent (label cleared, not re-applied) and back under a
labeled one (adopts label); enabling/un-splitting a lone origin; the share block; and a JSON
snapshot/`validateImport` round trip with groups. Clean console.

**Phase C (shipped 2026-10-06): group Move, Duplicate and Delete.**
- *Scope dialog:* Delete and Duplicate (from the grids' row buttons and from the Edit dialog's
  footer buttons, acting on the active tab's phase-mate) ask "Ø<label> only / All Phases" when the
  item has phase-mates; items without phase-mates behave exactly as before (no extra dialog, same
  messages). Duplicate keeps the Item Only / Entire Branch question, which now counts all the phases'
  children when "all" is chosen.
- *Delete:* "all phases" removes every phase-mate with its descendants in one step; the confirmation
  gives the phase count and the number of items beneath them. "This phase only" removes just that
  mate's branch, so a group can shrink to any subset of its parent's phases; deleting the primary
  promotes the next phase-mate automatically. The shared-item refusal and TRU group cascade are
  unchanged and apply to the combined set.
- *Duplicate:* "this phase only" is the earlier behavior (a lone copy beside the original). "All
  phases" copies every mate under its own parent as one new group with the same labels and group
  order; for a branch, the copied descendants' groups are re-created consistently, so e.g. the
  copied feeders form one group and the copied loads another.
- *Move (Edit dialog):* the parent select is now live for an existing group (it is locked only while
  unsaved phases are pending). The group moves as a whole by `phasePlanGroupMove`: under a
  phase-split parent each mate goes under the parent phase-mate with the same label (every label
  must exist there — nothing is created or relabeled); under an unsplit parent all of them go under
  it and become its split origin. Refused, with a message and no change: the top level, a DC or
  conversion-output parent, a Load group under an unsplit parent, and any destination inside the
  group's own subtrees (those aren't offered in the select). Each moved mate takes its new
  parent's voltage and AC/DC. Lone items keep the Phase A semantics (adopt the destination's label,
  or clear under an unsplit parent). New rule: an unlabeled item that has a multi-phase group
  beneath it can't be moved under a phase-split parent (its groups would all be forced onto one
  label); an unsplit parent is fine.
- *Related fix:* a lone labeled item moved under a DC parent (which makes it DC through the dialog's
  parent lock) now loses its label instead of leaving invalid phase data (`syncAllPhaseGroups`
  drops labels from nodes that can no longer carry one).

Verified live: delete this-phase / all-phases from grid and dialog (counts, confirmation text,
survivors, no violations), cancelling the scope dialog changes nothing; duplicate item-only and
entire-branch for all phases (new shared groups at each level, contiguous origin copies, original
group untouched), one-phase branch duplicate, dialog duplicate; move an origin group to an unsplit
generator, a deeper group to another split group by label, to an unsplit bus (becomes origin), the
refusals above (missing label, top level, DC parent, Load group, unlabeled item with a split
beneath), a lone item under a DC parent, voltage following a 200 V destination, and per-phase
Existing Load values surviving a move; unlabeled projects keep their original dialogs/messages;
JSON validation round trip; clean console.

**Phase D (shipped 2026-10-06): origin ordering and sharing guards completed.**
- *Ordering:* the up/down arrows (tree and both grids) now move sibling "units" — a plain sibling,
  or a split origin's whole block of phase-mates, kept together in group order. A phase-mate's
  arrows move all its phases together (the tooltip says so); a plain sibling jumps over a whole
  block, so a block can never be split apart by reordering. Siblings of other statuses keep their
  slots, and projects without phases reorder exactly as before (`siblingUnits`, `siblingMoveInfo`,
  `moveSibling`).
- *Sharing (mutual exclusion):* in addition to the Phase B rules (no Share button on labeled items;
  no split on an item with anything shared beneath it), sharing now also refuses any item whose
  not-yet-shared ancestor chain contains a labeled item — e.g. a DC load under a TRU fed from a
  phase-labeled bus, since sharing it would drag that bus into the share (a TRU checks every
  input's chain). The Share button is hidden for such items and `shareWithOther` refuses with a
  message as a backstop (`phaseShareBlocker`). `phaseViolations` (import validation) also rejects a
  file in which a shared item is labeled or sits under a labeled item.

Verified live: a plain sibling jumping over a block in both directions; a mate's arrows moving the
block; arrow enable/disable states and tooltip; DOM click on a mate's arrow; mixed-status siblings
and an unlabeled project reordering identically to the old algorithm; Share hidden/refused for a DC
load under a TRU under a labeled bus and for a labeled bus, while an unrelated load still shares
(with its ancestor confirmation); split still blocked above a shared item and allowed elsewhere;
validator rejections of a shared labeled item and a shared item under a labeled one, and a clean
snapshot (with a shared generator above a split) still importing. Clean console.

**Follow-ups after Phase D (2026-10-10).**
- *Grid description:* a labeled item's editable description cell now shows its "(ØA)" tag right after
  the input (read-only rows already showed it), so the Existing/Removed and Installed grids name
  phase-mates the way the tree and reports do. The input itself still holds only the bare description.
- *Edit dialog, "+ Phase":* a new phase starts with the previous phase's values (Existing Load, and
  Net Change Override / Load Value for those item types) instead of blanks; notes/references stay empty.
- *Edit dialog, Delete (this phase only):* the phase is deleted and the dialog stays open on the
  remaining phases with every unsaved edit intact (if the primary was deleted, the next phase-mate
  becomes the dialog's item and its parent is shown). "All phases", and Delete on a lone item, still
  close the dialog.
- *Edit dialog, parent list:* while an item is multi-phase — even a single phase, and as soon as
  the Multi-phase box is ticked — DC items aren't offered as parents (`efParentSync`).

All four phases of the three-phase effort are now complete. Not in this effort: whole-group sharing,
report layout, the phase-imbalance warning, and splits on conversion AC outputs. (TRU phase-mates
were added afterward — see §75.)

## 75. TRU Phase-Mates (extension of §74)

Designed 2026-10-10 in a design interview, building on Revision 57's multi-input TRU (§57–60) and
the §74 phase model.

### 75.1 Agreed design

- **One group, derived link.** A TRU's input phases that sit under *distinct phase-mates of one
  phase-split parent group* (Bus A / Bus B / Bus C feeding inputs A / B / C) are phase-mates of each
  other: one phase group, with `phaseSeq` following the TRU's own `phaseOrder` so the primary is the
  same node in both models. The link is derived in `syncAllPhaseGroups` (`phaseLinkTruGroups`), never
  stored on its own, so it self-heals on load and after every edit. The TRU group (`convGroupId`)
  still owns the output and the calculation. The DC output and all DC-side items stay unlabeled and
  the output stays parented to the primary input.
- **Only under phase-labeled buses.** A TRU under unlabeled buses behaves exactly as before. Legacy
  or mixed data (some inputs under labeled buses, some not, or parents that aren't phase-mates of
  one group) stays valid and unlinked — each input a lone phase group; only the Edit dialog stops new
  mixed combinations from being created.
- **Equal-share loads.** Inputs keep mirroring the same capacity / Existing Load and the total is
  divided equally across the inputs (no per-phase values).
- **Names.** Linked additional inputs mirror the primary's description and ref des and are told apart
  by the "(ØB)" tag; the editable " B" / " C" suffix applies only to TRUs that aren't phase-aware.
- **Edit dialog.** With the primary on a labeled bus, each "+ Parent" row offers only the unused
  phases of that bus; with an unlabeled primary parent only unlabeled buses are offered (no mixing).
  Linked rows show their Ø label and a read-only description/ref des.
- **Move.** Moving a multi-input phase-aware TRU (changing the primary's parent) works like a Phase C
  group move: every input goes under the phase of the new bus with its own label (the primary's
  pick snaps to its same-label phase); refused, restoring the old parent, if a label is missing, if
  the new parent is unlabeled, or if it would label only some inputs. A single-input TRU moves as
  before (adopts / clears the label).
- **Delete / Duplicate.** The TRU stays one indivisible unit: no "this phase only / all phases"
  dialog for TRU inputs; one input phase is removed only with the ✕ in the Edit dialog.
  Duplicating one phase of a bus that feeds a TRU input produces a *single-input* TRU (the copied
  input under the copied bus, plus a copy of the output); duplicating all phases of the bus group
  re-links the copied inputs into one group.
- **Splitting / deleting buses that feed TRU inputs.** Enabling Multi-phase on a bus that feeds an
  input of a TRU with other inputs under other buses is refused with a message naming the TRU.
  Deleting one phase of a bus that feeds a TRU input drops only that input phase: the TRU shrinks,
  the next input is promoted to primary and the output re-parents to it if the primary went; the TRU
  is deleted only when its last input goes, and the confirmation names the TRU phase.
- **Out of scope:** sharing of phase-aware TRUs (stays unavailable until whole-group sharing),
  reports, the imbalance warning.

### 75.2 Implementation status

**Phase 1 (shipped 2026-10-10): model, validation, Edit dialog, Move.**
- `phaseLinkTruGroups` (links/unlinks TRU inputs as described; runs inside every recalc);
  `phaseViolations` rejects a phase group that mixes TRU inputs with other items or whose group order
  contradicts the TRU input order; `phaseAskScope`/`phaseScopeIds` leave TRU inputs out of the scope
  dialog.
- Dialog: `fillAdditionalParentSelect` filters candidates by phase; `efTruPhaseAware`,
  `efTruSyncMirrored`, `efTruPrimaryParentChanged` (label-mapped move with refusals); `doEditSaveTru`
  re-checks the final configuration and mirrors description/ref des.

**Phase 2 (shipped 2026-10-10): Delete shrink, Duplicate narrowing, bus-split guard.**
- *Delete:* `delNode` now shrinks a phase-aware TRU instead of deleting it when the deleted branch
  holds only some of its inputs (`truShrinkPlans`) — e.g. "Delete just ØB" on the bus feeding input B.
  If the primary input goes, the output and the DC branch under it are rescued out of the deleted
  set and re-parented to the next input; the surviving inputs are renumbered (`phaseOrder` 0, 1 …) so
  the first is the primary. The TRU keeps its Total Capacity and Total Load (the input load follows
  the output load; the input capacity follows the TRU's output capacity unless deliberately
  constrained): each remaining input's per-phase values are scaled up by (inputs before ÷ inputs
  after), the same result the Edit dialog's ✕ gives (2026-10-11). Deleting the last input's bus, all phases of the bus group, or a TRU member
  itself still removes the whole TRU. The grid and dialog confirmations name the TRU phase that goes
  with the bus (`truShrinkNote`).
- *Duplicate:* copying a branch that holds only some input phases of a phase-aware TRU
  (`reconcileConvGroups(idMap,rootIds)`) produces a single-input TRU: the copied input(s) and an
  output copy (shallow when the output wasn't in the copied branch, with its DC subtree when it was).
  Duplicating a TRU member itself still clones the whole TRU; all phases of the bus group still
  re-link the copied inputs into one group. The narrowed copy keeps the original TRU's *Total*
  Capacity and Total Load: the copied input's per-phase values are scaled up by
  (original inputs ÷ copied inputs), so the copy's Phase values equal the original's Totals (fix
  2026-10-11; the first version carried the per-phase values over unchanged and so shrank the totals).
- *Guards:* `phaseTruSplitBlocker` refuses Multi-phase on a bus (checkbox locked with a hint naming
  the TRU, and re-checked at save) and refuses moving such a bus under a phase-split parent when it
  feeds one input of a TRU whose other inputs sit elsewhere. A bus holding every input of a TRU is
  unaffected.

Verified live: delete one phase of a bus (grid and dialog), the primary's bus (output + DC bus + load
rescued, re-parented, order renumbered), the last input's bus, all phases, the TRU input itself (no
scope dialog); duplicate one bus phase (non-primary → single-input TRU with a shallow output copy;
primary → single-input TRU with DC branch copied), all phases, and the TRU itself; the split and move
guards (blocked, allowed, whole-TRU-in-one-bus allowed); JSON round trip; clean console.

**Phase 3 (shipped 2026-10-10): grids and final verification.**
- *Grids:* linked TRU input phases are treated like any other non-primary phase-mate in both the
  Existing/Removed and Installed grids (`gridPhasePrepare` no longer skips conversion inputs): the
  extra rows show a read-only "TRU 1 (ØB)", and their type and ref des are read-only; the primary row
  keeps its editable description with the "(ØA)" tag and an editable ref des, and editing either in
  the grid reaches the other phases. Status, capacity and value cells were already locked for
  additional inputs. A TRU on unlabeled buses has the same editable grid rows as before.
- *Reports:* the Word Power Distribution Summary and both Load Analysis Detail layouts carry the
  "(ØB)" tags for TRU phases (the Power Distribution Summary lists only the TRU's output row, as before).

Verified live: three-phase TRU on a split bus in both grids (existing and installed status), the
description edit mirroring to all phases, a legacy two-input TRU's rows unchanged, the three Word
builders on a phased TRU project, and a clean console. With the Phase 1 and 2 checks (dialog, Move,
delete shrink, duplicate narrowing, guards, JSON round trip) this completes TRU phase-mates.

## 76. Whole-Group Sharing of Phase-Mates, and Sharing Clean-ups

Designed 2026-10-11 in a design interview; extends §47–§53 (item sharing), §65 (TRU whole-group
sharing) and §74/§75 (phases). Replaces the Phase B/D mutual-exclusion rule ("items inside a phase
split can't be shared").

### 76.1 Agreed design

- **Group-wide, controlled from the primary.** Share/Unshare appears only on the primary
  phase-mate's row (status of the primary in each analysis decides which grid shows it, as for any
  item), like a TRU. Sharing shares every phase-mate; the twins are created as phase-mates of one new
  group in the other analysis with the same labels and group order (so the primary is the same node
  on both sides). Every not-yet-shared ancestor is shared too; an ancestor that is itself a phase
  group is shared as a whole group (a DC load under a TRU fed from a phase-labeled bus becomes
  shareable this way). Import validation rejects a group that is only partly shared.
- **Unshare (every Unshare, not just groups).** Confirmation always says both copies remain,
  unlinked, and that sharing again later would create a new copy in the other analysis (so delete one
  of the two first). Shared items beneath the unshared item stop being shared too, with their
  count/names in the confirmation (a shared item can't sit under an unshared parent).
- **Look-alike check when sharing.** Before creating twins, look in the other analysis for unshared
  items that look like them (same parent twin, same type and description, and the same label for a
  phase). Prompt: link to the existing item / create a new twin anyway / cancel. Phase groups match
  per phase by label: matched phases are linked, the rest get new twins, and the prompt lists which
  is which. Linking copies the synced fields (description, ref des, capacity or load value) from the
  shared item onto the existing one; its status, Existing Load and Net Change stay (and when sharing
  from PCM into the Active Project, the Active Project's Existing Load then comes from the PCM
  twin's New Load as always).
- **Labels sync across the pair.** Renaming a label at the origin renames the twins' labels too
  (another synced field, also set when twins are created).
- **Adding a phase to a shared group** shares the new phase automatically (twin phase plus any
  unshared ancestor), naming what will be created in the other analysis.
- **Deleting one phase of a shared group** deletes the phase on both sides in one confirmed step
  (naming what goes in each analysis), but only when the twin phase's branch holds nothing unique to
  the other analysis; otherwise it is refused, naming those items. "All phases" works the same way.
- **Splitting / un-splitting a shared item** is mirrored onto its twin (the twin and its subtree get
  the label, added phases are shared automatically; un-splitting removes both sides' labels). The TRU
  rule "can't split a bus feeding one input of a multi-input TRU" applies on both sides.
- **Moves** of a shared group need a shared destination and are mirrored onto the twins (by label for
  deeper groups).
- **Existing load when sharing Active Project → PCM** (Q8; also fixes the PCM-creation problem
  below): capacity is always shared; the user chooses whether the new PCM items' Existing Loads start as
  a copy of the Active Project's or at zero. Asked when the PCM analysis is created (for the Total
  Aircraft Load) and on each Share from the Active Project that has non-zero existing loads to copy,
  folded into the "this will also share…" confirmation; items with nothing to copy skip the question.
  Sharing PCM → Active Project needs no choice (the Active Project's Existing Load is computed from the
  PCM twin's New Load).

### 76.2 Implementation status

**Phase 1 (shipped 2026-10-11): PCM creation fix, existing-load choice, Unshare warning/cascade.**
- *Problem found:* creating the PCM analysis linked the two Total Aircraft Load roots but left the
  new PCM root empty, so the Active Project root's Existing Load was immediately recomputed from PCM's
  (empty) New Load — zero — and PCM's blank capacity would overwrite the Active Project's at the
  first sync from the PCM side.
- *`createPcmAnalysis`* (now async): the PCM root starts with the Active Project root's description,
  ref des and capacity; when the Active Project root has a non-zero Existing Load the user chooses
  "Copy Existing Loads" (default) or "Start at Zero" (closing the dialog cancels creating PCM).
- *`shareWithOther`* (now async): for Active Project → PCM shares, the same choice is offered when
  any item being twinned has a non-zero Existing Load, merged with the ancestor confirmation
  (otherwise the old confirmation only appears when ancestors are being shared, and a share with
  nothing to confirm stays silent).
- *`unshareNode`:* new confirmation text (copies remain, re-sharing would create a new copy), and
  every shared item beneath the unshared one is unshared with it (count and names listed).

**Phase 2 (shipped 2026-10-11): look-alike linking for ordinary items.** `shareWithOther` looks, top
down along the chain it is about to twin, for an unlinked item in the other analysis under the twin
of the item's parent with the same type and (case-insensitive) description, and asks "Link to
Existing / Create New Copies" (closing cancels), listing the matches; the ancestor message is folded
into that prompt. Linking creates nothing: the existing item takes the shared item's description,
ref des and capacity (or load value) and keeps its own status, existing load and net-change override.
Items under a freshly created twin can't match (it has no children), and conversion (TRU) items are
left out of matching for now. When linking is chosen, the Existing Load copy/zero question covers
only items that will really be created. Sharing from PCM into the Active Project works the same; the
linked Active Project item's Existing Load then comes from the PCM item's New Load.

**Phase 3 (shipped 2026-10-11): whole-group sharing of phase-mates.** The Phase B/D mutual-exclusion
rule is gone (`phaseShareBlocker` removed; the import rule "a shared item can't be in a phase split"
replaced by "the phases of a group are all shared or none").
- *Share:* `shareWithOther` widens its targets to every phase-mate of any phase group among the item
  or its not-yet-shared ancestors, so sharing one phase (from any phase-mate, though the grids only
  offer it on the primary's row) shares the group and every ancestor, an ancestor phase group being
  shared whole. Twins are created as phase-mates of one new group in the other analysis with the same
  labels and group order (a split origin's twins get their label explicitly, deeper twins inherit it
  from their parent twin). The confirmation names the other phases and ancestors being shared.
  Phase-labeled items are not yet matched as look-alikes (Phase 4: per phase by label).
- *TRUs:* when a TRU input is among the items being shared (including as an ancestor of the item
  clicked, e.g. a DC load under the TRU output), its whole conversion group is shared and the output
  is twinned under the primary input's twin. For a TRU with no phases this also means sharing a
  descendant of the TRU now shares all its inputs (before, only the primary's chain was shared,
  leaving the TRU half shared).
- *Unshare:* from any phase-mate it un-shares the whole group; shared items beneath are un-shared too,
  and a TRU group or phase group found beneath is un-shared as a whole.
- *Labels:* renaming a label (grid Ø cell or Edit dialog) also renames the twin's label and its
  branch (`phaseApplyLabel`).
- *Grid:* Share/Unshare is hidden on non-primary phase-mate rows.
- *Temporary guards until Phase 4:* adding a phase to a shared group and moving a shared group (both
  would leave the pair out of step) are refused with a message; deleting a shared phase and splitting a
  shared item stay refused as before.

**Phase 4 (shipped 2026-10-11): group lifecycle across the pair.** The temporary Phase 3 guards are
replaced:
- *Add a phase to a shared group:* the dialog first confirms that the new phase(s) will also be
  created in the other analysis; after Save a twin phase is created as a phase-mate of the primary's
  twin group (same label and order; under the twin of the shared parent, or of the chosen parent
  phase), with the new phase's final values (`phaseShareNewMate`).
- *Delete phases of a shared group* (`deletionSet` / `applyDeletion` / `sharedDeletePlan`): "this
  phase only" or "all phases" deletes the phase(s) on both sides after a confirmation that says how
  many items go in the other analysis; TRU shrink and rescue are applied on both sides. Refused
  (nothing changes) when the matching branch in the other analysis holds items that exist only there,
  naming them. Every other shared item/branch is still refused until unshared.
- *Split / un-split a shared item:* splitting labels the item and its branch on both sides (including
  items that exist only in the other analysis beneath the twin); added phases are shared as above;
  un-splitting a shared lone phase clears both sides. Refused when the twin can't be split too (not AC,
  not under an unsplit parent, or it feeds one input of a multi-input TRU), or the twin's group has
  several phases when un-splitting (`phaseSharedSplitError`). The old "can't split while anything
  beneath is shared" rule (`phaseShareBlocked`) is gone.
- *Move a shared group:* every new parent must be shared; each twin is moved under the twin of its
  mate's new parent (the primary through the existing shared-move mirror).
- *Look-alike matching per phase:* a labeled item matches an unlinked item with the same type,
  description and label under the matching parent twin, all matches of a group coming from one group of
  look-alikes. Linked phases keep the look-alikes' group (order taken from the source); new twins for
  unmatched phases join it; look-alikes of that group that weren't linked leave it as lone items.

Verified live: add a phase (origin level and deeper); delete one phase and all phases of a shared
group, both sides; the refusal when the other analysis has its own item under the twin phase; split a
shared bus whose descendants include shared and other-analysis-only items, add a phase, delete it,
un-split; move a shared group to an unshared (refused) and a shared parent; unshare then re-share with
"Link to Existing" (nothing created, orphan status kept), source with fewer phases than the look-alike
group, and more; a shared 3-input TRU under a shared bus group losing a bus phase (both TRUs shrink)
and then the primary's bus (output rescued on both sides); ordinary shared items still refuse
deletion; JSON round trip; clean console.

**Phase 5 (shipped 2026-10-11): final verification and clean-up.**
- *Import validation:* shared twins must carry the same phase label (a file where they differ is
  rejected with a message naming the item); sharing-link reciprocity is deliberately not checked, so
  older files with imperfect links still open.
- *Verified end to end:* a shared bus/feeder group with different PCM new loads under each twin phase —
  the Active Project's Existing Load for each shared phase (and the bus and generator above) equals the
  matching PCM New Load (1000/2000/3000 VA, generator 6000), shown read-only; a real JSON export →
  import round trip through `doImport` restores both analyses, links and loads and validates; the Word
  Power Distribution Summary and both Load Analysis Detail builders run in both analyses with the Ø tags;
  Share appears only on the primary phase row (Unshare when shared) and not on the other phases;
  unsharing returns the Existing Loads to editable and keeps their last values; no references to the
  removed mutual-exclusion helpers remain. Clean console.
- *Known limits / not in this effort:* sharing of look-alike TRU items (their groups carry structure of
  their own) isn't offered as a link target; the copy-or-zero Existing Load choice applies at PCM
  creation and when sharing from the Active Project, but a phase added later to a shared group copies
  the Active Project's values without asking; reports are unchanged apart from the Ø tags;
  phase-imbalance warning and splits on conversion AC outputs remain deferred.

Whole-group sharing is complete; further changes are expected from live testing.

## 77. Vertical Load Analysis Detail — Sibling Tables (Revision 77)

Source: "Watts Up Revision 77 (+) – Vertical detail report modifications.txt", refined in a design
interview on 2026-10-13. Applies to the on-screen Vertical layout and the Word Vertical report
(including its PCM twin section); Print Report and the Horizontal layout don't use it.

### 77.1 Agreed design

- **Sibling tables.** The siblings that share a parent are shown together as column groups of one
  table instead of one table per parent: the first table is the shared parent (e.g. Aircraft Total)
  with the siblings as its child rows, the next has the siblings (AC Bus 1…n) as column groups with
  their children as rows. The left column holds the labels (CAPACITY, EXISTING LOAD, child items,
  Net Change, New Load, Reserve), then Rating, then Notes, then one group of value columns per sibling
  (the active units — A/VA/W/VAR/pf — repeated under each sibling's label).
- **Sibling label (above its columns):** description [ref des], rating "(100 A)" for protective
  devices, " — Installed" for an Installed sibling (bold), and "(Note: x,y)" on a new line for its
  item-level notes. Warning highlights apply to the label.
- **Rows:** Capacity, Existing Load, Net Change, New Load and Reserve are one row each across all the
  siblings (Existing Load and Net Change stay blank for Installed siblings); group-scoped notes go in
  that row's Notes cell, listing every sibling's note numbers. Child rows are ordered Existing, then
  Removed, then Installed (banners span the table; the Installed banner is skipped when every sibling
  in the table is Installed), within a status by sibling order, then each parent's own child order;
  a child's values sit only under its own parent's column group.
- **Which items are parents:** not a Load, not a Removed item, not a TRU input, and with children
  (a Removed item is only ever a child row). AC and DC sections stay separate.
- **Order of tables:** after a table, the walk goes to the first sibling's own parent-children as the
  next sibling set, then the second sibling's, and so on (where the old report went on to the second
  sibling, this one goes on to the second sibling's children). The path in the top-left header cell
  is the shared parent's path.
- **Siblings per table:** a setting (Auto or 1–4) in the report settings; Auto allows about 12 value
  columns per table, capped at 4 siblings — 4 siblings for 1–3 active value columns, 3 for 4 columns,
  2 for 5. More siblings continue in a new table straight after the first.
- **Phase-split items:** the split-point group is shown as individual child rows under its parent; the
  phase-siblings (Bus ØA/ØB/ØC) are then column groups of one table (labels with their Ø tags);
  phase-mates one level down (Feeder ØA/ØB/ØC) share one row with each phase's value in its own
  column group. A phase set is never split across tables (a new set starts on the next table if it
  wouldn't fit; a set larger than the siblings-per-table setting is kept whole), and the walk treats a
  phase set as one logical item (the next level's sets are the groups of phase-mates under its members).

### 77.2 Implementation status

**Phase 1 (shipped 2026-10-13): plan builder and on-screen renderer, ordinary (non-phase) trees.**
`ladSiblingPlan(section,maxSib,annotator)` builds the report-wide plan (tables → members, rows, notes)
and `renderLoadAnalysisDetailAlt` draws it (two-row header, shared value rows, status-ordered child
rows with per-parent value placement); `ladMaxSiblings` gives the Auto limit. The Word Vertical builder
still uses the old per-parent layout until Phase 3, and phase sets (Phase 2) and the settings control
(Phase 4) are not built yet.

**Phase 2 (shipped 2026-10-13): phase-sibling sets.** `ladSiblingPlan` now works on "units": the
phase-mates of one group among the same siblings (the split-point group under an unsplit parent) or under
the phases of one parent form one unit, kept whole when tables are packed (a unit larger than the
siblings-per-table limit simply makes that table wider). The split-point group still shows as
individual child rows under its parent; in the next table the phases are neighbouring column groups
labeled with their Ø tags, and phase-mate children of phase-mate parents share one row (named once,
no Ø tag, each phase's value under its own column group, notes merged); a child that exists under only
some phases is its own row and keeps its tag. The next level's sets are the groups of phase-mates under
a unit's members (the walk treats a phase set as one logical item), and the path above such tables
leaves the Ø tags off labeled ancestors. Ordinary and phase siblings can share a table.

**Phase 3 (shipped 2026-10-13): Word builder.** `buildLadVerticalWordContent` now builds the Word
Vertical report from the same plan (`ladSiblingPlan`) through `buildLadSiblingWordTable`: a two-row
header (path / rating / notes cells merged down both rows; each sibling's label — description [ref
des], rating, " — Installed", and "(Note: x,y)" on a second line — spanning its value columns; unit
labels repeated under each sibling), the shared Capacity/Existing Load/Net Change/New Load/Reserve
rows, status-ordered child rows with shared phase-mate rows, banners spanning the table, and the
numbered note list under each table. Column widths stay percentages of the page (value columns floored
at the 7-character minimum, the label column taking the remainder and never below 12%; the Rating
column is the narrow 4% from Revision 72 Follow-Up). The PCM twin section (`wu-lad-vertical-pcm`) uses the
same builder. Old per-parent Word helpers (`buildLadAltWordBlock` and its row builders) were removed.

Verified: for a tree with an ordinary bus, a breaker with a note, a split bus with phase feeders and a
DC section the generated XML parses, every row's cell spans match the table grid, the phase tables show
Bus 1 (ØA/ØB/ØC) and Feeder 1 (ØA/ØB/ØC) groups, notes numbering matches the on-screen report, and the
PCM section builds after sharing; the full Word document still generates and parses (the built-in
template has no `wu-lad-vertical` placeholder, so the section appears only in documents that have one).

**Phase 4 (shipped 2026-10-13): siblings-per-table setting.** The Settings dialog gains "Vertical Load
Analysis Detail — siblings per table" (Auto, 1, 2, 3, 4), stored as `reportCfg.ladSiblings` (default
`'auto'`; a missing value in older files means Auto) and saved with the project in the JSON/Word-embedded
data. Auto is the 4/3/2 rule above (`ladMaxSiblings`); a number is used as is, a phase set still never
being split. Done redraws the on-screen report and saves; Reset to Defaults restores Auto; the Word
builder reads the same value.

Verified: with 5 sibling buses and 4 active value columns, Auto gives tables of 3 + 2, 2 gives 2 + 2 + 1,
4 gives 4 + 1 and 1 gives one table per bus; the setting survives a JSON export/import and an older
config without the key behaves as Auto; Word produces the same table counts; clean console.

**Follow-up (2026-10-15): consistent column widths within a section** (as §23.4 did for the Horizontal
report). Every table in the AC or DC section of the Vertical report now uses the column widths of the
widest table in that section (the one with the most sibling column groups): the label, Rating and Notes
columns and each value column keep the same width in every table, so a table with fewer siblings — even
one — lines up column for column with the first siblings of the wider tables and is simply narrower
(on screen, `tableHtml(…,maxMembers)` sets the table width to its columns' share of the report width;
in Word, `buildLadSiblingWordTable(…,maxMembers)` sets the table width to that share of the page and the
cell widths as fractions of it). Verified: with a 3-sibling table and single-sibling tables the unit
headers of the first group sit at identical x-positions and the label column is the same width in every
table; the Word XML parses and the cell shares match across tables.

**Follow-up (2026-10-16): phase tags on child rows, multi-phase TRU inputs.** Vertical report only
(on screen and Word; the tree, grids and other reports keep their Ø tags):
- A phase-labeled child of a phase-labeled parent is named without its Ø tag, whether it shares a row
  with its phase-mates or exists under only one phase (e.g. "Only On B"), because the column group it
  sits under — the parent's phase — already says which phase it is. The split-point group itself (the
  children of an unsplit parent, e.g. Bus 1 (ØA/ØB/ØC) under Gen 1) keeps its tags, as those are the
  individual rows of 1.7. (`row.plainName` in the plan.)
- The input phases of a multi-phase TRU under a multi-phase bus are phase-mates of each other, so they
  now share one row like any other phase-mate children: the TRU's description without a phase tag and
  each phase's Net Change in the column group of the bus phase it sits under.

Verified: a bus split into three phases with a feeder group, a load only under phase B and a 3-input
TRU: the Bus 1 table shows "Feeder 1", "TRU 1" (one row, a value under each phase) and "Only On B" with
no tags, while the Gen 1 table keeps "Bus 1 (ØA)…(ØC)"; the Word XML shows the same labels and parses.

**Follow-up (2026-10-17): TRU outputs and root nodes as siblings.** Which section entry points share a
table is now configurable (Vertical report, screen and Word):
- Two Settings checkboxes (`reportCfg.ladTruSiblings`, default on; `reportCfg.ladRootSiblings`, default
  off): TRU DC outputs are by default sibling column groups of one table (in tree order, chunked by
  "siblings per table"), whichever bus feeds each TRU; several top-level (root) items keep one table each
  unless the second checkbox is on. With both on, a section that has both kinds (a DC section with TRU
  outputs and a top-level DC item) shows them together as one set; with only one on, only that kind is
  grouped; with both off, one table per entry point (the old behaviour).
- A per-item choice `ladGroup` on each TRU output / top-level item, set from a list in the Settings dialog
  (shown when there are at least two): Default (follow the checkboxes), Own table, or Group 1–4 (the same
  number = siblings in one set, any mix of kinds). E.g. "two of three TRU outputs together": set the third
  to Own table, or with the checkbox off put the two in Group 1. Stored on the item (so per analysis; a
  PCM twin can differ); Reset to Defaults clears the choices; older files behave as Default. Other entry
  points (items that share a parent) are grouped by parent as before.

Verified: default DC section has TRU 1+2+3 in one table with each DC bus following; TRU 3 set to Own table
gives [TRU 1+2] and [TRU 3]; checkbox off gives separate tables and Group 1 on two of them regroups them;
Group 1 on TRU 1 and 3 with TRU 2 Own gives [1+3]; two roots stay separate by default and join with the
checkbox; both checkboxes on put a top-level DC bus and the TRU outputs in one set; the Settings list
applies on Done, Reset clears it, older configs default correctly, screen and Word table counts agree,
and `ladGroup` is saved with the project; clean console.

Revision 77 is complete, apart from changes that live testing may suggest. Not in scope: Print Report
and the Horizontal layout (unchanged).

## 78. Phase Load Unbalance Warning (W6)

Designed 2026-10-13 in a design interview. Formula from MIL-E-7016F; the permitted unbalance was first
taken from MIL-STD-704F (table up to 30 kVA, 3.33% above), then simplified by the user to a single
3.33% limit regardless of total load. References use "unbalance" rather than "imbalance".

- **Rule.** Percent unbalance = (max phase VA − min phase VA) × 100 ÷ adjusted source phase VA rating,
  and it must not exceed 3.33%. It is compared at the two decimals the message shows, so a value that
  reads 3.33% passes (1,000 VA on a 30 kVA phase rating is 3.3333…%).
- **Where/what.** Checked once per generator/alternator (AC), in each analysis separately, on New Load
  VA: for every phase-split origin beneath it (the split points, wherever they sit below the
  generator), the New Load VA is added up by phase label — the same label means the same physical phase
  — and a missing phase counts as 0 VA, up to three phases. Unsplit AC items are treated as balanced
  three-phase loads, so they never change max − min. A generator with no phase-labeled items beneath it,
  or with no capacity, is not checked (the overload warning already covers a missing capacity); split
  items with no generator above them aren't checked.
- **Source rating.** The generator's capacity VA ÷ 3, taken as already adjusted for operating
  conditions (the app has no derating field).
- **Output.** A new W6 warning on the generator item (`phaseUnbalanceWarnings`, run at the end of
  `recalcAnalysis`): shown in the Warnings banner and as the usual yellow highlight on the generator's
  row in the reports. Message: `Phase load unbalance 4.2% (1,250 VA) exceeds the 3.33% limit — "Gen 1".`
  No other display of the computed values.

Verified: balanced and small differences pass; exactly 1,000 VA on a 30 kVA phase rating passes and 1,100 VA
warns; only two phases present warns (33.33%); two split groups that offset each other pass and two that
add up badly warn; an unsplit three-phase motor under the generator doesn't change the result; a split
below an unsplit main bus is found; blank capacity and a split with no generator above are skipped; the
warning appears in the banner; clean console.

## 79. Revision 78 — Detail Path Above the Table, Algebraic VA, Report Rounding

Designed 2026-10-17 in a design interview (every answer "as suggested").

### 79.1 Distribution path above the detail tables
In both Load Analysis Detail layouts (Horizontal and Vertical), on screen and in Word, the distribution
path (e.g. "Gen 1 > Bus 1 >") moved out of the table's top-left header cell into its own line above the
table; the top-left cell is now empty. On screen it is italic, larger than the table text and
highlighted (soft accent-colored background with an accent bar and accent-colored text,
`.rpt-detail-path-bar`). In Word it is its own paragraph, bold italic 10 pt, "keep with next" so it stays
with the table. Tables with no path (section entry points) show nothing above them.

### 79.2 VA calculation method (algebraic option)
A project setting (Settings dialog → "VA calculation (whole project)", `state.meta.vaMethod`, default
`'vector'`, saved with the project and in the Word-embedded data): **Vector** is the original method — an
aggregate's VA is derived from its summed W and VAR. **Algebraic**: a parent's Net Change VA is the signed
sum of its children's Net Change VA (removed items negative; a child conversion's VA is scaled by its
efficiency like its W); New Load VA = the item's own Existing Load VA + that Net Change VA; Reserve VA =
Capacity VA − New Load VA; Amps = VA ÷ volts; W and VAR still add up as before and an aggregate's power
factor shown is W ÷ VA. A load's own VA, a TRU's VA (Watts ÷ power factor) and data entry still derive VA
from W, VAR and power factor, and an entered Net Change Override (which has only W and VAR) keeps a
derived VA. One set of values follows the active method (`vaAlgebraic()`, `addPow`, `calcNC`), so the
tree, grids, reports, warnings (overload, phase unbalance) and Word all use it; changing the setting
recalculates everything on Done. Reports do not state which method was used. Reset to Defaults leaves
this calculation setting alone.

### 79.3 Report rounding
New Settings option "Report rounding" (`reportCfg.rounding`, saved with the project; default 4
significant digits = the original behaviour, verified identical across 20,000 random values):
- **Significant digits** (3, 4 or 5): N significant digits, never more than 3 decimals (0.001 is the
  smallest reported value); from 10^N upward rounded to the nearest 10 (never coarser).
  E.g. 1,234.56 → 1,230 / 1,235 / 1,234.6; 12.3456 → 12.3 / 12.35 / 12.346; 123,456 → 123,460.
- **Fixed decimal**: nearest 0.001, 0.01, 0.1, 1 or 10, shown with that many decimals including
  trailing zeros (0.01 → "2.00"), thousands separators kept.
Applies to the reports only (Print Report, Word, the on-screen Power Distribution Summary and Load
Analysis Detail — everything that uses `fmtRpt`); the tree, grids and the Analysis tab's summary table
keep their own formats, the power factor stays at 2 decimals, and protective-device ratings ("(45 A)")
always use the default 4 digits (`fmtRating`) so a breaker is never misreported.

Verified: path bars above every table in both layouts (screen) and bold italic 10 pt keep-with-next
paragraphs in both Word builders, header cells empty; with L1 1000 VA pf 0.9 + L2 1000 VA pf 0.8 under a
breaker, the breaker's Net Change VA is 1,991 (vector) vs 2,000 (algebraic), a removed 500 VA load makes the
bus 1,500, New Load 3,500 and Reserve 16,500 with W and VAR unchanged; the setting persists through
export/import; an override stays vector-derived; the rounding tables above, the Settings controls (digits vs step
shown by mode), Reset to Defaults, persistence, report/Word output under fixed rounding; clean console.

## 80. Security Review and Hardening (2026-10-17)

Prompted by a request for an IT summary for network deployment ("Watts Up - IT Summary and Security
Assessment.md" in the project folder). Review of the single-file app (no executable, no server, no network
calls of its own; only external load is JSZip from jsDelivr) plus injection testing with booby-trapped
project files found and fixed:
- **Print Report References** wrote a reference's organization and document number into the page
  unescaped (stored script injection from a crafted project file) — both now escaped.
- **Import validation** (`validateImport` → `checkImportFields`, used for JSON import, Word import and the
  saved-browser-data restore) now type-checks every item: identifiers (`[A-Za-z0-9_.:-]`, ≤ 80), status,
  AC/DC, conversion role, numeric fields, power-value objects, phase labels (no `<`/`>`), report-group
  values, note/reference entries and their ids, the current-analysis and VA-method values. A bad file is
  refused with a message naming the item and field; the sample project file still loads.
- **JSZip** script tag now has a Subresource Integrity hash (SHA-384) and `crossorigin="anonymous"`.
Test method: every string field, then every numeric, status, AC/DC, conversion-role, id, note-key,
note-group, reference-key and current-analysis field set to markup/script payloads; load through the real
import path; exercise every screen, every Edit dialog, the Print Report and the three Word builders;
nothing executes after the fixes. Not done: a formal penetration test, a Content-Security-Policy (the
IT document lists it as optional hardening).

## 81. Formal Versioning (Version 0.9.0)

Designed 2026-10-17/18 in a design interview; all seven proposals accepted. Phase 1 of 2 (Phase 2 is the Help
button and embedded user guide).

- **Scheme.** `MAJOR.MINOR.PATCH`. MAJOR = saved files or results change incompatibly; MINOR = new features, older
  files still open; PATCH = fixes. Today's build is **0.9.0** (testing); `1.0.0` is declared by the owner. The
  "Revision NN" numbers remain the internal history; `CHANGELOG.md` maps each release to them.
- **Single source of truth.** `APP_VERSION` and `APP_RELEASE_DATE` (next to `const LS`). Helpers `cmpVersion(a,b)`
  (numeric MAJOR.MINOR.PATCH, pre-release suffix ignored, `null` if malformed) and `confirmFileVersion(p)`.
- **Display.** `v0.9.0` beside the title in the header (tooltip: release date); a "Watts Up: v…" item in the Print
  Report header (both print builders); Word custom document property `WattsUpVersion` (`setWattsUpVersionProp`,
  added if the document lacks it, updated otherwise, never reported as missing). No visible text was added to the
  Word body, because a new content control would be reported as "missing" in older templates and users' own files.
- **File stamps.** `appVersion` is written by `snapshotState()` (JSON export, auto-save) and by
  `writeWattsUpMetaParts` (the embedded project in Word files).
- **Newer-file warning.** On JSON open, Word open/load and Resume, a file stamped with a *newer* version than the
  running copy asks "continue anyway?"; declining loads nothing. If a Word file was just connected through Open and
  the warning is declined, the connection is dropped (`importDocx` returns `'declined'`) so a later sync cannot
  overwrite a file that was never read. Unstamped files (pre-versioning) and malformed stamps pass silently.
- **Staying current.** No update check (the program makes no network requests of its own, which the IT summary
  states). Everyone launches from one read-only shared copy; every release is archived as
  `releases\watts-up-X.Y.Z.html`; a release note carries the version, date, changes and SHA-256; users compare it
  with the header. A later opt-in check against the user's own server would require updating the IT summary first.
- **Release routine.** `RELEASING.md` (checklist: bump constant, changelog, requirements, user guide, IT hash, commit,
  tag `vX.Y.Z`, push on request, archive and publish). Old tags `revision-19/-46/-64` stay.
- **Deviation from the proposal:** the proposed SHA-256 in the About view is not shown, because a page cannot hash its
  own file without reading it back from disk or the network; the hash is in the release note and IT summary instead.

Verified: header and tooltip; stamp in `snapshotState` and in the Word embedded JSON; comparison cases (equal, newer
patch/minor/major, older, pre-release, malformed); `confirmFileVersion` silent for unstamped/older/equal/garbage and
prompting for newer; JSON import declined leaves the project untouched, accepted loads it and re-stamps the current
version; unstamped files open silently; Word property added once (pid 16) and updated, not duplicated, on a second
sync; newer-stamped `.docx` declined loads nothing; print header shows the version; clean console.

## 82. Help Button and Embedded User Guide (Version 0.9.0, Phase 2)

Phase 2 of the versioning/user-guide work (see §81). All proposals accepted as made.

- **Source and build.** The guide is written in `Watts Up - User Guide.md` (the only file to edit). `tools/build-guide.py`
  (needs the Python `markdown` package) renders it to a light, printable HTML page with a contents list and writes it into
  `watts-up.html` between `USER-GUIDE-BEGIN/END` comment markers, as an inert `<script type="text/html"
  id="user-guide-html">` block (~31 KB). `{{VERSION}}` / `{{DATE}}` placeholders in the guide are filled in at click time.
- **Help button.** Toolbar, between Settings and Exit. `openUserGuide()` fills the placeholders, makes a `blob:` address
  and opens it with a temporary `<a target="_blank" rel="noopener">` click (so no `window.open`, and the guide has no handle
  back to the program). The address is not revoked, so the guide tab survives a reload. The guide page has no script.
- **Content.** Getting started, main screen, tabs, building an analysis (types, Edit/Add dialogs, PCM, three-phase,
  calculations, warnings W1–W6), Settings, saving/opening/exporting, the Word interface, troubleshooting, and versions/help (§9).
- **Word copies.** `Watts Up - User Guide.docx` (from the same text, version filled in) and a refreshed IT summary `.docx`
  (scratchpad converter `md2docx.py`, now with a document-title argument).
- **IT summary.** Replaced "no pop-ups" with the Help-tab description (§3.4), added version stamping text, the `blob:` row
  in the browser-features table, release/rollback wording, a 2026-10-18 security addendum, and the new SHA-256
  (688,517 bytes).

Verified: button present and wired; the generated page has the right title, version and date, no unreplaced placeholders and
no script element; guide renders correctly (contents list, tables, in-page links) at desktop width without horizontal
scroll; app console clean. The built-in browser pane blocks pop-ups and blob navigation, so the new-tab opening itself was
checked by capturing the anchor (`href` blob, `target=_blank`, `rel=noopener`) and fetching its content, and the page by
rendering the same HTML from a temporary file (deleted). **A real click in Chrome/Edge should be confirmed by the user.**

## 83. Revision 83 — Vertical Report Formatting, Summary Tables, Grid Focus, Word Connection (version 0.9.1)

Source: "Watts Up Revision 83 (+) – More word formatting - plus.txt" (8 items). Designed 2026-10-18 in a design interview;
two rounds, every proposal accepted (Q4 reworked by the user, see below). Delivered in two phases.

### Phase 1 — Vertical Load Analysis Detail (items 1.1.1, 1.1.2, 1.1.3, 1.2)

- **Labels (1.1.1).** CAPACITY, EXISTING LOAD, NET CHANGE, NEW LOAD, RESERVE are ALL CAPS in the shared plan
  (`ladSiblingPlan`), so screen and Word match, and the Word label cell's 340-twip indent is gone (flush left).
- **Widths (1.1.2).** Word (`ladSibWordWidths`): label column a fixed **12 %** of the table, CB rating **5.5 %**, Notes **4.5 %**
  (only when the report has notes), value columns share the rest equally — nothing depends on sibling count, so the leading
  columns line up from table to table; a table with fewer siblings keeps the same column widths and is narrower. This replaces
  the earlier idea of matching the horizontal report's first three columns (the user's landscape experience: lots of room for
  values). Measured in Word (landscape, 669.6 pt usable): 80.2 / 36.8 / ≈46 pt per value column, all tables aligned.
  The on-screen column widths are unchanged (20 % / 6 % / 4 %).
- **Auto siblings per table.** `ladMaxSiblings`: 4 for up to 3 value columns, **3 otherwise** (was 2 for 5 columns) — never
  fewer than 3; the same on screen and in Word (shared plan). Sized for a landscape page; on a portrait page numbers may run
  tight, and the manual 1–4 setting is still available. **If tables are still too wide, the user's next step is a smaller font
  for tables with more columns** (not done; not needed yet).
- **Blank cells (1.1.3).** `wxPar` has a new `markSz` option (paragraph-mark size); every cell paragraph of the vertical Word
  table uses the table's 7.5 pt, so empty cells no longer fall back to the 11 pt default and inflate rows. Verified in Word: blank cell
  size 7.5.
- **Parent-only table (1.2).** `ladOverrideLeaf(n)`: an **Existing**, non-Load, non-conversion-input item with a net change
  override entered and **no children** now counts as a parent in `ladSiblingPlan` (also in the Settings entry list), so it gets
  a table of CAPACITY, EXISTING LOAD, NET CHANGE, NEW LOAD, RESERVE with no child rows (screen and Word; it can sit among
  siblings or alone). Horizontal report: no change (the user confirmed it already shows these values).

Verified (test tree: generator, 4 buses, one Existing bus with an override and no children, CBs and loads): the override bus is a
member of the sibling table with its override as Net Change; alone as the root it yields one table with New Load = existing +
override and Reserve = capacity − new load, on screen and in Word; Word XML well-formed; first columns identical across tables; no
empty paragraph without a mark size; labels capitalised, ind 0; Word COM render of the generated document; console clean.

### Phase 2 — Summary tables, grid focus, Word connection (items 2.1, 2.2, 3.1, 4.1)

- **One table per section (2.1, Q1–Q3).** `buildWordSectionTables` (Load Analysis Summary) and `buildPdsWordTables` (Power
  Distribution Summary) still split the section into highest-order-sibling groups (`splitSectionGroups`), but now return one
  chunk of rows per group and `assembleSplitTable` joins them into a single `<w:tbl>`: the column header once (it repeats at the top of
  each page), each group's rows with "keep with next" (Revision 71 item 2.3), then the group's notes as full-width rows
  (heading "Notes", entries as before), then a thin 120-twip spacer row. The last row of every group has `keepNext` removed, so
  Word may break the page there; a group longer than a page still breaks inside it, as Word does. Note numbering and the
  notes' placement (after their own group) are as before. On-screen tables are unchanged.
- **One paragraph between AC and DC (2.2).** The extra spacer paragraph is gone in both builders (the Power Distribution Summary
  had the same doubling); each section's table is followed by its one closing paragraph, then the next heading.
- **Grid focus (3.1).** After a status-badge toggle the grid re-renders; focus is put back on that row's badge
  (`tr[data-nid] button[data-act=toggle-status]`), and the grid's own Tab handler (the badge is one of its row fields) then
  moves to the next/previous cell. An Installed-grid toggle moves the row to the other tab, so nothing is refocused there.
- **Word connection (4.1).** When connected, the Word Report dialog offers Sync, Load, Create New, **Connect Different…**
  (the existing connect flow: pick a file, then Sync or Load; cancelling the picker keeps the current connection) and
  **Disconnect** (confirmation; `disconnectWordDoc(true)`; the analysis is untouched). `.choice-btns` now wraps so five
  buttons fit.
- **Version 0.9.1.** `APP_VERSION` bumped; CHANGELOG entry; user guide updated; IT summary hash refreshed.

Verified: tree with three generators (three sibling groups), notes in two groups, a DC bus — AC and DC Summary are each one
table (and likewise the PDS), the XML parses, keepNext is cleared on the spacer/last row of each group and set elsewhere,
notes rows carry the right numbers, exactly one paragraph between AC and DC; the generated document opens in Word (AC and DC
Summary tables, 15 and 3 rows, rows of all groups in one table); dialog shows the five choices, Disconnect asks first, declining
keeps the connection, accepting clears it and hides the indicator; focus stays on the badge in the same row and a real Tab moves to
the next field; console clean. Not testable here: the real file picker behind Connect Different….

### Follow-up (version 0.9.2) — label column by section, CB and Notes columns, Notes header

Prompted by the first real use: AC detail sections have many value columns but few children, DC sections have more children
and fewer columns, so one label width doesn't suit both. Design interview, all four proposals accepted.

- **Label column** (`ladSibWordWidths`): **20 %** by default, **12 %** when the section's widest table has **more than 10 value
  columns** (sibling groups × value columns). Decided per section (AC / DC), shared by every table in the section. Because sibling
  count × column count can only total 10 or fewer, or 12 or more, this is effectively a two-state rule. On-screen widths unchanged.
- **CB rating 6.5 %** (was 5.5 %) and **Notes 5 %** (was 4.5 %): measured against standard Times New Roman, "(7.5 A)" needs
  ~21.7 pt and "(999 A)" ~23.5 pt, "Notes" in bold 7 pt ~16.7 pt (plus 6 pt of cell padding); at portrait margins of 0.5 / 0.8 / 1.0 in
  (usable 540 / 497 / 468 pt) the old shares were marginal or too narrow, the new ones fit all three.
- **Notes header 7 pt** (was 7.5 pt).
- **Auto siblings per table** unchanged (4 for up to 3 value columns, otherwise 3; the manual 1–4 setting remains).
- Verified in Word (portrait, margins 0.5 and 1.0 in; the intermediate 0.8 in case didn't apply): the Notes header and every CB rating on
  one line in all tables; AC leading columns 12/6.5/5 %, DC 20/6.5/5 %; label wraps to at most 3 lines (AC) / 2 lines (DC) in the
  test tree.

### Follow-up 2 (version 0.9.3) — 30 % label state, two-line sibling headers

- **Label column, third state** (`ladSibWordWidths`): 30 % when the section's widest table has **6 or fewer** value columns, 20 %
  for 7–10, 12 % above 10 (CB 6.5 % and Notes 5 % unchanged). Still decided per section and shared by every table in it, so a small
  table in a section with a wide one keeps the wide section's label width. Word only; on-screen widths unchanged.
- **Two-line headers** (`buildLadSiblingWordTable`): the sibling's name (with its Ø tag where it has one) on line one; line two
  carries `[ref des]`, `(rating A)` and, for an Installed item, "— Installed" (just "Installed" when nothing else precedes it).
  No line break when there is no extra information. Word only — the on-screen headers are unchanged.
- Verified: label 30 % at 2 and 6 value columns, 12 % at 12 (AC), parsed XML shows `AC Bus B<br>[B2]`, `AC Bus C<br>Installed`,
  `DC CB 0<br>[D0] (20 A)`, plain names unbroken; the generated document opens in Word.

## 84. Version 0.9.4 — Shared-TRU Phase Add/Remove, Load-Time Repair, Vertical Report Phase Tables

Two problems reported 2026-10-19 on a real project (Bombardier, "GEX SN 9090") saved by 0.9.3 that would not reopen. Diagnosed
with a loop built first: (a) the loader itself — `migrateLegacy` + `validateImport` on the saved JSON/Word file — which went red with
"the phases of "TRU 1 (ØA)" are only partly shared with the other analysis"; (b) a vertical-report scan for tables whose members have
different parents without being phase-mates of each other, which found "AC Generator 3 > AC Bus 3 (ØB) > AC 3 Cabin Feed (ØB)"
holding three phase-B breakers and "Fwd Lav Lights (ØC)" (under the phase C feeder). Regression loops: `tools/regression-checks.js`.

### 84.1 Cause and fix — TRU input phases on a shared TRU
- **Cause.** `doEditSaveTru` created and deleted additional TRU inputs (the "+ Parent" phases) on the current analysis only; a new
  input had no twin, a removed shared input merely un-linked its twin (which stayed behind). The TRU became "partly shared", which
  §76's import rule rejects; and Share can't repair it (the primary is already shared). In the user's file the phases had been added
  on both sides separately, so every TRU (TRU 1, TRU 2, Completion TRU) had only its phase A linked.
- **Fix.** `truMirrorPlan` / `truMirrorApply`: for a shared TRU, new input phases are created as twins in the other analysis (under the
  twin of the chosen bus, in the twin group, same label/order; per-phase Existing Load of every twin input rescaled so the totals
  carry on, as the dialog does on its own side); removed inputs are removed on both sides. Planned and refused up front when the new
  bus has no twin, or the twin bus already feeds an input of that TRU; one confirmation names what happens on the other side.
  Works from either analysis.
- **Repair on load.** `repairPartlySharedGroups` (end of `migrateLegacy`): for each phase group (TRU input phases included) that is
  only partly linked, link the unlinked phases to the unlinked phases of the other side's group with the same label and type under
  the twin of the same parent; if that doesn't make both groups whole, un-link the group on both sides (both copies stay). The
  user is told (`reportImportRepairs`: JSON, Word, Resume Previous) and must save again. Applied to the user's Word report:
  TRU 1, TRU 2 and Completion TRU relinked by label, zero phase violations.

### 84.2 Cause and fix — vertical report mixes phases
- **Cause.** `ladSiblingPlan`'s `processSet` built the next level's set from the children of every member of a unit, so lone
  items under different phases' parents (not phase-mates of each other) landed in one table whose path header names only the first
  member's parents.
- **Fix.** Children now go into a set per parent, except true phase-mate groups of children (a unit of several), which stay together
  in one table across the phases as before. Both the screen and the Word report use the plan.

### 84.3 Verification
Loops went red then green: adding phases B and C to a shared TRU through the real Edit dialog (both analyses `A,B,C` all linked,
no phase violations, twin parents A/B/C, total per-phase Existing Load equal on both sides), removing C (both `A,B`, output still
linked), adding C again from PCM; a damaged (B and C unlinked) file repaired on load; the vertical scan on a synthetic tree
(`CB B1, CB B2` under ØB and `CB C1` under ØC now separate tables, a three-phase "Sub Bus" group still one table). The user's real
saved Word report loads (3 repairs reported), 0 violations, no mixed vertical tables; the earlier JSON export (where the two sides
had different phase counts) loads with its TRUs un-shared. Clean console.

## 85. Revision 84 — Word Notes, Horizontal Detail, DC Accent, Presets, Dynamic Rounding, TRU Note (version 0.9.5)

Source: the Revision 84 request list (messages, 2026-10-22), items 1–6 (item 7, change tracking, is designed separately — see below). Design interview
2026-10-22; every proposal accepted, with one change to the DC accent.

1. **Hanging indent on Word row notes** (`wxNoteLine`, `wxPar` `hanging`): 0.15 inch (216 twips) — enough for a two-digit number at 8-9 pt; number, a
   tab, then the text; wrapped lines align under the text. All three Word note lists (Summary tables' notes rows, horizontal and vertical
   detail). General Notes keep their own indent. Verified in Word: left 10.8 pt, first line −10.8 pt.
2. **Horizontal detail, loads under Net Change** (screen `buildRptRow` 7th parameter `loadsInNc`, Word `buildWordDataRow` option `loadsInNc`): the
   `added` ("Installed (Removed)") group is filtered out of the horizontal columns; a Load's value shows in the Net Change columns (removed → parentheses,
   existing → "—"). The Summary tables and the vertical report still use the group.
3. **DC accent in the grids** (CSS `td.grid-col-type` gradient; `gridTypeCell` `--ind`): a 4 px square bar at the Type cell's far-left edge (every row now
   has the 4 px, so alignment is unchanged), the indent space (depth × 10 px) tinted a step brighter (.38; .5 on hover) ending at the badge's left edge; no tint on
   the identity columns. The tree pane is unchanged.
4. **Presets** (`PO_PRESETS`, `poApplyPreset`, `poDetectPreset`): **VA** = all AC groups VA only + algebraic VA; **Vector** = the earlier AC defaults + vector.
   The Settings dialog opens with the matching preset (or Custom); new projects (`freshState` `meta.vaMethod:'algebraic'`) and Reset to Defaults use VA;
   existing projects are untouched. DC columns aren't part of a preset.
5. **Dynamic rounding** (`fmtSig(n,digits,lower,upper)`; `rounding:{mode:'sig',digits,lower,upper}`): the "Significant digits" mode is labelled **Dynamic**.
   Below 10^digits the value keeps its significant digits but no finer than `lower` (0.001/0.01/0.1); from 10^digits up it is rounded to the nearest `upper`
   (1/10/100). New default 0.001 / 1; a stored rounding setting without `upper` (saved by Revision 78–0.9.4) reads as upper 10, so those reports are unchanged
   (checked against the old formula on 60,000 random values); ratings still use 4 digits, nearest 10.
6. **TRU transfer note** (`truXferNoteText`, `ensureTruNote`, `truNoteAttach`, `refreshNoteTemplates`, `fixTruNoteRefs`): a row-note bank entry
   `{tpl:'tru',cg:<convGroupId>}` whose text is regenerated on every `recalc()`: "<out name> DC loads transferred to <in names> using the formula VA = Wdc /
   (<efficiency> x <pf> x <number of inputs>)" (the " (IN)"/" (OUT)" suffixes are dropped; phased inputs read "TRU 1 (ØA, ØB, ØC)"; an output already named "… DC"
   isn't given a second "DC"). Created by the Add Item(s) dialog when a TRU is added and attached to every input and the output (Net Change, or New Load for an Installed
   TRU); input phases added in the Edit dialog (and their twins) get it too; a TRU received by sharing gets its own note in the other analysis; a duplicate gets a fresh one.
   Editing the note text in the Document tab or the Edit dialog drops the template (`tpl`/`cg`) so it becomes ordinary text. Existing TRUs don't get one automatically.

### 85.1 Item 7 — change tracking (designed, not yet built)
Agreed in outline (all accepted): a **project-wide baseline** of the inputs, taken at "Start tracking"; every reported number whose displayed (rounded) text differs from what
the baseline would produce is underlined (all four Word reports and their screen/Print counterparts); new items, renamed items and changed CB ratings underlined; deleted
items listed in the Document tab. **Pause**: edits made while paused are folded into the baseline (not marked), existing marks stay; **Resume**; **Accept All** (baseline := current);
**Revert All** (restore the baseline, after confirmation); **Stop** (discard). First version: All only; per-item Accept/Revert later; hovering a marked number on screen shows the
baseline value for manual undo. Still to decide: where the controls live and how the guide explains accept/undo. Delivery in stages after 0.9.5.

Verified: rounding examples (12,345.6 → 12,346 / 12,350 / 12,300 for upper 1/10/100; 0.01234 → 0.012 / 0.01 / 0 for lower 0.001/0.01/0.1); Settings dialog preset detection both
ways, Custom on a hand change, Reset → VA, Dynamic limit selectors shown/hidden with the mode; the Add dialog creates the TRU note (inputs and output) and it follows renaming,
efficiency and added phases (both analyses after sharing), a duplicate gets its own, hand-editing detaches it; horizontal detail on screen and in Word has no "Installed (Removed)" group
and loads under Net Change; grid screenshot shows the square bar, tinted indent and untinted identity columns; Word opens the generated report with the hanging indent. Clean console.

## 86. Change Tracking — Stage 1 (version 0.9.6)

Design interview 2026-10-22/23 (item 7 of the Revision 84 list); all proposals accepted, with the user's terminology and changes: buttons are
**Tracking On / Tracking Off / Accept All / Reject All** (no Stop Tracking — Accept All + Tracking Off covers it); no "changed since" legend in the Word
reports (screen only); row notes and references are tracked and restored too; Reject All warns what it can't restore (document properties,
Settings, general notes, the Word connection); overwriting an entry while Tracking is Off clears its mark and the marks of values recalculated from it.

**Model.** `state.track = {on, takenAt, baseline:{ap,pcm}}`, each baseline analysis `{nodes (inputs only), rootIds, rowNoteDefs, references}`
(`trackSnapAn`); saved in `snapshotState` and the Word hidden JSON (`track`). No marks are stored: `trackBaseView()` recalculates a copy of the baseline
(`recalcCore` on a swapped `state`, cached until the next `recalc`) so computed values compare like for like. `chgItem(n)` = new, or description / ref des /
status / type / parent differ; `chgCell(n,group,key,isPf,loadsInNc,fmtFn)` = the displayed text (`fmtRpt`, or `fmtN` on the Load Analysis Summary tab) differs from the
baseline's; compared on displayed text so invisible changes aren't marked.
**Tracking Off.** `recalc()` = `recalcCore()` + `trackFold()`: whatever changed since the previous recalculation is folded into the baseline (changed/added nodes copied,
deleted nodes removed, root order, note and reference lists by key) — so a new edit is never marked, an overwritten marked entry's mark and its dependents' marks clear, other
marks stay. The "previous recalculation" snapshot lives only in memory (`trackSeen`, tied to the project object so another project's snapshot is never used).
**Buttons.** `trackOn` (first time: takes the baseline), `trackOff`, `trackAcceptAll`; the Changes dialog shows counts (new / changed items, items with a changed number, deleted).
**Marks drawn in** (this stage): Word `buildWordDataRow` (Load Analysis Summary, Power Distribution Summary, horizontal detail; `wxRun` `u`), on-screen `buildRptRow` (horizontal
detail, Print) with class `rpt-chg`, and the Load Analysis Summary tab (`chgMarkCells`, `data-chg`).
**Import safety.** `sanitizeTrack` (end of `migrateLegacy`): shape, ids, item types, parents and node fields are checked like the project; damaged tracking data is removed with a
message (tracking off) rather than refusing the file.

Verified: no marks without a baseline; none right after Tracking On; an edit marks the item and its ancestors' totals (screen tab, Word summary and horizontal, Print, horizontal screen);
typing the old value back clears them; a new item and a rename are counted and marked; Tracking Off absorbs edits and clears the marks of an overwritten entry and its dependents while a
different tracked change keeps its marks; Tracking On keeps earlier marks; Accept All clears; JSON and Word round trips keep the baseline; damaged baselines (bad type, parent, root id,
field, date) are dropped with a note; the Word document opens with 32 underlined cells in the test. Not yet: vertical detail and PDS marks, note/reference marks and the baseline-value tooltip
(0.9.7); Reject All, per-item controls and the deleted-items list (0.9.8).

### 86.1 Stage 2 (version 0.9.7)

- **Vertical detail (screen + Word) and Power Distribution Summary (screen)** now mark cells (`chgTip`/`chgCell` per member and value group, per child and `added`/`nc`
  group; `chgMarkTd` for the PDS cells), plus the sibling header and the child names. The Word Power Distribution Summary already marked via `buildWordDataRow`.
- **Notes and references:** `makeAnnotator.annotate(rowNotes,rowRefs,node,group)` now returns `chg` (a note or reference newly attached to that item/group, `chgAttach`)
  and each list entry carries `chg` (a note whose text differs from the baseline's by key — `chgNoteChanged`; a reference entry whose bank record is new/changed —
  `chgRefBankChanged` — or whose comment is new — `chgRefComment`). Lists (screen `chgHtml`, Word `wxNoteLine(...,u)`), markers (`rpt-chg`, Word `u`) and the References lists
  (Word `buildRefsParas`, Print) underline accordingly. The vertical plan rows/members carry `markerChg`. Removed attachments aren't shown (no row to show them in; planned for the deleted list).
- **Tooltips (screen only):** `chgTip` ("Baseline: <displayed value>"), `chgItemTip` ("New item" / "Baseline: name "…", status …"), applied through `rptTd`, `chgMarkCells`/`chgMarkTd`
  (`data-chg` + `title`) and item spans.
Verified: no marks before tracking or right after Tracking On; an edit marks the vertical report (screen 11, Word 11), the PDS, the Load Analysis Summary tab and the horizontal detail with
the right tooltips; a rename shows the old name; editing a note's text underlines the list entry but not the marker; attaching a note to another item underlines that item's marker; a new
reference with a comment underlines its References entry and its note-list line (Word and Print); Accept All clears everything. Remaining: Reject All, deleted-items list, per-item
accept/reject (0.9.8).

### 86.2 Stage 3 (version 0.9.8)

- **Reject All** (`trackRejectAll`, with `trackPlan` for the confirmation): each analysis that has a baseline gets its nodes, root order, row-note bank and references replaced by clones of the
  baseline; an analysis created after the baseline is left alone (the dialog says so); `trackFixLinks` then drops any item/note/reference link whose twin is gone or doesn't link back.
  The confirmation counts items to remove / restore / reset and notes and references changed, and warns what isn't reverted: document properties, Settings and the VA method, general notes,
  the Word connection. Tracking stays in whatever state it was in.
- **Per item** (Edit dialog, `updateTrackItemButtons`): **Accept Change** (`trackAcceptItem`: baseline node := current node, the notes/references it cites accepted too, baseline child order
  rebuilt by `trackRebuildStructure`; refused while the item's parent is itself new) and **Reject Change** (`trackRejectItem`: every non-structural field restored from the baseline — not
  parent, type, links, TRU/phase membership — then `syncSharedFields`). A TRU's inputs and output are handled as a unit (`trackGroupIds`). A new item has Accept only.
- **Tracked Changes panel** (Document tab, `renderTrackPanel`): the deleted items of the current analysis (top-most of each deleted branch, with a count below it) with **Restore**
  (`trackRestoreDeleted`: plain items only — not TRU/phase/shared; needs the parent present) and **Accept deletion** (`trackAcceptDeletion`), and the notes/references removed from items or
  deleted from the banks.
Verified: a project with a changed value, a new item, a rename, a deleted item, an edited note and a detached note — Reject All restored node count, every node's inputs, computed totals and
note text and attachment exactly, and all marks cleared; per-item Reject restored one item's value and closed the dialog, buttons were absent on unchanged items and Accept-only on new ones;
accepting a new item adds it to the baseline (parent's child list too) and a later Reject All keeps it; accepting an item under an unaccepted new parent is refused with a message;
Restore brought a deleted item back at its place and Accept deletion removed it from the baseline; with items shared between the analyses, Reject All restored both analyses with all links
reciprocal, and with the second analysis created after the baseline it was left alone and its stale links were dropped; the project then reloads without errors. Change tracking is now complete.

## 87. Version 0.9.9 — Five Follow-Up Changes

Requested 2026-10-24 (all implemented as asked, no design questions needed):
1. **No row notes in the Power Distribution Summary** (screen `renderPowerDistSummary` `hasAnyAnnot=false`, no notes list; Word `buildPdsWordContent` `hasAnnot=false`/no `am`, `buildPdsWordTables` no longer annotates).
2. **TRU transfer note wording** (`truXferNoteText`): "… VA = Wdc / (0.85 eff. x 0.95 pf x 3 Ø)".
3. **Single input phase:** the "x N Ø" term is omitted when the TRU has one input ("… (0.85 eff. x 0.95 pf)").
4. **"Notes [Ref.]" heading** (two lines) in the Load Analysis Summary, the horizontal and vertical Load Analysis Detail and Print — screen (`buildRptHeader`, the vertical `notesTh`) and Word (`buildWordTblHeader`, the vertical header); not the Power Distribution Summary (which no longer has the column).
5. **Change tracking and references:** a row-note line that cites a reference with a comment is underlined only when the (reference, comment) citation is new or changed since the baseline (`chgRefComment`); a changed reference record no longer underlines it (the References list still does, via `chgRefBankChanged`).
Verified: PDS screen and Word have no Notes column/list while the other reports keep theirs; headings read "Notes" / "[Ref.]" in screen, Print and Word; single-input and three-input note text; a changed reference title/number leaves the row-note line plain and underlines the References list entry, and a new comment underlines the line.

## 88. Version 0.9.10 — User Guide Edits

Seven edits to the in-program guide requested 2026-10-24: (1) §3.2 ↻ note; (2) §4.1 older-converter sentence removed (latent development-only functionality is not described to users);
(3) §4.2 Net Change Override and children — worded to match the program (an Installed item with an override has no **+ Child**; for other items the Add dialog warns that children won't
change the total while the override stands); (4) §4.3 recast as "The Add Item(s) dialog" and a new §3.2 passage on adding from a grid (↳ inserts a blank editable row, `gridAddChildRow`;
**+ Item** opens the dialog; the **+ TRU (opens Add Item)** option, `GRID_ADD_TRU_SENTINEL`, opens it with that row as parent and TRU preselected); (5) §4.4 first sentence replaced;
(6) §7.3 "Load from Report" no longer mentions introduction / compliance / general notes; (7) general-notes mentions removed from §9 — and from the Reject All confirmation text,
for consistency. The latent functionality itself (hidden Document-tab fields and their Word content controls) is unchanged.

## 89. Version 0.9.11 — Moving an Unlabeled Item Keeps Phase Splits Below It

Reported 2026-10-25 with two saved files (an original and the same project after moving "AC Generator 1" to the top level): AC Bus 1 and everything split beneath it lost its phase
labels, in the Active Project and, through the mirrored move, in the shared twin branch in the other analysis (60 → 51 and 56 → 39 labeled items on the user's project).
**Cause.** `phaseOnAttach` (top-level case) and `phaseAfterReparent` called `clearPhaseSubtree` for *any* node landing at the top level or under an unlabeled parent. That is right for a labeled
node (its label was inherited or belonged to the split it just left) but wrong for an unlabeled node, whose branch can hold legitimate split origins (a split bus under a generator).
**Fix.** Both now clear only when the moved node itself carries a phase label. Verified with a loop that replays the real move through the Edit dialog (`tools/regression-checks.js`
`__moveLoop`, `__moveSynthetic`): the counts stay 60 / 56 on the user's file (0 phase violations), a synthetic split tree keeps its labels when its generator is moved to the top level and back under another
(shared) generator, and a labeled breaker moved to the top level still loses its label.

## 90. Version 0.9.12 — Unavailable Word Content Controls Disabled, Content-Control List in the Guide

Requested 2026-10-25. **Interpretation to confirm:** the request named `wu-intro`, `wu-general-notes`, `wu-references` and `wu-compliance`; the four hidden-field controls (Revision 70 §3.1) are
`wu-preparedby`, `wu-intro`, `wu-general-notes` and `wu-compliance`, while `wu-references` is live (Document-tab References, written by Create New Report and shown in the user's own report), so
`wu-preparedby` was disabled and `wu-references` left active. **Disabled** = `fillWattsUpXmlPart` no longer fills them, `WU_FILL_TAGS` no longer lists them (so they are never reported missing), and
`importDocx` no longer reads `wu-intro` / `wu-compliance` / `wu-general-notes` back; the underlying `state.meta` fields and their parsers (`buildBodyTextParas`, `buildGeneralNotesParas`,
`extractSdtText`) remain as latent code, and a document that still carries these controls keeps whatever they contain. Create New Report already omitted them (Revision 70).
**Message** (`syncToWordDoc`): "Synced, but some content controls were not found in this document.  See Help file for a list of available content controls, or use the "Create New Report…" option to create a file with all
the available content controls." — shown when anything expected (content control, custom property or part) was not found. **Guide:** new §7.4 with the tag table.
Verified on the user's real report: a sync left the four controls' content byte-identical (no project text leaked into them), filled `wu-make`, and showed the new message (that report has no `wu-tables`);
a freshly generated report syncs with no message; text typed into `wu-intro` in Word is not imported on Load. Note: the legacy download used where the File System Access API is missing (`generateDocx`, from the
bundled template) still contains those four controls with the template's own placeholder text, now never filled.

## 91. Version 0.9.13 — Word Sync Write-Permission Fix

Reported 2026-10-26: on a second computer the program could read (Load) but not write (Sync) a Word file, with nothing shown; not reproducible later on the original machine.
**Cause (code review, not reproduced).** `syncToWordDoc` called `handle.requestPermission({mode:'readwrite'})` outside its `try`, after the "This will update … Continue?" `confirm()`.
Reading a file never needs write permission, which is why Load worked; the permission request needs transient user activation (a recent click), so a pause on the confirmation (or any delay)
could make the browser reject it, and the uncaught rejection produced no message at all.
**Fix.** `ensureWordWritePermission()` (query first; request only if not granted; all errors caught, explained and logged to the console) is called right after Sync is chosen, in both
places that offer it (`doWordReportAction`, `connectExistingWordReport`), before the confirmation, and again inside `syncToWordDoc` (a no-op once granted). "Sync failed" now includes the
error name and a pointer to the console; `loadFromWordDoc` explains a failed read. User guide §8 has a troubleshooting row.
Verified with simulated file handles: a refused request (SecurityError) shows the explanation and writes nothing; an already-granted permission is not requested again; prompt → granted syncs;
denied shows the old message; a browser without `queryPermission` still works; a write error shows "Sync failed: NotAllowedError — …"; a failed read on Load is explained; from the Word Report dialog the
order is query → request → confirmation → write. Not verified on real hardware (the browser pane cannot use real file pickers).

## 92. Version 0.9.14 — Word Sync When the Browser Refuses the Permission Request

Reported 2026-10-28 from the second computer (Chrome and Edge, no "FileSystem" browser policy): after Connect Existing (or reconnecting) every sync failed with *SecurityError: Failed to execute
'requestPermission' on 'FileSystemHandle': Not allowed to request permissions in a third-party context*; a report just created with Create New Report synced fine.
**Why those differ.** Create New Report's handle comes from `showSaveFilePicker`, which grants edit access, so `queryPermission` says 'granted' and no request is ever made; a handle from `showOpenFilePicker`
(default read mode) has to *request* edit access before the first write, and on that machine the browser refuses the request itself. The cause on that machine (a page the browser treats as third-party)
is not established — the program cannot see it; suggested checks: open `watts-up.html` directly in its own tab, and the console values `window.top===window` and `location.href`.
**Fix.** `connectExistingWordReport` passes `mode:'readwrite'` to the picker (Chrome/Edge 108+; ignored elsewhere), so edit access is granted at pick time; and `ensureWordWritePermission` falls back, when the request
throws, to a `showChoiceDialog` ("Edit access needed" — its button click supplies fresh user activation) → `showOpenFilePicker({mode:'readwrite'})` for the same file, switching the connection to the re-picked handle
(a different file name asks first). Cancel or a dismissed picker changes nothing; any other picker error is explained.
Verified with simulated handles: refused request → choose again → synced through the new handle; cancel; picker dismissed; a different file declined and accepted; another picker error; Connect Existing passes
`mode:'readwrite'`; the already-granted path is unchanged. Not verified on the second computer.

## 93. Version 0.9.15 — User Guide: Run the Program from a Local Drive

**Finding.** The second-computer Word-sync failure (§91, §92) was caused by running `watts-up.html` from a network drive. Run from the local C: drive, the
same computer read and wrote Word files on the network drive. The program code was not at fault (0.9.13 and 0.9.14 remain as defensive hardening).

**Change (guide only, no program behavior change).**
- §1.1 "What you need": a bullet saying the program file belongs in a local folder; running it from a network drive, mapped drive or UNC path may prevent syncing to a Word report; Word reports and
  project files may stay on the network.
- §8 Troubleshooting: a new first row for permission / "third-party context" failures (run from a local drive, then Connect Existing… again), and the older Sync row now points to §1.1.

## 94. Version 0.9.16 — File Dialogs Open in the Last-Used Folder

**Problem.** Revision 70 gave every picker the same `id` (`watts-up-files`) so Chrome would remember the last folder, with `startIn:'downloads'` for first use. On the
user's machines the dialogs still opened in a fixed folder (suspected cause: pages opened from a `file://` address, where the browser's id memory is not kept).

**Decision (user, "remember across sessions").** Keep a reference to the last picked or saved file and use it as `startIn`.

**Implementation.**
- `wuRememberPicked(handle)` keeps the last file handle in `wuLastPicked` and in IndexedDB (database `wattsup_files`, store `handles`, key `lastPicked`); `wuLoadLastPicked()` reads
  it at start-up (only when the File System Access API and IndexedDB exist). A FileSystemFileHandle holds no file contents and grants no access by itself.
- `wuShowOpenPicker(opts)` / `wuShowSavePicker(opts)` wrap `showOpenFilePicker` / `showSaveFilePicker`: with a stored handle they pass `startIn:<handle>` (no `id`); without one they use
  `WU_PICKER_OPTS` as before. A picker error other than Abort/Security/NotAllowed while a handle was in use is retried once with `WU_PICKER_OPTS` (and the memory dropped); every successful pick
  is remembered. The five picker calls (Export JSON, Create New Word report, Connect Existing, the Choose-the-File fallback, Open) use the wrappers.
- Failures anywhere in this (no IndexedDB, private mode, stale handle) are swallowed: the dialog opens in the browser's default as before.
- A typed default path is not possible: browsers do not let a page choose a folder by path.

**Documents.** User guide §6.4 (new; New becomes §6.5); IT summary §3.3/§3.4 and the storage list now name IndexedDB and what it holds.

**Verified** in the browser pane with a stand-in file handle: first use passes the old options; a pick is stored and survives a simulated restart; both pickers then pass `startIn` the stored handle;
a refused `startIn` retries with the old options; Abort propagates and keeps the memory. Not exercised with the real native dialog.

## 95. Version 0.9.17 — Fine Vertical Borders Between Unit Columns in Word Tables

**Request.** In all Word tables with column groups (capacity, existing load, load, net change, new load, reserve), a fine vertical border between the unit columns of one group
(for example VA | W), the same thickness as the horizontal row boundary; keep the heavier lines at the outer edges and between groups; no visible border between the description and rating
columns of the summary and detail reports (`wu-tables`, `wu-tables-pcm`).

**Implementation.**
- `wxTc`'s `leftBdr` now takes `true` (the heavy 1.5 pt rule, `sz=12`, `777777`, between groups — unchanged) or `'fine'` (`sz=4`, `dddddd`: exactly the table's `insideH` row line).
- The value columns that are not the first of their group pass `'fine'`: `buildWordTblHeader` (sub-column label row), `buildWordDataRow` (values and em-dash cells) — used by the Load Analysis Summary, the Power Distribution
  Summary and the horizontal Load Analysis Detail, each with their PCM twins — and `buildLadSiblingWordTable` (header, blanks and values of the vertical report, between the units of one sibling).
- Group header cells (which span their unit columns), the description, rating and notes columns, and the full-width note/banner rows are unchanged. The description and rating cells carry no vertical border (table `insideV` is `none`).
- The color matches the row lines on purpose (the request named thickness only); change `dddddd` in `wxTc` to darken the vertical lines alone.

**Verified.** A report generated from the sample project and opened in Word through COM: in the summary, PDS and vertical-report tables the group-first columns read as 1.5 pt / `777777`, the second unit
column of each group as 0.5 pt / `dddddd`, and the rating column's left border is none.

## 96. Version 0.9.18 — Button Names, Sibling Switching, Existing Leaf Tables, TRU Copy Notes, No Child Under an Override

Requests 1, 2, 4, 6 and 7 of the 2026-11-05 list (3 and 5 are §97). Decisions taken in the /grill-me round: the user chose **OK** (Edit Item), **Add** (Add Item(s)) and **OK** (grids, instead of the proposed "Done"); everything else as proposed.

1. **Button names.** `#btn-save` is labelled OK in `openEdit` and Add in `openAdd`; the grid footer's `data-grid-save` is OK. "Accept" was avoided because the Edit dialog already has Accept Change / Reject Change for change tracking.
   The one message that told the user to "Save" the parent change first now says to click OK.
2. **Existing items in the vertical detail.** `ladExistingLeaf(n)` (was `ladOverrideLeaf`, which required an override) is true for any Existing, non-load, non-TRU-input item without children; `ladSiblingPlan`'s `isParent` and the
   Settings entry list use it, so such an item gets a table beside its siblings (same siblings-per-table rule, screen and Word). The horizontal report is unchanged (these items are already rows there). Installed items without children are not included.
4. **TRU copy note.** `duplicateBranch` now calls `fixTruNoteRefs()` after `reconcileConvGroups`, as `duplicateNodeById` already did, so copied conversion members drop the original's `{tpl:'tru'}` note and get one of their own.
   Reproduced first with the sample project (after a branch duplicate four copied TRU members cited the originals' notes and no new note existed), then verified (four notes for four groups, none foreign).
6. **Switching siblings.** `efFormSig()` fingerprints the Edit dialog (all inputs/selects, collected notes and references, phase drafts) when it opens (`efOpenSig`); `efSwitchSibling` compares at click time and, if different, asks Yes / No / Cancel.
   Yes runs `doSave()` and switches only if the dialog closed (a refused save leaves it open); No closes and switches; Cancel does nothing. Unchanged: switches without asking. No false positives on a TRU, feeder, Installed breaker or root.
7. **No ↳ under an override.** `gridActionsCell`'s `canAddChild` uses the new `ncOverrideEntered(n)` (any of A/VA/W/VAR typed; a cleared AC override object whose fields are all blank does not count), for Existing and Installed items alike.

**Verified** in the browser pane with the sample project (button names, Yes/No/Cancel paths, the child button with no override, a blank override object and a real one, the two Existing leaf items now having tables, the Word vertical builder, the TRU copy check above).

## 97. Version 0.9.19 — Voltage / AC-DC Down the Branch, and TRU Input / Output

Requests 3 and 5 of the 2026-11-05 list (the rest are §96).

**Request 3.** A root's voltage / AC-DC change reached only the first level. Cause: only a root (and a conversion output's voltage) holds its own value; a child's stored value was set when it was created, and the grid / Edit dialog only *display* the parent's
(`gridVoltAcdcInfo`). Children's stored values drive the calculations, so nothing below the root changed.
- `voltAcdcWalk(nodes,rootId,V,AC)` returns the `targets` (items to receive the value) and `issues`. A conversion input takes the voltage only and the walk stops there (the output keeps its own voltage and branch); a conversion input whose type needs
  the other AC/DC (`CONV_IN_ACDC`) is an issue, and so is a phase-labeled item under a change to DC. `voltAcdcApply` writes the targets.
- `applyVoltAcdcChange` (grid root row voltage / AC-DC fields) and the Edit dialog's `doEditSave` (only when the field is editable per `gridVoltAcdcInfo`) run the walk first. **Decision changed while building:** the /grill-me round offered "apply to everything else, skipping
  the invalid items"; that would leave a TRU hanging off a DC bus, so any issue now refuses the whole change with an alert listing the items (`voltAcdcConfirm`), which the user can resolve by changing or moving them first. A voltage-only change has no issues.
- A conversion output's voltage (TRU save, the other conversion types' Edit paths) is passed down its own branch the same way.
- `repairVoltAcdcInheritance` (load): for every root and conversion output, targets whose stored value differs are corrected, noted in `importRepairNotes` ("N item(s) below "X" did not follow its voltage / AC-DC…"). Values entered are not converted; they are re-read under the new voltage / AC-DC
  by the normal calculation (DC items keep amps, AC items keep W / VAR).
- Verified with the sample project: 115 to 230 V reaches all 19 AC items and leaves the 28 V DC side alone; AC to DC is refused (lists the seven TRUs) with nothing changed; a TRU output 28 to 24 V reaches its feeder and breaker; a copy of the file with the root at 200 V and children at 115 V opens
  with 16 items corrected; a clean file loads with no notice. The Edit dialog's save and refusal were exercised too.

**Request 5.** `calcConvPairRow` with values on both sides keeps each as it is, so Calculate's "Recalculate IN?" re-wrote what IN already held, and Save kept whatever was typed on each side without comment.
- `efTruRowPlan(key)` (`cap` / `ld`): the side the user changed (`efTruFieldChanged`, which now also snapshots the four OUT fields) is the source; if neither or both changed, the side shown (`efConvView`); a side with no values hands over to the other. The other side is derived from the source alone.
- **Calculate:** fills the source side's blanks; if the other side is blank or already agrees (0.2 % / 0.001), it is filled silently; otherwise it asks and then overwrites that side's fields (phase and total for IN). Blanks used to prompt too.
- **OK:** `doSave` (now async) asks `efTruSavePrompt` first when exactly one side of a row was changed and the other differs: **Recalculate** (the source is the only input of `calcConvPairRow` for that row), **Keep As Entered** (stored as typed, as before) or **Cancel**. `efSwitchSibling` awaits it.
- Verified with TRU 1 (A) of the sample: OUT capacity 100 A / 2800 W then Calculate gave IN 3467.49 VA total (= 2800 / (0.85 x 0.95)); OK with OUT existing load changed: Cancel kept the dialog open, Keep As Entered stored only OUT, Recalculate set each IN phase to 700 / (0.85 x 0.95) / 3; a consistent TRU gives no question.

## 98. Version 0.9.20 — Amps and Power After a Voltage Change; Warning W7

**Problem.** The 0.9.19 cascade changes an item's voltage but not the amps, VA and watts entered beside it, which were consistent only at the old voltage (the user found this testing the cascade). Considered: leaving it with a note, refusing the change, prompting, warning.
The user chose a prompt plus a warning ("items 1 and 2" of the proposal), without the per-field default rule.

1. **W7** (`ampsPowerMismatch`, called from `warnNode`): for capacity, existing load, load value and net change override, A x V against VA (AC) or W (DC) when both are present and the item has a voltage; tolerance max(1 % of the larger, 0.05). A group missing either figure is not judged.
   Shown like the other warnings (yellow row / banner). The sample project and both analyses produce none.
2. **The question** (`voltRebaseAsk`): `voltRebasePlan` lists the items the change touches that carry entered values (`rbEntered`: a non-zero A, VA or W in a group that applies to the type), taken before anything is written; if there are any the user picks
   **Keep Power** / **Keep Amps** / **Leave As Entered** / **Cancel**. `voltRebaseApply` then rewrites those groups with `rebasePow` (Keep Power: capacity through `computeCapacity` from the power, other groups through `calcAcPowerGroup` / `computeDcGroupValue` from W, VAR, VA, pf;
   Keep Amps: from the amps, keeping the pf of an AC group). It handles an AC/DC change as well (AC to DC keeps real power or the amps; DC to AC starts from W or the amps at unity pf).
   - Grid root row: `applyVoltAcdcChange` (now async; `gridFieldChanged` awaits it) includes the root itself.
   - Edit dialog: `doSave` asks (after the invalid-change refusal would apply, it does not ask), `doEditSave` rebases the root and the branch after `updateNode` and recalculates again.
   - TRU: a changed output voltage asks in `doSave`; `doEditSaveTru` rebases the output's own capacity / existing load (after they are stored) and the branch below it. For the other conversion types' Edit paths the cascade stays and W7 does the flagging.
3. **Verified** with the sample project: changing the root 115 to 200 V with Keep Power leaves every VA and recalculates the amps (TRU 1 (A) capacity 15.08 A to 8.67 A at 1733.7 VA); Keep Amps leaves the amps (VA 3015.2); Leave As Entered gives W7 on all 19 AC items; Cancel changes nothing.
   Edit dialog on the root with Keep Power: root capacity 160000 VA / 800 A at 200 V, no W7. TRU output 28 to 24 V: Keep Power gives 4200 W / 175 A, Keep Amps 3600 W / 150 A, Leave gives W7 on the output and its two children. Unit checks of `rebasePow` for AC/DC flips.

## 99. Version 0.9.21 — Common Installed / Removed Loads Share a Row (Vertical Detail)

**Request.** In the vertical Load Analysis Detail, installed and removed loads with the same status, description, reference designator, notes and references under several sibling items should be one line, with each sibling's load under that sibling
(example: a load line "Installed Loads", no ref des, no or the same notes and references, entered under several siblings).

**Implementation.** In `ladSiblingPlan`'s child-row builder (shared by screen, print and Word), a child that is a Load with status installed or removed (and not already placed in a phase-group row) gets a merge key
`status ~ description (trimmed) ~ ref des (trimmed) ~ notes (bank key + group, sorted) ~ references (key + comment + group, sorted)`. The first sibling to have such a load creates the row; later siblings' matching loads are added to it as further `kids`
(`memberIdx` already told the renderers which column group a kid belongs to, as it does for phase-mates, so neither the screen nor the Word builder changed). A sibling with several loads of one key fills the rows in order: its first with the first row of that key, its second with the second.
Rows appear where their first member appears. The row's note markers are the merged markers of its kids; a merged row names the load by its description (`plainName`), as phase-mate rows do.
- Matching is exact apart from surrounding spaces (case counts). Notes are compared by their note-bank entry, so two separately typed notes with identical text count as different, as they are numbered separately.
- Only loads are merged; other installed or removed items (a new breaker, say) keep a row per sibling.

**Verified** with a synthetic project (three breakers, loads "Installed Loads" 100 / 200 / 300 under them, a unique load, a second "Installed Loads" on one, one with a reference designator, removed loads under two): one shared row with three values, the second same-named load on its own row, the ref-des load on its own row, "Removed Loads" shared between two siblings.
With a common note on two of the three, those two share a row (marker 1) and the third has its own (marker 2). Screen table and Word builder both render; the sample project's table counts are unchanged; both regression loops pass.

## 100. Version 0.9.22 — "Dated" Before a Reference Date

**Request.** If a reference has a date entered, preface the date in the reference list with "Dated ".

**Implementation.** The two places that print a reference's date (the on-screen / print References list in `buildPrintR10`, and the Word references paragraphs in `buildRefsParas`) now print `Dated <date>` instead of the bare date. The date text itself is shown as entered; a reference with no date is unchanged.
Also confirmed with the owner (0.9.21 follow-up): merging common installed / removed rows stays limited to loads; multi-phase breakers already share a row as phase-mates.

**Verified** in the browser pane: the Word paragraphs read "Rev. B.  Dated 1998-09-08." and the printed list reads "Revision B. Dated 1998-09-08."; a reference without a date prints as before.

## 101. Version 0.9.23 — Print Report and Word Summary Tables: Headings, Grouped Notes, Page Breaks, Level Lines

**Request.** For the Print Report and the Word `wu-tables` / `wu-tables-pcm` tables: (1) "Analysis" instead of "Summary" in the headings; (2) row notes after each highest-level sibling with its descendants (the Aircraft Total goes with the first);
(3) in Word, no "Keep with next" on the blank row before the second and later of those siblings; (4) in Word, solid lines where the table steps from a lower level back to a higher one, heavier for higher levels.

**Finding.** Word already did (2) and (3) when the Aircraft Total was a section's only top-level item. With a second one (an inverter's AC output), `splitSectionGroups` grouped by top-level item, so the Aircraft Total's children shared one group.

**Decisions (all as recommended).** The Aircraft Total always splits at its immediate children, other top-level items form their own groups, and a DC section fed by several TRUs is unchanged. The Print Report lists notes as full-width rows after each group, numbered in page order (a note used twice is listed twice under one number),
repeats Installed / Removed labels at a new group, and avoids page breaks inside a group. Line widths by the level of the item stepped back up to: 3 pt (top), 2.25, 1.5, 1, then 0.75 pt. The heavy line precedes every new group. The Power Distribution Summary does not change.

**Implementation.** `splitAnalysisGroups` (the new grouping, used by the Word summary and the Print Report; the Power Distribution Summary still uses `splitSectionGroups`). Print: `buildSectionRows` returns one `<tbody class="rpt-split">` per group with its notes; `buildAnnotationMap` and the end-of-report Notes list are gone.
Word: `wxStepRule`, a `rule` option on `wxTc`, and `rule` per chunk in `assembleSplitTable`. Both build the AC and DC sections in page order so note numbers follow it.

**Verified** in the browser pane with a project that has an AC inverter output behind a DC bus; the Print Report printed to PDF with Edge (groups kept whole, header repeated); a generated report opened in Word (headings, line widths, "Keep with next" off on the blank rows between groups). Both regression loops pass.

## 102. Version 0.9.24 — Installed (Removed) Merged into Net Change in the Print Report and Word Summary Tables

**Request.** In the Print Report and `wu-tables` / `wu-tables-pcm`, merge the "Installed (Removed)" column group into "Net Change", as in the horizontal detail tables. The grids and the browser's Load Analysis Summary keep their load columns.

**Implementation.** Both drop the `added` columns and pass `loadsInNc` to the shared row builders (`buildRptRow`, `buildWordDataRow`), as the horizontal detail does; `buildWordSectionTables` now passes `loadsInNc` on to its rows.
No report has the `added` column group any more, but the vertical detail still used its Report Settings ticks to choose the units of load rows (see §103). The VA and Vector presets and the defaults tick the same units for both groups.

**Verified** in the browser pane (Print Report and Word XML: installed value, removed value in parentheses, AC and DC) and in a generated report read through Word; both regression loops pass.

## 103. Version 0.9.25 — Installed (Removed) Tick Boxes Removed

**Request.** Remove the Installed (Removed) tick boxes from Report Settings.

**Finding.** They still had one use: the vertical Load Analysis Detail (screen, print, Word) showed Load rows in the units ticked there. Those rows now use the Net Change ticks, like the other reports.

**Implementation.** The two dialog rows and the code that filled and read them are gone; `added` is no longer a column group (`AC_GROUPS`, `DC_GROUPS`), a preset group or a Select All group. The stored report settings keep an `added` entry that mirrors `nc` (set in `applyPrintOpts`, present in `defaultPrintCfg`),
because earlier copies of the program read it when opening a project. A stored `added` that differs from `nc` is now ignored.

**Verified** in the browser pane: the dialog rows are gone, preset detection and Select All work, vertical detail load rows follow Net Change on screen and in Word with a stored setting where the two differed; both regression loops pass.

## Appendix A: Future Enhancements

- Three-phase AC circuit support — see §74–§78 (TRU phase-mates, whole-group sharing, vertical report
  layout and the phase unbalance warning done). Long-term deferral, very low priority: splits on
  conversion AC outputs (the AC side of an inverter or frequency converter can't carry phase labels yet).
- Multiple flight phases / scenarios (Takeoff, Cruise, Approach and Landing, Emergency,
  generator failure, etc.)
- Load intervals (instantaneous, 5-sec, 5-min, 15-min, continuous)
- Print settings: user-defined rounding schedule
- Restrict Watts-Up-exclusive sections in the Word document so users can adjust formatting
  but cannot overwrite generated content (references list, analysis tables). Mechanism:
  `<w:lock w:val="sdtContentLocked"/>` on the relevant content controls, optionally combined
  with `<w:documentProtection>` allowing formatting-only changes in those regions.
- Incorporate the Power Distribution Summary and Load Analysis Detail reports (§20.3–20.4)
  into the Word document export.
