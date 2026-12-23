# Centered sketch verification

Local Windows testing passed 576 focused checks, including offscreen Qt,
project compatibility, history, job generation, framing and templates. Ruff
and compileall passed. A second automated run with a hidden native Qt window
used the mouse and keyboard to place an 80 × 40 mm rectangle and a linked
6 mm circle. Dragging the upper right corner to a width of 120 mm shifted the
center by 20 mm. The circle followed without changing diameter. Undo restored
the original dimensions and center.

A broader local run exposed a dependency on the main window in distribution
and trace edits. After the fix, all 78 targeted distribution, trace, menu
and sketch tests passed. Local build-script timeouts and a temporary Git
clone failure interrupted the full run. Refer to branch CI for the supported
Windows environment.
Before release, verify both placement tools on an interactive desktop,
including snapping over artwork, Shift to skip a link, undo and reopening.
Check an assigned operation with output disabled before editing layer settings.
No real camera, controller, motion or laser testing was performed.
