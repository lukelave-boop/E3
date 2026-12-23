# Roadmap

## Centered sketches on the Windows canvas

The first milestone covers Circle and Center Rectangle, center references,
diameter edits and explicit guide assignment. Verify placement over a workpiece,
resizing and reopening with an operator before release. Further work includes
chained lines, other placement tools, more sketch constraints, direct curve
editing and color-based image selection.

## Raster generation across PCs

Offline tests cover the 0.01 mm corner comparison for the same calibration.
Confirm that the same project generates on both Home PCs and
that their previews match before running the machine.

## Windows Home profile import

Implemented long-path handling and a reversible Home setup for existing PCs. Live Home network verification remains outstanding.

## Mixed Raster and Vector imports

The desktop now supports direct file selection and individual part assignment.
Confirm the native Windows file filter and review a saved mixed-operation
ornament on both Home PCs.

## Home onboarding

Implemented adapter-aware first-run discovery and a direct Pi fallback. Verify across Windows Wi-Fi and Ethernet clients.

## Home calibration rollout

Verify owner migration and fresh and configured Windows launches on the
physical LAN. Check camera alignment, stale edits and history restoration
with the same machine. See [Home setup](docs/HOME_SETUP.md).

## First-launch release coverage

Keep the packaged clean-profile setup/cancel/relaunch check in Windows package
validation and publication. Setup completion and loading saved configuration
are covered by startup regression tests; real controller/camera setup remains
an operator workflow.

## Guarded Home controls on the desktop update channel

Verify a second-PC upgrade from the original configured installer, including its existing shortcut, settings, controller and camera.

## Camera Trace detection area (2026-11-14)

Implemented in source: session-only **Select detection area** / **Clear area**
for non-grid tracing, intersecting existing trusted ROI and empty-bed suppression.
Boundary-cut objects are omitted and world coordinates stay unchanged. The bounded
tighter-fit topology recovery is carried forward. Exact camera-scene replay and
physical placement remain pending; automated, frozen-build and launcher evidence
are tracked separately in [current state](CURRENT_STATE.md).

## Approved Twin Sans lettering (2026-11-01)

The operator approved the original Twin Sans specimen. It is now the source
default for single-line engraving, with bundled OFL data and normalized curve
precision. Existing fonts remain selectable. Full Windows compatibility and
frozen verification passed; integrated into main and selected as build 0.8.47
in E3 DEV TEST. Application and physical engraving acceptance remain separate
from approval of the font specimen.

## Stroke-font quality correction (2026-11-01)

The operator rejected the crude single-line font in 0.8.43. Source now uses
selectable Relief SingleLine and Hershey Sans/Script fonts, with the conventional
smooth Relief face as default. Font data and licenses are bundled; existing
saved paths are unchanged. Full Windows compatibility and frozen verification
passed; E3 DEV TEST selects corrected build 0.8.45, integrated into main.
Operator review remains pending. Additional fonts and editable regeneration
remain future work.

## Text engraving modes (2026-11-01)

Implemented in source: built-in single-line lettering, filled normal-font text,
and grouped raster-plus-outline operations with atomic undo/redo and ordinary
PATH persistence. Existing outline and stencil modes remain. Windows
compatibility CI passed; the original 0.8.43 handoff is superseded by 0.8.45 above. Remaining:
operator/material verification, additional stroke fonts/Unicode coverage, and
editable regeneration of saved text. No physical engraving or controller
behavior is claimed verified.

## Retain stationary Z after Stop job

Implemented a distinct normal-stop request that still aborts queued GRBL motion,
with verified in-process Ender Z continuity and an explicit clearance-before-XY
Home path. PR66 is merged, full Windows/POSIX compatibility and frozen verification
pass, and E3 DEV TEST selects 0.8.39. The exact Pi source variant passes Windows
and Pi tests and is installed with operator approval, backups and local cooling
changes preserved. The restarted service advertises the retention capability;
all five installed hashes and unchanged protected files are verified, with the
controller disconnected, disarmed, idle and unowned. Physical acceptance remains
pending. Red STOP remains a full
secondary interruption with reference revocation. See CURRENT_STATE.md.

## Stop job interruption and Z text layout

Desktop Stop job now requests the existing priority abort rather than draining
the planner. Z/focus labels reserve their wrapped height. Merged as PR65; focused
fake-controller/offscreen checks and full Windows/Pi compatibility pass. Verified
frozen 0.8.35 is selected through E3 DEV TEST and needs no Pi update. Interactive
GUI and physical stop acceptance remain pending.

## Manual workpiece height

Implemented explicit operator-entered material thickness and spacers, with matching Pi capability and guarded focus selection. Merged as PR64; Windows/Pi compatibility and frozen build verification pass. E3 DEV TEST selects 0.8.32 and the matching two-file Pi companion is installed and hash-verified. Interactive GUI and physical dimensional/focus validation remain pending.


- Running-job reattachment and the legacy buffered-cancel RPC are implemented
  and delivered in 0.8.27. The desktop Stop button now uses the priority
  interruption correction above; physical acceptance remains pending.

- Implemented retained-session Pause/Resume dispatch after the 0.8.19 operator
  report; merged as PR62 and selected as DEV TEST 0.8.22. Windows CI and frozen
  checks pass; physical Pause/Resume acceptance remains pending.

## Completed-feature integration (2026-10-17)

Probe selection, generation speedups, arc tools, linked-pair manipulation and
Windows folder repair are merged into main (PR61) and selected as DEV TEST 0.8.19.
Unfinished diagnostic experiments and shared-checkout work remain separate.

- Implemented probe selection refresh recovery and explicit fresh-click button
  transition; operator verification and intermittent-camera diagnosis remain pending.

## Linked engraving image/vector manipulation (2026-10-17)

Implemented on the arc feature branch: either linked member can drive movement,
resize, rotation and mirroring; the pair shares handles when selected together.
Explicit object locks anchor the family, and one Undo restores the whole edit.
Saved links remain compatible. Source, frozen-build and operator verification
are tracked separately in CURRENT_STATE.md.

