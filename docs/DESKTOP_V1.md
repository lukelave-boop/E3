# E3 native desktop v1 foundation

## Draw a circle or center rectangle

Choose **Center rect** or **Circle** in the drawing toolbar. With the canvas
focused, press **R** or **C** respectively. The existing **Alt+E** shortcut now
selects Circle. The original **Rectangle** tool still draws between opposite corners.

1. Click the center over the workpiece or artwork. Move to see the size.
2. Click a corner for a rectangle or a point on the edge for a circle. You can
   also drag from the center and release. To enter an exact size after placing
   the center, type the diameter and press Enter. For a rectangle, type width,
   press Enter, type height and press Enter. Use decimal millimetres while drawing.
3. The tool stays active for another shape. Escape, right-click or choose Select
   to stop drawing. An unfinished preview never creates an object.

A second click at the starting point needs a typed dimension. An edge outside
the work area shows a warning and leaves the size editable. During placement,
**Undo** cancels the unfinished shape first. **Redo** becomes available again
when the draft ends if a previous edit can be redone. Save, Save As and Save
Template leave the current entry intact. Finish or cancel the shape and save
again. Canceling a drag or switching tools during a resize restores linked
objects together.

To put a 6 mm hole in an 80 × 40 mm rectangle, draw the rectangle, choose Circle
and hover over the rectangle center. When the link indicator appears, click,
type **6** and press Enter. Hold Shift at the first click for an independent
circle. A background image does not acquire a link just because you draw over it.

Choose Select to edit the rectangle. Drag a corner to change its size while
keeping the opposite corner fixed. The hole follows the new center and keeps
its diameter. Edit the circle’s **Diameter** separately. To move just the circle,
select it and choose **Detach center** in **Shape**. Undo restores the link.
Deleting the rectangle detaches retained circles. Duplicating both shapes links
the copies to each other. A locked circle blocks changes that would move it.

### Assign a guide to a job

A dashed teal guide stays out of jobs, framing and cutting templates even on a
layer with output enabled. Changing its layer alone keeps it a guide. Select one
or more unlocked guides and open **Guide** above the canvas. **Raster** covers
the enclosed area. **Vector** and **Cut** trace the outline on separately named
Line layers. Each assignment creates a layer with output off and zero power.
Review speed, power and passes in **Cuts** before enabling output. Regenerate
and review the job. Undo restores the guides and removes their new layer.

**Cuts** lists operations in job order. New operations go after the last row
even after earlier rows are removed. Move a row up or down to change the order.
Hidden, disabled and empty operations do not produce output.

If removing a layer would enable its artwork or increase power, E3 blocks
removal. Assign the artwork directly to a suitable layer first. Reassignment
and loading a layer profile ask for review before enabling output, increasing
power or raising the applicable power correction. Cancel leaves the assignments
unchanged. A new layer added with artwork selected starts disabled at zero power.

