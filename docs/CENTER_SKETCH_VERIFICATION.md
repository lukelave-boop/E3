# Centered sketch verification

Local Windows testing passed 576 focused checks, including offscreen Qt,
project compatibility, history, job generation, framing and templates. Ruff
and compileall passed. A second automated run with a hidden native Qt window
used the mouse and keyboard to place an 80 × 40 mm rectangle and a linked
6 mm circle. Dragging the upper right corner to a width of 120 mm shifted the
center by 20 mm. The circle followed without changing diameter. Undo restored
the original dimensions and center.

The broader local run showed failures under investigation at branch creation.
Refer to the branch CI results for the supported Windows configuration.
Before release, verify both placement tools on an interactive desktop,
including snapping over artwork, Shift to skip a link, undo and reopening.
Check an assigned operation with output disabled before editing layer settings.
No real camera, controller, motion or laser testing was performed.