## Arc recovery and reviewed Fit arc (2026-10-16)

Implemented on `codex/arc-recovery`: bounded automatic recovery of circular arcs
across small isolated contour defects and a selected-vector Fit arc dialog with
preview and Undo/Redo. Significant notches, corners and unsupported curves must
retain their observed geometry. Automated, offscreen, frozen-build and operator
verification levels are recorded separately in [current state](CURRENT_STATE.md).

## DEV TEST file browsing (2026-10-16)

Implemented: scope-aware desktop startup restores native Windows profile paths
before Qt initializes file dialogs, retaining private E3 state. Older frozen
executables keep their existing launcher behavior. Verification and the selected
replacement build are recorded in CURRENT_STATE.md.

## Toolpath generation under ten seconds (2026-10-17)

Implemented on `codex/toolpath-speed`: dense raster batching, vector containment
filtering, reduced allocation/parsing costs and one exact index after surface
binding. The verified 0.8.2 archive is selected in permanent E3 DEV TEST.
Three-run archived-code medians are 6.174 seconds for the retained 726,664-move
emblem, 6.688 seconds for an 811,800-move dense raster, and 2.825 seconds for a
3,136-contour vector grid. Commands are preserved. Offscreen emblem preparation
plus both preview canvases takes 9.168 seconds in a separate check. Final full
CI and interactive/operator acceptance remain in progress; this is not a
universal timing guarantee or physical verification.
See [measurement scope](docs/TOOLPATH_PERFORMANCE.md) and CURRENT_STATE.md.

## 0.8.0 integration (2026-10-16)

Prepared: confirmed download progress and version-state work combined with main's
UI/startup/installer fixes, its newer bounded/cancellable updater operations,
a 0.8 version baseline, update restart isolation and cross-platform package identity
checks. Fresh compatibility checks for the combined head, package builds, merge
and publication verification are tracked in [current state](CURRENT_STATE.md).

## Updater stall recovery (2026-10-16)

Implemented: bounded/cancellable manifest checks and download dialogs,
an independent desktop watchdog, cooperative cancellation, bounded
transfer duration, attempt-owned partial files and persistent failure evidence.
Historical ten-minute stalls are not retrospectively attributed to a network
cause; a slow-trickle timeout defect is reproduced offline. See CURRENT_STATE.md.

## Update download progress (2026-10-16)

Implemented: manifest-sized progress, downloaded/total bytes and a recent transfer
rate, followed by an explicit verification status. See [verification](CURRENT_STATE.md).

## DEV TEST file-dialog reliability

Implemented: native user-folder mappings for every isolated build profile.
Windows native-folder and isolation tests pass. The frozen launcher passed
two-version native-shell verification and is installed at the permanent path.
The selected application was not rebuilt.


## Independent desktop version state (2026-10-16)

Implemented: one-time state copies per installed version/revision and source
checkout, a prior-successful installed-state pointer, forward inheritance from
prepared test scopes, private DEV TEST file state and disabled test-launch
updates. The permanent launcher is installed and frozen-launcher isolation is
verified. Regular 0.7.153 was restored from exact compatible backups and its
unchanged installed EXE opens interactively with saved settings and calibration.
Source verification and final integration are tracked in
[current state](CURRENT_STATE.md). New source uses private Qt preference files;
older frozen Qt UI preferences remain shared. Project-format compatibility is
separate from application state. No physical machine qualification is implied.

## Windows installer long paths (2026-10-16)

Implemented: Inno Setup 7+ compiler preflight, explicit portable compiler support,
verified CI dependency preparation, long-path payload completeness regressions,
and a complete installer build on packaging PRs. Installation and interactive
update handoff remain separate verification levels. See [dated evidence](CURRENT_STATE.md).

## Cleaned-image tracing (2026-10-16)

Implemented: automatic outlines use the current cleaned grayscale image. Both
preview modes use bounded subpixel mask boundaries before native curve fitting.
Source assets and manual refinements remain unchanged until explicit acceptance.
See [current state](CURRENT_STATE.md) for verification and operator-test status.

## Desktop UI clarity (2026-10-16)

Implemented: shared control affordances, named drawing/job controls, clearer
operation settings and an organized engraving-editor workflow. Windows offscreen
layout and interaction checks are required; operator usability acceptance remains
separate. See [UI guide](docs/DESKTOP_UI.md) and dated [evidence](CURRENT_STATE.md).

## Viewer transparency for alignment (2026-10-16)

Implemented: per-object temporary transparency in the main desktop viewer, with
multi-selection, mixed values and Reset all. Selection outlines remain usable
at full transparency. Engraving and saved project data are unchanged. See
[current state](CURRENT_STATE.md) for verification and operator-test status.

## Machine-axis raster scans (2026-10-16)

Implemented in source: desktop raster angles are relative to machine X, so the
default 0° produces horizontal machine sweeps while the artwork retains its
calibrated honeycomb placement. Explicit nonzero raster angles remain available;
fill angles retain the project frame. Prepared/running programs are immutable.
See [current state](CURRENT_STATE.md) for verification; physical scan direction
and engraving acceptance require a later operator test.

## Confirmed surface travel (2026-10-16)

Implemented in source: exact calibrated surface authority alongside
the existing carriage rectangle, complete segment checks, contained transfer
routing, calibration/offset invalidation, matching Pi capability and a proposal-only
configuration helper. Full 191 x 191 image coverage with contained runout and the
reported high-Y raster are covered offline. The source candidate record preceded
paired installation; see [current state](CURRENT_STATE.md) for the supplied
installation context and dated evidence. This integration changes no active limits
and establishes no new physical qualification.