Projects containing sketch guides or circles use schema 7 and require an updated
desktop to reopen. Keep a separate copy if another PC runs an older version.
Projects without these records continue to save as schema 6. Opening an older
project preserves existing ellipses and creates no inferred links.
[Sketch templates](CUT_TEMPLATES.md#template-format) have their own schema 2
requirement for sketch circles. Other templates remain compatible with schema 1.

The runtime strip now separates **Stop job** from the red software STOP. After
normal Stop, wait for **JOB STOPPED**, change settings, regenerate, review and
Start a fresh job. Buffered moves finish before output-off; a paused job asks
before resuming that tail. Measured focus is retained only after verified
clearance. **Take control** recovers controls for an unowned running/paused Pi
job without resetting it. See [job controls](JOB_PAUSE.md).

## Fit an arc

Select one unlocked vector path or polygon, then open **Shape → Fit arc…**.
In the enlarged preview, pick the start and end of the edge to replace. For a
closed outline, the opposite-side control chooses the other route between the
endpoints. Review the original selected span and proposed arc, radius and maximum
movement. **Apply** creates one normal Undo/Redo step; **Cancel** discards the
proposal. A rejected or stale proposal cannot be applied. Images must first be
traced to vectors. See [arc fitting](OBJECT_TRACE.md#fit-an-arc-on-an-existing-vector).

The current desktop clarity pass supersedes the historical icon-only rail below:
drawing tools and Capture / Generate / Preview show names, the Cuts editor labels
its selectors and distinguishes job inclusion from canvas visibility, and dropdowns
and number steppers have visible indicators. **File → Import…** now opens the
[file picker](DESKTOP_UI.md#import-artwork) directly.

## Align with object transparency

Select one or more objects, then use **Transparency** above the main viewer.
Drag the slider or enter a percentage: **0%** is fully visible and **100%** hides
the artwork. Selection outlines and transform handles remain visible, and fully
transparent objects can still be selected. This works for images, vectors,
groups and selected locked objects. The camera's opacity is independent.

Each object keeps its value through deselection and ordinary edits for the open
project. Selecting objects with different values shows **Mixed**; changing the
control assigns the chosen percentage to all selected objects. **Reset all**
restores every object's transparency to 0%, including deselected objects.
Layer visibility still controls whether an object is shown.

Transparency is an alignment aid only. It does not change image pixels, project
data, undo history, laser power, generated paths or the exact-job Preview.
Values reset when a different project is opened and are not saved in `.e3laser`.

## Engraving image workspace

**Objects → Image → Edit image for engraving…** opens local exclusion/restore,
automatic trace preview, manual polygon/curved pens, editable nodes/handles,
before/after comparison and optional aligned vector snapshots. Follow the
[engraving editor usage guide](ENGRAVING_IMAGE_EDITOR.md). Projects now save schema
6; older E3 versions cannot load these files. New outlines use disabled zero-power
layers and require explicit cutting-operation assignment.

## Clean an image background

Select one unlocked image, then choose **Objects → Image → Clean background…**.
Enable **Clean background**, adjust **Tolerance**, and inspect Before/After.
Tolerance is distance from white: 5 includes grayscale brightness 250–255;
0 includes only pure white. Range is 0–64. Higher values can whiten light artwork
that connects to an outside edge. Enclosed highlights are preserved.
Scroll to zoom, drag to pan both views, or use Fit / 100%. Apply commits one
undoable edit; Cancel discards the draft. Disable the checkbox and Apply to
restore the original appearance. The source file is never rewritten.

Cleanup is calculated at full source resolution before raster resampling and
dithering. Settings are per image, so copies can differ. Saving uses project
schema 5; older builds cannot open these saves. Existing schema 1–4 projects
load with cleanup off. Generate and review a fresh job after changing settings.
This is image preprocessing, not a prediction of engraving appearance. The
separate Trace image to vectors dialog still reviews the original source.


## Raster preview detail and capacity

Raster jobs open in high-contrast engraving detail with laser-off travel and
gaps hidden. Show laser-off moves restores both rapid travel and feed gaps.
Disable high contrast to see layer colors or enable power shading. Zoom in to
inspect the exact generated pattern; no preview style predicts material burn.
The generated/validated command ceiling is 1,000,000. Larger jobs may need
more preparation time and memory. Remote execution above 250,000 requires
the matching Pi companion; Windows preview alone does not upgrade the Pi.

## Drawing tools (2026-09-17)

- New stencil text uses aligned top-and-bottom material bridges. Stacked counters
  share an axis; excessive widths that erase a letter are rejected.
- Polygon in the left sidebar: click its center, move to choose radius/angle,
  then click to freeze. Type 3–12 sides for live preview; higher values and other
  invalid input disable Create. Enter/Create adds one undoable polygon; Cancel
  discards it. Right-click or Select exits the persistent drawing tool.
- Hold Ctrl while rotating to snap to horizontal/vertical (90-degree) orientations.
  Press/release Ctrl updates immediately; free rotation resumes when released.
  Shift retains 15-degree object rotation, with Ctrl taking priority. Template
  placement and initial polygon orientation also support Ctrl.

Polygon center/sizing points obey snapping. The side-count prompt preserves
center, radius and orientation, and disables Create outside the work area.
Existing objects and saved text geometry remain unchanged. Escape still reaches
the main Stop shortcut while the inline side-count prompt has focus.

## Daily Machine panel cleanup and setup Z maximum

The daily panel omits the two spot-transfer buttons and the complete marked
maximum/duplicate focus status/Ender reconnect/Saved Z section. Manual Z jog,
reference/measurement, workpiece focus and actionable errors remain. Machine Setup
-> 7 - Z / laser focus -> Maximum Z height provides the existing guarded host-side
maximum editor; setup retains recovery and saved-Z controls. Backend limits,
controller routes and persistence are unchanged. The setup editor observes modal,
busy, suspension and shutdown gates. 455 focused Windows offscreen desktop/backend
and remote tests passed in the shared tree; operator validation is pending.


### Follow-up: keep the clicked button stationary during status layout changes

The 0.7.175 operator recording still shows movement as live Z text wraps and a
telemetry note appears. StableScrollArea now anchors the clicked button's viewport
position across asynchronous layout changes, including disabled controls. Wheel,
scrollbar, Tab and explicit reveal navigation release the anchor. Content remains
fully readable and controller behavior is unchanged. Regression coverage includes
the actual Home/reference layout, narrow/wide forms, disappearing controls, and
user navigation; the recording is UI evidence, not physical hardware qualification.


Desktop scroll stability: all form scroll areas preserve their position when
action buttons disable and Qt transfers focus, including Home/reference.
User scrolling, Tab/Shift+Tab and explicit setup-guide navigation are retained.
Windows offscreen regression tests cover the real focus panel busy transition.
Interactive operator validation and compatibility CI/integration remain pending.


Desktop confirmation and profile feedback: Yes is green, No red and Cancel
gray regardless of the default choice. Profile Save is green when the current
ordered layer settings differ from the selected saved profile, and clears after
saving, loading or reverting. Cancelled/failed saves retain the highlight.
Existing defaults and hardware behavior are unchanged.

Source verified by 42 focused Windows offscreen tests, affected-code Ruff and
compileall; frozen build verification and interactive review are pending.


## Updating saved cut/layer profiles

Above the Cuts table, select the saved profile and use **Save** to replace its
entire layer set after the named overwrite confirmation. **No** cancels;
**Yes** writes the current settings. Save is unavailable without a selection.
**Save As…** creates a new name and never overwrites. Profiles do not autosave.
Actions wrap below the selector when the inspector is narrow.


The `desktop-v1` foundation adds a native PySide6 workspace without removing the
existing browser application. Both interfaces use the same calibrated camera,
geometry, G-code, safety and controller services.

> This is a historical milestone record, not the current roadmap or platform
> boundary. The desktop foundation later gained the tracing workflow and the
> generic machine/import/planning architecture recorded in
> [../CURRENT_STATE.md](../CURRENT_STATE.md); current future work is in
> [../ROADMAP.md](../ROADMAP.md).

## Implemented in this milestone

### Native workspace

- Native `QMainWindow` application shell with persistent dock and window layout
- Build-first native window title showing the application name, release version,
  short source revision, current project, and unsaved-change marker
- A full-height right-side inspector for Cuts/Layers, Camera, Objects, Shape
  Properties, Templates, Trace, Machine, and Material Recipes. The obsolete
  lower raw-G-code and Laser/job docks are removed so the workspace uses the
  freed height; preparation and execution progress remain globally visible at
  the bottom
- Physical coordinate-aware workspace with adaptive grid, rulers, origin, pan,
  zoom and selectable snap spacing. Machine projects use machine coordinates;
  current honeycomb-local projects use the detected support's rigid X0/Y0 frame.
- Corrected camera image behind the workspace with adjustable opacity and
  nominal 0.5, 1, 2, 4, 5, 10, and 15 fps refresh choices; 2 fps is the
  current default
- Selection, drag movement, direct corner resize and rotation handles, numeric
  size/position/rotation, mirror, duplicate, delete, group/ungroup, alignment,
  distribution and z-order controls
- Persistent press-drag-release rectangle drawing plus basic rounded rectangle,
  ellipse and line creation, plus single-line, filled, outline-plus-filled,
  ordinary outline, and automatically bridged stencil-safe text
- Physical-size SVG import for absolute `mm`, `cm`, `in`, and `px` root
  dimensions plus viewBox-only files (`96 CSS px = 1 in`), including transformed
  groups and `preserveAspectRatio` mapping. Imports remain centered at the
  requested project placement. CSS stylesheets, clipping, masks, and any lossy
  parser warning stop the import before a project object is created. A bounded
  manifest scan and explicit review precede the authoritative strict parse.
- Native `.lbrn2` and legacy `.lbrn` vector-project import for rectangles,
  ellipses, transformed groups, line/Bezier paths, shared path data, and text
  with vector backup geometry. Referenced LightBurn layer modes and usable
  speed/power/pass/raster settings become ordinary E3 layers, always with
  output disabled until reviewed. Unsupported content stops rather than being
  silently discarded. See [LIGHTBURN_IMPORT.md](LIGHTBURN_IMPORT.md).
- Shared window-modal pre-import review for SVG, raster images, LightBurn, and
  bounded foreign G-code. It presents the scan manifest's source,
  layer/operation, coordinate,
  warning, approximation, unsupported-feature, and error facts before strict
  import. Blockers disable **Import**; warning-only and valid manifests require
  explicit approval; Cancel leaves project and authoring state unchanged. Each
  rendered layer/text list is capped at 200 with exact omitted counts, while the
  strict loader verifies the reviewed raw-source SHA-256 before parsing.
- Mandatory window-modal exact-job Preview distinguishing rapid, powered and
  unpowered moves, with a distinct **START JOB** gate, time scrubbing, animated
  playback, move coordinates, power, timing/distance statistics, display
  controls, and PNG export

### Current control-surface layout

The desktop shell now follows a LightBurn-inspired information hierarchy
without copying LightBurn branding or changing the E3 machine-control model:

- Boolean options use one consistent compact switch: gray with the control on
  the left for off, and green with the control on the right for on. Disabled
  switches remain visibly unavailable rather than appearing active.

1. Traditional File, Edit, Tools, Arrange, Laser Tools, Window, and Help menus
   retain application commands; drawing, template and trace commands live on
   the left rail with their shortcuts instead of also appearing in Tools. File groups SVG, G-code, LightBurn-project,
   and raster-image actions under one **Import** submenu; the child labels omit
   the repeated word "Import" while retaining the existing shortcuts and
   implementations.
2. Original icon-only File/Edit/Arrange/Job controls share one compact command
   row above the workspace.
3. A non-hideable runtime strip always reports hardware authority, Pi
   reachability, the authoritative primary-controller session state, and motion
   readiness separately. It distinguishes opening, synchronizing, Home required,
   motion ready, job running, stopping, recovery, reconnect required, fault, and
   shutdown; stale Pi status becomes controller-state unknown rather than cached
   ONLINE. Connect/Reconnect, Disconnect, the
   session-bound Pause / Resume, and software STOP share its primary-control
   region. STOP remains enabled during ordinary background work. The strip
   stays inline when space permits, moves to its own toolbar row on narrower
   windows, and wraps status above controls when allocated less than 1100
   logical pixels so STOP cannot disappear into toolbar overflow.
4. An always-present two-row property bar exposes X, Y, width, height,
   percentage scaling, aspect lock, rotation, millimetre/inch display, and
   explicit `mm` or `in` entry in dimensional fields,
   mirroring, and contextual rectangle radius. Controls disable when the
   selection cannot be edited instead of making the toolbar collapse.
5. A contextual **Stock layout** toolbar appears when a non-stock object is
   selected and a traced Stock boundary exists. Its immediate controls center
   horizontally or vertically, snap rotation to a meaningful stock edge, and
   fit the selection inside the stock with a retained margin; a compact dropdown
   holds the expanded command list.
6. A compact left rail holds selection, creation, trace/template, fit, zoom,
   and snap tools.
7. The central workspace uses the active project's physical coordinate space,
   a near-white adaptive grid, thin light rulers, no permanent scroll-bar
   chrome, auto-fit until the user zooms or pans, and a 70% corrected-camera
   overlay by default. A dynamic
   key identifies transient Trace, camera-detection, template-cut, and toolpath
   lines by both role and line style. The key stays in the upper-left viewport
   corner during canvas interaction unless the operator drags the key itself.
8. Cuts/Layers, Camera, Objects, Shape Properties, Templates, Trace, Machine,
   and Material Recipes share one full-height tabbed inspector on the right.
9. Templates places Generate immediately below Create cuts; Trace places the
   same shared action immediately below its dynamic Create objects control.
   The Job toolbar retains its Generate and Preview actions and shortcuts.
10. A fixed 30-color bottom palette assigns selected objects to existing
    operations; clicking an unused color creates a matching operation. The
    status bar keeps preparation/execution progress globally visible alongside
    direct-edit and live workspace feedback. At compact widths it reserves a
    readable progress label first, then shows runtime, zoom, and editing details
    only while each lower-priority readout fits without compression. Temporary
    status messages receive their own measured space, suppress lower-priority
    readouts as needed, and restore them when the message clears.

There is no persistent main-window raw-G-code pane or lower Laser/job panel.
The optional Console remains available from the Window menu and hidden by
default. Generating or framing a job still opens the dedicated graphical
Preview. **Window > Reset workspace layout** restores this maintained
arrangement. Window geometry, dock state, and the active inspector tab use
versioned Qt settings keys for layout `v7`. Compatible older geometry and tab
choices migrate, while opaque `v6` dock topology is deliberately ignored so it
cannot restore the removed bottom row.

The default unified-sidebar layout is offscreen-tested at `1080x780` and
`900x680` logical pixels with 13 pt application text. The requested window size
is retained, the full-height canvas and visible right sidebar remain disjoint,
global progress stays inside the bottom status bar, and every inspector fits
its horizontal viewport; compact panels use vertical scrolling where needed.
Operation speed, power, pass, interval, angle, and overscan editors update the
project on edit completion rather than creating an undo entry and rebuilding
the inspector for every typed digit.

Trace can now create a locked, teal dashed **Stock boundary (layout only)**
instead of cut geometry. The construction outline survives project save/load
but is excluded from line, fill, raster, generated-job, and zero-power framing
entry points. Selecting ordinary artwork reveals the contextual Stock layout
toolbar for horizontal/vertical centering, rigid rotation parallel to a nearest
or named outward-facing edge, and conservative fit-to-stock scaling with preset
or custom uncut margins. The original irregular polygon controls containment;
its simplified edges are used only for rotation choices.

The Text action opens a vector-text dialog rather than creating a display-
only TEXT object. **Single-line engrave** has a Font dropdown with bundled
**Twin Sans** (default, smooth conventional lettering), **Relief SingleLine**,
**Hershey Sans**, and
**Hershey Script**. These are the fonts' original open paths, with their advance
widths, kerning where provided, and multiline layout. Supported accented letters
are available; unsupported characters are rejected, not replaced. Previously
saved text remains unchanged, including geometry created with the retired crude
E3 Single Stroke font. Create new text to use the corrected fonts.
Installed fonts remain available for **Filled engrave**, which raster engraves
letter interiors while leaving counters (such as the center of O) empty.
**Outline + filled engrave** creates two aligned, grouped copies on separate
operations: Raster first, then Line for the contour. Configure their speed and
power independently in Cuts / Layers. Ungroup to edit the copies separately.

Single-operation text uses the active layer only when its mode matches (Line
for strokes/outlines/stencils, Raster for filled text). Otherwise it creates a
new operation without changing existing artwork. All new operations start with
zero power and Output off; configure them and enable Output before Preview.
Combined text always creates two new operations. Creation, layers, and grouping
are one undo/redo action and persist as ordinary PATH objects without a schema
change. Stroke paths remain open sequences, including loops that return to
their starting point; assigning them to Fill/Raster is rejected.

**Outline cut** emits ordinary font contours. **Stencil-safe
cut** detects enclosed counters and opens scaled bridges through the glyph so
centers such as O, A, R, B, and 8 remain connected to the parent sheet. Source
text, font, mode, size, bridge width, and bridge count remain in object metadata;
existing vector text is not yet reopened for editable regeneration.

Direct resize/rotation handles appear only for one visible, unlocked object on
a visible layer. Resizing keeps the opposite corner fixed; holding Shift while
rotating snaps to 15-degree increments. The document is not mutated during the
live preview. Releasing the handle commits through the existing command stack,
so undo/redo and generated-job invalidation remain consistent. Rectangle
radius clamping is part of the same atomic history command.

Rectangle is an exclusive persistent drawing tool rather than a fixed-size
insert command. Pressing it changes no project state. Dragging on empty bed
space previews a square-cornered rectangle in the active operation color and
reports live width/height; release creates and selects exactly one object through
the command stack. Both endpoints obey the current snap setting, every drag
direction is normalized, and zero-size drags are ignored. The tool remains
active for repeated rectangles. Select or a canvas right-click exits drawing;
middle-button and Space-drag still pan. Escape cancels the active tool and clears selection; software stop / laser off
remains available through the dedicated Stop control.

The Operations/Layers table summarizes layer color/name, mode, speed/power,
Output, and Show state. Inline toggles, ordering controls, the quick editor,
and operation color selection all update the existing project-layer model.
Each Objects row shows the same operation color as a 24 px button directly
beside the layer name. That button opens the shared operation-color chooser;
the resulting layer edit is undoable and refreshes every object assigned to the
layer without creating a separate per-object display color.
New projects start with the E3 10 W material profiles in palette slots 00–12:
paper, plywood, MDF, opaque black acrylic, leather, and cardboard cuts followed
by the corresponding raster profiles supplied by the operator. These are
editable starting points, not physically verified material guarantees; saved
projects retain their own layers unchanged.
Fill and raster layers generate scanline toolpaths. Their quick editor exposes
line interval and scan angle; raster additionally exposes laser-off overscan.
Raster scan angles are relative to machine X: 0° keeps Y constant throughout
each sweep, then advances to the next row. The artwork still follows the
calibrated honeycomb placement and its own rotation or mirror settings. Nonzero
raster angles select another machine scan direction. Fill scan angles remain
relative to project X. These meanings also apply to material recipes and newly
generated jobs from existing projects; generate and review a fresh preview.
Prepared and running programs keep their original scan direction.
Imported PNG, JPEG, and BMP images are alpha-composited onto white,
area-prefiltered when the physical raster pitch minifies the source, and use
deterministic 8x8 ordered dithering at the operation's maximum power. TIFF is
rejected consistently because its Qt decode plugin is not portable.

Exactly one selected image also exposes **Trace image to vectors…** in the
Objects panel. The window-modal review compares the bounded, SHA-verified source,
foreground mask, and vector overlay. A display-only **Quick preview** appears
before expensive fitting and remains visible while **Refining verified
vectors…** runs in a separate worker. It is seamlessly replaced by the exact
**Verified** native result; **Create vectors** is disabled until that exact
result exists. Settings changes coalesce independently across the two bounded
stages, and stale results cannot overwrite newer options. Magenta, cyan, yellow,
white, and black presets plus 0–100% opacity are preview-only and do not rerun
fitting or change output authority. The workflow creates one ordinary compound native PATH
while either replacing or retaining the image. Contours are fitted at 4×
internal resolution with physical cleanup/smoothing/error controls, full-cycle
seam canonicalization, persistent physical corner classification, generic
straight-run classification across both cornered and smooth contours, and shared
tangents only at non-corner joins. Material, rotation-independent straight
source runs persist as lines after continuous revalidation; short curve
plateaus, rounded transitions, and shallow arcs remain cubic. Curved spans use
constrained cubic handle solving, Newton reparameterization, conservative
continuous error bounds, and verified adjacent merging. Before that exact fit,
eligible independent curve samples may move only along their local normal to a
strong, unique, bounded threshold crossing sampled from the original
grayscale/alpha source. Nested contours, hard-corner support, classified
straight runs, and ambiguous profiles retain their extracted positions. The
displayed 0.10 mm tolerance and fixed 0.08 mm internal budget are unchanged;
Quick Preview does not perform this refinement. Hidden between-sample
lobes and current native-arc topology
ambiguities are rejected. The dialog reports validated maximum/RMS fit error,
hard corners, recursive splits, and verified merges. Nested holes remain
separate closed child subpaths; preview/topology samples are not stored as a
second geometry copy. The copied image transform preserves its full displayed
frame, rotation, and mirrors. A retained image stays beneath the vector, and the
new vector and its ordinary editable Line layer are selected. The entire
layer/object/source choice is one undoable command, and any automatically created
layer is visible Line mode at 0% power with output disabled. This offline
authoring action does not call camera, planning, G-code, controller, or hardware
paths.

### Feature-preservation map

| Existing capability | Current surface | Preservation boundary |
|---|---|---|
| Project file, import, undo/redo, and object commands | Menus, global toolbars, left rail, and context bar | Existing `ProjectDocument` commands and history stack remain authoritative |
| Machine authority, arming, execution, and stop | Persistent primary runtime strip, Machine inspector, and global bottom progress | `DesktopController` and `MachineService` gates are unchanged; the strip and progress widget are presentation only |
| Camera overlay, focus, and corrected test sources | Camera inspector and workspace | Existing camera/controller lifecycle is unchanged |
| Object tracing and stock layout | Trace tool, inspector, contextual Stock layout toolbar, and workspace | Existing frozen-frame review remains authoritative; Stock boundaries are role-tagged construction objects that persist but are filtered from every output path |
| Cutting templates and alignment | Templates tool, inspector, and grid designer | Existing rigid placement, review, and one-command apply path is unchanged |
| Operation layers and materials | Operations/Layers table, bottom palette, and Material Recipes inspector | Existing layer schema, ordering, machine-aware recipes, and explicit unsupported-mode checks are retained; recipes add no execution authority |
| Toolpath generation, framing, preview, and run | Job toolbar, shared Generate controls in Templates/Trace, global bottom progress, dedicated graphical Preview, and explicit G-code export | Preview parses the exact finalized stream; existing revision invalidation, validation, arming, and execution gates are unchanged |
| Browser calibration and placement application | Native Machine Setup plus richer desktop project workflow | Browser remains an optional legacy single-SVG surface; no operator capability requires it |

### Project and operations model

- Framework-independent undo/redo command stack
- Undoable object, transform, layer, grouping, alignment, stock-relative
  layout, and ordering edits
- Transparent `.e3laser` JSON project format
- Atomic project saves, `.bak` files, periodic autosaves and recovery prompts
- Colored operation layers with line/fill/raster mode, speed, power, passes,
  visibility, output state and priority
- Machine-aware SQLite material-recipe library stored outside the source tree;
  legacy/custom rows remain universal, scoped rows use exact stable machine and
  tool-head profile IDs, and incompatible rows cannot be applied
- Per-operation and material-recipe Vector/Raster Power Correction controls;
  zero retains ordinary GRBL `M4`, while nonzero settings add bounded localized
  commanded-power bias near modeled motion changes
- Compatible material recipes apply complete authoring settings to the active
  operation layer as one undoable action without scaling or enabling output;
  hand-edited layer values remain equally valid inputs to preflight and planning

### Toolpaths and machine controls

- Multi-layer vector G-code generation using the existing safety/bounds core
- Honeycomb-local vector, fill, raster, frame, and exact-preview placement
  through the current rigid support frame; emitted G-code remains absolute
  machine millimetres
- Per-layer speed, power and pass count
- Nearest-path travel ordering and time/distance estimates, with a recorded
  source-order fallback above 512 vector paths
- Zero-power framing generation
- Immutable preview plans parsed from the exact finalized G-code stream, with
  layer/pass/source metadata stored only in controller-ignored comments
- Prepared-job status reports maximum planned power independently from live
  controller execution progress
- Closed-vector fill, binary vector raster, and area-prefiltered ordered-dither
  grayscale raster output with bounds-checked laser-off overscan
- Legacy display-only TEXT objects, open fill geometry, missing/changed raster
  assets,
  unsupported raster metadata, and empty dither results are rejected explicitly
  rather than silently omitted
- Zero-effective-power vector, fill, and raster layers never emit `M3` or `M4`;
  their exact motion is counted as travel rather than cut distance
- Existing camera and controller status in native dock panels
- A separate raw Live Monitor window for authenticated `e3camera://` sources,
  with Start/Stop, 5/10/15 fps selection, distinct Pi Capture / socket Network /
  Qt Display FPS and source Age diagnostics, resolution, connection state,
  direct-MJPEG/transcoded source diagnostics, and latest-frame display
  independent of calibration and controller state
- Guarded controller connect, diagnostics, software stop and job run; hardware
  Start automatically performs one laser-off Home before arming and execution, while a
  successful powered job drains queued motion, homes, and parks again before
  motor release and finish. Drain/home/park/release phases remain visibly
  running, and an asynchronous completion failure raises a one-time error
- Powered output receives a one-use authorization for the exact prepared
  program when Preview's **START JOB** delegates to the guarded run path; the
  desktop does not show a confirmation or typed-phrase dialog

After software STOP, the runtime strip shows **Stopping** and then **Recovering
controller** while the Pi quarantines the old session and attempts one bounded
fresh communication-only recovery. Successful recovery shows **HOME REQUIRED**;
it never Homes, moves, resumes, arms, or enables output. If recovery fails, the
normal Connect control becomes one actionable **Reconnect**. Reconnect invokes a
single Pi-owned atomic replace-and-synchronize operation rather than separate
desktop Disconnect and Connect calls. Repeated/concurrent requests share one
result and a later STOP cancels it. Home, Jog, Arm, Start, manual Send, and
motion-producing calibration actions remain disabled outside their exact ready
state; STOP remains available. Desktop modal message boxes use a shared
queued first-show polish and repaint so Linux compositors receive complete
dark-theme contents on the initial exposure without blocking the GUI event loop.

Native Machine Setup exposes raw camera preview and controls,
checkerboard capture/solve, a no-prior-map keyed 5×5 base job with automatic
rotation/reflection resolution and transactional application, manual and
CSV-assisted fallback points, seeded grid refinement, residual review, eight-point fine registration, workpiece
detection, and fiducial inspection. Fine registration prepares jobs through the
normal preview/run path. It can apply either a bounded consistent camera-map
translation or a separately gated seven-inlier full-bed homography refinement,
with explicit review, confirmation, persistence, and rollback. The desktop
then provides a separate five-point holdout job with automatic fixed-limit
accuracy scoring and no calibration mutation. The desktop camera panel and
setup dialog use the same corrected-camera core.

Machine Setup keeps the Qt event loop responsive during Home / park, stable and
precision camera captures, and lens solving. It owns one background operation,
shows progress, keeps an in-dialog software STOP available, and prevents the
modal dialog from closing until cleanup finishes. Starting or failing a new
analysis clears the previous review and Apply authority; results arriving after
STOP are not presented.

Project generation follows the same responsiveness contract. The desktop task
pool clones the project while authoring is temporarily held, then performs
toolpath, zero-power framing, or Start Here planning against the clone or
immutable plan.
Distinct worker/render owners plus source-document and revision checks reject
late success and failure results without mutating newer preparation. Workspace
paths, dedicated Preview paths, and backward timeline rebuilds are constructed
in short GUI-thread slices with visible global progress; Qt objects never cross
into workers. Conflicting job actions remain unavailable until every required
exact view finishes, while software STOP stays live. Preview is window-modal,
and the main-window Preview action can only reopen it rather than execute
directly. **START JOB** dismisses Preview before synchronously entering the
existing guarded run path. Closing an unfinished Preview fails closed. Accepted
application Close cancels worker authority, retains runnable ownership, and
suppresses late callbacks; it drains the pool for at most one second before
bounded runtime teardown under one four-second process-exit deadline.
Generated programs remain in memory until the explicit export action writes
one; there is no persistent raw-G-code pane.

Start Here planning snapshots the configured controller photography pose and
records it in the replacement program. Its exact Preview includes the
laser-off approach from that Home/park pose to the reviewed boundary, with the
configured physical laser-spot offset applied, before normal execution
preflight and arming. Preparing Start Here never executes; its replacement must
complete and pass through another exact Preview.

## Installation

From the repository root:

```bash
./install.sh
./install-desktop.sh
```

The desktop installer adds PySide6 to the existing virtual environment and
creates one **E3 Positioning System** application entry. The normal desktop is
hardware-capable, but startup itself does not open the controller. Rerun the
installer after a source upgrade so it removes the obsolete application entry
previously labeled **E3 Positioning System (Safe)**; that old label no longer
describes a supported launch mode.

Direct launch commands:

```bash
./run-desktop.sh
```

## Project format

`.e3laser` files are readable JSON. The current schema stores:

- physical work area;
- an explicit machine or honeycomb-local coordinate-space kind;
- operation layers;
- vector objects and their z-order;
- object transforms, visibility, lock and group membership;
- role metadata for construction-only Stock boundaries and source metadata for
  generated vector text;
- embedded original SVG text when available;
- project metadata and timestamps.

Schema 3 stores PATH and POLYGON geometry as one versioned native representation
containing only line and cubic segments, one or more open or closed subpaths,
and an explicit even-odd or nonzero fill rule. Legacy schema-1 and schema-2
`geometry.polylines` migrate in memory to native line-only subpaths. Opening an
old project does not rewrite it; a later explicit save writes canonical schema
3 while preserving the existing atomic-save and backup behavior. Schema-1 files
still migrate explicitly as machine-coordinate projects and are never silently
reinterpreted as honeycomb-local. The format deliberately does not depend on
LightBurn project files. Schema 3 is forward-incompatible with older E3 builds
that support only schema 2: those builds reject the newer file rather than
silently discarding native path fields.

Canonical schema-3 PATH/POLYGON `geometry` is:

```json
{
  "path_version": 1,
  "fill_rule": "evenodd",
  "subpaths": [
    {
      "start": [-0.5, 0.0],
      "closed": true,
      "segments": [
        {"type": "line", "to": [0.0, -0.5]},
        {
          "type": "cubic",
          "control_1": [0.2, -0.5],
          "control_2": [0.5, -0.2],
          "to": [0.5, 0.0]
        }
      ]
    }
  ]
}
```

Coordinates are finite JSON numbers in normalized object-local space. A
current object never stores `polylines` beside this representation.

The workspace builds `QPainterPath` line and cubic elements directly, so zooming
does not reveal a stored point staircase. Whole-object move, resize, rotation,
mirrors, duplicate, group/ungroup, save/reopen, recovery, undo, and redo retain
the native controls. Node/handle editing is not part of this increment. Exact
planning applies the complete object transform before deterministic adaptive
flattening at 0.025 mm and then uses the existing guarded G0/G1 pipeline; it
does not send controller spline or arc commands.

## Data locations

The source remains in the Git repository. Default user data remains outside it
under `storage.default_user_data_dir()`:

```text
Linux:  $XDG_DATA_HOME/e3-positioning-system/
        (or the Python user base under share/e3-positioning-system/)
Windows: %LOCALAPPDATA%\E3 Positioning System\
         (falling back to %APPDATA% or the Python user base)
```

The current milestone uses:

```text
<user-data-root>/backups/
<user-data-root>/materials.sqlite
```

Existing camera and machine calibration data continues to use the configured
`app.data_dir` until the calibration-profile migration is implemented.

## Safety boundary

The desktop shell does not relax the existing machine controls:

- serial access still requires process hardware authority, which the one normal
  desktop launcher explicitly grants;
- motion must still be enabled in the local configuration;
- powered G-code still requires exact-program, one-use authorization, created
  internally when Preview's **START JOB** submits it through the guarded path;
- machine-coordinate programs remain validated against the configured guarded
  machine rectangle. Honeycomb-local geometry is first validated against the
  complete support, then its placed beam and spot-corrected controller paths are
  validated against the exact fixed configured polygon bound to that prepared
  job;
- the desktop passes that stored polygon to `MachineService` unchanged, and a
  configuration change invalidates the immutable preflight before arming or
  Start;
- every generated vector path is bracketed by `M5`;
- rapid travel occurs only while the laser is off;
- the software stop is not a replacement for a physical emergency stop.

The Machine panel provides Home / park and separately tested laser-off
incremental jogging; connection controls and software STOP remain in the
primary runtime strip. Home / park must first establish the current XY position;
every jog press is converted to an absolute move, begins with `M5`, uses an
explicit bounded travel feed on `G1` motion, and intentionally does not apply
the configured work-area rectangle so the operator can measure the actual
travel limits. STOP, disconnect, jobs, and motor release invalidate the jog
position. Pause is enabled during supported GRBL laser-mode jobs when the matching
Pi companion is installed. It displays Pausing, Paused/Resume and Resuming from
controller telemetry. See [Pause / Resume](JOB_PAUSE.md) for gates and physical
acceptance requirements; automated tests do not qualify physical behavior.

## Validation performed for this milestone

- Core project, history, save/recovery, material and toolpath tests
- Desktop source parsing without requiring PySide6 in headless CI
- Stock-boundary persistence/output exclusion, stock-relative center/rotation/
  fit behavior, and vector-text source wiring tests
- Python bytecode compilation
- Shell-script syntax checks
- Editable package installation without desktop dependencies
- Friendly startup failure when PySide6 has not yet been installed
- Persistent, bounded frozen-startup diagnostics and a native Windows dialog
  when an import fails before Qt can create the application window

At this milestone, the Qt windows still needed exercise on the Linux Mint
workstation because PySide6 and a graphical display were not present in the
build environment.

During the later simulator era, the complete desktop application started, ran
its event loop, and shut down under Qt's offscreen backend on Windows with
injected test doubles and a simulated controller. That remains historical smoke
evidence rather than an interactive GUI test or current product capability.
Direct local POSIX serial and V4L2 remain Linux-specific; the authenticated
Windows-to-Pi hardware path is described in
[NETWORK_MACHINE.md](NETWORK_MACHINE.md).

## Historical follow-on list

This list records what was next at the time of the desktop-v1 foundation.
Several items—including Windows CI, guarded jog, packaging/update work, and
parts of the authoring backlog—have since been implemented. Use the current
[roadmap](../ROADMAP.md) rather than this list for planning.

1. Windows launch scripts and CI. OS-native user-data paths and legacy-data
   migration are implemented.
2. Broader behavioral Qt tests for the remaining project-editing and object-
   tracing workflows.
3. Multi-selection transform boxes, proportional canvas resizing, node
   editing, and smart snap guides. Single-object resize/rotation and transient
   cutting-template drag/rotation are already implemented.
4. Guarded jog API and tested controller-specific realtime pause/resume.
5. DXF import and editable regeneration of existing vector text.
6. Managed or embedded portable raster assets, selectable dithers, and
   calibrated grayscale power curves.
7. Job history and calibration profiles by material height.
8. Stable release packaging, update checks and rollback.

## Distribute within an area

Select the objects to arrange and choose **Distribute horizontally…** or
**Distribute vertically…** from the Distribute toolbar menu or Arrange menu.
The dialog defaults to **Full bed (project work area)** and displays that area's
size and coordinates. It offers three references:

- **Full bed (project work area):** equal empty gaps between object bounding-box
  edges, including the two end margins, across the project's width or height.
- **Chosen rectangle:** the same spacing inside a native rectangle chosen from
  the list. First use **Draw rectangle** to create a custom boundary, return to
  selection, select the artwork, and choose the rectangle in the dialog. It may
  be included in the selection; it stays fixed and is excluded from movement.
  Use square corners and horizontal/vertical sides (90-degree rotations work).
  The rectangle keeps its output settings; put a guide-only rectangle on a layer
  with output disabled. A rectangular stock boundary can also be the reference.
- **Current selection span:** original behavior, requiring three or more
  objects. Keeps the two outermost centers fixed and spaces the others equally
  between them. It does not use the bed or any surrounding rectangle.

Area modes work with one or more movable objects. Objects retain their size,
rotation and order along the chosen axis. The other-axis positions stay as they
are when inside the area, or move only enough to fit. An area that is too small
rejects the operation instead of shrinking or overlapping objects. This arranges
individual selected objects, not a multi-row packing layout. Use Align first if
you want a straight row or column.

The dialog reports how many objects will move, or why nothing would change.
**Distribute** applies one undoable project edit; **Cancel** changes nothing.
Layout areas do not replace the existing execution bounds and job validation.

### Fixed Machine coordinate boxes

X and Y appear immediately above the XY jog controls; Z appears above its controls. Each coordinate box is fixed at 154 by 38 logical pixels regardless of text, including unknown/unavailable values. X/Y use the existing completed Home/jog position in controller work coordinates, not a live encoder feed; they clear during actions/jobs, disconnect, stale/error status or absent reference. Z retains its existing live telemetry/readback freshness rules; homing/unreferenced qualifications appear below the box and in its tooltip.
