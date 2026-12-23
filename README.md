# Laser Camera Aligner / E3 Positioning System

## Sketch on the workpiece

Use **Circle** or **Center rect** on the drawing toolbar. Click the center, then
click the edge or corner. You can also type dimensions in millimetres. A circle
can stay centered on a rectangle as it moves or resizes. New shapes from these
two tools are guides. Select them and open **Guide** above the canvas to assign
Raster, Vector or Cut. See [drawing centered guides](docs/DESKTOP_V1.md#draw-a-circle-or-center-rectangle).

On an existing PC with an unlinked machine, choose **Help → Load Home from Pi**, confirm, and restart E3. The original machine and its settings stay separate. Choose **Help → Return to previous setup** and restart to switch back. Verify camera alignment before use.

On first launch E3 searches private LAN adapters for Home. If the welcome screen appears, enter the Pi’s LAN IPv4 address and choose **Load Home from Pi** before creating a machine.

## Shared calibration on a Home Pi

The [one-time owner setup](docs/HOME_SETUP.md) lets new PCs import the
configured machine and camera calibration automatically. Existing matching
PCs check the Pi at startup. **Help > Pi calibration** reports changes or
conflicts. Restart to load a new map and verify alignment before use.

## Installing on a new PC

If automatic Home setup is unavailable, the Windows release opens first-time
machine setup when no saved configuration exists. Canceling exits without configuring a machine; opening E3 again returns
to setup. Once setup finishes, later launches use the saved machine settings.
See [first launch and package checks](docs/UPDATES.md#first-launch-on-a-new-pc).

## Home laser controls

Existing configured Windows installations receive the guarded jog, Home and probe controls through the regular desktop update channel. See [desktop updates](docs/UPDATES.md#updating-a-configured-home-pc).

Desktop text includes **Single-line engrave** with **Twin Sans** as the default,
plus selectable **Relief SingleLine**,
**Hershey Sans**, and **Hershey Script** fonts,
**Filled engrave**, and **Outline + filled engrave**, alongside outline and
stencil cuts. Combined text has grouped Raster and Line operations with separate
settings. New operations start with Output off; configure speed/power in
Cuts / Layers. See [text creation](docs/DESKTOP_V1.md). E3 DEV TEST selects the
verified Twin Sans build **0.8.47**. Recreate previously saved text to use
the new font; the specimen is approved, while application/operator testing
and physical engraving remain pending.

## Manual workpiece height

Workpiece focus can accept material thickness and optional spacers without probing the workpiece. It retains the machine Z reference, saved gauge calibration and guarded job start. See [manual height](docs/LASER_FOCUS.md#manual-workpiece-height); matching desktop and Pi support is required.


The runtime strip offers **Take control** for an unowned running Pi job, then
**Pause / Resume** and a separate **Stop job**. Stop job requests a priority
controller interruption, discards queued motion and requests laser off; a paused
job is never resumed to finish its queue. With the matching Pi update, stationary
Ender Z can retain its border reference after fresh verification. Use Home / park
XY, reapply the workpiece height and regenerate; a border probe is unnecessary
when retention succeeds. Red STOP still discards Z. Z/focus status text keeps its full
wrapped height in the scrolling panel. See [job controls](docs/JOB_PAUSE.md).

Pause and Resume retain the active job's controller session and do not issue a
Connect request first. Session changes and stale pause revisions still reject.

The combined desktop update includes probe selection refresh, faster toolpath
generation, arc recovery/Fit arc, movable linked image/vector pairs and native
Windows folder access in DEV TEST. See [verification](CURRENT_STATE.md).

Position probe keeps the crosshair active while refreshing the camera, including
when Live overlay is paused. Click a fresh point to change it to **Move probe here**;
that separate action retains the existing movement checks.

Desktop tracing now recognizes circular arcs across small, isolated edge defects
when the remaining contour consistently supports the circle. Larger notches,
corners and incompatible curves remain unchanged. For a reviewed correction,
select one unlocked vector and use **Shape → Fit arc…**, choose the span, review
the overlay, and Apply. The edit supports normal Undo/Redo. See
[arc fitting](docs/OBJECT_TRACE.md#fit-an-arc-on-an-existing-vector).

Toolpath generation now batches dense raster and vector work and builds one
exact preview after material-surface binding. See [generation performance](docs/TOOLPATH_PERFORMANCE.md)
for the under-ten-second target, repeatable measurements and verification scope.

The 0.8 series combines desktop update progress, bounded and cancellable updates,
and independent version state with the UI and installer improvements. See
[versioning](docs/VERSIONING.md) and [current release verification](CURRENT_STATE.md).

Update checks can be cancelled and are limited to 75 seconds.
Stalled update attempts now return control after 45 seconds without progress,
with Cancel download, a 15-minute total limit, and local diagnostic records.
Retry through Help > Check for Updates; every package still requires exact
size and SHA-256 verification.

Desktop updates show the package size before download, then downloaded/total bytes,
percentage and current transfer speed. See [updates](docs/UPDATES.md).

DEV TEST preserves access to the real Windows Desktop and document folders
inside each isolated build profile. Application settings remain per-build.
See [the launcher guide](docs/DEV_TEST_LAUNCHER.md).


Desktop builds now keep independent copies of machine settings, calibration,
materials and recovery data. The permanent **E3 DEV TEST** launcher prepares a
private copy for each exact test version/revision, including older frozen test
executables. Newer test versions can inherit prior test settings; returning to
an initialized version reuses its own saved state. New installed builds use the same separation and import a prior successful
installed version only on their first launch. Install application updates from
regular E3; test launches keep the updater disabled and use the permanent
launcher for build selection. See [version state and recovery](docs/UPDATES.md#independent-version-state)
and [current verification](CURRENT_STATE.md).

Updated DEV TEST builds restore your normal Windows profile before file dialogs
open. Desktop, Documents, Downloads and the Explorer navigation pane use your
usual folders; E3 settings and recovery files remain in the private test scope.

Image-editor automatic outlines use the current cleaned image, including background
cleanup and local edits. Both outline previews preserve thin pixel features without
retracing their edges. See the [image editor guide](docs/ENGRAVING_IMAGE_EDITOR.md).

Desktop controls now have visible dropdown arrows and number steppers, stronger
hover/focus/selection states, and named drawing and job tools. The Cuts panel
labels operation selection and distinguishes **Include in job** from **Show on
canvas**. The engraving editor groups its workflow and exposes named editing
tools with contextual help. See [desktop UI guide](docs/DESKTOP_UI.md).

The main viewer has a **Transparency** slider and percentage field for selected
objects. Fade images or vectors to align them with the bed and other artwork;
**Reset all** restores every object's normal appearance. This is a temporary
view setting and does not change engraving output. See the
[desktop guide](docs/DESKTOP_V1.md#align-with-object-transparency).

Normal packaging commands now share a [build storage guard](docs/LOCAL_ARTIFACT_RETENTION.md).
Local Windows, Home and launcher builds place all new outputs, caches and
temporary files in managed directories under a shared eight-GiB admission budget.
It includes concurrent reservations, preserves selected/running/rollback outputs,
and allows verified reuse. Historical storage remains unknown and outside this
budget; the physical free-space floor still includes its disk impact. Builders
use installed dependencies and print exact output paths. Private installers use
metadata-only accounting; cleanup remains a separate approved action.

Large Pi-owned jobs use negotiated lossless upload compression and larger bounded
chunks with the matching companion. Validation reuses fixed polygon geometry and
avoids unnecessary stream encoding passes. Exact bytes, bounds, arming and Start
checks remain required. Older nodes retain the original upload path. See
[job preparation](docs/NETWORK_MACHINE.md#faster-bounded-job-preparation).

Start preparation removes a second desktop preflight when focus
attachment leaves the program unchanged, reuses validated immutable job metadata,
and reduces repeated raster endpoint checks and parser allocations. Current
policy, material, focus, session and arming checks still run. Offline validation
of the retained 729,269-line job was about 28.5% faster; this is a local Windows
measurement, not total Pi Start time. The recorded benchmark preceded matching-
companion installation; it does not establish physical pause/resume acceptance.
See [current state](CURRENT_STATE.md) for dated verification and the supplied
integration context.

## Pause and continue a job

The desktop now supports **Pause / Resume** for compatible GRBL laser-mode
jobs with the matching Pi companion. Wait for **JOB PAUSED**, then Resume to
continue the retained controller queue. Separate Air Assist keeps its state;
primary GRBL coolant follows firmware suspension and restoration.
See [Pause / Resume](docs/JOB_PAUSE.md) for controller requirements, reconnect
behavior and supervised physical acceptance. Operator qualification is pending.


GRBL jobs use continuous command streaming for consecutive linear moves, with
lossless wire compression and guarded FIFO acknowledgements. This removes the
per-segment quiet delay in detailed raster areas while preserving Stop, focus,
arming and program bounds. Pi-owned jobs require the matching Pi companion.
Serial bandwidth can still limit requested feed; see [command streaming](docs/COMMAND_STREAMING.md).

Large-job Start reuses a completed stream-size check for the exact immutable
commands and controller capacity, avoiding an expensive repeat after arming.
Raster validation also avoids unused legacy-area calculations. Upload and
full safety validation still take time for very dense images.

Preview playback identifies direction and laser state: amber means laser on,
cyan means laser off. Bidirectional raster output is unchanged.

Raster preview draws the initial laser-off approach as a separate red dashed line.
The orange boundary encloses job movement after that approach, including raster
run-up/run-out and row transfers. Full travel extents still drive fitting and
safety validation; generated motion, power, calibration and settings are unchanged.

## Raster scan direction

Desktop raster jobs use machine-relative scan angles: **0° scans along machine
X**, with Y held constant through each sweep and advancing between rows. Artwork
still follows the calibrated honeycomb's position and rotation. Nonzero raster
angles remain selectable relative to machine X; fill angles remain relative to
project X. Generate a fresh preview to use this behavior for a saved project.
Existing prepared or running programs keep their original motion.

## Raster surface and verified travel

When two PCs use identical honeycomb calibration records, the planner allows
up to 0.01 mm of difference per fitted corner. The job keeps the exact
verified boundary. If E3 still reports a surface mismatch,
check the active machine and **Help > Pi calibration** before proceeding.

An explicitly confirmed calibrated surface can now be recorded as a separate
carriage-travel polygon alongside the existing verified rectangle. This permits
full-size images when their complete motion fits those verified regions. Records
bind the exact calibration and laser offset; transfers can use a verified overlap
waypoint. Overscan beyond both regions still rejects. Matching desktop and Pi
support and reviewed configuration are required; see the
[surface-travel proposal workflow](docs/RASTER_OVERSCAN.md).

Desktop raster generation now requires a separately recorded, verified carriage
travel envelope. The calibrated engraving surface remains the powered-output
boundary; laser-off lead-in, blank gaps and transfers are checked in machine
carriage coordinates after placement and spot-offset correction. Preview shows
the engraving surface, powered bounds and complete movement footprint separately.
Missing or unverified travel blocks preparation with a useful error. Existing
legacy bounded programs and the browser SVG path retain their stricter bounds.

White margins contribute to run-up/run-out after the unchanged sampling and
ordered-dither stage. The planner keeps at least the requested percent of the
original row width and the configured acceleration-model distance. The model is
not physical qualification at every feed. See [raster overscan](docs/RASTER_OVERSCAN.md)
for settings and operator validation, and [measured performance](docs/RASTER_PERFORMANCE.md).
## Engraving image editor

Select an image and open **Objects → Image → Edit image for engraving…** for
local shadow removal, reversible grayscale masks, automatic or manual Bézier
outlines, node editing, and aligned vector snapshots with physical offsets.
New vectors start with output disabled and power zero. Project schema 6 retains
edits and explicit transform links. Grab either a linked image or its vector to
move, resize, rotate or mirror both together, with one Undo step. Explicitly
locking either member anchors the pair. See the [usage guide](docs/ENGRAVING_IMAGE_EDITOR.md).

The editor build also reads existing verified raster-travel records in saved
machine profiles. It preserves their values and enforcement; see
[configuration compatibility](docs/RASTER_TRAVEL_COMPATIBILITY.md).

Image background cleanup is available under **Objects → Image → Clean background…**
for one selected image. Enable it, adjust tolerance (start at 5), compare
Before/After, and Apply. Settings are undoable and saved per image; original
files remain unchanged. Schema 5 stores these settings; existing schemas 1–4
load with cleanup off. Older E3 builds reject schema-5 files.
See [the desktop guide](docs/DESKTOP_V1.md#clean-an-image-background).

## Detailed raster previews

Large-job preparation stays on the Pi, with optimized exact-command validation
and reuse of its unchanged validated program at START. Sending, checking,
starting, failure and completion have distinct progress labels; a sent file
is not displayed as a completed job. Temporary arming follows preparation.

Jobs can contain up to 2,000,000 streamed commands. Raster previews open in
high-contrast engraving detail with laser-off travel and gaps hidden. Use the
Display controls to show them or restore layer colors/power shading. Zoom in
to inspect the exact pattern; this view does not predict burn darkness. The
matching Pi validator update is required for jobs above its installed command cap. Preview shows project checks separately from
machine readiness and blocks START when required surface measurement is missing.

Same-machine LAN/Tailscale camera aliases retain calibration after the saved
endpoint enrolls an authenticated stable camera identity. Keep the same camera,
focus, resolution and credential; changed optics or identity still require review.

## Cancel a desktop tool

Press Escape to cancel the active drawing tool or unfinished object transform
and clear selection. This also works while typing polygon sides. Escape sends
no machine command; use the dedicated Stop control for software stop/laser off.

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

## Saved gauge status

Setup wizard **Check progress** refreshes read-only machine status before checking
the saved gauge calibration. If status is unavailable, restore the connection
and check again; do not repeat gauge teaching merely because status is missing.
Saving honeycomb height does not require teaching the gauge offset again.

## Base-map grid containment (2026-09-17)

Base-map recalibration now fits the complete keyed 5 x 5 pattern, with boundary clearance, inside the current saved four-corner honeycomb and machine area. Setup coordinates and generated marks use the same grid. Prepared recalibration jobs bind the saved support/map and reject changed geometry at Start or capture. First-time mapping without a current support retains the machine-bounded bootstrap pattern.


Raster/image jobs use a fixed **7 mm gap above the measured material surface**,
including when the material sits on supports. Cut/vector and Fill retain their
existing focus settings. Mixed jobs switch focus with laser output off and a
verified clearance move. This requires a matching Pi companion advertising
`pi-operation-focus-v1`; measure the workpiece before preparing a raster job.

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


## Update a saved layer profile

Select a profile above the Cuts list, edit the layers, then click **Save**.
Confirm **Yes** to overwrite that named profile, or **No** to leave it unchanged.
**Save As…** creates a separate profile. Profiles do not autosave.


## Distribute objects within an area

Select objects, then open **Distribute horizontally…** or **Distribute vertically…**.
Choose **Full bed (project work area)**, **Chosen rectangle**, or **Current selection
span**. Bed and rectangle modes give equal empty gaps between object bounds and
both end margins, without resizing. To use a custom area, first draw a rectangle,
then choose it in the dialog. See [desktop distribution](docs/DESKTOP_V1.md#distribute-within-an-area).

## Saved cut/layer profiles

Use **Profiles** above the Cuts list to **Save As** a named layer set and **Load**
it into another project for the same machine/tool profiles. Loading is undoable;
review restored speed, power and output flags before Preview. Used layers must
match by identity or unique color. Delete removes only the saved profile.
Drawing, template and trace tools remain on the left sidebar with their shortcuts;
their duplicate Tools-menu entries are removed.


## Clearer setup instructions

The Setup wizard now gives numbered instructions and links that reveal the exact
controls. Step 4 is **Level the bed and save honeycomb height**; Step 5 names that
step when it needs finishing. **Check progress** checks saved settings and
measurements; technical reasons are available under **Troubleshooting details**.


## Precision placement and guided setup

The precision workflow targets **0.10 mm maximum radial XY error including
measurement uncertainty**, on a flat parallel surface up to 20 mm above the
honeycomb including spacers. Physical qualification is pending. Use
**Measure surface → Capture for placement → optional Align to workpiece →
place designs → Preview → Run**. Native-detail analysis, continuous template
placement, measured-height mapping and stale-job rejection are described in
[Precision placement](docs/PRECISION_PLACEMENT.md). Open **Tools → Machine
Setup… → Setup wizard** for eight guided stages and an progress review.
**Back** and **Next** browse setup; use each stage's explicit controls to perform
actions or save evidence. **All setup tools** restores the seven setup tabs.
Height-aware jobs require the matching Pi companion. New saves use project
schema 5; existing schema 1–4 geometry is preserved on load.

The Pi Start path now recognizes acknowledged Air Assist OFF after controller
recovery from STOP, clearing the matching terminal job's stale recovery block.
See [deployment status](CURRENT_STATE.md) and [Pi recovery](docs/NETWORK_MACHINE.md).

A captured Pi Home/cooling deadlock correction covers Home / park and job
completion while retaining measured focus. It preserves the Windows 0.7.150
interface and saved calibration. See [focus status](docs/LASER_FOCUS.md).


Invalid thickness after a completed probe/clearance cycle now blocks jobs with
numeric diagnostics while retaining the controller connection. Correct the datum,
spacers or probe location and measure again; see [focus setup](docs/LASER_FOCUS.md).

A tested Pi-side focus/cooling deadlock correction is available; see
[focus teaching status](docs/LASER_FOCUS.md). It preserves the existing gauge
calibration and automatic thickness rule. Operator verification remains pending.

## Automatic focus from material thickness

Daily **Machine → Z axis · Ender → Measure surface** selects the focus gap automatically:
`gap_mm = max(3, 7 - 2 * thickness_mm / 3)`. Thickness is measured surface elevation
above the black border − saved honeycomb height − entered spacer thickness. Enter total spacers
before measuring (zero for material directly on the honeycomb); clear the measurement
before changing them. The panel shows thickness, automatic gap and target Z.
Edit and save **Honeycomb Z relative to border** in **Machine Setup → 7 · Z /
laser focus**. Negative means below the border. Saving clears job focus and
requires remeasurement. The initial −1.5 mm datum is the operator-reported value
for this rig, not a physically verified dimension. This workflow requires the
matching desktop and Pi thickness-focus update. See [focus setup](docs/LASER_FOCUS.md).

## Faster Z setup travel

Probe positioning and same-point probe/laser transfers use the configured XY
travel feed, bounded by the machine feed ceilings. The former 1,200 mm/min
setup cap is removed. With the matching Pi and Ender firmware, Z lifts use
1,200 mm/min (20 mm/s), lowering uses 600 mm/min (10 mm/s), and sub-millimetre
downward gauge fitting uses 120 mm/min. The native contact/homing cycle retains
its prior effective speed. Bounds, clearance, readbacks and STOP guards remain.
The firmware update requires a fresh border reference and gauge teaching.
These rates require physical qualification; see [Z setup travel](docs/LASER_FOCUS.md#setup-travel-speeds).

The coordinated Pi feature uses **E3 DEV TEST 0.7.132**, the combined
speed/connection-priority Pi companion, and matching speed firmware. That
desktop sends the existing remote actions; the Pi selects the faster feeds.
Direct/local-controller operation in the frozen 0.7.132 desktop retains the
earlier feeds. Use the combined companion's INSTALL.md for this handoff.

## First-connected app keeps Pi control

With the connection-priority Pi companion, the first E3 app to connect retains
control. A second normal E3 or E3 DEV TEST instance can view status and use STOP,
but cannot replace/disconnect the first app's connection or operate the machine.
Updated desktops show **PI IN USE** or **VIEW ONLY**. Disconnect the first app,
then Connect in the other app to transfer control.

Updated apps renew a 30-second reservation through normal status polling; a
lost reservation does not stop a Pi-owned job or change controller state.
Older desktops retain priority until explicit Disconnect or Pi service restart,
since they do not send identifiable status renewals. Full protection requires
the Pi companion; updated desktop cleanup also avoids disconnecting controllers
it has only observed on an older Pi. See [connection ownership](docs/NETWORK_MACHINE.md#first-connected-app-priority).

## Windows updates

Development publication requires the complete Compatibility CI tier to pass for
the exact release commit before packages are built. See [release review](docs/RELEASE_REVIEW.md)
and [update policy](docs/UPDATES.md).

Windows updates create the verified installer before starting E3's shutdown
deadline. Launch failure keeps the app open; launch and setup diagnostics remain
in the update cache. See [updates](docs/UPDATES.md).

## Saved Z after a normal shutdown

The retained-Z feature preserves a verified border reference and Z coordinate
when the Pi finishes a clean, idle disconnect or shutdown at or above the saved
clearance. The next connection can restore Z without probing or travel; fresh
XY Home / park is still required and automatically selects compatible saved
material focus. There is no Reuse button or startup confirmation; change the
workpiece height only when its material or supports change. Old measurements
and job selections are discarded; reuse creates a fresh guarded binding. See
[saved material focus](docs/SAVED_MATERIAL.md). If the axis, probe mount, or border/support moved while off, use
**Forget saved Z**, then use the reference action again.

This candidate requires matching desktop, Pi and restore-capable firmware.
Existing firmware-bound gauge calibration is preserved but may need one new
teaching after the firmware update. No retained-Z hardware installation or
physical power-cycle test has been performed yet. See [saved Z](docs/Z_RETENTION.md).

## Z controls in Machine and Machine Setup

**Machine → Z axis · Ender** contains daily **Reference and measure**,
Ender status/recovery and saved-Z controls beside the existing manual Z controls.
**Home / park + reference** becomes **Home / park XY** after an accepted saved-Z
restore and parks without probing again. Choose **Position probe**, then click
a solid spot in the main calibrated view on the left. Review its crosshair and
target coordinates, then press **Move probe here** to move at clearance. The
click only previews the target. The duplicate right-hand live bed view is
removed. The separate **Surface / laser focus…** button/dialog and the focus
workspace's Position XY jog row are removed.

**Measure surface** automatically calculates and selects the focus for every
job on the same flat workpiece. The daily **Workpiece focus** section shows the
material thickness, derived gap and calculated Z. Clear the measurement before
changing spacer thickness, then measure again when the workpiece or supports change.

Manual **Preview and position** controls live in **Tools → Machine
Setup… → 7 · Z / laser focus**, alongside probe XY offsets, 7 mm gauge teaching
and reference/measurement helpers, including its raw live camera preview.
**Move to focus** and **Use measured focus for next job** confirm the physical
conditions printed beside those actions;
the two separate checkboxes are removed. Headroom, manual-Z probe-stowed/path,
recovery and gauge-fit confirmations remain. This desktop layout preserves
backend safeguards, calibration and saved-Z behavior. Automatic reusable focus
requires the matching Pi companion; no new firmware or gauge teaching is needed
for this correction. See [the focus guide](docs/LASER_FOCUS.md).

The companion installer also recognizes the recorded Pi installation assembled
from targeted focus updates. A rejection of the known earlier remote-client
file by the first 0.7.120 companion is corrected in the replacement package;
the Windows executable and application payload remain unchanged.

## Focus selection and camera parking

After measuring the workpiece, successful Home / park
retains that job height after verifying clearance and unchanged controller/Z
authority. You can park for the camera view and then START without re-probing.
Changing the work still requires a new measurement. The saved 7 mm teaching is
unchanged; this correction needs only the matching Pi update.

## Measured focus for every job on the workpiece

In **Machine → Z axis · Ender**, position the probe and **Measure surface**.
Check that the same flat surface spans the job, the gauge is removed and Z/XY
paths are clear. No extra selection in Machine Setup is needed. START lifts to
clearance, completes the XY approach with output off, then moves to and verifies
the measured focus Z before laser output. Successful completion turns output
off and lifts before Home / park. Successful jobs, framing, XY jogging and
Home / park retain the workpiece height under unchanged controller/reference
authority. A new measurement replaces it. Lost reference, STOP, failed moves
or changed calibration block powered jobs until a fresh measurement; they
cannot silently fall back to XY-only cutting. Compatible workpiece settings are reused automatically after a clean restart
and verified Home / park with the matching saved-material companion. Establish a fresh reference/measurement after
the matching Pi update; saved gauge teaching is preserved.

The focus-preview client fix refreshes completed-operation status before
presenting the target, preserving the operator's saved gauge calibration.
See [current verification and build status](CURRENT_STATE.md).

Surface measurement supports the matching firmware's requested **-10 mm below
border** probing limit. The Pi validates its advertised contact range and the
desktop displays it; older -2 mm firmware remains supported. Normal Z jog and
focus travel still begin at Z0. Installation and the requested physical retry
are tracked in [CURRENT_STATE.md](CURRENT_STATE.md).

The probe-failure candidate corrects discarded CR Touch deployment/stow errors
and adds first/second-touch failure evidence to the focus error. Native tests now
execute the real descent and pin-control wrappers with fake hardware. The -10 mm
candidate completed the previously failing paper measurement; repeatability and
gauge-focus accuracy remain unverified. See [the focus guide](docs/LASER_FOCUS.md).

## Recovery after a failed surface probe

**Machine → Z axis · Ender** provides a separate **Recover XY at current height**
action when a retained Z-clearance restriction prevents ordinary Home. After
reconnecting the controllers, freshly confirm that the probe is physically
retracted and the entire XY homing/search/parking path is clear at its current
height. This moves only XY and still requires a separate border reference.
Install the matching Pi companion first; see [the focus guide](docs/LASER_FOCUS.md).
The physical cause of a generic PROBE_FAILED remains undetermined.

## Focus preview readiness

Preview target calculates a Z destination; Move to focus is the separate motion
action in **Machine Setup → 7 · Z / laser focus**. The page explains any
missing prerequisite above that button. A camera interruption does not
invalidate the already measured surface's Z preview. See [surface / laser focus](docs/LASER_FOCUS.md).

## Z focus workflow compatibility

Camera-selected honeycomb positioning and2/5mm teaching jogs require the matching
Pi companion. Existing surface-height V2 firmware supports these actions without
a firmware update. Reference border also accepts a freshly verified homed Z below
20mm by first positioning at the native cycle's checked starting height. See
[Surface / laser focus](docs/LASER_FOCUS.md) for the complete sequence.

## Live Z and honeycomb focus positioning

The Machine-tab and Machine Setup Z readouts can display executed
controller step counts during motion with the matching live-Z firmware and Pi
companion. Homing readings are labelled unreferenced; stale samples disappear.
Focus positioning uses both the configured machine rectangle and any explicit
fixed honeycomb polygon, with complete transfer-path checks. See
[the focus guide](docs/LASER_FOCUS.md). No live readout is an encoder measurement.

## Camera probe selection feedback

Rejected probe selections retain a red marker and show the calculated XY,
failed limit and original image pixel. They cannot enable movement. This makes
camera mapping rejections inspectable without estimating clicks from screenshots.

## Gauge teaching controls

Machine Setup → **7 · Z / laser focus** offers fine 0.1/0.5 mm steps and
1/2/5 mm approach steps with matching Pi support. Its displayed Z travel range is independent of the
probe's contact coordinate; the taught laser offset may be negative. Use small
steps near the gauge fit. See [laser focus](docs/LASER_FOCUS.md).

## Focus camera preview sizes

The daily Position probe action uses the main calibrated image and its displayed
machine or honeycomb coordinates. A fresh image with matching camera and
calibration metadata is required. Machine Setup retains its raw camera preview,
including support for the Pi's reduced full-frame images; those clicks are
converted to original camera coordinates before lens and bed correction.
Resizing either view does not change the target. Existing motion checks remain.
See [laser focus](docs/LASER_FOCUS.md). This correction needs only a desktop update.

## Ender connection recovery

**Machine → Z axis · Ender** shows Ender readiness separately from XY homing. An
explicit Reconnect Ender retries the shared connection and verifies outputs
off, while retaining configured limits and offsets. It never replays motion.
Matching Pi support is required; recovery from a firmware halt additionally
requires the new compact recovery firmware. See [Ender recovery](docs/ENDER_RECOVERY.md).

## Probe positioning completion

Focus positioning waits for the commanded travel to finish, with a bounded
timeout based on distance and feed. It uses the configured travel speed up to
1,200 mm/min. Required confirmations appear above their actions. This correction
requires the matching Pi companion update; see [laser focus](docs/LASER_FOCUS.md).

## Camera probe selection limits

Camera probe selection covers the configured work area using the current bed
map. The initial calibration grid is not a travel boundary; points beyond it
receive an informational preview note. Probe and laser-return carriage limits
still apply. See [the focus workflow](docs/LASER_FOCUS.md).

## Console diagnostic replies

Window > Console retains manual command replies and errors in the current
window, including on Pi connections. Copy the response pane with Ctrl+A/Ctrl+C.
This source fix is not yet in the selected frozen build. See
[Console and laser-fan diagnosis](docs/CONSOLE_DIAGNOSTICS.md).

## Laser focus setup

The daily reference workspace's **Position probe** mode lets you click the main
calibrated view on the left, review the mapped target and explicitly move the
probe there at clearance using its saved XY offset. It uses current lens/bed
calibration and preserves a separate Measure surface action. Camera estimates remain on the bed plane; raised work
requires a visual probe-placement check. See [laser focus](docs/LASER_FOCUS.md).

The Machine Z section provides step guidance beside the main view; Machine Setup
tab 7 retains its own raw live bed view for calibration. A saved measured probe
XY offset enables separate probe/laser transfers over the same spot at
clearance, with the Pi checking positions and retaining only that measurement.
See [the focus sequence](docs/LASER_FOCUS.md) for the matching Pi update and
operator calibration; no additional mainboard flash is needed for this change.

Teach the 7 mm gauge in **Machine Setup → 7 · Z / laser focus**. Measure a work
surface in **Machine → Z axis · Ender** to set the focus for subsequent jobs.
The daily gap is calculated continuously from measured material thickness;
Machine Setup tab 7 retains manual **Preview and position** helpers.
Raised supports contribute to surface elevation without being mistaken for
material thickness. It requires the matching Pi companion and surface-height
V2 firmware. Calibration and positioning are explicit laser-off actions;
**Measure surface** automatically selects reusable focus for the coordinated job
sequence. Raised-work camera correction remains separate.
See [the calibration and installation guide](docs/LASER_FOCUS.md).


The working Ender's startup failure is under [F401 diagnosis](docs/ENDER_STARTUP_DIAGNOSIS.md).
Its historical F4 version does not establish flash capacity. A bounded Pi-only
identity capture is ready; no new firmware or physical fix is claimed.

A separate [experimental F103RET6 installer](firmware/ender_aux_f103/README.md)
includes USB updates from its first installation. It has offline verification
only. The working Ender's historical firmware identifies F4, so this candidate
is not recommended as a trial fix for that machine's current startup failure.

The [mainboard SD firmware](firmware/marlin_mainboard/README.md) now supports
independent FAN1/FAN2, native probe deployment/stow, Z motion and bounded native
material-height measurement. The complete SD installer and stock rollback kit
are ready for operator physical validation. The spare has exercised real
firmware command/readback paths and now runs this image. See
[installation](firmware/marlin_mainboard/INSTALL.md) and
[validation](firmware/marlin_mainboard/VALIDATE.md). The working machine, Pi and
webcam have not been changed. Earlier prototype/BENCH notes below are historical.


For the intermittent Ender connection investigation, see the bounded
[operator-run USB capture](docs/ENDER_USB_CAPTURE.md). It retains transfer
metadata with the webcam running; actual Pi capture validation is pending.


Desktop numeric fields now support clearing/replacing numbers and typing
incomplete decimals without losing keystrokes. Enter, Tab or leaving the field
commits a valid value; existing Apply/Save actions remain. See
[numeric editing](docs/NUMERIC_INPUT.md).

E3 Dev's Machine tab includes Ender Z jogging and adjacent reported height;
the saved Z maximum is configured in Machine Setup. The matching Pi companion owns movement validation
and persistence; see [Z controls](docs/MAINBOARD_Z_CONTROLS.md).

The compact F401 source now includes a border-relative Z80 upper travel ceiling,
aligned with E3's existing manual-Z limit. Firmware identification and update
instructions are in [the compact profile](firmware/marlin_mainboard_compact/README.md).
The installed 08beaf0d image does not include this new planner check.

Automatic Pi cooling on the physically identified FAN1 is available as an
opt-in Pi companion: 45 C on, 40 C off. See [Pi CPU cooling](docs/PI_CPU_COOLING.md)
for installation and current physical validation limits.

Compact F401 operator update: the Pi native homing client recognizes the
compact V1 Z0 endpoint before its final Z20 lift; stock retains the Z5 check.
The source-checked Pi patch kit is built by `scripts/package_compact_probe_fix.py`.
See `firmware/marlin_mainboard_compact/PROFILE.md` for the contract and
`CURRENT_STATE.md` for physical validation limits.

The working Ender has been restored to stock **2.0.8.26F4**, with its normal
screen and Pi USB M115 response verified by the operator. A new
[compact F401 SD/USB installer](firmware/marlin_mainboard_compact/README.md)
fits either supported 256/512 KiB F401 and includes USB updating in its first
installation. It retains both fans, native probe/Z and material-height commands.
The stock touchscreen menu, heaters, extrusion and SD jobs are disabled; check
startup through USB. The package includes stock recovery and needs physical
acceptance before attached-hardware use. Earlier development notes follow.

Connected startup now has updater 0.2.0 and a bounded Pi Marlin-readiness
handshake. Ordinary traffic cannot hold the updater; incomplete images still
remain in recovery. A new SD install and companion Pi source update are required.
[Startup validation](firmware/marlin_mainboard/STARTUP.md) remains operator-pending; no physical
fix of the separate zero-response fault is claimed. Earlier release notes follow.

An experimental [native Marlin material-height patch](firmware/marlin_material/README.md)
now preserves the fast/slow probe cycle with a separate bounded contact range.
The spare has verified USB startup, capability reporting, unhomed rejection and
return to the retained updater; it has been restored to BENCH 0.2.0. Physical
probing of this new firmware remains unverified. The working-machine stock
firmware previously measured a thin piece successfully; see CURRENT_STATE.md
for the latest measurement and dwc2 USB evidence, superseding older pending notes.
Experimental spare-board firmware now has a separate [retained-loader USB updater project](firmware/ender_aux/README.md). It builds a USB-updatable STM32F401RET6 bench application with simulated FAN1/FAN2, Z probe and Z controls, plus raw probe-input reporting; physical outputs stay disabled. See the [bench console guide](firmware/ender_aux/BENCH_GUIDE.md). The operator verified SD installation, a USB update and cold startup on the spare. The controlled incomplete-upload test also recovered successfully through USB and normal startup. Power loss during active flash writes and broader fault recovery remain unverified.

Source material-height tests now provide `reference-border` and `measure-height` with a required border contact check and one contact per material reading. See [the test procedure](docs/MATERIAL_HEIGHT.md#current-height-test-using-the-source-cli). Physical measurement validation is pending; legacy desktop probe buttons remain blocked.

**Material-height Z sequences are under correction** after observed descent
without pin deployment. Reference and Measure remain blocked while separate
[operator-run pin diagnostics](docs/MATERIAL_HEIGHT.md#operator-run-pin-diagnostics)
provide Inspect, Deploy and Stow actions with no axis commands. The earlier
accepted border result is not physical safety validation.
The separately confirmed [native-cycle test](docs/MATERIAL_HEIGHT.md#single-native-fastslow-cycle-test)
uses a 5 mm initial lift, one native Z homing cycle and final Z 20 mm clearance. It moves Z but
does not report material thickness; physical verification is pending.
The test accepts either reset position or already-homed Z 20 clearance, and a
rejected pre-check no longer shuts down otherwise healthy connections.

The [production height workflow](docs/PRECISION_PLACEMENT.md) acquires lower,
upper and independent middle-height observations without replacing the support
map. Its selected measured plane applies consistently to photographs, tracing,
template placement and bound jobs. Physical qualification remains pending.
Machine Setup's seventh tab is **7 · Z / laser
focus**, with the current surface-height V2 workflow, probe XY offset calibration
and 7 mm gauge teaching. It replaces the earlier Material height page;
[the focus guide](docs/LASER_FOCUS.md) and [current state](CURRENT_STATE.md) record
the supported protocol and physical verification history.

The development START flow displays acknowledged upload progress, verification,
and starting while Pi status monitoring remains responsive during upload syncing
and validation. Brief refresh gaps are distinguished from failed status requests;
all motion and execution-ownership checks remain in force. See
[status and progress](docs/REMOTE_STATUS_AUTHORITY.md).

Version **0.7.0** consolidates the controller/session, desktop status, STOP
recovery, and serial timing work. GRBL axes remain held while READY_MOTION;
primary Marlin's configured post-job release remains dialect-specific.
See [current verification](CURRENT_STATE.md) and [versioning](docs/VERSIONING.md).

Development diagnostics now preserve primary serial/receiver evidence in the
Pi journal automatically on an acknowledgement timeout, before recovery closes
the session. See [timeout evidence](docs/PRIMARY_SESSION_AUTHORITY.md#automatic-timeout-evidence)
for collection and interpretation. This instrumentation does not resolve the
intermittent stall observed on 0.7.0.

A self-hosted camera-alignment and vector-placement application for a
laser-converted 3D printer. It includes a native PySide6 project and machine
setup workspace plus a legacy dependency-light browser workflow. The initial hardware target is
an **Ender-3 S1 Pro**, a **Creality 10 W blue-diode laser module**, and a
stationary overhead **Logitech C920**.

> **Project status: early alpha.** The portable geometry, calibration, project,
> tracing, and G-code layers are under active development. Windows supports the
> authenticated Raspberry Pi job-execution/camera node; direct local serial and
> Linux-specific camera controls remain Linux-only. E3 has no simulated hardware
> runtime: unavailable hardware remains unavailable. Powered alignment experiments are recorded in
> `CURRENT_STATE.md`, but the controller/profile and final physical accuracy
> are not yet verified configurations.

> The network-hardware candidate lets Windows prepare/upload an exact job while
> the Raspberry Pi owns one guarded `MachineService`, the controller serial port,
> and execution after START acceptance. An accepted job continues through loss
> of Windows or Wi-Fi; the connection is not a run-enable heartbeat. Pi failure
> never auto-resumes. Direct USB hardware remains Linux-only. This new ownership
> path is software-tested but is not physically verified; see
> [docs/NETWORK_MACHINE.md](docs/NETWORK_MACHINE.md).
>
> Primary GRBL sessions now observe idle faults continuously and reject unowned
> replies before another command writes. STOP and uncertain execution attempt
> realtime abort before M5/close; successful jobs retain verified stepper hold.
> See [primary session authority](docs/PRIMARY_SESSION_AUTHORITY.md) for behavior,
> limitations, and pending physical acceptance.
>
> Desktop monitoring publishes machine snapshots independently of optional job
> details. Stale machine status blocks motion without claiming a controller
> reset. Explicit **Home / park** can be repeated while idle and disarmed in
> READY_MOTION. See [Pi status authority](docs/REMOTE_STATUS_AUTHORITY.md).
> Pending Start preserves machine-status freshness. Job failure dialogs identify
> the Pi job, ignore stale/nonterminal records, and treat expected STOP as a
> normal outcome while retaining distinct cleanup failures.
> Pi serial timing now separates idle readiness waits from queue access and
> gives pending command/boundary work a turn before another receive poll.
> See [serial receive timing](docs/SERIAL_RECEIVE_TIMING.md) for regression
> evidence and the remaining physical speed retest.
>
> Primary-controller reliability uses generation-bound sessions. A candidate is
> not usable until a bounded, quiet serial synchronization and complete safe
> GRBL identity/alignment handshake succeed. Software STOP permanently
> quarantines the old session and starts communication-only recovery; successful
> recovery still requires **Home / park** before job motion. **START JOB** now
> performs that full sequence automatically when HOME_REQUIRED, then runs the
> exact prepared job only after success. STOP cancels that pending start. This is a
> software protocol-integrity measure, not a safety-rated stop or interlock. The
> pre-change mechanisms are recorded in the
> [primary-session failure audit](docs/GRBL_SESSION_FAILURE_AUDIT.md), and the
> later hardware campaign is defined in the
> [primary-session recovery validation runbook](docs/GRBL_SESSION_RECOVERY_VALIDATION.md).

Read [CURRENT_STATE.md](CURRENT_STATE.md) for the active branch and verification
boundary. [PROJECT_STATUS.md](PROJECT_STATUS.md) is the dated 2026-08-06 Windows
portability snapshot retained as historical evidence. Read [SAFETY.md](SAFETY.md)
before connecting hardware.

For permanent-camera calibration, follow the single current-version
[Permanent Camera Setup Runbook](laser_aligner/operator_docs/PERMANENT_CAMERA_SETUP.md).
It gives the exact five-tab button sequence, completion gates, and calibration-job
handoff rules. The longer calibration documents are technical references, not
alternative operator sequences.

## What is implemented

Shared core and browser workflow:

- Browser-based local calibration and placement interface with no paid cloud service
- Logitech C920 capture through Linux V4L2/OpenCV
- Manual focus, exposure, white-balance, and gain locking when exposed by the camera driver
- Precision analysis capture that settles, discards buffered frames, measures a
  configurable fresh-frame burst, rejects temporal outliers, and reports mark
  jitter plus camera-control readback
- Multi-image checkerboard lens calibration
- Multi-point image-pixel to machine-XY homography with RANSAC and residual error reporting
- Perspective-corrected, top-down bed photograph
- Traditional computer-vision detection of a rectangular workpiece
- SVG loading and display with drag, size, and rotation controls
- In-house SVG vector parser for paths, lines, polylines, polygons, rectangles, circles, ellipses, groups, transforms, curves, and arcs
- Path flattening, nearest-path ordering, design bounds checks, zero-power framing, and vector G-code generation
- Linux serial communication without a mandatory pyserial dependency
- Exclusive Pi-local serial ownership plus transport-owned RX purge/quiet
  evidence, with bounded failure when startup input never becomes quiet
- GRBL/Marlin identification probes and a read-only diagnostic command console (`M5` is the only actuator command accepted there)
- Temporary laser arming, automatic disarming, and software stop
- Unit tests and GitHub Actions configuration

Native desktop workflow:

- Dimensional inputs accept metric or imperial suffixes (`25.4 mm` or `1 in`;
  likewise `mm²`/`in²`). Job and Jog speeds use percentages of the running
  machine's configured work and travel limits respectively. Hover for the exact
  mm/min value and 100% reference. Engineering speed limits remain explicit
  physical values; project and controller values retain their existing units.
- Every desktop table supports dragging column dividers, including the last
  column, and double-clicking a divider to fit its contents. Widths survive row
  refreshes for that panel's lifetime. Preview opens with balanced canvas/details
  space and readable operation names, speed, and power before technical fields.
- LightBurn-inspired compact icon chrome with a bright drafting bed, persistent
  runtime/safety status, always-present selection properties, one full-height
  right sidebar for Cuts, Camera, Objects, Shape, Templates, Trace, Machine, and
  Material Recipes, and a fixed 30-color operation palette. Objects rows expose
  their shared operation color as a clickable swatch that uses the normal
  undoable Cuts/Layers color path. The former lower Laser and raw-G-code docks
  are removed so the workspace extends downward
- Consolidated primary runtime controls keep Connect/Disconnect and the
  intentionally disabled Pause beside the always-available software STOP. The
  strip moves to its own toolbar row and wraps status above controls at compact
  widths, while global preparation/execution progress remains at the bottom
- The shared Generate action remains available from the Job toolbar and appears
  directly below Create cuts in Templates and Create objects in Trace
- PySide6 machine-coordinate workspace with camera overlay, pan, zoom, grid,
  rulers, snapping, toolpath preview, a 70%-opacity camera default, selectable
  corrected-overlay rates from 0.5 through 15 fps with a 2 fps default, and a
  draggable viewport-fixed overlay key. These are requested maximum cadences;
  slow correction or network delivery drops timer ticks instead of queuing
  overlapping frame work
- Multi-object `.e3laser` projects with operation layers, undo/redo, grouping,
  alignment, distribution, ordering, autosave, backup, and recovery
- Schema-5 projects retain native PATH/POLYGON geometry with versioned line and cubic Bézier
  segments, multiple open or closed subpaths, and explicit even-odd or nonzero
  fill rules. Curves remain native through project editing, transforms,
  duplication, grouping, save/reopen, autosave, recovery, and workspace
  rendering; planning flattens them deterministically in physical millimetres
  at one controlled boundary. Schema 4 adds validated optional material-surface
  provenance; schema 5 adds optional image background cleanup. Older E3 builds
  reject newer project files; schema 1–4 projects
  migrate without changing geometry
- Rectangle, rounded rectangle, ellipse, line, imported SVG/LightBurn paths,
  imported 2-D laser G-code (`.gc`, `.gcode`, `.nc`, `.tap`) reconstructed into
  output-disabled speed/power layers, vector outline text, and automatically
  bridged stencil-safe text objects, with
  numeric width/height and corner-radius editing for rectangles
- **File > Import…** and **Ctrl+I** open one file picker filtered to supported
  SVG, bitmap, LightBurn and laser G-code files. E3 reviews the selected file
  with the matching importer. Blocked scans
  disable Import, valid or warning-only scans require explicit approval, and
  Cancel leaves project, history, selection, active layer, and authoring state
  intact. The review caps each rendered list at 200 with exact omitted counts,
  and its SHA-256 approval is rejected if source bytes change before strict
  import
- **Objects > Raster / Vector parts…** assigns individual marks or contours
  within imported artwork. [See how to separate engraving from outlines](docs/DESKTOP_UI.md#assign-raster-and-vector-parts).
- A dedicated **Trace image to vectors…** action for exactly one selected raster
  image. Its modal review first shows the decoded original, foreground mask, and
  a bounded **Quick preview** contour overlay, then replaces that display with
  the exact **Verified** native fit in a separate worker. Quick geometry is
  display-only; **Create vectors** remains disabled until the verified fit and
  all authoritative validation finish. The verified fit includes one shared,
  conservative post-fit recovery of arbitrary-angle lines and conceptual
  circular arcs from compatible baseline spans. High-contrast color presets and
  preview-only opacity repaint locally; the workflow supports
  automatic, manual, or usable-alpha detection; and creates one native
  multi-contour line/cubic PATH while preserving the image frame, position,
  rotation, and mirrors. Closed-contour fitting uses full-cycle seam
  canonicalization, physically persistent corner evidence, scale-aware straight-
  run classification on both cornered and smooth contours, shared tangents at
  non-corner joins, constrained cubic handles, Newton reparameterization, and
  conservative continuous fit validation. Material straight source runs persist
  as native lines after revalidation, while shallow arcs and rounded transitions
  remain cubic, so raster phase does not invent angular shoulders or hide
  between-sample lobes.
  Compatible adjacent spans merge only after the same fit and native-topology
  checks pass. Replace, Keep, optional source hiding, safe-layer creation, and
  vector creation are one undoable operation
- Persistent rectangle drawing directly on the bed with a live active-layer
  preview, snapping, immediate selection, and undo/redo-backed commits
- Direct single-object corner resizing and rotation on the canvas, including
  fixed-size handles, Shift-to-snap rotation, and undo/redo-backed commits
- Camera-traced, locked Stock boundaries plus a contextual layout toolbar for
  horizontal/vertical centering, rotation parallel to meaningful stock edges,
  and fit-to-stock scaling with preset or custom uncut margins
- Per-layer line, fill, vector-raster, and grayscale-image speed, power, pass
  count, ordering, exact scan interval/absolute machine angle, laser-off raster
  overscan, estimates, and image-aware zero-power framing
- Material-specific, acceleration-aware Vector and Raster Power Correction
  layered over GRBL `M4`, with bounded corner/image-edge ramps and exact Preview
  diagnostics
- Mandatory window-modal exact-job Preview with a distinct **START JOB** gate,
  time scrubber, animated playback up to 40×, cut/travel visibility, power
  shading, live move coordinates, timing and distance statistics, and PNG export
- Machine-aware SQLite material recipes with strict stable-profile
  compatibility, complete one-step operation-layer application, and preserved
  custom CRUD; recipes remain authoring aids and never become execution
  authority
- Camera focus/sharpness controls
- Authenticated raw Live Monitor for Pi-hosted cameras, preferring exact source
  JPEG passthrough from the single-owner native Linux V4L2 backend and visibly
  falling back to 1280×720/10 fps transcoded JPEG when native capture is
  unavailable, with distinct Capture, Network, Display, and source Age diagnostics.
  The monitor clears images two seconds old and shows **STALE** until fresh
  video arrives. With the machine idle, use **Tools → Refresh camera** (F5)
  in the main window to reopen a stalled camera.
- Native Machine Setup for camera controls and preview, checkerboard lens
  calibration, a fresh keyed 5×5 base-map job with automatic orientation and
  transactional installation, manual/CSV fallback mapping, eight-point fine registration,
  reviewed translation/full-bed refinement with rollback, bounded 5×5 local
  correction, independent 4×4 holdout validation, and guided five-point
  holdout accuracy validation. Registration and validation can use precision
  multi-frame capture and can be repeated without another home cycle to
  separate camera variation from homing variation. Every numbered tab shows a
  compact Goal / Do this now / Done when guide; Bed Mapping presents ruler
  capture and four-edge honeycomb saving as two ordered, status-backed actions
- Profile-driven first-run and Machine Manager for multiple saved GRBL and
  Marlin machine/tool snapshots. Edits select the next launch without
  hot-swapping the immutable running identity or contacting hardware; new
  projects resolve curated operation defaults from that running identity and
  fall back to a visible 0%-power, output-disabled layer when unmatched
- Binary per-layer Air Assist using the existing project setting, with typed
  mappings for disabled output, same-primary GRBL coolant or indexed Marlin fan,
  and a Pi-owned `secondary_marlin_fan`. Secondary jobs carry strict non-comment
  `E3AIRASSIST <mapping-sha256> ON|OFF` instructions in their immutable program
  bytes; the Pi validates and intercepts them before the separate primary GRBL
  stream. Powered requests without a usable mapping fail closed, and STOP keeps
  primary `M5`/STOP authority ahead of bounded secondary cleanup
- A sixth read-only Coordinate Audit tab with running-machine/calibration
  binding checks, immutable capture-time GRBL pose evidence, machine/support
  overlays, and clicked-point tracing across camera, beam, honeycomb, and
  carriage coordinate frames. Only its explicit capture action commands
  hardware; refresh, report copy, and point inspection are observational. Bed
  Mapping displays the same saved-machine physical span read-only and blocks
  support detection until that dimension is configured in Machine Manager
- Structured Job Preflight remediation with numbered recovery steps and fixed,
  UI-only navigation to the relevant Machine Setup tab or Machine Manager;
  navigation grants no camera, calibration, motion, or laser authority
- Versioned `.e3template` cutting-template library with manual selection,
  geometry-based automatic matching, role-labeled camera/cut overlays, rigid
  alignment review, and one-step undo when aligned cut objects are created
- Dedicated regular-grid template designer with a live preview, editable cut
  size/radius, rows, columns, edge-gap or center-pitch spacing, and direct
  template-library or project-object creation
- Guarded controller connection, camera-pose parking, diagnostics, job run, and
  software stop; successful powered jobs drain queued motion, Home/park, and
  retain controller-verified GRBL stepper hold and coordinate trust, with visible
  completion phases and failure alert
- Bounded desktop shutdown with active remote-camera socket interruption, a
  short idle-Pi Disconnect attempt, non-destructive detach for Pi-owned jobs,
  cooperative CPU cancellation, late-callback suppression, and a hard
  four-second process-exit deadline; ordinary operation timeouts are unchanged
- Authenticated, versioned Pi-owned job upload/execution with atomic local job
  storage, independent Pi preflight, durable START ownership, reconnect/status/
  terminal-result discovery, priority STOP, bounded retention, capability-gated
  safe policy-mismatch field diagnostics, and no fallback to the incompatible
  legacy raw-serial bridge
- Validated G-code export; no operator capability requires the browser UI

Follow the [Permanent Camera Setup Runbook](laser_aligner/operator_docs/PERMANENT_CAMERA_SETUP.md)
for the native calibration workflow. See [docs/MACHINE_SETUP.md](docs/MACHINE_SETUP.md)
for technical detail and browser parity, and [docs/JOB_PREVIEW.md](docs/JOB_PREVIEW.md)
for the generated-job review workflow.
See [G-code project import](docs/GCODE_IMPORT.md) for the supported foreign
program subset, layer reconstruction, and review boundary.
See [Power Correction](docs/POWER_CORRECTION.md) for its mapping, motion model,
overscan interaction, limitations, and tuning guidance.

To engrave lettering and trace an ornament border, select the import and press
**Ctrl+Shift+R**. In a bitmap, click the border and choose **Vector**. The
lettering stays raster. Check **Outside edges only** for one path around a thick
border and **Preview edges** to inspect it. In vector artwork, drag around the
lettering and choose **Raster**, then select the border and choose **Vector**.
Click **Apply** and review the layers in **Cuts**. New part layers have output
disabled and power set to 0%. Undo reverses the assignment in one step.

To convert an entire single-color image, select exactly one image in the
**Objects** panel and choose **Trace image to vectors…**. Adjust the physical
minimum-feature area, smoothing, and **Native fitting tolerance** while
reviewing the original, mask, and overlaid contours. **Quick preview** appears
without waiting for cubic fitting and topology checks; **Refining verified
vectors…** remains responsive, and only **Verified** enables **Create vectors**.
Changing settings invalidates both stages and coalesces work to the newest
values. Choose a magenta, cyan,
yellow, white, or black comparison overlay and adjust its opacity without
rerunning or changing the trace, then choose whether to replace or retain the
source. Keeping the source leaves it in place beneath the new, selected vector
and preserves the hide-source choice. Preserving all contours keeps counters and
closed child subpaths in the same native PATH. The fitted lines and cubic
Béziers are persisted directly; the review reports validated maximum/RMS fit
error plus hard-corner, recursive-split, and verified-merge counts. Material
curved spans also use RMS and signed-normal distribution evidence to avoid a
one-sided fit that is numerically bounded but visibly off-center.
Before exact fitting, eligible non-nested curve samples use the original
grayscale/alpha raster to recover a bounded subpixel threshold crossing along
their local contour normal. Ambiguous profiles are left unchanged, and detected
hard corners plus persistent straight runs remain locked to the extracted
contour. The 0.10 mm displayed tolerance and existing 0.08 mm internal fit
budget remain fixed; this source-edge step does not introduce a local span
tolerance or give Quick Preview geometry authoring authority.
After the baseline fit, the source-neutral primitive-recovery stage may replace
compatible neighboring spans with arbitrary-angle total-least-squares lines or
conceptual circular arcs. This is geometric fitting, not OCR, font, logo, or
template recognition. Maximum, RMS, and endpoint/join gates are bounded
jointly by source-pixel spacing and the existing fit tolerance. Only bounded
isolated defects allow adjacent corner partitions to be joined into an arc;
substantial straight runs and retained corners remain protected. A recovered join may move an observed corner only
to a nearby model intersection inside both endpoint allowances; a rejected
hypothesis, unsafe join, or failed frame or topology check keeps the original
fitted pieces unchanged; a rejected compound result is rerun once through the
complete baseline fit with recovery disabled. Model selection tries a line,
then a circle, then the unchanged freeform fallback, with bounded arc unions
across proven local defects and no increase in the replaced segment count. Circular arcs are stored as bounded canonical cubic
Bézier spans, so the native schema, existing G0/G1
planning, and Straighten behavior do not change. The stage does not rotate or
deskew the raster and does not change thresholding, source-edge localization,
or smoothing.
Preview/topology samples are not a second authoritative geometry copy. When
planning is requested, E3 applies the complete
object transform and then adaptively flattens the native curve at the fixed
0.025 mm planning tolerance before the existing G0/G1 pipeline. A trace uses an
existing layer
only when it is a visible Line layer already at 0% power with output disabled;
otherwise E3 creates `<image name> trace` with those safe settings and selects
both that layer and the vector. Its ordinary layer swatch uses the same color
picker as other Line layers. This is an offline authoring action: it does not
generate G-code, enable output, connect, move, Home, arm, or start a job.

The desktop also contains an automated and behaviorally tested
object-tracing workflow for converting detected camera outlines into editable
project objects or one construction-only Stock boundary. Rounded-label output
previews the same fitted vector that will be created. A Stock boundary persists
in the project and drives center, edge-rotation, and fit-to-stock commands while
remaining excluded from all laser output and framing. Repeated rounded-label
grids can share one fitted cell geometry and
lattice so damaged observations and inferred gaps produce corresponding
identical row/column objects, while pixel contours remain available for
irregular objects. Ordinary non-grid Auto and By contrast freeze one corrected
frame, apply the guarded Trace ROI, suppress only trusted empty bed whose
structure and compensated Lab appearance both match the reference, normalize
eligible material with polarity-specific opening/closing backgrounds, and use
bounded image-derived Auto threshold selection before the shared raster
4× contour/native-fit path. Otsu remains the baseline; cheap source-resolution
stability, coherent/thin-stroke retention, speck, occupancy, and border evidence
choose the exact production threshold before native fitting. The Trace inspector
shows that byte for a successful Auto raster result, `N/A` for an Auto Color
winner, and no stale value after Clear, failure, or settings changes. The 4× path
keeps bicubic edge localization at real source boundaries while locking
homogeneous source interiors so interpolation cannot invent holes or islands.
For these non-grid raster routes, object filtering and enclosed-hole cleanup are
independent: minimum object area first removes source-resolution connected
foreground components, maximum object area later rejects complete vectorized
root candidates, and minimum/maximum hole area define the inclusive range of
legitimate holes. Holes below the hole minimum or above its optional maximum are
filled in the exact
production Mask before contour extraction; the external border-connected
background is never filled, and background touching hard-ineligible pixels is
likewise protected. Existing Trace preferences inherit the old minimum hole
behavior once and use no maximum-hole filter until explicitly changed.
**Trace detail** then independently selects either the default **Full detail**
compound hierarchy or **Outer silhouette**, which fits only each disconnected
root's true exterior boundary. Outer silhouette does not solid-fill the Mask,
close exterior gaps, take a convex hull, merge roots, or weaken validation;
exterior-connected notches and concavities remain. A bounded external-only
extraction path prevents ignored holes and nested islands from consuming
contour-hierarchy or native-fit budgets. Manual/Auto Contrast, top-level Auto,
and Color honor this choice, while Grid retains its specialized Full-detail
interpretation.
On hardware, Trace completes Home / park before acquiring the temporary
capture-only stepper hold; only the short settle/discard/raw-frame burst is held.
The Camera display selector exposes the exact **Camera**, **Exposed bed**,
**Eligible**, **Normalized**, and production **Mask** stages without granting
project or laser authority. After a successful non-grid native **Cut geometry**
result is created, E3 selects the new combined object or complete separate-object
batch and reviews that finished project geometry in the normal Shape inspector.
Straighten uses current world-space native lines, demonstrably near-linear
Béziers, component axes, and component alignment—never OCR or source pixels—and
applies one rigid shared-pivot project transform. Ambiguous evidence and failed
native fits do not receive an offer. Straighten is its own CommandStack edit, so
Undo and Redo restore and reapply the exact placement without a parallel Reset
state. Stock boundaries and unrelated project objects remain ineligible. An
operator-reported
2026-08-30 Coleman run found a much cleaner Mask at manual threshold 128 (with a
later bounded topology failure), usable geometry near 150, and a successful
Auto-selected threshold of 170. Those observations lack a recorded
controller/firmware/configuration acceptance record, and Straighten itself still
needs physical validation. See
[docs/OBJECT_TRACE.md](docs/OBJECT_TRACE.md).

For individual pieces or openings, turn off **Use grid**, choose **Select
detection area**, and drag a box around the objects with a little margin.
**Clear area** restores the full eligible camera view. Objects cut by the box
edge are omitted; enlarge the box if a wanted object disappears. Existing
trusted work-area limits and empty-bed suppression still apply inside it, and
traced objects keep their original coordinates. The box lasts only for this
session and clears on a new/opened project or changed calibration/project frame.
Non-grid Auto/Contrast can retry a topology failure once with a tighter native
fit, retaining the same mask and validation. The reported round-piece scene
and physical placement remain unverified.

Reusable label-sheet cutting templates can be created from visible project
objects, selected manually or ranked against detected sheet geometry, and
placed by reviewed translation and rotation. Drag the cyan preview directly in
the workspace to move the whole cut layout, or drag its round handle to rotate
it; the canvas and numeric placement fields remain synchronized. Scale is never applied
automatically. Marker IDs are reserved in the file format but marker detection
is not implemented. Automatic review uses one frozen corrected-camera frame,
rejects weak or ambiguous fits, and always leaves final adjustment and approval
to the operator. See
[docs/CUT_TEMPLATES.md](docs/CUT_TEMPLATES.md).

For a regular label sheet, open **Create > Design grid cutting template…**.
Enter the rectangle width, height, corner radius, row/column count, and spacing
as either the clear edge gap or the center-to-center pitch. The designer shows
the resulting footprint and supports at most 500 cuts. A saved grid keeps its
editable parameters; custom templates can still be created with **From current
project…**. Grids with fewer than three cuts remain available for manual
placement but cannot pass automatic matching. Automatic matching does not
compare corner radius, so templates that differ only by radius must be selected
manually.

## Deliberately disabled by default

The packaged default is a setup template, not a runnable machine. Its controller
port is the explicit `SELECT_CONTROLLER_PORT` placeholder; the former implicit
`/dev/ttyUSB0` default is not treated as a configured machine. First-run must
save a real machine before `CoreRuntime` is created. In every configured profile:

- Every normal browser and desktop launch is hardware-capable, but startup does
  not automatically connect to the configured controller.
- Motion remains blocked until `machine.allow_motion` is explicitly changed.
- Positive laser commands receive a one-use, time-limited authorization for the
  exact prepared program when Preview's **START JOB** enters the guarded run path.
- A zero-power program contains no `M3`/`M4` laser-enable command; positive
  output is never used merely to outline a job.
- Laser-head mounting offsets default to zero. Real-hardware profiles can set
  `laser.spot_offset_x_mm` and `laser.spot_offset_y_mm`; generated jobs show the
  applied values and validate both desired spot and shifted controller bounds.
- The shipped server configuration binds to `127.0.0.1`. An explicitly
  configured IPv4 wildcard bind still rejects non-loopback clients and requires
  the guarded Host, Origin, JSON, and per-process token checks.

These are software guardrails, not safety-rated controls.

## Fastest way to try it on Linux

On Linux Mint, Ubuntu, or Debian:

```bash
unzip laser-camera-aligner-0.2.0.dev0.zip
cd laser-camera-aligner
./install.sh
./run.sh
```

The browser opens to `http://127.0.0.1:8080`. A configured but unreachable
controller or camera is shown as offline; E3 never substitutes fake hardware.

For the native desktop after the base installation:

```bash
./install-desktop.sh
./run-desktop.sh
```

The desktop includes the complete native Machine Setup workflow. The browser
uses the same calibration files and remains available as a legacy alternative.

## Platform and CI status

The browser and native desktop applications run on Windows as normal
hardware-capable processes. Windows supports configured `e3bridge://` and
`e3camera://` endpoints; direct local POSIX serial and V4L2 discovery/control
remain Linux-specific and are imported lazily. Missing real hardware remains
offline rather than being replaced with simulation or synthetic camera state.
Autosaves and material recipes use a writable OS-native per-user data root.
Remote machine profiles require an explicit matching `grbl` or `marlin`
dialect. `E3MACHINE/2` is not compatible with the old `E3BRIDGE/1` raw serial
service and E3 never silently falls back to Windows-side powered streaming.

Windows packaging and automatic-update assets are implemented and
automated-test covered. Development releases keep the current package pair and
two recent pairs, with a seven-day grace before older packages can be removed
after a successful publication; see [update retention](docs/UPDATES.md#package-retention).
The installed frozen PyInstaller E3 to visible Inno
Setup handoff still requires package-level verification in a disposable
interactive Windows environment.

Windows installer builds require **Inno Setup 7 or newer** for long Qt dependency
paths. Install it explicitly or select an existing portable compiler with
`-InnoCompiler` / `E3_INNO_COMPILER`. Old or missing compilers fail before storage
admission. Packaging PRs also build a complete installer on Windows CI and retain
it for seven days; see [build prerequisites](docs/LOCAL_ARTIFACT_RETENTION.md#dependencies-and-temporary-files).

The Windows build sanitizes foreign native-library directories from its
PyInstaller environment and rejects known root-level ICU/OpenSSL collisions in
the finished bundle. If a frozen dependency still fails before Qt can start, E3
writes `logs/startup-error.log` under its per-user data root and presents a
native Windows error dialog with rebuild/reinstall guidance.

Windows feature builds use the separate permanent **E3 DEV TEST** launcher.
Its stable executable and Desktop shortcut remain visually and taskbar-distinct
from production E3, while `current-feature.json` selects the exact frozen build.
The launcher gives that build its own settings and calibration copy before it
starts, preserving the installed application's files. Project files selected
explicitly remain shared documents with their existing schema checks. See
[the feature-test launcher workflow](docs/DEV_TEST_LAUNCHER.md).

GitHub Actions has two validation tiers. Pushes to `fix/**`, `feature/**`,
`agent/**`, `cleanup/**`, and `architecture/**` run Fast Development CI on
Windows Python 3.12: repository Ruff, desktop dependency and bytecode
validation, the complete desktop-enabled pytest suite with four bounded
xdist workers, and a focused Ubuntu/POSIX controller-session job. Compatibility
CI runs for pushes to `main`, pull requests
targeting `main`, and manual dispatch. It runs serial core/non-desktop tests on
Windows Python 3.10, serial desktop-enabled tests on Windows Python 3.12, and
repository Ruff as a separate Windows Python 3.12 job. Its focused Ubuntu job
continuously exercises pseudo-terminal input synchronization, controller-session
recovery, secondary-controller framing, Pi RPC/job ownership, and remote-client
regressions without claiming general Linux desktop support. Each major CI phase
records its duration in the job summary.

From an existing desktop-enabled virtual environment, launch the native UI with
a completed real-machine configuration:

```powershell
.\.venv\Scripts\python.exe -m laser_aligner.desktop.main `
  --config path\to\configured-machine.json
```

Launch the browser with:

```powershell
.\.venv\Scripts\python.exe -m laser_aligner `
  --config path\to\configured-machine.json
```

The browser and desktop both resolve the active saved machine through
`CoreRuntime`; raw JSON machine/laser values cannot override an existing
registry selection. Legacy simulator or unconfigured-placeholder state fails
closed with real-machine setup instructions. Desktop legacy recovery runs before
credentials or runtime services and requires an explicit physical-machine
selection; cancel performs no migration and exits. A normal packaged legacy
fallback is repaired into upgrade-preserved user state, while an explicit
`--config` is repaired in place. Normal startup is
hardware-capable, while the existing motion, arming, coordinate, bounds, and
exact-program gates remain authoritative.

## Moving to the real C920

In **Manage machines → Duplicate**, choose **Same machine — keep calibration**
for another connection to the same physical machine and camera setup, such as
LAN and Tailscale. This keeps the calibration associations and honeycomb span.
**Different machine — clear calibration** copies the machine/laser settings
without those associations. Both entries in a same-machine copy share the
existing calibration; camera-address or optical changes still require review.
The new entry takes effect only after selecting **Use on next launch** and
restarting E3.

Importing an image into a new raster layer starts with **Out** enabled. An
existing raster layer keeps its current Out setting. Review speed and power in
the job preview before starting.

1. Copy the hardware example:

   ```bash
   cp config/ender3_s1_pro.hardware.example.json config/local.json
   ```

2. Find the stable C920 device path:

   ```bash
   ls -l /dev/v4l/by-id/
   .venv/bin/python tools/camera_probe.py
   ```

3. Replace the camera device placeholder in `config/local.json`.
4. Keep serial motion disabled during camera and calibration work.
5. Start with:

   ```bash
   ./run.sh
   ```

See [docs/CAMERA_SETUP.md](docs/CAMERA_SETUP.md) and [docs/CALIBRATION.md](docs/CALIBRATION.md).

## Controller bring-up

Do not guess whether the Creality conversion is speaking GRBL or Marlin. With laser power physically disconnected if practical, run:

```bash
.venv/bin/python tools/controller_probe.py --port /dev/serial/by-id/YOUR_CONTROLLER
```

The probe only sends identity/configuration requests (`$I`, `$$`, and `M115`); it does not send motion or laser-enable commands. Record the output in a GitHub issue or commit it to a local bring-up note with secrets removed.

Only after the port, protocol, coordinate system, reachable laser work area,
power scale, and framing behavior are verified should `machine.allow_motion` be
changed to `true` and the normal application restarted with:

```bash
./run.sh
```

See [docs/HARDWARE_BRINGUP.md](docs/HARDWARE_BRINGUP.md).

## Repository layout

```text
laser_aligner/
  camera/        local C920/V4L2 and remote camera capture
  calibration/   lens model, bed mapping, printable target generation
  core/          UI-neutral runtime lifecycle
  desktop/       native PySide6 project workspace
  geometry/      SVG parsing, curves, transforms, units
  gcode/         placement, validation, generation, preview parsing
  machine/       local controller service plus Pi-owned job protocol/store/runner
  materials/     SQLite material-recipe library and compatibility model
  project/       project model, history, persistence, alignment, toolpaths
  templates/     reusable templates, grid authoring, library, and rigid placement
  vision/        workpiece, fiducial, object tracing, and template alignment
  web/           dependency-free browser interface
config/          setup template and hardware examples
docs/            setup, calibration, safety, and architecture notes
targets/         exact-size SVG calibration targets
tools/           camera/controller probes and release tooling
tests/           unit and integration tests
```

## Development commands

Linux:

```bash
# Run all tests for broad changes or merge/release preparation
.venv/bin/python -m pytest

# Generate calibration targets
.venv/bin/python -m laser_aligner --config config/local.json --generate-targets

# Run with verbose logs
./run.sh --verbose

# Build a clean source ZIP
.venv/bin/python tools/make_release.py
```

Windows PowerShell:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m ruff check .
```

POSIX pseudoterminal tests skip explicitly on Windows. Contributors should read
[AGENTS.md](AGENTS.md) before making changes.

## GitHub setup

```bash
./bootstrap-git.sh
git remote add origin git@github.com:YOUR_USERNAME/YOUR_REPOSITORY.git
git push -u origin main
```

Keep `config/local.json`, captures, calibration photographs, logs, and generated G-code out of Git by default. Calibration JSON files also live under `data/`; back them up separately after the physical rig is finalized.

## Current limitations

- Direct local serial/camera hardware remains Linux-only; Windows uses the
  authenticated Raspberry Pi job-execution/camera node. Its Pi-owned execution
  path still requires physical Pi/controller/laser acceptance testing.
- Line vectors, generated vector text, closed-vector fills, binary vector
  rasters, and imported grayscale images with deterministic ordered dithering
  are supported. Existing generated text cannot yet be reopened for editable
  regeneration; selectable dither algorithms and calibrated grayscale power
  curves are not implemented.
- Raster vectorization is intentionally a single-foreground tracer for logos,
  line art, silhouettes, stencils, and similar artwork, not a full-color or
  multi-layer tracer. Eligible independent curve samples are localized against
  the original intensity/alpha transition before fitting; unsupported,
  ambiguous, nested, hard-corner, and classified-straight samples retain their
  threshold-contour positions. Source resolution, antialiasing, threshold, and
  smoothing therefore still limit real accuracy. Projects retain fitted native line and
  cubic segments; bounded flattened points are transient preview, topology, and
  planning artifacts rather than editable node data. Persistent straight-source
  evidence is scale-aware and rotation-independent; short flat raster plateaus
  on curved regions are not sufficient to force a line. Exact fitted extrema must
  remain inside the reviewed source frame, and accepted compound contours must
  retain provable separation through their flattening-error envelopes. Highly
  pixel-constrained `A` and `S` glyphs can still vary at narrow counters and
  curved shoulders; using a cleaner or higher-resolution source for those cases
  is an accepted first-release quality limitation.
- SVG text and embedded images are not converted. Native desktop import stops
  before creating an object when either is present; convert them to paths in
  the design program.
- CSS stylesheets, clipping paths, masks, markers, dashed strokes, and
  geometry-changing CSS are not supported and are explicitly rejected rather
  than imported with a mismatched cut path.
- Height correction uses an accepted measured-surface model within its calibrated
  height interval. With correction disabled, mapping applies only to the support
  calibration plane. The 0.10 mm XY target still needs independent physical
  qualification; see [precision placement](docs/PRECISION_PLACEMENT.md).
- Cutting-template identification and alignment have automated coverage but
  have not been verified with real corrected label-sheet images. Automated
  tests cannot validate lens/bed calibration, parallax, camera pose, material height,
  controller motion, or laser accuracy. Placement is rigid translation/rotation
  only, and `marker_id` is currently metadata rather than an active marker
  detector.
- Automatic template matching cannot distinguish layouts whose matching
  features differ only in rounded-corner radius; use manual selection and
  inspect the overlay for those templates.
- No safety-rated enclosure, interlock, flame detector, or hardware E-stop can be implemented in this software.
- The primary laser/motion controller remains separate GRBL hardware. Its exact
  Pi-local persistent serial path has not yet been confirmed; do not substitute
  the secondary controller path for it.
- FAN2 ON is physically verified on the Creality/Marlin secondary controller at
  `/dev/serial/by-id/usb-1a86_USB_Serial-if00-port0`, 115200 baud, using exactly
  `M106 S255`. Intended OFF is exactly `M106 S0` and still needs physical
  confirmation. This mapping never uses `P` or `M107`; keep it disabled for
  production until OFF and the complete startup/completion/STOP/restart/failure
  lifecycle are physically recorded.
- Software stop is not a substitute for immediately removing power with a hardware emergency stop.

## References used for the initial design

- OpenCV camera calibration documentation: https://docs.opencv.org/master/d4/d94/tutorial_camera_calibration.html
- OpenCV calibration-pattern guidance: https://docs.opencv.org/master/da/d0d/tutorial_camera_calibration_pattern.html
- Logitech C920 technical specifications: https://support.logi.com/hc/en-us/articles/360023307294-C920-Technical-Specifications
- Creality laser engraver safety/manual material: https://wiki.creality.com/en/laser-engraver/cr-laser-falcon/user-manual
- GRBL source and protocol project: https://github.com/grbl/grbl

## Safety

Read [SAFETY.md](SAFETY.md) before connecting the application to real hardware. A 10 W, approximately 455 nm diode laser is capable of permanent eye injury, fire, harmful smoke generation, and damage from reflected beams. Never leave a laser job unattended.

Pi Start now synchronizes idle secondary RX before a fresh acknowledged
`M106 S0` and uses the existing bounded framing-rejection reopen policy.
Startup/restart OFF and exact typed mappings remain unchanged. Failed Start
preserves bounded secondary diagnostics; cleanup STOP no longer manufactures an
operator STOP. Desktop rejection returns promptly and reports the error once,
including when controller cleanup invalidates its session. Physical retesting
remains required; the original physical exception was not retained, so idle RX
contamination or a framing rejection cannot be confirmed from that log alone.

## Pre-start secondary OFF recovery

Pre-start secondary OFF permits exactly one fresh-session recovery after a
persistent-session synchronization, write, acknowledgement, or framing failure.
The existing owner closes the uncertain session, reopens, settles, synchronizes,
and requires a new acknowledged `M106 S0` before primary streaming. Failure of
that sole retry preserves both bounded diagnostics and rejects Start. Air Assist
ON is never automatically replayed. Startup/restart, STOP, mapping validation,
and primary GRBL readiness/stepper-hold behavior are unchanged.

Raster scans keep the selected engraving feed across powered spans and white gaps, using inline zero/nonzero power changes. Explicit laser-off remains at row boundaries before rapid travel. Machine-tab X, Y and Z positions have fixed-size boxes; X/Y show the last completed Home/jog position and clear during motion or unavailable status.