Compressed upload and repeated-geometry/stream-size optimizations are implemented.
Inert upload timing is verified: 58.922 to 6.346 seconds for the same 22 MB job.
Preparation removes unchanged desktop duplicate preflight and
repeated immutable metadata/endpoint checks. Local validator timing improves
about 28.5%; the original benchmark preceded matching-companion installation.
Pi verification and Start timing require separate measurements. Physical
pause/resume qualification remains separate from transfer and software
preparation timing.

## Job pause / resume

Implemented desktop and Pi-owned controller-confirmed pause/resume with retained
queue, stale-request rejection and fail-off coverage. Complete supervised
zero-power, powered raster, resume-alignment and paused-STOP qualification before
claiming physical acceptance. See [Pause / Resume](docs/JOB_PAUSE.md).

Dense-job Start now avoids a repeated scan after arming and unused raster-area
calculations. Confirm actual Pi Start timing with the matched companion; the
offline timing improvement does not establish physical-machine performance.


## Continuous command streaming

Implemented for verification: bounded GRBL G1 streaming, exact modal wire
compression, and original Stop/arming/session guards. Remaining acceptance is
the matched Pi installation and supervised physical feed/Stop validation on the
actual controller. Serial bandwidth still bounds dense-pattern throughput;
see [command streaming](docs/COMMAND_STREAMING.md).

Release preparation now gates packaging and publication on exact-commit Windows
compatibility, Ruff and POSIX controller checks. Physical run-up, placement and
installed-update handoff qualification remain separate; see [release review](docs/RELEASE_REVIEW.md).

Preview playback identifies direction and laser state: amber means laser on,
cyan means laser off. Bidirectional raster output is unchanged.

Raster preview draws the initial laser-off approach as a separate red dashed line.
The orange boundary encloses job movement after that approach, including raster
run-up/run-out and row transfers. Full travel extents still drive fitting and
safety validation; generated motion, power, calibration and settings are unchanged.

## Raster overscan separation (2026-10-15)

Implemented for source verification: independently configured verified carriage
travel, exact calibrated powered boundary, post-dither blank-margin use with a
modeled acceleration floor, complete serialized-segment checks and separate
Preview boundaries. Operator travel-envelope confirmation, supervised zero-power
validation at the intended speeds, physical engraving acceptance, a matching Pi
companion deployment and Windows compatibility CI remain release gates. No
historical X-only travel record or provisional Y235 value qualifies a whole envelope.

The measured performance follow-ups are ranked in
[RASTER_PERFORMANCE.md](docs/RASTER_PERFORMANCE.md). The remote wrapper's
unchanged-text duplicate preflight is now removed; broader raster caching remains
future work.
## Engraving image workspace

Startup compatibility with existing raster-travel profiles now includes their
complete validation and job-policy contract; it does not infer new travel limits.

First-stage implementation adds local reversible cleanup, foreground trace
preview, native pen/node/handle editing, mask persistence, and explicit linked
cut-path snapshots. Inversion is included; broader tonal and retouching tools
remain deferred. Next candidates are magic wand/background selection,
brightness/contrast, levels/gamma, artwork threshold, crop/straighten/flip,
sharpening/despeckle, tonal curves, and clone/heal. These should extend the shared
portable image-edit pipeline and ordered history rather than introduce another
canvas/export/planner processing path. See [first-stage guide](docs/ENGRAVING_IMAGE_EDITOR.md).

## Image background cleanup

Implemented in source: per-image, edge-connected near-white cleanup, adjustable
0–64 tolerance, linked before/after preview, and undoable schema-5 persistence.
Windows offscreen and raster-generation verification is recorded in CURRENT_STATE.md.
Frozen EXE, interactive operator and physical engraving validation remain pending.


## Same-machine connection profiles (2026-10-15)

Implemented: Duplicate distinguishes another connection to the same physical
machine from a different machine, with explicit calibration/span retention.
Authenticated camera-address aliasing now preserves unchanged optics/mapping
for an enrolled stable camera identity. Different or missing identities remain
blocked. Operator LAN/Tailscale switching verification is pending.

Two-million-command capacity, corrected per-row command budgeting and visible
measured-focus start readiness are implemented; focused verification is recorded
in CURRENT_STATE.md. Physical enlarged-raster execution remains pending.

New raster image layers now default to output enabled; existing saved layer
choices remain intact.

## Larger raster jobs (2026-10-15)

Follow-up implements faster authoritative Pi validation, exact in-process proof
reuse, post-preparation temporary authorization and honest progress stages.
Recorded-file offline timing is separate from physical engraving acceptance.

Implemented: a shared 1,000,000-command ceiling and high-contrast raster detail.
Image/sample/row limits and machine safety checks remain bounded. Matching Pi
installation and physical throughput/engraving acceptance remain separate
from automated Windows validation; see CURRENT_STATE.md for verification.

## Escape cancellation

Implemented: Escape cancels desktop authoring and clears selection without
sending a machine stop. Focused Windows offscreen tests cover polygon prompt
focus, drawing, selection, point picking and unfinished transforms. Operator
verification of the updated frozen build remains pending.

## Drawing tools acceptance

Implemented in source: consistent vertical stencil bridges, center-first polygon
creation with live 3–12-side preview, and Ctrl axis snapping for rotation.
Frozen-build, compatibility CI and operator acceptance are recorded in
CURRENT_STATE.md. Additional sidebar shapes remain future work.

## Saved gauge recognition

Implemented: refresh wizard gauge evidence through read-only machine status,
separate unknown/incompatible feedback, and preserve recognition of compatible
saved teaching across bed-survey changes. Physical operator verification remains
pending; this change does not implement an automatic bed mesh.

## Base-map grid containment (2026-09-17)

Base-map recalibration now fits the complete keyed 5 x 5 pattern, with boundary clearance, inside the current saved four-corner honeycomb and machine area. Setup coordinates and generated marks use the same grid. Prepared recalibration jobs bind the saved support/map and reject changed geometry at Start or capture. First-time mapping without a current support retains the machine-bounded bootstrap pattern.


## Raster surface focus acceptance

