# Centered sketch verification

## Independent review checks

The following cases exercise the review of branch revision 32a392b. All
hardware-dependent paths remain disabled or use explicitly injected test
fixtures. The Windows desktop workflow runs the same tests in CI.

| Area | How to verify | Expected result |
| --- | --- | --- |
| Template compatibility | Save both assigned shapes as one template and try opening it in E3 0.8.72. | The old reader rejects schema 2. Ordinary schema 1 templates still open. |
| Resizing | Reopen the pair and resize the 80 x 40 mm rectangle to 120 x 40 mm from the right. | The X center moves from 40 to 60 mm and the hole stays 6 mm across. Undo and Redo move both shapes. |
| Transfer | Try to remove a hidden, disabled, zero-power or lower-power layer whose fallback has output on at 85%. | Removal is refused. Explicit assignment and profile changes require confirmation. Cancel leaves the document and history intact. |
| Order | Delete two earlier layers, assign a Cut after Engrave, move it, undo, redo and reopen. | The Cuts rows match the generated layer sequence and powered blocks with optimization on or off. |
| Gestures | Cancel a drag with Escape or switch tools during a resize. Click twice without movement. Move an edge outside the bed. | All linked previews reset together. A repeated click alone creates nothing. Invalid dimensions remain visible for correction. |
| Draft history | Try Save, Save As, Save Template and Undo during entry. | Save waits for the draft to end. The first Undo cancels the draft and preserves the previous committed edit. |
| Artwork | Place the pair over an imported PNG and move the bitmap. | The sketches stay put. Guides add no job output. |

## Compatibility check

The unmodified template reader at c8ed695 (0.8.72) opened the original
schema 1 file and dropped the center reference. With the revised writer
the same reader reported `Unsupported template schema 2; expected 1`. The
new reader also accepts valid earlier schema 1 links and upgrades them
on explicit resave. Check the [template format](CUT_TEMPLATES.md#template-format)
before exchanging files with an older desktop.

## Coverage

The regression files include `test_sketch_templates.py`,
`test_layer_transfer_safety.py`, `test_layer_profiles.py`,
`test_desktop_layer_profiles.py`, `test_desktop_sketch_review.py`,
`test_desktop_sketch_reopen.py` and `test_desktop_sketch_canvas.py`.
The original milestone also passed a hidden native Windows Qt placement
and drag check. Operator testing on an interactive desktop remains pending.
No real camera, controller, motion or laser testing was performed.