Raster/image jobs now request a 7 mm measured surface gap while cut/vector and
Fill retain the current rule. Mixed-operation and Start Here source coverage
uses fake controllers. E3 DEV TEST 0.7.181 is built and selected; the matching
Pi companion is installed and hash-verified with 322 passing Linux/Pi checks.
Physical qualification remains pending; installed firmware and calibration are preserved.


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


## Saved-profile update acceptance

Save with overwrite confirmation is implemented and verified by focused Windows
tests and offscreen layout/popup inspection. Confirm the workflow interactively
in the next DEV TEST build; profiles continue to save only on explicit request.


## Distribution area operator review

Desktop source supports full-bed, chosen-rectangle and selection-span distribution.
Focused Windows geometry and offscreen widget checks cover both directions,
rejections, cancel and undo. E3 DEV TEST 0.7.169 is selected; interactive review remains
pending; compatibility CI is required before integration.

## Cut/layer profile review

The 98 focused profile, menu, desktop layer and launcher tests, repository Ruff
and compileall pass on Windows. Compact layouts were inspected offscreen.
Complete operator testing of saved layer sets in the frozen feature build.
Compatibility CI remains required before integration.


## Setup wizard operator feedback

The operator found the progress wording and Step 4/5 handoff unclear. Plain
step names, ordered instructions and direct control links address this feedback.
Retest the complete setup path with the operator; software checks alone do not
verify usability or physical calibration.


## Precision placement qualification

The measured-surface placement path and step-by-step Machine Setup wizard are
implemented. The wizard reuses the existing controls and UI-neutral evidence
workflow; its operator walkthrough and physical qualification remain pending.
Complete independent one-height assessment, then lower/middle/upper physical
trials through 20 mm above the honeycomb including spacers. Qualify only points
where radial XY error plus measurement uncertainty is at most 0.10 mm. Publish
tested area and interval, identify limiting contributions on failure, and qualify
arbitrary tracing separately. Keep the current camera. See
[precision workflow](docs/PRECISION_PLACEMENT.md) and CURRENT_STATE.md for current
verification and build status.

## STOP Air Assist recovery

Rechecking terminal-job OFF recovery at Start is implemented and focused tests
pass. Pi installation and operator STOP/recover/new-job validation are tracked
in CURRENT_STATE.md. Unconfirmed OFF and mismatched bindings remain blocked.

## Home/cooling concurrency correction

The lock inversion captured on the Pi is corrected across Home and job-focus
completion. Deterministic concurrency coverage includes STOP cancellation;
broader verification and deployment are tracked in CURRENT_STATE.md. Physical
Home/park and job-completion testing remains operator qualification.


## Saved honeycomb datum follow-up

An explicit saved height editor in Step 7 is implemented for the paired
desktop/Pi feature build; automated checks pass and the Pi companion is installed; operator physical
verification remains pending in CURRENT_STATE.md. Guided four-corner/center surveying, manual leveling guidance
and measurement/return-button regrouping are implemented for precision setup. Continuous bed mesh
compensation is separate scope. Small-negative thickness tolerance was canceled.


## Invalid thickness recovery (2026-09-13)

Separate invalid derived measurements at verified clearance from motion failures.
Keep jobs blocked and expose numeric diagnostics while preserving the connection
and reference for corrected measurement. Physical validation remains pending.

## Focus/cooling hang correction (2026-09-13)

A simulated regression reproduces and corrects a focus/cooling lock inversion
before teaching motion. Focused Windows/Linux tests pass; hand off the guarded
Pi-only update for controlled operator validation. Compatibility CI passed. The reported loss of SSH is
not established as a consequence of this application deadlock.

## Thickness-derived workpiece focus (2026-09-13)

Implemented the operator-selected linear 7-to-3 mm gap over 0-to-6 mm thickness,
with explicit spacer subtraction and the reported −1.5 mm honeycomb datum.
Daily focus selection is automatic; gauge teaching remains a calibration action.
Acceptance/rejection and fake-controller sequence tests pass on Windows and Linux.
Physical focus accuracy and material cutting results remain pending.

## Faster Z setup qualification

Remove the private XY positioning cap and supply direction-dependent Z feeds
with a matching 20 mm/s travel firmware ceiling. Preserve effective native
probe/homing feeds and all existing admission, bounds, clearance and STOP
guards. Qualify the matched Windows/Pi/firmware build physically, including
up/down travel without missed steps, renewed gauge teaching, repeated surface
measurement and job focus/clearance. See CURRENT_STATE.md for software evidence.

## First-connected Pi app priority

Implement server-enforced client ownership, negotiated 30-second reservations,
observer-only desktop controls and non-owner cleanup rejection. Verify competing
clients, legacy priority, owner handoff, expired/in-flight reservations and global
STOP through authenticated loopback and Windows offscreen checks. Package the
combined speed/priority Pi update against the recorded 568b1cc9 installed baseline. Physical
two-app testing and installation remain pending; no connection-stability claim
extends to Wi-Fi, Pi power, USB, firmware or hardware faults.

## Windows update handoff reliability

Separate installer creation from the shutdown deadline and preserve launch
diagnostics. Cover slow and failed launches, bounded teardown, and frozen
Windows process creation. Original operator failure timing remains unknown.

## Workpiece-focus companion compatibility

Recognize the exact recorded Pi combination of the e57adbb5 base and targeted
12dbb3d/59c31d7 updates. Test its full predecessor hashes and upgrade/import
path, including rejection of unknown edits. Keep this packaging correction
separate from the verified 0.7.120 executable and unchanged application payload.
Physical installation and focus qualification remain operator tasks.

## Automatic workpiece focus

Machine-tab measurement supplies reusable job focus directly. The Pi must
finish the clearance XY approach and verify the calculated Z before positive
output. Successful jobs, framing, XY jogging and Home / park retain the flat
workpiece datum under unchanged authority. New measurement or gap selection
replaces the binding; lost reference/failures require a new measurement and
block powered jobs. Reuse across Pi/controller restart remains excluded.
Matching Pi deployment and repeated-job physical qualification are pending;
see CURRENT_STATE.md for exact automated/build evidence.

## Retained Z qualification

Implement clean idle Pi-owned Z checkpoints, consume-before-connect storage,
guarded firmware coordinate restoration, and explicit Forget saved Z controls.
Keep border-reference retention separate from surface measurements and reusable
job focus. Matching desktop/Pi/firmware deployment and a recorded physical
power-cycle acceptance test remain pending; automated acceptance does not
establish unpowered axis stability. Preserve exact-firmware gauge compatibility
and require explicit re-teaching when that identity changes. See
[the retention workflow](docs/Z_RETENTION.md) and CURRENT_STATE.md for verification.

## Machine Z layout

Place daily reference, measurement, recovery and saved-Z controls in
**Machine → Z axis · Ender**. Position probe selects a spot in the main
calibrated view on the left, previews a crosshair and requires a separate
**Move probe here** press; remove the duplicated right-hand live view. Require
fresh calibrated image metadata and preserve machine/honeycomb coordinate
mapping. Show calculated reusable **Workpiece focus** in the daily controls;
keep manual **Preview and position** controls in
**Machine Setup → 7 · Z / laser focus** with probe offsets, gauge teaching and
its raw live camera preview. Remove the separate Surface / laser focus dialog
and its Position XY jog row. Move and next-job selection explicitly confirm the physical conditions
printed beside their buttons; headroom, manual-Z, recovery and gauge-fit checks
remain. Preserve saved-Z restoration, retained Home / park XY and Forget saved Z
without project persistence changes. Automatic workpiece focus requires its
matching Pi companion; the layout alone adds no firmware requirement. Verification
and build status belong in CURRENT_STATE; revised-layout operator testing is
separate from historical physical results.

## Focus selection across camera parking

Implemented and regression-tested retention of selected flat job height through
successful clearance/Home/park. Pi correction 59c31d7 is installed and hash-
verified; 228 isolated Linux/Pi tests pass. Windows 0.7.93 and firmware are
unchanged. Full Windows development CI passed. The operator reports successful
physical execution of the requested focus/job/clearance/parking sequence on
2026-09-12; dimensional accuracy and failure-injection qualification remain separate.

## Measured job focus integration

Implemented explicit one-use selection and Pi-owned clearance/approach/focus/
cut/lift sequencing, including automatic clearance before manual Home / park.
Windows 0.7.93 and the matching Pi companion are delivered. Automated acceptance,
216 isolated Linux/Pi tests and full Windows development CI pass. Operator
physical sequence verification remains pending. Multi-height/layer focus and raised-surface camera
correction remain separate work.

## Completed focus preview handoff

Windows 0.7.92 is packaged, verified, selected and open through E3 DEV TEST.
The corrected Preview retains its target through status polling in the live
read-only/offscreen test. The saved 7 mm teaching is retained. Physical focus
movement and gauge-fit verification remain separate; full Windows CI is still
incomplete because its job was cancelled.

## Operator-requested lower surface limit

The matching V2 -10 mm firmware and Pi validation are installed. The requested
single paper retry after recovery/reference passed at -2.072 mm and returned to
Z30. Windows 0.7.91 is selected and launched with the truthful range display.
Qualify repeatability and gauge focus separately; ordinary travel limits are
preserved.

## Native probe failure qualification

The candidate now propagates deployment/stow errors and records first-failure
evidence from the actual native descent path. Complete operator-confirmed
firmware installation and a single observed reference/measurement before claiming
the original paper-probing issue resolved. Do not widen limits or retry blindly.

## Probe-failure recovery verification

The explicit current-height XY recovery path repairs the reproduced software
deadlock while retaining clearance and a separate border-reference requirement.
Automated cancellation and invalid-state tests do not establish probe deployment,
contact, stow, physical headroom or the cause of PROBE_FAILED. Matching desktop
and Pi deployment plus an operator-observed recovery/reference remain required.

## Focus preview usability

Separate camera-selection freshness from measured-surface Z preview validity,
and display the reason for unavailable focus movement. Keep explicit preview
and movement requests plus the existing session, bounds and confirmation gates.
Physical gauge reproduction and raised-surface accuracy remain operator checks.

## Z workflow repair verification

The current focus repair keeps the existing surface-V2 firmware for positioning
and larger teaching jogs. The known-Z re-reference path and full non-live-firmware
focus sequence have regression coverage. Matched deployment and real movement
checks are recorded in CURRENT_STATE before declaring the repair ready; gauge
fit and quantitative raised-surface calibration remain operator measurements.

## Live Z and focus-area follow-up

Executed-step Z telemetry and fixed-honeycomb focus bounds are implemented with
focused automated tests. Install and physically observe the matching firmware,
Pi and desktop together before declaring live motion reporting verified. The
operator's actual retained click is covered by a complete simulated focus
sequence. Gauge accuracy and raised-surface qualification remain pending.

## Camera probe selection follow-up

Rejected-click diagnostics are implemented for operator investigation. Resolve
the reported same-spot discrepancy using the actual retained click; the cause
is not established by the screenshot estimate. Machine travel limits remain.

## Gauge teaching travel qualification

Corrected the probe-contact lower-bound assumption and added bounded coarse/fine
teaching steps with responsive idle polling. Focused simulated-controller and
Windows widget tests cover negative taught offsets and travel-limit rejection.
Operator gauge fit, resulting focus accuracy and observed response time remain
physical qualification steps; raised-surface camera correction is separate.

## Reduced-preview probe positioning

Implemented calibrated click mapping for the Pi's full-frame monitor resize.
Acceptance/rejection and offscreen resize/DPI coverage accompany the correction;
physical camera-selected placement remains an operator check before probing.
Height-dependent camera correction remains outside this bed-plane workflow.

## Ender recovery qualification

Implemented explicit secondary reconnect, persistent fault visibility, bounded
shutdown and separation of XY/read-only failures from Ender emergency halt.
Added a restricted compact-firmware halt/restart protocol. Offline verification
does not establish physical recovery: install matching host/firmware support
after restoring processor responsiveness, then qualify reconnect, retained
settings and fresh Z referencing before resuming focus calibration.

## Probe positioning recovery correction

Implemented a travel-duration completion wait and reordered focus prerequisites.
Simulated acceptance/cancellation and offscreen UI checks cover the fix. Install
the matching Pi companion and frozen desktop build, then qualify actual camera
placement before continuing surface measurement and gauge teaching.

## Camera probe selection correction

The inset calibration-grid restriction is corrected; selection uses the
configured bed with current registration and mesh. Physical placement and
gauge-focus acceptance remain the next operator checks.

## Console replies and laser-head idle fan

Desktop Console reply persistence is implemented in source; frozen delivery
and operator verification remain pending. The physical primary controller
reports M5/S0 and no $152 setting in its settings listing. Its exact firmware
identity and the cause of continuous laser-head fan operation remain unknown;
no fan behavior, standby setting or motor-hold policy has been changed.

## Gauge focus calibration

Implemented for operator testing: camera-selected probe positioning with
crosshair/coordinate preview, calibration and frame checks, offset-aware
clearance transfer, and same-point return to the laser. Physical click-placement
accuracy and raised-surface camera correction remain separate validation/work.

Added for operator testing: a live observational bed view and explicit offset
transfers to probe and then position the laser over one point. Physical transfer
alignment and gauge fit remain next; camera-click positioning on raised work is
separate from this raw live view.

Implemented for operator testing: native border reference and surface probing,
7 mm gauge teaching, 5/3 mm derived gaps, persistent mounting offset, explicit
preview/position/clearance, and raised-surface V2 firmware. Next: verify actual
gauge fit at multiple elevations, then bind the accepted surface/calibration to
job preparation and coordinate a final Z lift before post-job XY homing. Camera
projection correction for raised work remains an independent calibration task.


Next for the installed Ender: collect the [independent Pi identity report](docs/ENDER_STARTUP_DIAGNOSIS.md),
then use the existing stock recovery baseline if silent. Confirm its actual
F401 memory capacity before selecting another custom image. USB updates remain
a requirement of the final custom installation.

The [F103RET6 USB-update candidate](firmware/ender_aux_f103/README.md) is built
and offline-tested, but target identification and physical qualification remain
pending. The current Ender has historical F4 firmware evidence; resume diagnosis
of its F401 startup/serial failure rather than selecting another processor image
by trial. No F103 deployment or integration is claimed.

Connected startup now has updater 0.2.0 and a bounded Pi Marlin-readiness
handshake. Ordinary traffic cannot hold the updater; incomplete images still
remain in recovery. A new SD install and companion Pi source update are required.
[Startup validation](firmware/marlin_mainboard/STARTUP.md) remains operator-pending; no physical
fix of the separate zero-response fault is claimed. Earlier release notes follow.

## Numeric editing consistency

Shared numeric controls cover desktop tabs and dialogs, including Z maximum
editing and live refresh. E3 DEV TEST 0.7.63 is selected at revision 11db1bc;
full Windows and focused POSIX CI passed. Automated keyboard/focus/action
checks cover accepted and rejected edits, Save/Generate and layer selection.
Operator verification remains pending; no Pi or firmware change is needed.

## Desktop Ender Z controls

Machine-tab jogging, live idle readback and persistent host maximum are built
in E3 DEV TEST 0.7.61. Full Windows and focused POSIX CI passed. Pi-companion
installation and physical operator verification remain pending. The 30 mm
material probing extension remains separate and unimplemented.

## Compact Z travel qualification

The operator selected an absolute Z80 ceiling from the current border-frame
Z20 plus 60 mm remaining travel. Compact firmware enforcement is being prepared
for operator installation. Extending G39 and clearance for the 30 mm reference
remains separate work; the current G39 range is unchanged.

Pi FAN1 cooling is implemented and tested offline; operator installation and
thermal on/off observations remain pending. Next Z calibration work separates
measured travel scale, independently measured sample thickness/support offset,
and position-dependent honeycomb variation. See docs/PI_CPU_COOLING.md.

Compact F401 qualification: boot, Pi service integration, both fan on/off
mappings and probe deploy/stow have operator evidence. The Pi Z0/Z5 endpoint
mismatch is corrected offline; final Z20 clearance, material accuracy and
installed-board USB uploads still require physical qualification.

The stock F401 baseline is restored and its Pi USB identity works. Next,
operator-test the [compact F401 kit](firmware/marlin_mainboard_compact/README.md):
confirm live MCU/capacity and all capabilities, cold start with normal Pi/webcam
wiring, then explicit USB update/boot and attached fan/Z/probe qualification.
The initial installer already includes USB updating. The headless profile
intentionally omits the stock menu; future display support is separate.
Earlier milestones below are historical.

Mainboard firmware now has a complete SD installation/recovery package for
both fans, probe and Z. The next stage is operator physical validation of the
attached loads and known-thickness measurement using
[the supplied procedure](firmware/marlin_mainboard/VALIDATE.md). Firmware and
guarded source controls are implemented; full-machine installation has not
occurred. Webcam continuity remains required. Prior stage notes follow.

Native material-height firmware now has a bounded Marlin prototype and guarded
host integration. Spare-board communications, unhomed rejection and restoration
to BENCH passed. Remaining work is physical native-cycle/contact qualification
with attached hardware, repeatability/known-thickness evidence, then desktop and
camera-plane integration. See [the prototype](firmware/marlin_material/README.md).
No operator validation is requested as part of this software/board-only task.

Spare-controller firmware: SD installation, USB update and cold startup of the communications-only retained-loader updater have operator verification on the spare. Controlled incomplete-image recovery has also passed, including USB restoration and cold startup. The next application adds raw input reporting and FAN1/FAN2/probe/Z simulation for a board-only bench setup. Physical probe, Z and fan control remain later stages after bench acceptance. Broader fault recovery, physical outputs and exact target compatibility remain to be verified before using the working machine board. See [the isolated firmware project](firmware/ender_aux/README.md).

Material-height next step: operator-test the single-contact border check and a known-thickness material, then wire the accepted path into desktop controls and camera correction. The native homing cycle has operator acceptance.

Probe priority: verify the new single native fast/slow homing test with a 5 mm initial
lift and final Z 20 clearance, following successful operator-observed deployment/stow.
Reference/measurement admission remains held during this correction; the earlier
repeated G30 procedure is withdrawn.
The supplied terminal history confirms a completed native test with final Z 20;
verify the 5 mm version and the corrected repeat/pre-check handling next.

Material-height work now includes production material/support-plane separation,
measured-height selection and bound tracing/placement/jobs. Physical acceptance
of the 0.10 mm XY target through the intended height range remains pending.
See [precision placement](docs/PRECISION_PLACEMENT.md); the earlier
[height/probe study](docs/MATERIAL_HEIGHT.md) is retained as history.

Development release publication now includes package retention: current plus
two recent versions, followed by a seven-day retirement grace for older packages.
Observe the first live retirement/deletion cycle; see [update policy](docs/UPDATES.md#package-retention).

Desktop readability now includes resizable columns throughout the app, relative
speed controls, and balanced Preview defaults. Validate the new layout and
percentage entry in E3 DEV TEST. A future hybrid speed display can build on the
existing physical feed values; no project migration is required for this display.

Upload/start monitoring now avoids the durable job store's disk transaction lock,
and the desktop shows submission progress separately from machine authority.
Validate the combined feature on the Pi, including long uploads, slow verification,
actual communication loss, STOP during preparation, and the next successful job.

Active reliability investigation: capture primary ACK timeout evidence before
cleanup, distinguish raw serial polling/framing from receiver contention, and
identify the intermittent 0.7.0 streaming stall before changing lifecycle or
timing policy. Instrumentation is implemented; root cause and physical
verification remain open. See CURRENT_STATE.md for automated coverage.

This roadmap describes work after the foundational runtime, machine-profile,
import, planning, and updater-hardening milestones. Detailed implementation and
verification evidence belongs in [CURRENT_STATE.md](CURRENT_STATE.md); the dated
Windows portability snapshot in [PROJECT_STATUS.md](PROJECT_STATUS.md) remains
historical evidence.

Production simulation is no longer an E3 runtime or product capability. Normal
browser and desktop launches are hardware-capable, but unavailable controllers
and cameras remain honestly offline. `MachineService`, motion permission,
coordinate trust, bounds, exact preflight/program authority, temporary arming,
STOP, and `M5` remain the execution boundary. GRBL and Marlin are the only
implemented controller dialects; additional compatibility is not implied.

The physically relevant target remains the Ender-3 S1 Pro, generic 10 W diode
tool head, overhead C920, and the current direct-or-authenticated-Pi-bridged
controller/camera path. Current software verification is not physical
acceptance. Additional named-machine support should wait until matching hardware
is available for the same recorded acceptance process.

## Whole-application audit sequence

0.7.0 consolidates the completed lifecycle corrections. The operator reports
speed recovery and a successful STOP/Home/next-job retest after c016e19.
That closes the specific retest below, not the full fault-injection campaign.
The separate S1 Pro Z-homing feature is archived for later review. Exact
prepared-job automatic Home/START and consistent object layer assignment are
implemented on `codex/auto-home-object-layers`, awaiting operator validation.
The remaining secondary lifecycle and cooling capability investigations follow.

Step 1 implements continuous primary GRBL receive ownership, fault-driven trust
revocation, reply admission boundaries, and explicit abort versus successful
completion. Physical acceptance remains pending; see
[primary session authority](docs/PRIMARY_SESSION_AUTHORITY.md) and
[CURRENT_STATE.md](CURRENT_STATE.md) for test evidence. Subsequent audit steps
now include the implemented Pi/desktop snapshot correction and explicit repeat
Home, pending physical acceptance; see [Pi status authority](docs/REMOTE_STATUS_AUTHORITY.md).
The STOP/Home/next-job follow-up separates pending START, delayed job observations,
and terminal notifications; Windows verification precedes operator retesting.
The subsequent speed report exposed nested serial/receiver lock contention;
the [timing correction](docs/SERIAL_RECEIVE_TIMING.md) retains response ownership
and requires Linux transport tests and a physical speed/STOP retest.
Remaining work includes exact prepared-job auto-Home/Start, secondary lifecycle corrections, cooling capability validation,
and broader physical-sequence acceptance.

## Completed foundation

The following foundations are implemented and automated-test covered:

- deterministic planner behavior with checked-in planning goldens;
- typed planning stages, stable dependency digests, and bounded selective
  recomputation;
- importer registry and immutable bounded-scan manifests;
- shared desktop pre-import review with blocking findings, bounded rendering,
  explicit approval, and exact-source binding;
- imported-raster tracing with seam-invariant bounded fitting, persistent
  physical corner classification, conservative source-neutral recovery of
  arbitrary-angle lines and conceptual circular arcs, editable safe Line-layer
  output, and high-contrast preview comparison controls;
- unified Camera Trace review with physical material eligibility, bounded Auto
  threshold selection, independent physical object/hole area filtering for
  non-grid raster strategies, explicit full-hierarchy or exterior-only Trace
  detail, compound native line/cubic fitting, and an
  optional post-Create geometric Straighten command over selected finished
  project artwork, while retaining the independent repeated-object/grid
  workflow;
- SVG, raster-image, LightBurn, and foreign-G-code preflight;
- structured job readiness preflight before authoritative exact planning,
  including immutable numbered remediation and allowlisted UI-only navigation;
- numbered Machine Setup guidance with an explicit capture-then-save honeycomb
  frame workflow and independent ruler-overlay/frame status;
- machine-aware material recipes that remain authoring aids rather than
  execution authority;
- neutral machine transports separated from immutable GRBL and Marlin dialect
  policy;
- explicit generation-bound primary-controller sessions with private synchronized
  candidates, exclusive Pi serial ownership, command transactions, permanent
  uncertainty quarantine, communication-only post-STOP recovery, structured Pi
  causality metadata, and fail-closed desktop action projection;
- profile-driven real-machine first-run and Machine Manager flows with multiple
  saved physical machine instances;
- immutable running-versus-next-launch machine identity;
- machine/tool-aware new-project defaults, including a visible 0%-power,
  output-disabled fallback for unmatched physical profiles;
- shared operation-color editing from Cuts/Layers and clickable Objects-row
  swatches through one undoable layer command;
- guarded exact Preview and the existing `MachineService` execution boundary;
- capability-gated Pi execution-policy mismatch diagnostics whose authenticated
  profile remains subordinate to the unchanged opaque digest and whose logs
  contain fixed field labels only;
- bounded desktop process shutdown with active remote-camera cancellation,
  finite worker draining, shutdown-only idle-Pi Disconnect, and non-destructive
  accepted-job detach;
- Windows frozen packaging and automatic-update source boundaries, including
  the hardened external Inno process handoff.

These items have different automated, offscreen, interactive, and historical
evidence levels. Completion here means the architecture exists; it does not
upgrade software verification into a hardware or safety claim.

## Near-term hardening

### Automated and software verification

- Keep Fast Development and Compatibility CI aligned with the supported Windows
  test boundary and the standing focused Ubuntu pseudo-terminal/controller-session
  job, without treating that job as general Linux desktop support.
- Keep repository, dependency, workflow, packaging, launcher, and documentation
  drift checks clean.
- Complete the installed frozen PyInstaller E3 -> HTTPS download/verification ->
  close -> visible Inno -> install -> final-page launch exercise in a disposable
  interactive Windows environment. This remains intentionally deferred and is
  not package-verified.
- Continue focused rejection-path coverage for stale authority, source changes,
  controller uncertainty, STOP, reconnect, persistence failures, and updater
  process-creation failures.
- Exercise remaining desktop authoring and review interactions that currently
  have only offscreen or source-level coverage.
- Curate corrected-camera template/Trace fixtures only when they are deliberate,
  reviewed test evidence rather than personal captures.
- Preserve deterministic planning goldens; do not regenerate them merely to hide
  behavior changes.

### Future physical acceptance

When the actual target hardware is available, record the controller, firmware,
configuration, environment, and result for each step:

1. Confirm controller identity, firmware, protocol, relevant settings, and
   usable power scale.
2. Exercise the intended direct or authenticated Pi-bridged connection.
   Record process-exit timing while idle/live, immediately after camera refresh
   and Trace start, with the Pi reachable and unreachable, and while ordinarily
   disconnected; every accepted Close must terminate E3 in under five seconds.
3. Confirm Home/reference establishment and reset/reconnect behavior.
4. Confirm coordinate origin, X/Y directions, and active offsets.
5. Confirm the configured photography park pose and repeatability.
6. Exercise small conservative laser-off jogs in both directions.
7. Complete the documented
   [20-cycle laser-disabled recovery sequence](docs/GRBL_SESSION_RECOVERY_VALIDATION.md)
   (STOP → fresh communication recovery → explicit Home) while retaining the
   physical emergency-stop boundary; record every session generation and
   contradictory/stale result.
8. Run and review a small centrally located zero-power job.
9. Only with the required physical safeguards and attending operator, run one
   supervised low-risk armed test on suitable sacrificial material.
10. Repeat calibration/alignment measurements to establish repeatability for the
    accepted camera, work plane, and support.

This sequence is not a safety certification. Enclosure, extraction, interlocks,
hardware emergency stop, fire controls, and an attending operator remain
physical requirements.

## Product-feature backlog

### Authoring and import

- Shared multi-selection transform boxes, proportional resize, node editing,
  and smart snap guides.
- Persistent on-canvas creation for shapes beyond rectangles.
- DXF import and improved SVG `<use>`, stylesheet, clipping, and text-outline
  support.
- Managed or embedded raster assets instead of external absolute paths.
- Editable regeneration of existing vector text.
- Optional fiducial/marker identification after selecting and testing a real
  marker format.

### Camera, calibration, and material height

- Curated real-camera template and Trace datasets with measured geometry.
- Investigate the separately reported ordinary corrected live-overlay failure;
  the Raw Live Monitor remained usable during the Pi-owned Trace reproduction.
- Repeatability and coverage visualization after camera remounting.
- Material-thickness input connected to calibration profiles.
- Camera-height and optical-center modeling, multiple calibration planes, or
  bounded parallax compensation.
- Optional distance-sensor integration only after its accuracy and failure
  behavior are characterized.

### Raster and production

- Selectable dither algorithms and calibrated grayscale power curves.
- Further fill/hatch optimization without changing guarded motion semantics.
- Improved duration estimates and reproducible job manifests.
- Job history and recovery workflows.
- Controlled pause/resume only for specifically tested controller behavior.
- Stable update rollback and clean-machine recovery verification.

## Release direction

A production-oriented release requires:

- documented repeatable physical alignment across the supported work area;
- a recorded controller/firmware profile and verified power scale;
- installation, update, rollback, and recovery checks on supported systems;
- no known path-generation or guarded-bounds defect in supported inputs;
- physical safeguards and interlock expectations documented without describing
  software controls as safety-rated;
- documentation that clearly separates automated, offscreen, interactive,
  historical, package-level, and physical evidence.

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

## Continuous raster and fixed coordinate boxes (2026-09-16)

Implemented inline raster power switching and matching preview/Start Here behavior, plus fixed-size X/Y/Z boxes near the Machine controls. Operator motion/engraving validation remains pending; acceleration and row reversals still limit achieved speed.
