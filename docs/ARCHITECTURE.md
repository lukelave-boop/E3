# Architecture

## Centered sketch guides

The desktop project pipeline owns sketches. The browser single-SVG pipeline
is unchanged. The workspace holds an ephemeral CenterSketch gesture until
commit. Shape creation uses the existing history stack. Project schema 7 adds
an object-level sketch record with a guide flag, a circle flag and an optional
rectangle center reference. Older schemas reject the new record. Projects
without sketch records keep the schema 6 representation.

A circle uses equal ellipse dimensions and stores its diameter separately from
the rectangle dimensions. The project resolves center references for preview
and committed transforms, preserving one undo step. A link requires an existing
non-stock rectangle and coincident centers. Deletion detaches surviving circles,
and duplication remaps references within the copied set.

The output predicate excludes guides from project planning, framing and template
export. The desktop Guide menu adds a disabled zero-power layer and promotes the
selected guides as one undoable edit. Vector and Cut each use the existing Line
mode. No machine settings, job allowlists or power permissions change.

## Home profile storage

Profile validation stages config and data under a single temporary root. Extended Windows paths are used only for file operations. The optical identity and wire format remain unchanged. A user can opt in to a separate pi-home directory inside the installed version. The next launch selects that directory before loading credentials. Both configurations migrate with the installed version and the operator can switch back.

## First-run discovery

Qt supplies private IPv4 subnet broadcasts alongside the limited broadcast. Direct address retries use the same pinned transport, profile checks and empty-state guard as automatic setup.

## Home calibration lifecycle

The separate Home node owns a private SQLite revision log. Initial enrollment
uses pinned LAN discovery. Configured clients contact their saved host and
compare a local digest with the last shared revision. Only startup can replace
a loaded profile on disk. Background workers publish stable edits using the
expected revision and report conflicts to Qt. The hardware node continues to
own job, Z and controller state. See [Home setup](HOME_SETUP.md).

## Packaged first-run configuration

The packaged entry point records a caller-supplied `E3_CONFIG_PATH` before
resolving its independent state. An automatically selected `default.json` is a
setup template, so the entry point clears that generated override and invokes
desktop startup without `--config`. The selected state directory and credential
lookup order remain intact. Desktop startup can then use a saved
`network-local.json` or run first-time setup. Explicit configuration paths,
including a file named `default.json`, remain authoritative.

## Guarded desktop controls

The desktop sends the manual XY override explicitly for one jog. The Pi validates bounds by default and checks the lift before XY Home. The sequential probe button delegates each step to the existing guarded machine operation.

## Desktop text engraving

The text dialog also offers single-line, raster-filled, and outline-plus-filled
creation. `project/stroke_font.py` is a Qt/HTTP-free adapter for unmodified,
licensed Twin Sans (default), Relief SingleLine and Hershey Sans/Script SVG
font resources. It uses the existing bounded SVG path parser with curve tolerance
normalized to cap height (1/6800), so small-em fonts retain smooth curves,
font advance widths, provided glyph-name kerning and NFC normalization. Line
spacing accounts for both positive and negative descent conventions. Text
is bounded to 4096 input characters and the project flattened-point limit.
`desktop/text_geometry.py` scales explicit pen paths and preserves open endpoints
without implicit closure. Unknown fonts and unsupported glyphs reject creation.
The Font dropdown preserves separate stroke/installed-font selections. Font data,
attributions and licenses are packaged and checked against committed bytes by
the frozen verifier. Existing saved PATH objects never reload or regenerate from
font metadata, so replacing the retired crude font cannot change saved geometry.
`desktop/text_creation.py` stages ordinary PATH objects and matching operation
layers in one undoable command. Combined text groups two copies and appends a
Raster layer before a Line layer using priorities above existing layers. New
layers have zero power and Output off. Existing matching layers keep their
settings; existing mismatched layers are never rewritten. Font contours use the
existing even-odd raster planner, preserving counters. There is no persistence
schema or planner/controller change, and browser SVG behavior is unaffected.

## Manual workpiece height

The desktop daily focus panel sends the typed `set_workpiece_height` action through MachineService or its remote facade. The Pi calculates the asserted surface datum from thickness, spacers and saved honeycomb height, then uses existing session-bound job focus and operation targets. Manual provenance is retained separately from probe evidence; gauge teaching requires a probed surface. This changes the desktop project workflow and shared machine admission, not the browser single-SVG generation UI.


Desktop Stop job dispatches `request_job_stop()` directly through the priority
`job.stop` path, bypassing the ordinary desktop worker queue. Cached capability
`pi-job-stop-retain-z-v1` enables the strict optional `retain_z` boolean; old nodes
receive the existing emergency STOP. No capability query delays interruption.
GRBL abort/reset and bounded M5 cleanup retire XY and job authority. A memory-only
candidate may retain the separate Ender's datum when no Z operation is active and
the exact running job has verified Z. Primary recovery verifies unchanged Ender
generation, firmware, known position, stowed probe and rig/calibration binding
before publishing that datum. STOP, failure or invalidation revokes the candidate.
No workpiece selection or old job binding survives. Explicit Home / park may lift
verified retained Z to clearance before homing XY; ordinary Z moves still require
XY readiness. Red STOP always requests secondary interruption and discards Z.
The old `job.cancel` RPC remains
compatible for older clients but is not used by the desktop button. This changes
desktop dispatch and shared machine recovery; browser STOP remains unchanged.
Active-job Connect is control-lease reattachment only when
the exact supported job/session remains active; it sends no serial command.

WrappedStatusLabel reserves height at its current width when status text, font,
style or geometry changes. Daily Z/focus and setup labels use it so nested Qt
layouts scroll their full text instead of compressing wrapped paragraphs.

## Active-job Pause/Resume dispatch

Desktop workers keep Pause/Resume bound to the request-time controller authority,
operation generation and serialized worker gate. They skip ensure_connected for
these retained-session operations: remote Connect is a lifecycle request that the
Pi rejects while running a job. The existing job/run/pause-revision RPC remains
authoritative and is not retried on rejection or timeout.

Daily probe selection temporarily requests corrected-frame refreshes through
DesktopController without changing the Live overlay preference. Placement
review is released by explicit selection; other review holds and single-flight
correction remain enforced. Camera delays retain selection intent, never an
expired motion target. Movement still requires fresh mapped evidence.

## Circular arc reconstruction

The shared physical contour fitter owns automatic arc recovery for imported
rasters and camera-native tracing. Its bounded defect exception applies only to
circular hypotheses and retains the ordinary geometric tolerance and final
native/topology checks. It does not change threshold masks or machine authority.

`project/arc_fit.py` is the UI-neutral selected-span operation. It fits in physical
object dimensions and returns a proposed native geometry without mutating a
project. The desktop dialog owns selection and overlay review; Apply uses the
ordinary object-shape command only while the original project/object/selection
snapshot is current. Cancel has no project effect. Canonical cubic storage keeps
existing persistence, transforms, preview and toolpath handling.

Release packaging verifies a shared version and exact revision against the
Windows installer product version, both platform bundles' metadata and the
update manifest before the publisher can switch the offered update. The Linux
package check extracts metadata without starting the application.

Manifest checks use a 75-second UI deadline and the same active-dialog identity
rule, so stale workers cannot offer an update after cancellation or timeout.
Update downloads retain the controller-owned background-task lifecycle but use
an independent UI timer to bound the visible operation. No progress for 45 seconds
or 15 minutes overall cancels that attempt and restores the update action.
Callbacks require the same active dialog identity; late worker outcomes cannot
close a newer dialog or initiate installation. Each worker owns a unique partial
and diagnostic file, so retries cannot delete or append to another attempt.
Cancellation is cooperative at available-data reads; DNS, response-header and
filesystem waits may outlive the dialog, but their eventual results are ignored.
The worker also checks its own deadline before accepting or committing bytes.
Deadlines are rechecked when accepting a queued result. Best-effort failure
diagnostics run on a separate daemon writer so filesystem latency cannot block
the watchdog; this writer owns no Qt or machine state.
These changes affect only desktop updates, not browser jobs or machine authority.

Desktop update progress uses the exact package size from the validated manifest.
The UI-neutral downloader reports byte counts after writing each available chunk.
A locked counter transfers worker progress to a 250 ms GUI timer, which renders
percentage and a rolling three-second byte rate without queuing one Qt event per
chunk. Completion still requires exact size, SHA-256 and atomic cache promotion.

## DEV TEST user files and private state

The launcher redirects application state into a version/revision scope but maps
its private home's user document folders to Windows known-folder targets using
native junctions. It never links AppData or config to production state. Folder
preparation occurs before launching even older frozen E3 builds and is independent
of the currently selected feature identity.


## Desktop version state

Automatic update handoffs on both platforms restore the genuine user profile
and remove the launching build's state/config/credential/build overrides. The
new installed process chooses its own version scope; it cannot inherit the
previous process's `E3_USER_STATE_DIR` through this handoff.

`state_scope.py` is a Qt/HTTP-neutral, launch-time snapshot boundary. Importing
the module does not migrate state. The desktop establishes its scope before
configuration loading; `deployment.resolve_launch_profile()` uses the same
preparation boundary. The packaged entry selects the scope before its first
bridge-credential read, preserving explicit process overrides without caching
a credential from another version. `storage.platform_user_data_dir()` identifies the original
native root, while `default_user_data_dir()` honors the selected
`E3_USER_STATE_DIR`. Normal packaged desktop state is keyed by version and exact
revision; source desktop state is keyed by checkout path. The browser's direct
configuration-loading path remains explicit and does not silently migrate state.

`prepare_state_scope()` copies a seed into a temporary sibling, verifies ordinary
source-file stability, writes `state-scope.json`, and publishes the directory
atomically. Existing complete scopes are reused without refreshing their state.
Calibration, registry and configuration-sidecar payloads remain unchanged;
only copied application data-directory paths are rebased. External configured
data is copied under `imported-data/`; SQLite uses a consistent backup. Links,
incomplete scopes and failed imports reject rather than writing the seed.
Download caches and nested scopes are not copied.

Installed builds publish `last-successful.json` only after main-window
construction. A new, strictly higher numeric version may clone that successful
scope once. Existing scopes bypass this selection; reopening an older build
cannot replace the newer pointer. Older/unorderable first launches and distinct
same-version revisions retain the legacy seed policy, never an implicit downgrade
of newer settings. Explicit configuration overrides preserve their chosen config
and machine-data path while scoping auxiliary storage separately.

`dev_test_launcher.py` prepares private version/revision state before executing
even an older frozen E3. Test scopes live under `state/<version>-<revision>/`
beside the permanent launcher; the actual application state is in its
`local/E3 Positioning System/` child. Its child environment also redirects Windows
profile directories so pre-existing file-backed storage defaults remain isolated.
Scope-aware desktop startup restores the saved native profile environment before
Qt initializes, while retaining the explicit E3 state/config/credential paths.
The storage override and isolated-state legacy-fallback guards keep material,
autosave and Qt settings private; shell browsing uses the real Windows profile.
Older frozen executables that lack this startup step retain their prior behavior.
The launcher supplies private `E3_BUILD_INFO` metadata with unchanged version and
revision, a `dev-test` channel and an empty `manifest_url`. This disables historical
test-build updaters whose child installers would inherit redirected profiles;
neither the selected binary nor its adjacent build metadata is rewritten.
`prepare_test_state()` serializes source selection, snapshot and publication of
`state/last-prepared-test.json`. Only a strictly higher numeric test version
inherits that source. Existing exact scopes are reused; unseen older/equal or
unorderable versions use the regular seed. The pointer records preparation before
child startup, not application or physical acceptance, and cannot regress when
an older version runs.
`desktop/preferences.py` stores new window/trace QSettings in version-local INI
files and imports the original registry read-only once. Old frozen binaries still
use their original Qt registry UI-preference keys. Material and autosave migration
cannot fall back to writing or deleting another version's files.

This boundary changes persistence ownership, not either G-code pipeline or
machine authorization. Strict settings, calibration and project schema checks
remain in their existing modules. Shared user-selected project files remain a
separate persistence domain. Pi protocol errors affect their remote services;
they do not authorize local startup to discard settings or change hardware.
See [updates and recovery](UPDATES.md#independent-version-state).

## Windows packaging

Windows installer tooling selects and identifies Inno Setup 7 or newer before
build admission. Its native long-path support preserves deeply nested PySide/Qt
payloads without relocating the source or changing storage policy. Long compiler
output directories receive an extended-path prefix only at the compiler call;
storage ownership and returned artifact paths keep their canonical form. An explicit
portable compiler path takes precedence over installed-tool discovery. Separate
CI dependency preparation pins Inno 7.1.0 by SHA-256 and Authenticode publisher;
the canonical builder consumes existing tools only. Real compiler regressions
include this repository's installer script and verify the exact input list,
sizes and SHA-256 hashes through its output manifest. Packaging PR validation
builds a complete installer without installing or publishing it.

Desktop visual affordances live in `desktop/theme.py` and packaged
`desktop/assets/control-*.svg` indicators. Shared navigation stays in
`desktop/controls.py`; the main shell, operation labels and image-editor workflow
remain desktop-only presentation. Existing actions, project draft/commit paths
and shared controller services retain ownership of behavior. The browser SVG
pipeline and project schema are unchanged. See [UI guide](DESKTOP_UI.md).

## Selected-object display transparency

`WorkspaceFrame` hosts a `SelectionTransparencyBar` above its rulers and canvas.
`WorkspaceView` owns temporary integer percentages keyed by object ID; selection
changes refresh the control without modifying objects. The map survives refreshes
of the same document and resets on document replacement. Reset all clears it.
`ObjectGraphicsItem` applies opacity only while painting artwork, leaving scene
hit testing and selected-object cues available even at 100% transparency.
Camera and toolpath overlays remain independent. This desktop project-view
feature changes no project schema, history, image processing, G-code, machine
service or browser single-SVG behavior.

Pi job upload negotiates bounded compressed chunks through `pi_job_protocol`.
The server expands each complete bounded stream before passing original bytes
to `PiJobStore`; storage durability, finalization and MachineService ownership
are unchanged. Pure geometry predicates prepare immutable polygon edges for
whole-program validation. See [node transport](NETWORK_MACHINE.md).

`RemoteMachineService` retains the first local preflight only when focus
attachment leaves the text unchanged, after checking current policy and focus
selection. Changed text still receives complete preflight. `MachineService`
keeps immutable directive facts alongside its exact program snapshot, avoiding
repeated scans for focus modes, raster bounds, first movement and material
bindings. Reuse requires the same validated line tuple, field values/types and
current safety profile. Current material, focus/session state and temporary
arming are checked independently; committed Pi bytes are still read and hashed.

Within one program analysis, successful powered endpoint proofs can cover an
identical later endpoint under the same fixed polygons and physical spot. Each
new travel endpoint is checked; rectangle-only motion can reuse its preceding
endpoint proof under the same immutable convex envelope. Surface-authorized
motion still checks every complete segment against the exact verified union.
Power transitions still require a powered start-point proof. The canonical
raster parser uses scalar values and a bounded decimal
grammar; other syntax retains the general allowlist. These shared service changes
cover both execution pipelines without changing their generated program bytes.

MachineService owns continuous GRBL G1 streams. ControllerReceiver temporarily
gives the job worker exclusive receive pumping with bounded FIFO byte credit;
ordinary commands retain individual transactions and quiet fences. The pure
`machine/grbl_stream.py` encoder removes only redundant modal wire words after
the original immutable program is validated. Both execution pipelines share
these guards; see [command streaming](COMMAND_STREAMING.md).

The development publisher reuses the complete Compatibility CI workflow from
its own commit before either package build. Publication requires that gate and
both packages; only the publication job can write repository contents. See
[update policy](UPDATES.md).

Preview playback identifies direction and laser state: amber means laser on,
cyan means laser off. Bidirectional raster output is unchanged.

Raster preview draws the initial laser-off approach as a separate red dashed line.
The orange boundary encloses job movement after that approach, including raster
run-up/run-out and row transfers. Full travel extents still drive fitting and
safety validation; generated motion, power, calibration and settings are unchanged.

## Raster engraving and carriage domains

During desktop generation, the same four recorded observations can yield
slightly different fitted corners across CPU math libraries. The planner
uses the exact saved beam polygon when the frame digest matches and each
corresponding corner is within 1e-12 mm of its saved position. The ordinary
verification and spot offset checks still apply. Serialized boundaries and
Pi validation retain exact comparisons.

An optional `VerifiedSurfaceTravel` adds the exact calibrated surface, translated
by the recorded beam-to-carriage offset, to the independently verified rectangle.
Schema 2 binds the surface and envelope digests; schema 1 bytes remain unchanged.
The combined domain can be non-convex, so segment validation covers its complete
parameter interval. Laser-off planning may route through a rounded waypoint in
the regions' intersection. Route selection uses emitted coordinates while keeping
the actual initial position exact; final serialized validation remains required.
The Pi advertises `pi-raster-surface-travel-v2` and independently matches the local
record. No axis-aligned bounding box or convex hull gains travel authority.

`raster_safety.py` owns Qt/HTTP-independent typed travel evidence and the strict
`E3RASTER` program directive. Its convex polygon is the current calibrated
machine-beam engraving surface, while its travel rectangle is the separately
verified homed machine-carriage envelope. The directive binds the exact envelope
evidence digest and is never forwarded to GRBL. MachineService checks positive
laser enable at the current point and powered segments at both ends; every G0/G1
segment must remain inside carriage travel. Existing configured output authority
also constrains powered beam and head positions. Cached preflight proof and Pi
policy matching include the new authority. Old nodes cannot accept expanded jobs.

In `project/toolpath.py`, image sampling, Bayer indices, edge coverage and
serpentine row parity are unchanged. Only after spans exist are unused white
margins trimmed. `RasterRow.lead_distance_mm` retains the original-width percentage
or configured modeled braking distance, whichever is larger, through rigid
placement, spot correction and pass reversal. Finalized serialized JobPlan motion
is rechecked in bounded batches, including transfers and the planned start.
No path is clamped and no measured limits are inferred from image or surface bounds.

The desktop requires explicit verified travel for raster generation. The public
low-level generator's absent-envelope compatibility path retains its former
restrictive surface/output checks and never grants expanded travel. The browser
single-SVG pipeline remains separate and unchanged. See
[RASTER_OVERSCAN.md](RASTER_OVERSCAN.md) for configuration and verification limits.

## Saved raster-travel compatibility

The image-editor build includes the existing strict raster_safety contract used
by configuration, saved profiles, MachineService and the remote/Pi policy identity.
The planner gates image eligibility after dithering, then constructs laser-off
clearance around the surviving spans. E3RASTER metadata binds the surface and
verified carriage envelope to the exact program; it is never a controller command.
Desktop preparation/restart/cache identity includes the envelope so changed
evidence invalidates prepared output. The startup compatibility repair preserves
release workflows, deployment tools and preview display behavior. See
[the compatibility boundary](RASTER_TRAVEL_COMPATIBILITY.md).

## Engraving image editor

Schema 6 adds strict IMAGE geometry.image_edit (version 1, original SHA256/size,
centered native outline, mask flag, ordered regions, inversion and trace options)
and PATH metadata.image_outline (source id, explicit transform link, offset and
interior-contour provenance). Legacy schemas reject these fields. Image edits
are Qt/HTTP-independent in project/image_edit.py and reuse foreground extraction,
the authoritative native curve fitter, and topology validation. Regions preserve
source geometry and grayscale; accepted outline rasterization has a bounded cache.

Image-editor mask extraction lives in project/image_mask_contours.py. Directed
marching squares uses half-level crossings and foreground-connected saddles,
avoiding the retraced edges of pixel-centre walks. Point, contour and hierarchy
work limits plus cancellation bound extraction. Parent-first loops pass through
the existing authoritative fitter and topology checks. Automatic preview workers
snapshot the current processed grayscale; mask previews snapshot eligibility.
This change is confined to the desktop image editor's project pipeline.

The desktop image editor owns transient overlays and local history, decoding once.
Preview workers carry cancellation and generation identity. Acceptance uses the
existing project history and invalidates prepared jobs. Canvas variants include
all edit settings in cache/recovery identity. project/toolpath.py processes through
the same image function and gates post-dither cells using a summed-area exclusion
mask over each whole source footprint, conservatively bounding rotated cells.

project/image_outline.py creates disabled zero-power PATH snapshots, propagates
only transforms, and provides explicit detachment. Pure transform commands and
canvas previews accept either member as the driver and expand to every linked
member, rejecting conflicting transforms or an explicit lock within that family.
Shape replacement keeps its source-only transform rule so changing a path's local
frame cannot reshape the source image. A selection confined to one linked family
shares transform handles; no additional grouping or project schema is required.
History supports linked undo, source removal, and duplicate-link remapping. Native geometry is never rewritten
by later source edits. Nonzero offsets are reviewed mitered polylines; invalid or
topology-changing results reject instead of auto-repairing. The browser SVG
pipeline, MachineService and hardware authority remain unchanged.

## Raster background cleanup

Project schema 5 adds optional IMAGE geometry.background_cleanup:
`{"enabled": true, "tolerance": 5}`. Both fields are strictly validated; absence
means disabled, tolerance defaults to 5, and supported tolerance is integer 0–64.
Legacy schemas 1–4 migrate without adding cleanup, and reject cleanup fields
that would otherwise bypass the version boundary. Material and path provenance
remain unchanged.

`project/raster_cleanup.py` is Qt/HTTP-independent. A bounded full-resolution
four-connected flood fill of grayscale >= 255 - tolerance is seeded from all
edges using one padded border. Source pixels are never mutated. The mask runs
after alpha compositing but before area prefiltering and physical row sampling.
`desktop/background_cleanup.py` reviews the same immutable verified payload and
mask, preserving color in the canvas. Settings use UpdateObjectShapeCommand,
normal history/job invalidation and strict revalidation on Apply. Workspace
cache and quality-recovery groups distinguish processing variants while source
SHA identities still identify the original bytes. Browser SVG behavior is unchanged.


## Camera endpoint identity and preview readiness

Remote camera status provides the stable by-id device path over authenticated
RPC. The client derives an HMAC identity from that path and the shared camera
credential; credentials are never persisted in calibration records. AppContext
stores a schema-1, first-writer-wins identity sidecar keyed by the unchanged bed
mapping digest. Only the previously accepted endpoint may enroll it. Matching
identity and optical settings normalize address aliases for provenance checks;
bed matrices, provenance, mapping digests and visual references stay unchanged.
Missing/mismatched identity or corrupt sidecars reject a bound mapping.

Desktop preview projects the existing measured-focus status into a visible
start-readiness label and button gate. Project preflight remains read-only and
does not assert runtime readiness. The existing Pi START checks remain final.
Raster planning budgets shared laser-mode commands once per row; both local
and Pi validators retain the common two-million-command ceiling and 64 MiB
file bound. This does not alter motion, power, arming or allowlist rules.

New desktop raster-image imports create output-enabled raster layers, matching
ordinary operation-layer defaults. Imports into an existing raster layer keep
its saved output choice. This authoring default does not start a job or change
machine arming, motion, or preflight gates.

## Shared job capacity and raster display

`gcode/limits.py` owns the 1,000,000-command ceiling imported by the browser
generator, project planner/preflight and MachineService (including the Pi).
Raster sample, row, edge and asset limits, and the Pi 64 MiB upload cap, remain
independent. Older Pi validators still reject jobs above 250,000 commands.
The exact JobPlan remains authoritative. High-contrast preview changes pens
only; hiding laser-off moves covers both rapid and feed moves and their active
overlay. Raster jobs default to this view; vector-only jobs retain layer colors
and visible travel. Power shading is available after disabling high contrast.

## Desktop authoring cancellation

The window owns an Escape action separate from the machine Stop action.
WorkspaceView cancels drafts and point picking, releases canvas mouse grabs,
rolls unfinished object transforms back to their original geometry, and clears
object/trace selection. Cancellation never calls the controller or commits a
history entry. The dedicated Stop action retains its existing controller path.

## Stencil, polygon and rotation authoring

Stencil text separates exact font subpaths and groups enclosed counters by
parent. Vertical bridge bands share an axis through overlapping counter spans
and are united/subtracted per letter to avoid clipping slivers and changing
neighbours. Bridge count still means enclosed areas; an erased letter rejects
creation. Existing PATH objects retain their saved geometry.

Pure `project/polygon.py` validates 3–12 sides and generates regular vertices.
WorkspaceView owns a transient center/radius/angle/side-count draft. The inline
PolygonSidesPrompt redraws valid counts immediately and blocks invalid values.
Create emits one history command using the existing native POLYGON schema;
bounding-center normalization preserves the picked circumcenter for odd counts.

Rotation retains the unsnapped pointer state. Ctrl selects absolute 90-degree
orientation steps; object handles retain Shift's 15-degree steps. Ctrl has
priority. Key changes reapply the stored pointer immediately. Templates snap
the reported placement angle; polygon drafts preserve radius and remain fixed
after their second click. Browser and machine execution paths are unchanged.

The vertical stencil pattern follows the classic comparison in
[David Jonathan Ross's typeface notes](https://djr.com/notes/nickel-stencils-font-of-the-month).

## Wizard gauge evidence

The wizard worker refreshes observational machine status before reading the
validated setup-evidence snapshot. Failed refreshes cannot reuse old gauge
evidence. The synchronous setup guide reads cached evidence only. Workflow
presentation distinguishes unknown status from explicit incompatibility and
recognizes a compatible gauge independently of the bed survey; execution
continues to require existing MachineService authority.

## Base-map grid containment (2026-09-17)

Base-map recalibration now fits the complete keyed 5 x 5 pattern, with boundary clearance, inside the current saved four-corner honeycomb and machine area. Setup coordinates and generated marks use the same grid. Prepared recalibration jobs bind the saved support/map and reject changed geometry at Start or capture. First-time mapping without a current support retains the machine-bounded bootstrap pattern.


## Per-operation measured focus

The desktop project encoder emits strict `E3OPFOCUS CUT` / `E3OPFOCUS RASTER`
instructions for jobs containing powered raster layers. These are immutable job
bytes, not comments or controller G-code. The parser requires G21/G90 and a
standalone preceding M5, and requires an operation mode before laser enable.
Cut-only output and the browser single-SVG pipeline retain their existing focus.

MachineService binds the original measured workpiece plan, validates every
requested target at admission, and owns all Z execution. Raster target Z equals
the original target plus `7 - gap_mm`, equivalent to raw contact Z plus the taught
7 mm calibration offset. The original cut plan remains unchanged for retention.
Transitions drain primary motion with laser off, verify a lift to clearance,
and descend at the next powered operation only after its XY approach drains.
Existing session/STOP, motion permission, readback and bound guards remain.

The remote client requires `pi-operation-focus-v1` and a measured plan before
preparing or starting these jobs. The Pi repeats validation and interprets the
instructions locally; they never reach GRBL. Preview moves retain the exact
focus mode, allowing Start Here to reconstruct it without guessing from labels.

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


## Explicit layer-profile overwrite

LayerProfilesBar supplies Save in addition to create-only Save As. Save captures
the selected name, finishes pending numeric edits and requests explicit Yes/No
confirmation. Only Yes calls LayerProfileStore.save with overwrite=True. The
store requires an existing same-scope profile, validates the complete layer set
and uses the existing atomic JSON publisher; it cannot silently recreate a
missing profile or replace a different machine/tool profile. This updates the
separate profile library, not project history or controller authority.
The action group moves below the selector when the inspector is narrow.


## Distribution area selection

`project/alignment.py` extends `distributed_transforms` with explicit selection,
bed and rectangle targets; its default preserves the existing center-spacing API.
Bed uses the document work area in project coordinates. Rectangle mode validates
an axis-aligned, square-cornered native rectangle and excludes it from movement.
Area modes distribute bounding-box edge gaps including end margins, preserve
sizes/rotation, and clamp only the other-axis position as needed for containment.
Oversized layouts, empty areas, locked objects and stock objects as moving items
reject before mutation. A stock rectangle can remain the fixed reference.

`desktop/distribution_dialog.py` calculates without mutation, reports invalid or
unchanged layouts, and revalidates on acceptance. The main window applies the
result through `UpdateTransformsCommand`, preserving undo and revision-based job
invalidation. No schema, browser pipeline, machine bounds or controller behavior
changes. Choosing a rectangle does not change its output role or layer settings.

## Saved cut/layer sets

materials/layer_profiles.py owns schema-1 layer-profile persistence and an
undoable replacement command without Qt or HTTP dependencies. The separate
layer-profiles.json library uses the native user-data directory and atomic JSON
publication. Desktop LayerProfilesBar supplies explicit save/load/delete controls
above the layer list. Profiles bind to running machine/tool profile IDs. Loading
matches used layers by ID then unique color, rejects missing/ambiguous/merged
assignments, and touches the document to invalidate existing prepared jobs.
Project schema, material recipe storage and controller paths remain unchanged.
The focused Windows tests cover persistence failure, layer matching, undo/redo,
prepared-job invalidation and compact desktop layout.


## Wizard instructions and navigation

`desktop/setup_instructions.py` translates shared step IDs and statuses into
operator instructions. IDs, saved records and completion rules remain unchanged.
Links only select and reveal allowlisted existing tools. Focus destinations
scroll to the actual button in the nested workspace and retain its normal style
after highlighting. Busy navigation is rejected. Machine commands still require
their original explicit controls and guards.


## Precision material-surface placement

`AppContext` owns the shared UI-neutral `MaterialWorkspaceMixin`. It derives an
immutable `MaterialPlaneSelection` from a currently validated focus measurement,
schema-2 raw camera evidence and camera/datum/pose provenance. Its transient
`BedMapper` replaces only the image-plane transform and removes plane-specific
fine correction; the persisted support map and execution bounds remain fixed.
Camera images, raw clicks, detection and template analysis share this mapping.
Native sampling determines precision analysis resolution; display resizing does
not. Captures and asynchronous results bind the exact selected surface.

Schema-4 projects retain prior geometry and optional historical material
provenance; loaded metadata never restores measurement authority. `E3SURFACE 1`
metadata participates in immutable program digests, is validated with the current
measurement at Arm/Start and is consumed before serial output. The Pi advertises
support explicitly. `setup_workflow.py` stores independent checklist, survey,
repeatability and physical qualification evidence without Qt or controller calls.
The desktop guide and embedded Machine Setup wizard share one observational
evidence snapshot and the same status evaluator. The wizard presents eight
stages plus evidence review around the existing tab controls. Back/Next select
a stage; explicit tool buttons dispatch the existing survey, height and precision
dialogs. Navigation does not perform an action or complete evidence. Wizard
position is separate from the seven physical tab indices, and All setup tools
restores those tabs while retaining the selected wizard stage. Busy operations
hold navigation; the existing STOP control remains available. This is a desktop
presentation change with no new controller, motion or Pi path. See
[precision placement](PRECISION_PLACEMENT.md) for qualification boundaries.

## Home/job focus and cooling lock order

Every job-focus guard that checks Ender readiness acquires the Ender owner lock
before the secondary write gate and STOP epoch lock. This includes the guard
used by the primary Home cancellation callback, and successful job-completion
retention. Cooling already holds Ender before requesting those gates. Reversing
that order deadlocks Home and cooling and also blocks status/STOP on the epoch
lock. Pure generation reads are nonblocking; ready/fault checks take Ender.
Regression tests force Home and completion overlap with cooling and verify
successful completion and STOP invalidation, using fake controllers only.


## Saved honeycomb datum

LaserFocus owns a schema-1 `<focus-path-stem>-honeycomb.json` sidecar bound to
controller_port. Missing files retain the previous -1.5 mm default; malformed,
nonfinite, out-of-range or differently bound files reject. The typed
set_honeycomb_height action atomically saves an explicit value from -10 to +10
mm through MachineService's existing idle/disarmed/session/STOP guards, clears
surface/preview/job authority, and preserves gauge teaching and reference.
No motion is issued. Policy linear-0-6mm-v2 derives thickness from this value;
job admission verifies the plan's datum against current controller state.
The remote facade gates v2 actions and validates the save acknowledgment. This
affects the shared focus/job controller path and the desktop Step 7 editor;
there is no project-schema change or browser-specific UI change.


## Completed measurement with invalid thickness

LaserFocus catches only thickness derivation rejection after contact_at has
verified clearance, known Z and the stowed probe. It returns a blocked result
with no surface, preview or job plan, preserving alignment for remeasurement.
Final connection/session/STOP guards and telemetry cleanup still run. All other
exceptions retain MachineService's existing failure/STOP behavior. Numeric
rejection diagnostics appear in job_focus_block_reason and the Pi journal.

## Focus and CPU cooling lock order

Focus guards acquire the Ender owner lock before the secondary write gate and
STOP epoch lock. Readiness reads acquire the owner lock, so the initial primary
M5 must follow this order even before the focus-active flag is set. Cooling
already owns Ender before its guarded writes. Reversing those acquisitions can
deadlock both operations. Connection/session/deadline validation follows lock
acquisition; waiting cannot preserve expired motion authority.

## Thickness-derived daily focus

`machine/laser_focus.py` owns the UI-neutral thickness policy and the typed
`measure_workpiece` action. Its numeric `value` is total spacer thickness in mm.
It uses the existing guarded probe sequence, derives sheet thickness from border
relative surface elevation − saved honeycomb height − spacers, and computes `max(3, 7 - 2*t/3)`.
The operator-selected −1.5 mm honeycomb datum is specific to this rig.
The plan stores the policy version, thickness, spacer and support values, gap,
and the existing contact/calibration/session/clearance binding. Job admission
rechecks the derived values. Invalid thickness cannot retain a previous job plan.

The daily desktop panel sends this action through MachineService or the existing
Pi facade; the Pi advertises `pi-thickness-focus-v2` and owns the calculation.
An older Pi is rejected before receiving the new measurement. The gap is read-only
in daily use. Spacer edits require clearing the measurement; parked jobs retain
their values. Legacy `measure`, preview and gauge teaching remain available for
calibration compatibility. They do not alter a selected automatic gap through
`set_job_gap` or `use_job`. No `.e3laser` schema, G-code allowlist, XY geometry,
arming or stop semantics change. The shared backend also governs browser jobs;
no new browser UI is added.

## Z setup travel feeds

The UI-neutral `machine/setup_motion.py` owns direction-dependent stowed-probe
feeds and exact `Cap:E3_Z_SETUP_SPEED_V1:1` admission. Mainboard manual Z,
LaserFocus and job focus verify it from their existing fresh M115 exchange
before motion. Probe returns choose direction from the post-contact readback.
Native reference lifts use the same raise feed on capable firmware; historical
stock diagnostic paths retain their original feed. MachineService's shared
focus XY path uses configured travel/work ceilings without its former private
1,200 mm/min ceiling. Both desktop and browser execution share the backend.

Firmware supplies a 20 mm/s Z travel ceiling after settings load and preserves
the previous effective 5 mm/s ceiling throughout native G28/G39 cycles. The
capability reflects the active planner setting. No host EEPROM write, machine
configuration migration, project schema or calibration-format change is used;
exact firmware-bound calibration still requires renewed teaching.

## Pi operator connection ownership

PiMachineServer owns operator admission separately from PiJobService's durable
job ownership and MachineService's controller session. An authenticated client
UUID can claim admission through Connect, Reconnect, or START. Read-only status,
camera observation, and focus polling cannot claim it. Competing controller
requests return controller.in_use before entering PiJobService; same-client
lifecycle requests retain their existing coalescing and session guards.

The pi-control-owner-v1 capability negotiates control_lease=true, identifiable
status renewal, and machine.control_release. Ownership revisions reject delayed
client metadata without changing controller-state revisions. A 30-second lease
expires only when no admitted operation remains; explicit release also waits
for admitted work to unwind. Legacy UUID owners have no implicit expiry. STOP
bypasses ownership and never claims/releases it. Expiry/release has no physical
side effect and never cancels accepted Pi execution.

RemoteMachineService tracks its own control claim separately from globally
observed connectivity. Observer cleanup detaches; owning idle cleanup retains
bounded disconnect. Both browser/core and desktop remote execution use this
facade and server. The desktop additionally gates its action matrix and focus
polling while showing actual Pi/controller state. See NETWORK_MACHINE.md.

## Update launch before committed shutdown

The desktop pre-close hook runs after unsaved-project approval and before the
close latch and forced-exit deadline. Installer process creation must complete
there; failure returns to the running desktop. Successful creation enters the
ordinary bounded teardown. The portable updater records local Windows launch
state and requests a persistent Inno Setup log; it never changes machine state.

## Pi companion predecessor identity

The workpiece-focus installer validates complete known predecessor maps.
Installed identity can describe a recorded combination of targeted packages:
the e57adbb5 base plus four 12dbb3d files and two 59c31d7 files left the Pi's
remote client at its earlier known bytes. That complete combination is pinned
separately from the full bb37be7 and c638b36 Git trees. Per-file candidates must
still intersect to a single supported combination; arbitrary mixed sources
and unknown edits remain rejected before replacement.

## Reusable measured workpiece focus

MachineService owns the workpiece datum. A successful typed measurement with
compatible gauge calibration creates the plan directly, including when the
probe carriage is offset from the laser. The contact Z plus taught mounting
offset and thickness-derived gap determine daily job Z. Legacy manual calibration
plans still accept `set_job_gap`; automatic thickness plans reject that override.
Status reads never change the gap.

The `E3FOCUS` UUID binds canonical job bytes to the datum. Preflight and START
reject missing/stale bindings once focus is required. A calibrated process
starts with focus required but no workpiece datum. Generic invalidation leaves
this requirement set, preventing accidental ordinary powered execution after
STOP, failure or lost reference. An untouched non-focus machine and zero-power
programs keep their existing behavior.

The running job owns a copy of the plan and performs the existing guarded
clearance/XY barrier/Z readback/output sequence. Only successful drained
completion at verified clearance republishes its reusable plan. Laser-off
framing verifies clearance without descending. Home/park and ordinary XY jog
retention similarly validate both sessions, STOP, firmware, reference and Z.
New measurements and legacy manual-gap changes generate new UUIDs; program authorization and
Pi job identity remain specific to each execution. No project schema changes
or workpiece persistence across controller/Pi restarts are introduced.

The Pi advertises `pi-workpiece-focus-v1` and publishes `workpiece_focus` in
coherent machine status. RemoteMachineService caches only accepted current
metadata and validated plan summaries; the Pi remains authoritative at upload
and START. Older focus-capable Pi services reject with an update message in the
new desktop. The daily panel shows the gap and target from this shared state;
manual positioning and gauge teaching remain in Machine Setup.

## Clean-shutdown Z retention

MachineService owns retention for the split GRBL XY / Ender Z workflow. The
Pi's clean idle disconnect/shutdown, rather than a Windows exit flag or cached
telemetry, can publish a checkpoint after fresh laser-off/drain, firmware,
stowed-probe, known-Z and clearance checks. Saving requires a valid border
reference, Z at or above selected clearance and within the configured maximum,
no active job/operation, no arming and no unresolved recovery restriction.
Failure, STOP or changed authority prevents a clean publication.

machine/z_retention.py stores an atomic, versioned checkpoint beside the focus
calibration file in a separate .z-retention.json persistence domain. It binds
the snapshot to the configured rig and exact firmware/geometry. A clean record
is consumed into a dirty session claim before controller admission; atomic
writes, process locking and claim checks prevent a stale session from restoring
or publishing another session's checkpoint. A later crash leaves no reusable
clean checkpoint. Storage failure while consuming prevents connection admission.

Restoration uses the shared secondary owner under primary/Ender generations,
STOP and configuration guards. The new Cap:E3_Z_RESTORE_V1:1 contract admits
M124 for unknown reset Z0 or validates already-known matching Z without rewriting
it; different known Z and unknown nonzero Z reject. M124 issues no travel or
probing, and no G92 fallback exists. The host separately sends M84 S0 and M17 Z
to establish Z hold, then verifies position, known-axis and stowed-probe reports.
Only successful readback restores the border datum. Fresh XY Home is still
required and preserves that datum; surface/preview/next-job state remains cleared.

The desktop presents z_retention status and a typed, confirmed forget_z action.
Forgetting revokes retained/current reference authority and leaves gauge
calibration intact. Nodes without the status field expose no new control. This
changes desktop/Pi focus and shared controller lifecycle behavior, not either
toolpath geometry pipeline or the project schema. Exact-firmware gauge binding
is unchanged. Physical installation and power-cycle qualification are pending;
see [the operator workflow](Z_RETENTION.md).

## Retaining selected height through XY Home / park

The job_focus.preserve_through_park context retains only an already validated
flat-job height selection. It performs a clearance lift and secondary readback,
guards primary Home/park with both sessions and STOP epoch, then rechecks Ender
firmware, known Z, clearance and stow before publishing the same UUID with the
verified parked approach position. Generic focus invalidation still clears the
probing reference/surface/preview. A dedicated parked-plan marker permits job
binding without inventing probing authority at the new XY location. Exceptions
discard the plan and revoke primary coordinate readiness.

## Job-bound measured focus

Measurement now selects a reusable Pi-owned workpiece plan after the stated
flat-surface/path conditions. The Setup-only legacy selection remains supported.
A UUID directive at the beginning
of the immutable canonical program binds upload, authorization and execution to
that exact plan. The normal parser rejects misplaced, repeated or malformed
directives. MachineService validates live authority and copies the plan into
the job context at START, retaining it again only after successful clearance
verification. Ordinary manual commands cannot send
the directive. Remote monitoring loss cannot interrupt an accepted Pi job.

machine/job_focus.py performs bounded secondary Z positioning under the running
job's STOP and controller generations, with firmware/known/stowed/readback checks.
Primary commands continue only under the same focus authority. The stream waits
for XY completion before descent and for laser-off/drain before the final lift.
The normal focus service performs any pre-arming or manual Home clearance lift.
No project schema, firmware, calibration persistence or optical correction changes.

## Focus preview completion snapshot

The Windows remote client follows a successful focus Preview with a fresh
machine-status RPC before publishing the result. This replaces the monitor's
in-flight activity snapshot with actual post-completion state. The same STOP
epoch, Pi boot and controller session must remain valid through that read.
The desktop's normal busy/stale/session guards and explicit move remain intact.

## Versioned surface minimum

The G39 envelope carries its lower contact bound explicitly: V1 retains -2 mm
and V2 uses the operator-requested -10 mm minimum. The native V2 descent and
acceptance checks share that bound without changing ordinary native probing.
The Pi recognizes the supported -2/-10 firmware geometries and binds contact
and saved-calibration validation to the reported geometry. Desktop range text
uses returned contact_min_mm; no live value is invented while disconnected.

## Native material probe diagnostics

The material envelope owns a per-cycle failure trace. Native descent records
the first failure and synchronized Z where available; later cleanup cannot
overwrite it. G39 emits one informational E3PD line after cleanup followed by
its existing terminal error. The secondary owner attaches evidence from the
same exchange to its failure text; it never treats the line as acknowledgement
or motion authority. Native BLTouch errors propagate through set_deployed.
Earlier native alarm errors can terminate the exchange before E3PD is received.

## Retained-clearance XY recovery

MachineService admits typed recover_xy only for a retained focus-clearance
restriction, a GRBL session requiring Home and a separate ready Ender owner.
Read-only Ender preflight accepts bounded known Z or explicit unknown reset
Z approximately zero, consistent known/stow flags and compatible native firmware.
The existing Home/park helper receives a bound guard only from this action;
ordinary Home and job startup never receive the clearance exception. The guard
checks both sessions, STOP, monitor connection and configuration through homing,
parking and final XY/Ender readbacks. Ender Z travel is never part of recover_xy.
LaserFocus preserves a pending-reference latch across invalidation and clears
it only after successful explicit reference, preventing known-Z clearance or
manual-Z actions from bypassing the required next step. These changes affect
the desktop/Pi focus workflow and shared Home guard plumbing, not job geometry
or either browser/desktop toolpath generation pipeline.

## Focus and camera request generations

The desktop coordinator tracks camera-selection changes separately from focus
parameters. A camera request binds both generations; a Z preview binds gap and
clearance plus existing measurement/session/readback authority. Losing the camera
therefore cancels camera positioning without dropping an unrelated Z preview.
Status polling cannot grant local preview authority. Explicit Preview and Move
remain separate, and the Pi revalidates the supplied preview before motion.

## Focus reference start normalization

MachineService admits reference only at the configured border with current XY,
idle/disarmed hardware and explicit path confirmation. LaserFocus then validates
fresh known Z inside0..active maximum, stowed pin and headroom to25 before moving
to the native Z20 start from either side. Acknowledged normalization precedes
homing; failed position/STOP/session checks prevent further commands. Unknown
coordinates retain the native reset-start rules. Matching Pi support is required
for the expanded configured focus area; telemetry capability remains optional
and contributes no motion authority.

## Observational Z telemetry and focus XY authority

Compact F401 publishes E3Z:1 records from idle at a maximum of 5 Hz only after
strict M154 S1 opt-in; M154 S0 disables it. Reports use executed step counters
with logical modifiers. During G28 they explicitly carry homing/unreferenced
flags. A full line must fit the UART TX ring or the sample is dropped. Stable
idle emits one final sample and then becomes quiet.

CrealityControllerOwner demultiplexes telemetry before the normal response
budget in its existing sole reader. It retains an immutable generation-bound
sample without granting an acknowledgement or coordinate reference. Scoped
focus/mainboard operations enable/disable the stream through their current
write guards. Machine status reads only the cache. Remote status includes
network and local age; focus Z actions temporarily request 200 ms monitoring.
Desktop observational caches refresh labels and independently age data; typed
results still exclusively govern controls, bounds, measurements and completion.

FocusXYBounds uses the exact union of the existing machine rectangle and
explicit fixed guarded-output polygon. Segment clipping requires continuous
coverage of the actual rounded probe transfer and later laser return; a convex
hull or axis-aligned bounding box never authorizes additional space. Camera
selection signatures bind this geometry and the Pi checks it again before
writes. This policy is restricted to idle disarmed laser-off focus actions;
ordinary job/powered-output policy and calibration provenance are unchanged.

## Focus selection rejection feedback

AppContext continues to reject invalid mapped work-area points and now includes
precise coordinates and violated limits in the error. The desktop may retain a
red visual click marker, separately from its actionable camera target. Rejected
markers never authorize a move; source and session invalidation still clear them.

## Focus teaching travel

The raw probe-contact coordinate is a measurement datum, not the laser face.
LaserFocus uses absolute Z0 and the configured maximum for teaching, target
preview and movement; its saved mounting offset may be negative. The UI retains
legacy limits until the companion explicitly returns focus_travel_min_z_mm=0.
The companion advertises max_teaching_step_mm=5; unsupported nodes retain fine
steps through 1 mm. Every jog retains fresh identity, reference, pin, position,
XY/session and completion checks. Fine steps use F60 and approach steps F300.
The coordinator restarts its idle-poll interval at operation completion rather
than request start, without delaying an operator click or queuing repeated jogs.

## Focus preview and camera coordinate spaces

FocusBedView converts label coordinates into transmitted-image coordinates,
independently of widget size and display DPI. AppContext validates the monitor
metadata and converts supported full-frame transcoded previews back to original
camera coordinates before undistortPoints and the registered/meshed bed mapping.
This preserves the existing continuous image-edge click convention. Direct and
transcoded frames at the same relative point therefore map to the same target.
The original source must match lens and bed calibration. Preview/source sizes
and source mode join the mapping signature, while the view fingerprint cancels
selections when the stream changes. Preview calculation remains read-only;
the separate MachineService positioning request retains its existing guards.

## Ender recovery authority

MachineService owns explicit focus recovery through the single Creality owner.
The action requires an authenticated current primary session, idle/disarmed
state and acknowledged M5, but no motion authority or XY home. It clears
ephemeral references and verifies a fresh secondary identity and fan OFF.
STOP/session/network changes cancel bounded reads and prevent result publication.
An unavailable result under pi-laser-focus-recovery-v1 contains configured data
and fault detail with no fresh Z, reference, surface or executable preview.

The desktop separates primary readiness from Ender readiness. Its recovery
button is explicit; routine refresh never resets hardware or replays an action.
An own status read is not a probe operation. Actual secondary Z/probe motion is
tracked separately from primary-only focus transfers, preserving emergency
interrupts without halting the Ender on an XY completion or read-only failure.
Owner cleanup does not reopen a failed serial session during shutdown.

The compact F401 kill latch retains disabled motion/output state and polls
USART1 without interrupts. Fresh token/board identity and an acknowledged
E3RECOVER exchange permit one processor reset; other commands remain rejected.
This protocol is neither authentication nor a safety-rated control. It cannot
repair an already halted older image without an independent processor reset.

## Focus XY completion timing

MachineService derives the focus planner-barrier timeout from distance and the
configured feed, capped at 1,200 mm/min and machine travel/work limits. Before
motion it reserves the G1 acknowledgement and final coordinate readbacks within
the 120-second operation budget. Its optional ACK response guard rechecks focus
session/network/deadline authority between bounded serial reads without holding
STOP or Ender locks during reads. Other command paths keep their ordinary ACK
timeouts. Desktop RPC and status-monitor ownership are unchanged.

## Camera probe mapping domain

AppContext.focus_probe_target uses the provenance-bound configured work area
after lens correction and BedMapper's current registration/residual mesh. The
original fit-point hull is preview metadata, not a motion boundary, since later
refinement can cover a larger area. MachineService still independently bounds
the physical target, probe carriage and later laser-return carriage. The typed
Pi operation and both G-code pipelines are unchanged.

## Manual diagnostic display

DesktopController publishes the result of an explicitly submitted manual
command to ConsolePanel through diagnosticOutput. The panel retains a bounded
window-local transcript separately from replaceable local controller-log
snapshots. Pi monitoring continues to omit raw logs and the arm phrase; manual
RPC replies use the existing guarded MachineService path and allowlist. This
changes desktop presentation only, not either G-code pipeline or hardware.

## Laser focus setup boundary

LaserFocusWorkspace shares the focus panel and coordinator between the embedded
Machine-tab **Z axis · Ender** reference/measurement workspace and Machine Setup
tab 7. Daily Position probe selects in the main corrected workspace and creates
no duplicate camera pane; calibration mode retains its raw FocusBedView. The
separate Surface / laser focus dialog entry point is removed. Daily mode shows
the reusable workpiece gap/target without a preview or next-job selection step.
Calibration mode creates manual **Preview and position**,
measured probe XY offset editor and 7 mm teaching controls only in Machine
Setup, which also retains reference and measurement helpers. Both surfaces use
AppContext's existing camera and machine services. Ender recovery, saved-Z
status, Home / park XY after a valid restore and Forget saved Z remain part of
the shared reference workspace; the layout does not alter retention or gauge
persistence.

The desktop coordinator combines Home/park and reference under one submitted
operation. It checks fresh Ender readiness, successful primary Home and unchanged
primary/Ender sessions before issuing the existing typed reference action; STOP
or changed parameters cancel continuation. After Home, the Windows remote client
performs one bounded full status RPC to refresh the changed state revision. The
coordinator tolerates that expected cache gap only for the read and rechecks all
motion readiness afterwards; it does not invent a ready status. Recovery uses that button for
reference alone after the separately confirmed XY recovery. The camera button
changes from Position probe to Move probe here only after a valid preview, and
requires another explicit press to dispatch motion. The focus workspace has
no Position XY jog row. Move to focus and next-job selection use their explicit
action press to confirm the physical conditions stated beside the buttons,
replacing their separate checkboxes. Headroom, manual-Z probe-stowed/path,
recovery and gauge-fit confirmations remain. Backend request validation,
clearance, bounds, session and STOP guards are unchanged.

The main view carries capture-age, camera-source, lens/bed and displayed-area
metadata with its corrected image. Daily probe selection respects the displayed
machine or honeycomb coordinate frame and rejects unavailable, stale or changed
evidence before target mapping. Main-view selection is a preview interaction;
it does not edit the project or provide direct machine access. Machine Setup's
FocusBedView emits explicit raw-pixel selection metadata and also owns no
machine access. AppContext.focus_probe_target validates camera/lens/bed
provenance and maps the selected point without motion. LaserFocusCoordinator
binds the preview to parameter/session state, rechecks the mapping before dispatch, and calls the
typed MachineService position_probe action. The Pi checks physical target and
both offset carriage endpoints, confirmed Z clearance and normal write/STOP
invariants. Camera selection never auto-starts a contact cycle or Z descent.

Machine Setup's observational camera pane reuses the bounded latest-frame
monitor worker and cannot send motion. Daily viewing reuses the existing main
corrected-image pipeline. Typed focus XY actions run under the existing
MachineService command/session scope, check Z clearance and both work
area endpoints, and verify primary XY before reassigning a surface measurement
to the laser-return pose. The measured XY offset is persisted separately from
all session-only sequence and measurement authority. Ordinary XY invalidates it.

MachineService admits typed focus_control actions through the existing shared
Creality owner. LaserFocus separates durable machine/firmware/probe-bound gauge
calibration from session-only reference, surface and single-use preview state.
The desktop computes no authoritative motion target. The backend recomputes and
checks target/clearance/geometry/session before Ender movement. Ordinary manual
Z/probe actions invalidate the focus observation; dedicated teaching jogs retain
it at the same primary XY. A separate clearance restriction survives clearing
observations and prevents ordinary XY/Home/arming/job entry while lowered.

G39 C/H V2 provides a bounded native contact envelope and E3SG runtime geometry;
parameterless G39 remains V1. The workflow is explicit laser-off setup, with no
laser emission, camera correction, persistent live authority or automatic job
focus. See [LASER_FOCUS.md](LASER_FOCUS.md) for the operator and persistence
contracts.


`scripts/diagnose_ender_startup.py` is a standalone, explicitly enabled Pi
maintenance diagnostic that requires the hardware service to be inactive and
opens only the selected CH340 exclusively. It preserves replies and sends
M115/conditional INFO only; no service, actuator or updater state changes are
requested. It does not replace MachineService in normal operation or affect
either desktop/browser pipeline. See ENDER_STARTUP_DIAGNOSIS.md for its limits.

`firmware/ender_aux_f103` is a separate experimental target with F103 flash-page
programming, a 0x08007000 retained updater and 0x08010200 application vectors.
It shares the native fan/probe/Z behavior but has a distinct image board ID and
USB client. Explicit idle-only M997 enters maintenance; normal controller access
remains through MachineService. The Pi startup reader recognizes the F103 updater
only as a transient pre-application state. Desktop and browser pipelines are
unchanged. See its README for target and physical-verification limits.

Connected startup now has updater 0.2.0 and a bounded Pi Marlin-readiness
handshake. Ordinary traffic cannot hold the updater; incomplete images still
remain in recovery. A new SD install and companion Pi source update are required.
[Startup validation](../firmware/marlin_mainboard/STARTUP.md) remains operator-pending; no physical
fix of the separate zero-response fault is claimed. Earlier release notes follow.

## Numeric input drafts

Desktop NumericDoubleSpinBox and NumericSpinBox share deferred keyboard
tracking and an Intermediate validator state for incomplete numeric drafts.
MeasurementSpinBox extends that behavior with existing unit parsing, while
PercentageSpeedSpinBox retains canonical feed precision. Only valid committed
values emit model changes; raw bounds are checked before display rounding.
The Z maximum panel separately tracks text edits so idle status results cannot
overwrite drafts, and validates pending text before its typed service request.
Browser scalar inputs validate complete finite values at payload construction.
Configuration/backend bounds and hardware authority remain unchanged.

Project action boundaries finish a focused numeric editor before Save/Generate
or layer selection. Layer edits are captured with their document identity and
deferred through a data queue; explicit action flushes never pump unrelated Qt
events. Late entries for another document or removed layer are discarded.

## Ender Z controls and persistence

The desktop mainboard_z coordinator schedules typed read/jog/maximum requests
through the runtime machine facade. Idle reads do not block Qt or take foreground
busy ownership. Ordinary controller work shares a worker gate with Machine
Setup; STOP/disconnect bypass it, and hidden/modal panels stop polling. Result freshness and session epochs prevent stale UI motion.
RemoteMachineService requires pi-mainboard-z-v1 and validates response shape.
MachineService keeps the existing shared Ender owner, performs fresh position
read/relative-target calculation atomically, and enforces its saved maximum.
A validated schema-1 sidecar beside the loaded configuration binds the persistent
maximum to the Ender port. Windows does not replace the Pi's active value with a
local profile default. The firmware ceiling capability is displayed separately.

## Compact firmware Z ceiling

MachineService retains the 20..80 mm typed manual-Z range. The compact F401
profile additionally sets native Z_MAX_POS=80 and checks the machine-space Z
at Planner::buffer_segment before queueing, including internal probe/retract
paths and when M211 is disabled. A violation invokes native kill. Capability
E3_Z_LIMIT_80_V1 identifies this enforcement; older compact firmware does not
advertise it. The ceiling relies on a valid border-homed frame. It is not a
physical limit switch and does not expand the G39 contact range.

The optional Pi CPU cooling worker polls a Linux CPU thermal zone and passes
only OFF/full-speed demand to MachineService.update_cpu_cooling. The service
uses the existing Ender owner with bounded FAN1-only exchanges and STOP/session
guards; it does not reuse manual controls that would issue primary M5 during
a job. See PI_CPU_COOLING.md for ownership, deferral and recovery behavior.

Compact native homing contract: the shared CrealityZProbe client chooses
Z0 only from exact E3_COMPACT_F401_V1:1 identity, otherwise retaining legacy
Z5. MachineService remains the authority for the complete sequence, including
known-axis/probe checks and final Z20 verification. Unknown compact versions
reject before motion. No transport or manual-command permission is added.

The separate `ender_aux_f401compact` / `marlin_mainboard_compact` target uses
one 256 KiB flash / 64 KiB RAM layout for the exact F401 RC/256 and RE/512 pairs.
It preserves the first-stage loader below 0x08010000, retains its updater in
sector 4 and confines application erasure to sector 5. Native Marlin vectors
are at 0x08020200. Runtime M115/DIAG report silicon identity/capacity; unsupported
hardware stays in a read-only diagnostic loop. Updater identity and image board
ID 0401C013 are distinct from earlier F401/F103 targets.

The compact application retains typed fan/probe/Z/G39 capabilities and adds an
explicit guarded M997 transition. It omits display/SD jobs/heating/extrusion and
uses EEPROM schema E31 without automatic initialization writes. Its standalone
maintenance host requires explicit hardware authority, inactive Pi service,
matching application/updater identity and validated image before flash writes.
`install_pi_support.py` atomically installs only a hash-approved startup reader;
normal runtime remains owned by MachineService/CrealityControllerOwner. Neither
browser nor desktop geometry/project/camera pipelines change. See the
[compact profile](../firmware/marlin_mainboard_compact/PROFILE.md).

The `firmware/marlin_mainboard` profile extends the pinned material patch with
two independent native fan channels, an explicit capability/status contract and
fan shutdown in native kill. Its SD package combines the unchanged accepted
updater with Marlin, retaining the first-stage loader. `machine/mainboard.py`
is the typed runtime client: MachineService owns admission; PiJobService and
`machine.mainboard` RPC retain session/replay/idle ownership; the existing
CrealityControllerOwner remains the sole secondary serial owner. Neither the
desktop project nor browser SVG pipeline is changed. Camera ownership is unchanged.

## Native material-height Marlin prototype

`firmware/marlin_material/` pins external Creality source plus narrowly scoped
patches/overlays, independently of the retained `ender_aux` updater and BENCH
application. G39 uses the native probe machinery with a separate fixed material
contact interval. Builds, executable tests and ELF packaging never open serial.
The relocated application restores interrupts after the retained-loader handoff.
The profile disables Marlin laser support and EEPROM auto-initialization.

`CrealityZProbe.native_measure` uses G39 only after the session's complete M115
identity advertises the exact V1 capability, and checks it again before contact.
Both border and material use the same cycle. Stock firmware continues using G30;
failed/unknown G39 never falls back. MachineService remains the sole normal
controller path and retains existing authorization, reference, session and STOP
rules. No browser/desktop geometry, camera service or runtime reconnect behavior
changes. See [the protocol and checks](../firmware/marlin_material/README.md).

## Experimental auxiliary MCU firmware

`firmware/ender_aux/` is a standalone Cortex-M4 maintenance project. It preserves the expected first 64 KiB Creality loader, places a second-stage UART updater in sector 4, and confines its flash writes to application sectors 5-7. It does not participate in desktop/browser pipelines or replace MachineService. The Python client requires explicit hardware authority and a port; builds and verification remain offline. Application 0.2.0 adds a BENCH identity, simulated FAN1/FAN2/probe/Z state and raw PC14 input reporting. Its physical outputs remain disabled and cannot be enabled through the SIM commands. A standalone typed console accepts only that exact BENCH identity; it is not a MachineService runtime backend. The updater remains 0.1.0. The operator has verified SD installation, normal USB application update and cold startup on the spare (see CURRENT_STATE.md). The host can deliberately abandon an update after one acknowledged block for recovery testing. The operator also recovered from a transfer abandoned after one completed block: cold startup into UPDATER, full USB restoration and cold startup into APP. GPIO states, exact stock-loader preservation and power loss during active flash operations remain unverified. See [firmware design and protocol](../firmware/ender_aux/README.md).

Source CLI native_reference/native_measure operations use MachineService admission and the existing Creality owner. Native homing stores a provisional session-bound datum; an explicit G30 border check establishes measured zero before material contacts. Each request retains coordinates, verifies homed/retracted state and final clearance, and reports one sample without a repeatability estimate. Legacy GUI operations remain suspended.

The material-height calibration study in `calibration/surface.py` fits a single
camera pose to original undistorted correspondences at two known Z planes using
fixed lens intrinsics. A third plane is scored independently. `AppContext` owns
its profile-scoped atomic evidence store; `desktop/surface_height.py` provides
collection and diagnostic image review. Schema-2 acquisition does not replace
the active bed map. Validated measured-plane selection now enters the shared
desktop/browser pipeline described above. Schema-1 studies remain diagnostic;
physical qualification is specified in [PRECISION_PLACEMENT.md](PRECISION_PLACEMENT.md).

`machine/probe_pin.py` is a separate typed diagnostic client. The operator-run
`probe_diagnostic.py` CLI submits one inspect/deploy/stow action to the Pi; it
does not connect or home hardware. `MachineService.probe_pin` requires an idle,
disarmed, hardware-enabled primary session and the initialized shared secondary
owner, establishes M5/M106 S0, and invalidates any Z reference. Servo actions
also require exact motion authority and clearance confirmation. Pi admission,
session compare-and-swap, replay caching and socket/STOP guards apply. M115
identity precedes the optional single M280; M119/M114 are diagnostic readbacks
only. The servo ACK is followed by 0.8 seconds of settling outside the write
gate. ACK failures close the owner without M112, reopening or automatic stow;
no axis command is issued. Bounded transcripts survive in responses and logs.

The CLI's separately confirmed `native-cycle` maps to the typed `native_test`
operation in `MachineService.probe_z`. Ordinary motion admission, border pose,
controller generations, STOP/socket checks and Pi exclusivity apply. It performs
a verified relative 5 mm lift, one G28 Z R0 and final verified Z 20 clearance.
There is no manual M280 or G30 in this path, and it never publishes a reference
or material height. Reference/Measure remain suspended independently. The native
test is an operator-triggered physical test, not a software bypass for measurement.
Native pre-checks run before `_z_probe_active` is set. Their exchanges retain
deadline/socket/session guards but opt out of M112 because no motion was sent.
The first attempted lift marks motion active before writing; subsequent failures
retain the existing stop path. Reset/unhomed Z zero and homed Z 20 clearance are
the two admitted initial states. Each operator invocation still homes only once.

`machine/z_probe.py` is a typed client of the same `CrealityControllerOwner`
used by secondary Air Assist. `MachineService.probe_z` owns disarmed admission,
and currently rejects both operations before controller access due to observed
descent without pin deployment. This suspension has no runtime override. The
sequence description below is retained for investigation, not operator testing.
The suspended implementation owns
primary pose/reference checks and the complete laser-off operation. Pi's ordinary
operation admission excludes job START and competing motion. The authenticated
`machine.probe_z` action binds the primary session and checks socket liveness;
its request replay returns the cached result without repeating motion. Secondary
Z references bind both controller generations and the STOP epoch. Owner response
collection is bounded, and generation-targeted M112 cleanup bypasses the ACK lock
after primary STOP. Desktop `z_probe.py` adds the seventh Machine Setup tab with
reference, existing Jog and measurement controls. Neither browser job generation
nor desktop project/calibration persistence gains new Z or height authority.
Three G30 readings use firmware-managed stow/return between contacts, with
bounded M114 readback before repeating. The host commands full clearance only
after the last reading and verifies completion before publishing. It does not
override the firmware's fast/slow probe cycle or re-zero between material samples.

Development update publication owns package retention after verified manifest
promotion. Current and two recent package pairs stay available; dated GitHub
asset labels persist a seven-day retirement grace for older packages. Incoming
current packages have retirement cleared before promotion. Cleanup revalidates
manifest/asset identity and remains best effort; see [UPDATES.md](UPDATES.md#package-retention).

Large-job validation uses a strict fast path only for the generator's exact
G0/G1 XY/F/S syntax; all other lines use the general guarded parser. Static
configuration is checked around analysis, with line-specific limits and modal
state checked throughout. MachineService retains at most one immutable locally
validated program and a separate field snapshot. Reuse checks exact fields,
current safety profile and output authority. PiJobService additionally reads
and hashes the committed file and compares its bytes at START. The proof never
crosses the wire or survives a process restart. Periodic validation yields let
status workers run. Explicit START intent is revocable throughout inert
preparation; temporary one-use authorization is created after READY. Legacy
pre-armed uploads still expire. Only preparation/START RPC budgets scale with
command count (130–900 seconds); status/STOP budgets do not change. Progress
uses the local submission phase independently of machine polling freshness,
without granting execution authority.

PiJobStore publishes committed record observations under a separate short lock
after durable writes. Pi machine/job status reads this bounded projection,
independent of file syncing, hashing, and validation. Execution admission and
recovery still consult the durable store. Machine-status response metadata must
describe the body sampled for that response, never a later controller revision.
The desktop's local job_submission describes upload/verification/START progress;
it cannot grant controller authority or prove Pi ownership. Machine freshness and
explicit poll errors remain separate, and new controller metadata wakes the
monitor without making an old snapshot fresh.

Conditional Home-on-START belongs to `MachineService.start_preflighted_program`,
inside the Pi-owned durable start operation for remote execution. The same
immutable validated program, request STOP generation, authorization generation,
and controller session span Home, revalidation, arming, and acceptance. Desktop
state permits Start from explicit HOME_REQUIRED but does not permit direct
arming there or infer this permission from missing legacy reference fields.
RPC client lifetime does not own this operation; STOP still defeats continuation.

Desktop layer assignment remains `AssignLayerCommand` over object IDs, with no
project schema change. Cuts rows, palette tiles, and dropdowns use a queued
assignment handler that captures targets at the click and returns from Qt's
native signal before rebuilding widgets. Selection-driven presentation refresh
does not assign layers or modify their shared settings.

Primary ACK timeout observation is separate from control authority. POSIX
transport and primary receiver maintain bounded progress metadata; MachineService
samples it before transaction unwinding and records the first timeout for the
exact session. Snapshots do not read serial data or take serial/ingress locks.
Busy metadata gates yield unavailable evidence. Targeted Python thread snapshots
contain only code locations, not local variables. These approximate observations
never classify the controller as safe or alter timeout/STOP/recovery decisions.

The 0.7.0 consolidation preserves dialect-specific completion: a successful
GRBL Home/park verifies indefinite $1=255 hold before publishing READY_MOTION.
A primary Marlin controller instead acknowledges its motor-release command
after parking and receives no held-coordinate authority. This primary
completion path never releases a secondary Air Assist controller.

The repository has two user interfaces over a shared camera, calibration,
geometry, vision, G-code, and machine core.

## Runtime map

```text
Browser entry point                     Desktop entry point
laser_aligner.__main__                  laser_aligner.desktop.main
          |                                       |
          v                                       v
      CoreRuntime                             CoreRuntime
          |                                       |
          v                                       v
      AppContext                              AppContext
          |                                       |
          v                                       v
  AppHTTPServer + web UI                  DesktopController
          |                                       |
          v                                       v
 single-SVG placement                 E3MainWindow + WorkspaceView
          |                                       |
          v                                       v
  gcode.generator                    ProjectDocument + CommandStack
                                                  |
                                                  v
                                         project.toolpath
          |                                       |
          +-------------------+-------------------+
                              v
                         AppContext machine
                              |
                +-------------+-------------+
                v                           v
       local MachineService          RemoteMachineService
       safety / execution            Windows preflight/upload/
                |                    monitor/STOP facade
                v                           |
       local POSIX serial                    v  E3MACHINE/2
                                     PiJobStore + PiJobService
                                                |
                                                v
                                     one Pi-local MachineService
                                                |
                                                v
                                         local POSIX serial
```

Both entry points use `CoreRuntime` as the UI-neutral lifecycle and active
saved-machine authority around `AppContext`. The browser passes the runtime's
context to `AppHTTPServer`; the desktop performs blocking camera/controller work
through `DesktopController` worker tasks. Neither entry point substitutes raw
configuration machine values for an existing active saved-machine snapshot.

For a network-attached machine, `AppContext` selects `RemoteMachineService` when
the serial endpoint uses `e3bridge://`. Windows owns exact program preparation,
local preflight, bounded upload, START authorization, monitoring, and explicit
STOP. The authenticated `E3MACHINE/2` node persists and independently validates
the immutable program, then its one Pi-local `MachineService` owns controller
connection, Home/park, arming, command/ACK streaming, completion, and failure
cleanup. A successful START response is issued only after durable
`ownership_accepted` state exists; monitoring-client loss afterward does not
stop or steal the serial session. The old `E3BRIDGE/1` raw serial bridge remains
a separately importable legacy component, but the combined node does not host it
and new clients never fall back to it. Direct local serial continues to use the
original local `MachineService` path.

A configured `e3camera://` device independently selects `RemoteCameraService`;
the Pi retains sole ownership of the real `CameraService`, `VideoCapture`, and
V4L2 controls. Camera-client loss has no machine-execution meaning. See
[NETWORK_MACHINE.md](NETWORK_MACHINE.md).

Accepted desktop Close establishes one absolute four-second monotonic deadline.
The controller first revokes and cooperatively cancels worker authority, closes
all tracked remote-camera request sockets, and performs a finite task-pool drain.
Late runnable outcomes remain memory-safe but cannot publish into Qt. Runtime
camera and machine cleanup receives the same deadline rather than independent
budgets. Idle remote machine cleanup uses one short best-effort Disconnect;
accepted or ownership-uncertain Pi jobs are local detach only. A process-exit
watchdog is the final bound for non-cooperative native or Qt-pool work.

## Module ownership

| Module | Responsibility |
|---|---|
| `config.py` | JSON defaults, merging, validation, and resolved paths |
| `storage.py` | Atomic JSON persistence used by calibration |
| `camera/` | OpenCV/V4L2 and remote camera capture plus camera controls |
| `calibration/` | Lens model, checkerboard solving, bed homography, rectification, targets, bounded fine registration, holdout accuracy scoring, and Qt-free read-only coordinate auditing |
| `vision/` | Workpiece, fiducial, crosshair-grid, camera-object detection, and camera-photo normalization |
| `vision/camera_raster_normalization.py` | Qt-free, authority-free low-frequency illumination modeling and symmetric dark/light raster adaptation for non-grid Camera Trace |
| `vision/camera_trace_eligibility.py` | Qt-free hard physical Trace ROI and trusted empty-bed comparison that produces immutable material eligibility without creating foreground geometry |
| `vision/trace_orientation.py` | Qt-free, image-free conservative skew consensus over selected Trace-created native project geometry in world coordinates, plus the shared-pivot rigid affine used by the project transform |
| `geometry/` | SVG parsing, curve flattening, transforms, and physical units |
| `gcode/` | Legacy single-SVG generation and G-code parsing/preview utilities |
| `project/` | Desktop project schema, undoable object/shape commands, save/recovery, alignment, and multi-layer toolpaths |
| `project/path_geometry.py` | Qt-free canonical line/cubic path values, schema adapters, exact affine operations and bounds, deterministic flattening, and bounded complexity |
| `project/raster_vectorize.py` | Qt-free exact-payload raster masking, bounded hierarchy-aware contour fitting, native line/cubic persistence, and preview/topology flattening |
| `planning/` | Qt-free stage identities, coordinate-domain contracts, artifact provenance, and shared planner payload models |
| `templates/` | Shared semantic shape geometry, versioned multi-shape grid authoring, atomic library storage, project normalization, and rigid instantiation |
| `materials/` | SQLite material-recipe library, scoped compatibility, and legacy database migration |
| `project/power_correction.py` | Qt-free bounded power mapping, corner analysis, and sparse vector/raster correction profiles |
| `machine/` | Local `MachineService`; authenticated Pi job protocol, durable store, Pi runner/server, and Windows remote facade; neutral transports; immutable controller dialects; and the versioned saved-machine/profile registry |
| `server.py` + `web/` | Local HTTP API and browser UI |
| `core/` | Shared runtime lifecycle for non-HTTP consumers |
| `desktop/` | PySide6 window, workspace, panels, tasks, and presentation logic |

Qt and HTTP types must not leak into the project, calibration, geometry,
vision, G-code, or machine models.

## Camera and calibration flow

```text
CameraService or RemoteCameraService
  -> sequence-numbered raw OpenCV BGR frame
  -> immediate snapshot for live preview, five-frame sharpest interactive still,
     or 45-frame parked-bed FrameBurst for calibration analysis
     (control reapply/readback, settle, unique-frame discard, fresh samples;
      the configured deadline covers that complete acquisition sequence)
  -> cached composed raw-camera-to-bed map when a lens model exists
     (inverse bed homography/residual mesh coordinates distorted back into the
     raw camera domain)
  -> one cv2.remap() into the top-down bed image
     (BedMapper.rectify() remains the no-lens path)
  -> top-down image at configured pixels/mm
  -> workspace background and optional vision detectors
```

The background reader is the sole owner of `VideoCapture.read()`. Camera start,
restart, V4L2 control changes, and precision bursts use
one bounded exclusive-operation contract. Shutdown invalidates the current
camera generation and releases the backend before joining its reader, so a
burst or control request cannot publish state after teardown. Preview snapshots
remain available during a burst: they retain the published immutable frame
reference under the state lock and copy its pixels after releasing the lock.
Sharpness and downstream vision analysis likewise run after camera ownership is
released. This keeps large frame copies and CPU work from delaying new source
frames while preventing two precision workflows from consuming the same capture
sequence. `CameraStatus.fps` measures completed usable-frame publication after
validation and any direct-MJPEG decode; `negotiated_fps` remains the separate
backend-reported mode and is not proof of sustained delivery. Burst diagnostics
include observed and negotiated FPS plus skipped sequence counts.

`RemoteCameraService` adapts one retired status-wire field from legacy physical
Pi nodes without changing the current model. It first copies the returned status
mapping, removes `synthetic` only when its value is the exact boolean `False`,
then constructs `CameraStatus` from every remaining field unchanged. Any other
`synthetic` value is invalid. The adapter neither mutates the received mapping
nor reintroduces a simulated camera path.

On Linux V4L2 MJPG sources with persistent device paths, startup first attempts
a small native V4L2 MMAP backend. It negotiates the configured profile and
publishes each bounded SOI/EOI-framed source JPEG together with one decoded BGR
image under the same sequence, generation, and timestamp. The remote monitor
may forward the compressed representation at native size; snapshots and
precision capture continue to consume the decoded representation. Unsupported
devices or initialization failures close the native descriptor and mappings
before ordinary decoded OpenCV capture is opened, preserving one camera owner.
Raw-monitor metadata carries that Pi-side publication rate as Capture FPS. The
desktop timestamps each complete socket packet before JPEG decode, calculates
Network FPS from every worker-thread receipt, and calculates Display FPS only
from frames Qt presents after latest-frame replacement.

Parked hardware workflows request an unscored raw burst while the temporary
stepper hold is active. Home / park and any other ordinary machine RPC complete
before that hold is acquired. The hold ends immediately after the last frame
has been copied; lens correction and clarity scoring then populate the same
`FrameBurst` outside that scope. The short parked Trace workflow uses the same
two-phase capture/selection path. Each burst retains its camera-session
generation, so a stop or reopen during deferred processing rejects the stale
result. Callers never choose a representative frame from an unscored burst.

The desktop camera panel and workspace share one presentation constant for the
initial corrected-overlay opacity. It is 70%, remains operator-adjustable from
0–100%, and does not alter captured pixels or any vision analysis input.

The corrected workspace overlay offers nominal 0.5, 1, 2, 4, 5, 10, and 15 fps
cadences and defaults to 2 fps. The nearest integer timer period for 15 fps is
67 ms. `DesktopController` permits that interval but retains one corrected-frame
worker at a time: periodic ticks that arrive during an in-flight correction are
dropped, while any number of explicit refresh requests coalesce into one
boolean pending replacement. Correction or network throughput therefore limits
the displayed rate without creating an accumulating work queue. This path is
separate from both raw Live Monitor rate selection and configured camera capture
FPS.

## Coordinate domains

The desktop has three deliberately separate coordinate domains:

- machine/controller millimetres and its independently configured output
  authority;
- calibrated camera coverage in machine millimetres;
- honeycomb-local design millimetres, with ruler zero at `(0, 0)` and an
  orthonormal rigid pose derived from the detected square.

Schema-2 and schema-3 projects persist their coordinate-space kind. Legacy
schema-1 files migrate as machine-coordinate projects. A honeycomb-local project stores only
local geometry; the movable support pose remains calibration state. Camera
rectification maps each local output pixel through the rigid support pose and
the complete bed/lens mapping. Project generation performs the inverse boundary
operation: it plans vectors and fill rows in the project frame. Raster scan
angles are machine-relative, so raster construction subtracts the support pose's
rotation from the requested angle before sampling local artwork. The resulting
geometry is validated against the support, rigidly placed in machine coordinates,
and laser-spot corrected. Both desired-beam and controller paths are validated
against the selected execution authority. Ordinary jobs use the guarded machine rectangle;
an execution-bound honeycomb job may use the separately configured fixed convex
polygon. Generated G-code remains absolute machine millimetres.

Fine registration, dense fit/validation/confirmation, and accuracy validation
detect every expected cross in every burst frame and screen each center with
median/MAD rejection. The default `stable_clarity_consensus` strategy ranks
frames that remain inliers for every mark by clarity and takes each mark's
median across the best 15 stable frames from the 45-frame burst. Configurable
comparison strategies retain the robust median across all surviving samples
and the single sharpest common-inlier frame. Results are rejected when too few
common samples survive or temporal jitter exceeds the configured limit. Their
persisted reports include frame sequences, sharpness, consensus or selected
frame indices, camera control status, inlier/outlier counts, and jitter. Trace,
template matching, workspace captures, and calibration stills use the sharpest
frame from the same stable capture path; continuous UI preview and streaming
remain single-frame operations.

Interactive Trace, template matching, color sampling, workspace refresh, and
ordinary stable stills use a short five-frame burst with a 0.1-second settle,
two discarded fresh frames, and a two-second deadline. They select only the
sharpest image and do not run calibration mark statistics. The 45-frame burst
is reserved for parked-bed fine registration, dense fit/validation/
confirmation, and accuracy validation.

`LensCalibrator` stores captured checkerboard images, a detection cache, and the
solved camera model. Cold status reads image headers but not pixel bodies. Owned
index and solve operations instead load size-capped immutable encoded payloads,
derive content identity and decoded pixels from the same bytes, and recheck the
selected evidence signature before committing; forced re-indexing rebuilds the
advisory cache after external replacement. `BedMapper` stores image/machine point
pairs plus forward and inverse homographies. A dedicated base-map session can
generate a keyed
5×5 job without a prior homography. Two larger interior crosses orient the
regular grid under all rotations/reflections; incomplete, unkeyed, ambiguous,
zero-power, or stale sessions are rejected. The candidate fit is analyzed without
mutating active state, then reviewed points and the fresh homography are
installed transactionally with rollback on persistence failure. A fresh base
map intentionally clears corrections belonging to its predecessor and records
the keyed generated-coordinate labels as normal on both axes. A reviewed
fine-registration result may compose one
persisted, resettable translation onto that homography. Its separate full-map
path fits raw image coordinates to commanded mark coordinates with RANSAC,
checks inlier count, bed coverage, residual, orientation, scale, and modeled
whole-bed displacement, then retains the previous solved map as a rollback
snapshot. A new full solve clears both refinements. The Qt-independent
registration model owns those gates; Qt only presents review and confirmation.

The same Qt-independent model defines five accuracy-validation holdouts and
fixed pass/fail limits. `AppContext` binds every fine-registration and
validation session to the exact active homography and residual-mesh revision,
persists the generated job/capture/report, and rejects legacy, stale, or
zero-power-only sessions. Live capture checks that identity before Home / park and
camera acquisition. The desktop sends both calibration and validation jobs
through the ordinary guarded preview/run pipeline; validation has no write path
to `BedMapper`.

The native `MachineSetupDialog` owns the primary camera, lens, bed-mapping,
fine-registration, and alignment-check workflow. It calls `AppContext`,
`LensCalibrator`, `BedMapper`, and the portable registration model without
introducing Qt into those modules. The browser retains the legacy coarse
calibration surface; fine registration is desktop-only. Only one UI process
should own a physical camera at a time.

## Vision flows

- Rectangular workpiece detection runs on the active rectified image. It reports
  machine-coordinate placement hints for machine projects and honeycomb-local
  placement hints when a current support frame drives the desktop canvas.
- ArUco, keyed unseeded cross-grid, and rough-map-seeded crosshair detection
  support bed mapping.
- Every ordinary non-grid Camera Trace request keeps the full corrected raster
  and established pixel-to-physical transform, but builds an immutable
  eligibility mask. In machine coordinates the hard ROI is the existing guarded
  output polygon or guarded rectangle. In honeycomb-local coordinates it is the
  intersection of the recorded support rectangle and that same guarded output
  geometry transformed into the existing local frame. This restricts vision
  evidence only; it does not enlarge support, planning, G-code, or laser
  authority. Pixels outside the hard ROI cannot enter color analysis,
  normalization statistics, Otsu, components, scoring, or fitting.
- The accepted empty-honeycomb reference is supplied only after its schema,
  encoded-image SHA-256, bed-mapping digest, support-frame digest, coordinate
  frame, rectification, and final dimensions validate. Correlated locally
  detrended luminance, normalized patch error, and compatible local texture on a
  bounded model produce structural evidence but cannot classify bed alone.
  Strong reference-like seeds drive a bounded robust Lab luminance-affine plus
  chroma-offset planar lighting model. Compensated point and patch appearance
  must also match. The retained 3 mm-radius closing starts only from strong
  combined seeds at model resolution and can add only appearance-consistent,
  structurally supported bridge pixels. Changed or uncertain pixels remain
  material-eligible. A changed sheet is therefore eligibility, not foreground.
  Manual Contrast and explicit Color may fall back to hard-ROI-only eligibility
  when no current reference exists; honeycomb-local Auto fails closed instead of
  claiming a reference-aware result. A supplied mismatched reference is rejected.
- Non-grid Camera Trace **By contrast** fills ineligible pixels only in the
  temporary low-frequency background model, derives scale from eligible
  material, forces excluded response white, then uses the complete source-neutral
  imported-raster vectorization pipeline. Camera Auto first chooses one bounded,
  image-derived threshold or the operator supplies a manual threshold; either
  byte applies to that normalized raster, not absolute camera brightness.
  Source-neutral cleanup then applies separate physical foreground-component and
  enclosed-background-hole limits. The hole range is inclusive: enclosed holes
  below its minimum or above its optional maximum are filled, while external
  border-connected background is never a hole. A background component touching
  hard-ineligible pixels is likewise protected and omitted from filterable-hole
  aggregates. Cleanup precedes exact 4× Mask reconstruction, detail-selected
  contour extraction, and native fitting, so any accepted native topology is
  validated against that production Mask. A later fitting failure or
  cancellation publishes no accepted geometry, although the already-produced
  Mask preview may remain visible. Filling a hole may intentionally absorb
  nested foreground descendants; preserving it retains the normal even-odd
  hierarchy.
  Full detail uses the existing bounded `RETR_TREE` hierarchy: each root plus all
  descendants is one indivisible temporary review candidate, and unrelated
  failing roots do not discard verified peers. Outer silhouette instead uses
  bounded `RETR_EXTERNAL` extraction before contour-count limits and fitting, so
  only each disconnected root's actual exterior is authoritative. Children
  cannot consume hierarchy/native-fit budgets or veto that root, while the
  exterior retains its ordinary closure, source-edge, topology, bounds, and
  complexity validation.
- Non-grid Camera Trace **Auto detect** is orchestration, not a fourth detector.
  One corrected capture and one eligibility result become one immutable camera-
  normalization result. Auto
  estimates the background once and derives both the dark and light
  `PixelVectorizationSource` values from it, then evaluates ordinary shared-
  raster production geometry at one bounded Auto-selected threshold for each
  polarity. It also runs a production Color attempt only
  when eligibility-scoped HSV/Lab evidence identifies a coherent hue that is
  neither negligible nor material-background- or boundary-dominated. A Color
  mask above 35% of eligible material or 25% of its boundary is rejected, and
  Color must beat a credible raster result by eight points. Every successful attempt
  returns authoritative native candidates through its ordinary production path,
  and deterministic quality scoring chooses one prepared result for review. A
  score below 70 is not credible, so Auto may return no interpretation rather
  than choosing the least-bad strategy.
- The Trace panel treats those non-grid Auto choices as strategy-owned: hue,
  sample, threshold, and polarity controls are inactive, output is native
  lines/Béziers, and border offset is zero. Its independent hole limits remain
  available because both raster polarities consume them. Explicit Color owns
  hue/sample and bypasses raster hole cleanup; explicit non-grid Contrast owns
  manual threshold/polarity and consumes the hole limits. Grid Auto preserves
  the specialized output and normalization controls and bypasses these hole
  limits. One read-only value shows
  the exact winning production byte for successful Auto raster output, `N/A` for
  an Auto Color winner, and `—` before detection or after Clear, failure, or
  staleness; it never overwrites the editable manual threshold.
- Trace detail is orthogonal to geometry representation. Missing preferences
  select Full detail. Full detail preserves current nested topology. Outer
  silhouette keeps the exact cleaned Mask but supplies only true external roots
  to the shared raster and Color fitting adapters; top-level Auto propagates the
  same choice to every eligible attempt. Grid disables the control and remains
  specialized Full detail. Neither mode closes gaps, takes a hull, merges roots,
  or changes threshold/eligibility evidence. Object-limit values are not
  rewritten: Full detail retains its even-odd post-vector area basis, while
  Outer silhouette reports and reviews the exterior geometry it emits.
- Camera Trace **By contrast** with grid enabled retains the specialized
  global/illumination-corrected/adaptive and signed-local multi-mask detector. It
  ranks repeated-grid hypotheses by coherent filled-region support, can classify
  and normalize cells, and can infer missing cells. Auto with grid enabled uses
  this same repeated-object/lattice architecture rather than literal raster
  components; **By color** remains the explicit operator override.
- Live desktop trace capture establishes the photography pose rather than
  trusting prior machine state: Home / park completes first, temporary hold
  encloses only the stable camera frame set, and rectification and vision
  analysis run after the controller's original idle behavior has been restored.
- Rounded-rectangle output fits center, dimensions, rotation, and radius and
  emits an analytic rounded vector. Simplified and exact modes preserve
  pixel-derived contours; simplification is a bounded polygon reduction, not a
  curve-fitting operation.
- Trace review uses one temporary selectable-candidate scene layer. Candidate
  clicks, Ctrl-clicks, and rubber bands update the same detection-ID set as the
  inspector checkboxes; project objects are non-selectable and non-movable until
  review ends. The temporary layer never mutates `ProjectDocument` and has no
  planning, G-code, or execution consumer.
- Successful non-grid native Cut-geometry creation marks the resulting ordinary
  `SceneObject` values as orientation-eligible Trace artwork. One combined object
  or every member of one separate-vector Create shares a persistent,
  non-authoritative artwork identity. The temporary Trace-candidate layer has no
  orientation state or transform. After Create, `E3MainWindow` selects the new
  object or complete batch and the normal Shape inspector reviews the current
  project selection. A Qt-free adapter applies each object's signed width/height,
  mirrors, rotation, and translation to obtain world-space native geometry.
  The estimator reduces line, near-linear-cubic, disconnected-component-axis,
  and component-alignment evidence modulo 90 degrees and fails closed on weak or
  conflicting consensus. Components inside one artwork contribute evidence but
  cannot veto one another; separately created reliable artworks can conflict.
  Selection changes, ordinary transforms, and CommandStack Undo/Redo recompute
  from the current project geometry without capture, normalization, thresholding,
  contour extraction, or fitting. Accepted Straighten rotates all selected
  object transforms about the exact combined native-geometry bounds center in
  one `UpdateTransformsCommand`. Local native paths and primitive topology are
  untouched. Stock boundaries, unrelated objects, raster preview slots, and
  planning/execution authority are excluded.
- For a current non-grid request, the Trace **Camera display** selector can show
  the immutable corrected **Camera** frame, exact production **Exposed bed**
  mask, exact material **Eligible** mask, exact polarity-specific **Normalized**
  threshold input (or grayscale context for Color), or the exact 4× production
  contour **Mask** used by Full-detail `RETR_TREE` or Outer-silhouette
  `RETR_EXTERNAL` extraction.
  The workspace validates 4× dimensions from the already-rounded source raster,
  not by re-rounding the physical area at the higher display density, so a
  fractional final pixel strip cannot reject the exact mask. Raster mask
  preparation publishes those pixels before
  contour extraction and native fitting; request identity and calibration
  signatures reject late or stale previews. These arrays are diagnostic-only
  and cannot create or authorize geometry.
- Corrected camera pixels have the rectifier's explicit constant pixels/mm even
  though the upstream raw-camera homography has a spatially varying Jacobian.
  Camera normalization uses that physical pitch to choose its low-pass scale;
  it never changes image dimensions or the pitch presented to the vectorizer.
  Non-grid contrast uses the raster vectorizer's pixel-center mapping and exact
  requested fit-tolerance semantics before one final local-to-machine affine.
  Auto's raster attempts use that same path. Auto Color, explicit By color, and
  grid paths convert detector contours to physical machine or honeycomb
  millimetres before classification or fitting.
- Identical-grid normalization derives its shared orientation from populated
  row-center baselines and refits the lattice in that orientation. Grid pose
  snapping is independent of dimension normalization: direct cells may retain
  observed centers and rotations while sharing dimensions and radius, whereas
  inferred cells always require a lattice pose.
- Grid detections retain row/column identity and sort in stable row-major order.
  Proposed cells crossing the work area remain visible but are marked outside
  and unselected by default; occupancy and emitted detections therefore cannot
  silently disagree. Desktop Trace capture and color picking use the project's
  coordinate domain: machine projects retain the configured-area behavior,
  while honeycomb-local projects use the current support frame and review the
  mapped machine-output polygon independently.
- The workspace previews the proposed vector that object creation will consume.
  The exact analyzed frame is delivered with the result and remains frozen
  during review. Corrected pixels use the rectifier's exact pixels/mm scale
  instead of deriving a slightly different scale from rounded raster dimensions.
  until the review is cleared or committed.
- The role-labeled overlay key is a viewport control rather than scene geometry.
  It defaults to the upper-left, remains fixed through canvas scrolling,
  workpiece movement, zooming, and refits, and moves only when dragged directly.
- Inferred trace cells are deliberately not selected by default.
- Template alignment compares unordered detections in the active project
  coordinate domain with
  normalized template features, ranks rigid rotation/translation candidates,
  and reports coverage, residual, ambiguity, and scale diagnostics.
- Scale diagnostics are warnings only. The matcher never scales cut geometry.

### Camera-photo raster-normalization contract

The earlier camera/raster convergence treated a rectified photograph as if it
were already artwork. A single full-frame brightness threshold could therefore
promote a broad sheet shadow, vignetting, or a dark machine edge even when the
local sheet was visibly blank. The non-grid raster route now converges one stage
later:

```text
corrected uint8 BGR photograph at a constant pixels/mm
  -> camera-specific low-frequency background normalization
  -> polarity-specific uint8 grayscale raster
  -> PixelVectorizationSource
  -> unchanged shared threshold, cleanup, 4× hierarchy, and native fitter
```

For an image of `W x H` pixels at `p` pixels/mm, the background-model scale is
`s = min(1, 1/p, 512/max(W,H))`. The model dimensions are
`max(1, round(Ws)) x max(1, round(Hs))`, so the expensive low-pass model is at
most approximately 1 pixel/mm and 512 pixels on its longest axis. Grayscale is
converted deliberately to `float32` and reduced with `INTER_AREA`.

One deterministic flat-field guard prevents that finite physical envelope from
turning a large, already-clean solid into a ring. It is deliberately narrower
than general segmentation. The eight most populated four-level-wide bins of the
full-resolution uint8 histogram must cover at least 99.5% of the frame. In the bounded model, a
2 mm outer band has robust median `b`; at least 99.5% of that band must lie within
three grayscale levels of `b`, and that same band around `b` must cover at least
50% of the full model so a machine-colored border cannot impersonate the sheet.
Finally, for `d = abs(I_model - b)`, let
`intermediate` count `3 < d < 32` and `far` count `d >= 32`. The guard requires
`far / (far + intermediate) >= 0.80`, with the ratio defined as one when both
counts are zero. This rejects gradual low-frequency variation even when it has
been quantized into a small palette. When all three tests pass, `B` is the
constant `float32` border level `b`; an interior clean solid can then be larger
than the local envelope without being absorbed. This branch remains one
polarity-neutral background estimate and does not inspect or repair geometry.
The bounded gates accept low-noise flat fields but deliberately fall back for
ordinary photographic entropy or gradual tone ramps. Image-only processing
cannot distinguish every deliberately posterized shadow from flat artwork; a
frame that does not meet every gate uses the rank envelope rather than guessing.

All other frames use the physical rank-envelope model. At each model-axis
pitch, a nominal 35 mm physical diameter becomes the next odd elliptical-kernel
extent, bounded to 35 model pixels. Let `O` and `C` be `BORDER_REFLECT_101`
grayscale opening and closing by that kernel. Each is Gaussian-smoothed at
4 mm sigma on each physical axis, also bounded to 4 model pixels, and returned
to full resolution with `INTER_LINEAR` as `B_L` and `B_D`. At the normal
4 pixels/mm corrected pitch, a 760 x 480 frame therefore uses a 190 x 120,
1-pixel/mm model, a 35 x 35 centered ellipse, and a 4-pixel (4 mm) finishing
sigma.

Let `I` be the full-resolution `float32` grayscale image. The one-sided
distances are `d_D = B_D - I` for dark features and `d_L = I - B_L` for light
features. Only the larger distance wins at each pixel; a tie produces neither
polarity. Subtracting the common three-level noise floor after that winner gate
produces `D` and `L`. This retains the symmetric polarity decision without
using the old midpoint as amplitude: the midpoint could imprint half of a
foreground feature into its own background and let darker surface variation
erase adjacent glyph pixels. The nearest-rank 99.5th percentile of
`max(D, L)` defines the one shared response scale `R = clamp(q, 32, 64)`,
preventing a few extremes from setting gain while also bounding noise
amplification. The normalizer exposes each as an artwork-style raster
`A(X) = uint8(rint(255R / (R + X)))`: blank and opposite-polarity pixels are
white, `X = R` maps to 128, and stronger selected responses approach black
monotonically without the old clipped-black endpoint. Thus the normalized
manual threshold 128 has the concrete meaning "at least the robust response
scale," and level differences supplied by photographic or antialiased input
remain available to 4× reconstruction. A truly two-tone source necessarily
remains two-tone under any pointwise transfer; the unchanged vectorizer still
owns its interpolation and topology behavior. The light adapter inverts `A(L)`
and uses the shared vectorizer's established `invert=True` contract, so its
threshold and polarity behavior remains algebraically identical to ordinary
light artwork.

The source-neutral imported-raster automatic mode retains OpenCV Otsu. Camera
Auto uses that stabilized value as its baseline but evaluates a maximum of 12
source-resolution values before native fitting: Otsu, Triangle, interpolation
toward the Otsu foreground/background class medians, and image-derived thresholds
for 1%, 3%, 8%, 16%, and 30% foreground occupancy. Each mask receives the cheap
`22T + 18C + 14N + 14F + 14B + 12R + 6W - D` score documented in
`OBJECT_TRACE.md`. Credibility bounds foreground, border occupancy, coherent area,
and significant components. A non-Otsu result must clear a two-point departure
margin that increases for more than two added components and worsened border
occupancy. The selected byte alone is passed into the existing production mask
and native fitter; candidate scoring never performs native fitting. No physical
capture threshold is stored in code or configuration.

The Otsu baseline accounts for OpenCV choosing the lowest member of an equally
optimal plateau. Only when the chosen threshold has fewer than two levels of
low-class interpolation headroom, and unused grayscale levels exist before the
nearest high-class value, does it advance by at most two levels within that empty
gap. Normal polarity measures headroom from the selected foreground minimum;
inverted polarity measures it from the low background maximum. Source-resolution
foreground classification is therefore identical; ordinary imported multi-level
Otsu, manual thresholds, and polarity semantics are unchanged. The 4× stage retains bicubic edge placement only in the
one-source-pixel transition band. A cleaned source pixel with a homogeneous 3×3
neighborhood is nearest-neighbor locked to that foreground or background
classification, preventing cubic overshoot from inventing positive-area
topology away from a real source boundary. The bounded plateau nudge remains
useful for two-tone endpoints and the transition band.

Opening and closing operate only on the bounded temporary background model;
neither is applied to the normalized raster or the production mask. The 35 mm
nominal diameter is larger than the expected 3–10 mm stencil strokes and the
dense 21.5 mm label thickness, while the flat-field guard removes a finite-size
cutoff for qualifying clean interiors. The 4 mm final blur makes both one-sided
estimates smooth while following broad illumination. Their midpoint and
`I - midpoint` remain immutable diagnostic context only. The adapter itself still performs
no threshold, output-mask closing, output-mask opening, gap repair, stroke
growth, hole filling, classification, or geometry inference. Deterministic
clean-raster coverage verifies exact Otsu geometry for qualifying clean inputs,
including dark and light 40 x 40 mm interiors; a variable-tone rank-envelope
fixture verifies dark and light long glyphs remain solid at manual threshold 128
despite polarity-specific darker/lighter internal surface marks.

`CameraRasterNormalizationResult` owns defensive, immutable-byte-backed,
C-contiguous read-only arrays for corrected BGR (`uint8`), grayscale (`uint8`),
background and signed residual (`float32`), and both normalized rasters
(`uint8`). Its frozen diagnostics record the versioned content key,
physical/image/model dimensions, effective model pitch, envelope diameter and
odd kernel dimensions, smoothing sigma, noise floor, percentile, observed
robust level, reciprocal scale, selected background/response-model kinds, and flat-field
palette/border/separation coverage. It is temporary analysis data with no project,
planning, G-code, or laser authority and never fabricates
`RasterAssetIdentity`.

Opt-in non-persistent timing keeps capture and rectification at the desktop
boundary, records `grayscale_preparation`, `background_estimation`,
`normalization`, and `camera_normalization_total` in the camera adapter, and
retains the shared vectorizer's mask, component-cleanup, 4× preparation,
contour-extraction, native-fitting, and validation stages. Auto records each
raster attempt separately plus one normalization key and a background-estimate
count of one. Timing is diagnostic only; it neither chooses an algorithm nor
relaxes any validator.

This boundary applies only to non-grid Contrast and Auto's dark/light raster
attempts. Explicit **By color**, Auto's conditional Color strategy, and all
**Use grid** production masks retain their chromatic or specialized repeated-
object implementations. Deterministic synthetic gradient/shadow, polarity,
gap/hole, clean-raster parity, immutability, and timing coverage exists. A
2026-08-30 operator-reported Coleman run produced successful manual and Auto
native geometry, but did not record the controller, firmware, configuration, or
measured placement needed for formal physical acceptance; Straighten itself
remains physically untested.

All vision accuracy depends on current lens calibration, bed mapping, camera
pose, material height, focus, lighting, and resolution.

## Authoring and toolpath flows

### Browser pipeline

```text
SVG text
  -> geometry.svg.parse_svg()
  -> DesignPlacement
  -> placed polylines
  -> work-area validation
  -> gcode.generator.generate_vector_gcode()
```

This is a single-design workflow. Placement state lives in browser memory and
generated files are written under the configured application data directory.

### Desktop pipeline

```text
native shapes / imported SVG / traced outlines / native cubic paths
  -> SceneObject instances
  -> ProjectDocument operation layers
  -> undoable CommandStack changes
  -> project.job_preflight.build_job_preflight_report()
  -> immutable structured findings (blockers stop before exact generation)
  -> project.toolpath.generate_project_gcode()
  -> immutable canonical program bytes: primary G-code + controller-ignored
     E3 metadata + strict non-comment E3AIRASSIST mapping/schedule instructions
  -> gcode.job_plan.build_job_plan()
  -> immutable JobPlan used by the dedicated desktop Preview
  -> window-modal exact review and distinct START JOB signal
  -> unchanged guarded main-window run path
  -> the same finalized bytes are submitted to the guarded execution path;
     E3AIRASSIST instructions are validated/intercepted before primary streaming
```

#### Desktop presentation topology (`v7`)

`E3MainWindow` keeps `WorkspaceFrame` as the central widget and uses one
full-height right `InspectorTabs` dock for Cuts/Layers, Camera, Objects, Shape,
Templates, Trace, Machine, and Material Recipes. Machine and material pages
reuse their existing panels; moving them does not move state or authority out
of `AppContext`, `DesktopController`, or `MachineService`. The former lower
raw-G-code and Laser/job docks do not exist. The optional Console remains a
separate bottom dock that is hidden by default, so it reserves no normal
workspace height.

`JobProgressWidget` projects the existing preparation and controller-job status
into the main status bar. It keeps prepared maximum power distinct from live
execution percentage and finishing phases. Templates and Trace each emit into
the same main-window Generate `QAction` used by the Job toolbar; they do not own
another planning path. Finalized G-code remains in the prepared job for exact
Preview, explicit export, and guarded submission, but it is not mirrored into a
persistent main-window text pane.

The status bar measures its live text at layout time. It always reserves room
for a compact preparation/execution label, then admits runtime, zoom, and
editing/cursor/selection readouts only when they fit. Hidden runtime detail is
retained on the status-bar tooltip; complete preparation, prepared-power, and
controller summaries remain on the progress tooltip. `QStatusBar.messageChanged`
drives the same layout policy for temporary notices: progress retains its
readable minimum, editing details are suppressed, runtime and zoom remain only
when the notice also fits, and the normal responsive widgets return when the
notice clears.

`RuntimeSafetyStrip` owns only the primary presentation and request signals for
Connect/Reconnect, Disconnect, session-bound Pause / Resume, and software
STOP. `DesktopController` receives those requests and retains the existing
`MachineService` boundary. STOP stays enabled during ordinary background work.
On compact windows the non-hideable strip moves to its own toolbar row, and when
its allocated width falls below 1100 logical pixels it reflows into a status row
above a control row. This reflow changes no connection, motion, arming,
authorization, STOP/`M5`, or execution rule.

The dedicated window-modal exact Preview remains the only visible **START JOB**
gate. Its signal dismisses Preview and enters the same guarded main-window run
path described below. Layout `v7` may reuse compatible older geometry and tab
choices, but it does not restore opaque `v6` dock state that describes the
removed bottom row.

`ObjectPanel` treats each row's color control as a request for its assigned
operation-layer ID. `LayerPanel` remains the single color-dialog owner, and its
`layerEdited` signal continues through `E3MainWindow._layer_edited()` and
`UpdateLayerCommand`. The normal history refresh therefore updates every object
on the shared layer, the workspace, Cuts/Layers controls, and the palette while
retaining prepared-job invalidation and undo/redo behavior.

The structured job-preflight boundary is Qt-neutral and advisory.
`PreflightSeverity` classifies findings as info, warning, or blocker;
`PreflightFinding` carries a stable dotted code, title, message, optional detail,
immutable structured context, immutable ordered resolution steps, and an
optional stable navigation target/label. It never carries a Qt callback or
arbitrary callable. `JobPreflightReport` carries the ordered findings, severity
counts, and derived `ready` / `has_blockers` state. The
builder receives only a detached project snapshot plus a detached
`JobPreflightContext`. It does not construct `SceneObject` values, flatten
geometry, decode pixels, generate G-code, call `MachineService`, or communicate
with a controller.

Preflight projects existing preparation rules into one reviewable report. It
checks project/machine work-area agreement; machine-coordinate versus
honeycomb-local frame, support signature, guarded polygon, and calibration-
profile identity; the read-only bed-calibration validity and honeycomb-support
CURRENT state required for local output; layer/object/output eligibility and
operation-setting validity; configured machine work/travel feed ceilings; and
bounded raster headers and aggregate encoded/decoded/row/sample/command budgets.
Stale bed-calibration or support readiness blocks honeycomb-local generation.
Structured camera, lens, bed-map, profile-binding, physical-span, and support
reason codes select context-specific recovery without parsing display text.
Only provably exact local bounds for unrounded rectangles and valid two-point
lines are eligible for structured bounds blockers. Rounded rectangles, ellipses,
images, paths, and other complex geometry bounds remain explicitly deferred
with vector flattening, fill and raster construction, laser-spot correction,
raster payload identity/decode, motion placement, final stream limits, and
G-code validation. Stable finding codes are the programmatic contract; display
text can improve without changing those identifiers. The existing strict
`generate_project_gcode()` planner may therefore still reject a report that has
no blockers, and its result is the only geometry/program source for exact
Preview. `MachineService` preflight and the guarded start path remain the only
execution authority.

Desktop Generate extends the existing asynchronous owner chain rather than
adding a synchronous UI pass:

```text
GUI captures detached configuration/coordinate facts
  -> owned worker clones the current ProjectDocument
  -> worker builds JobPreflightReport
  -> blockers: release owner and show non-modal structured report
  -> ready/warnings: same request and cancellation token enter exact planning
  -> bounded GUI rendering opens exact Preview with the report embedded
```

Project revision, STOP, replacement, application close, feed-ceiling changes,
and coordinate/calibration/support authority changes invalidate the detached
request under the same token and stale-result checks used by exact generation.
CPU-heavy Trace, native fitting, raster conversion, and planning loops poll that
cancellation authority; a result canceled before START cannot later acquire
execution authority.
No worker creates or mutates Qt objects. Blocking review is modeless so it does
not hold preparation ownership or hide software STOP. The desktop alone maps
stable navigation IDs
through a fixed allowlist, dismisses the report, and opens the exact Setup tab
or Machine Manager field. That route performs no Home/park, capture, motion,
calibration write, arming, or laser action; navigation-only Machine Setup opens
also suppress automatic pending lens-evidence indexing until the operator
explicitly chooses an evidence action. Navigation is not completion.
The exact generated-job Preview remains the window-modal execution review gate.

The staged-planning contract is:

```text
SceneRevision
  -> NormalizedGeometryArtifact
  -> OperationArtifact
  -> PlacedGeometryArtifact
  -> ControllerGeometryArtifact
  -> EncodedProgramArtifact
  -> immutable JobPlan
```

Every artifact declares its coordinate domain, stage version, bounds, warnings,
statistics, and provenance. The first increment moved the existing layer/raster
working records into `laser_aligner/planning/model.py`. LINE-layer object
geometry now crosses `NormalizedGeometryArtifact`, `OperationArtifact`,
`PlacedGeometryArtifact`, and `ControllerGeometryArtifact`, and the exact
finalized program text crosses `EncodedProgramArtifact` before the immutable
`JobPlan` is built. Placement and laser-spot correction still use the existing
`_place_paths()` and `_controller_paths()` implementations unchanged. The
encoded artifact does not rewrite G-code; it records program statistics, the
current encoder provenance, the staged LINE controller-artifact identities, and
the count of non-LINE layers that still use the legacy internal path.
`project.toolpath.generate_project_gcode()` remains the compatibility entry
point and orchestrator. `SceneRevision.source_digest` is a canonical SHA-256
fingerprint of persisted planning source content; project ID, timestamps, and
the monotonic revision counter remain separate identity and bookkeeping fields.
The normalized-geometry stage is version 2. Native path anchors and controls are
first transformed into physical project millimetres and then flattened exactly
once with the deterministic native-path algorithm at
`NATIVE_PATH_FLATTEN_TOLERANCE_MM = 0.025`. The tolerance and algorithm version
participate in the normalized dependency identity, while
`polyline_sequence_digest()` remains at the downstream flattened boundary.
LINE geometry artifacts also carry a deterministic `dependency_digest`
separate from their run-oriented `artifact_id`. The normalized digest covers the
ordered source geometry consumed by that layer, the operation digest adds layer
settings, the placed digest covers effective geometry plus the exact coordinate
frame, and the controller digest covers placed geometry plus laser spot offset.
A revision-only change can therefore produce a new artifact ID while retaining
the same dependency digest. The first reuse boundary is now opt-in normalized
LINE geometry through a caller-owned `PlanningCache`. The cache is bounded,
memory-only, keyed by the normalized dependency digest, and stores copied
geometry payloads rather than artifact metadata. `E3MainWindow` owns one
session-long cache and passes that exact object into each background project
planning snapshot, so normal generate/edit/regenerate cycles can reuse unchanged
normalized geometry. The cache is lock-protected because planning executes off
the GUI thread. Placement is the second reuse boundary: identical effective LINE
geometry plus the same coordinate frame reuses the copied machine-beam paths,
while the normal placed-path safety validation still runs afterward on every
planning request. Controller geometry is the third reuse boundary: identical
placed geometry plus the same laser spot offset reuses copied controller-space
paths, while controller-path bounds or guarded-polygon validation still runs
afterward on every request. Speed or power changes therefore keep normalized,
placed, and controller geometry reusable; geometry, coordinate-frame, or spot-
offset changes invalidate only the applicable dependency keys. Every hit still
constructs fresh artifact metadata for the current project revision. Cached
paths are copied on store and retrieval so downstream path mutation cannot
contaminate later runs. There is no module-global cache, disk persistence,
operation reuse, raster/fill cache, or encoded-program cache yet.
`EncodedProgramArtifact` is intentionally not assigned a cache dependency
because the final stream still contains volatile generation-time text and
whole-job dependencies.

Dense generation now separates encoding from exact indexing so temporary raster
geometry is released before allocating PlannedMove records. Raster spans retain
the same per-span matrix arithmetic but are dispatched in row batches; rectangle
and convex-polygon checks still inspect all points. Vector containment first
filters bounding boxes in arrays, then applies the original even/odd test to
candidates. Exact preview recognizes only a full-match, bounded-decimal G0/G1
XYF[ S] grammar; unfamiliar syntax retains the general parser. Immutable move
metadata and timing constants are reused within their original modal scope.
PlannedMove uses immutable named-tuple storage; named-field serialization uses
`_asdict()` and retains the golden preview schema. Recurring canonical numeric
words reuse parsed values within a bounded cache, independently of modal state.
Unchanged raster spans can be shared read-only through placement and zero spot
offsets; transformed coordinates remain independent. Raster run clipping and
serialized-coordinate collection use arrays without per-point tuple lists.
The desktop snapshots material-surface metadata with its request and supplies it
to the generator before encoding is finalized and indexed, avoiding a second
full plan after provenance insertion. Surface/capture/context checks remain live.
See [generation performance](TOOLPATH_PERFORMANCE.md) for measurement boundaries.

Cache performance is measured explicitly rather than inferred from hit counts.
`scripts/benchmark_planning_cache.py` compares uncached generation, cold-cache
generation, warm identical regeneration, speed-only and power-only edits,
spot-offset invalidation, and one-layer geometry invalidation. It reports local
median/min/max wall time plus normalized/placed/controller hit-miss deltas and
verifies the expected dependency pattern without enforcing a timing threshold in
CI. Performance claims should be recorded from an actual benchmark run rather
than from unit-test duration.

`parse_svg()` retains source user-space polylines and records the exact mapping
from that coordinate system to physical millimetres. Absolute root dimensions
use CSS physical-unit conversions (`96 px = 1 in`); `viewBox` and
`preserveAspectRatio` establish the viewport transform, while a viewBox-only
document treats its user units as CSS pixels. The desktop applies this mapping
before its SVG-Y to machine-Y inversion, then centers the resulting physical
bounds at the requested project placement. Group transforms therefore affect
shape geometry before physical sizing without changing the placement center.

Desktop SVG import is fail-closed. Selector-based CSS, clip paths, masks,
markers, dashed strokes, and geometry-changing CSS are rejected by the parser.
Any remaining lossy warning, such as ignored text or embedded raster content,
also stops desktop import before `SceneObject` creation. Operators must convert
that content to explicit vector paths in the source editor. Its bounded scan
uses the same capped parser to produce detached `SvgGeometry` facts without
constructing a `SceneObject`; the strict loader reparses the approved bytes and
remains authoritative for geometry.

SVG, raster-image, LightBurn, and foreign-G-code desktop imports share the
pre-import review boundary:

```text
selected foreign file
  -> bounded format-specific scan_*_file()
  -> immutable ImportScanManifest + exact source-byte SHA-256
  -> bounded window-modal ImportReviewDialog and explicit non-blocked approval
  -> exact-byte verification + existing authoritative strict parse/probe
  -> native E3 conversion and existing undoable commit path
```

The review presents every manifest category, including discovered layers or
reconstructed operations and explicit errors/unsupported features. Its Qt
projection preserves manifest order while showing at most 200 layer/operation
rows and 200 entries per repeated text section, with an exact omitted count;
the immutable manifest remains complete. A blocked manifest cannot be accepted.
Cancel occurs before the selection tool, project document, command stack,
active layer, or selection is changed. The manifest is advisory rather than a
geometry source: the existing strict parser/probe paths remain authoritative
and can still reject details not fully established by the scan. They verify the
bytes they consume have the reviewed SHA-256, so changed content cannot be
imported under stale approval. SVG retains its one-object undo command;
LightBurn and G-code retain one atomic import transaction; raster retains its
existing object command and, when needed, preceding raster-layer command.

#### Imported raster vectorization

Raster vectorization is a second, explicit authoring step and does not replace
the raster importer. The Objects panel exposes **Trace image to vectors…** only
for exactly one selected `ObjectKind.IMAGE`. The workflow is identity-bound from
the pixels already approved and displayed through project mutation:

```text
selected IMAGE + workspace payload identity
  -> read_raster_asset_payload(expected_source_sha256=displayed SHA-256)
  -> window-modal RasterVectorizationDialog
  -> coalesced quick worker: decoded original + mask + preview-only raw outline
  -> coalesced exact worker: native line/cubic fit + authoritative validation
  -> replace quick overlay with the verified native-path flattening
  -> strict exact-source SHA-256 recheck after approval
  -> one FunctionalCommand for layer + PATH + source replace/visibility choice
```

`PixelVectorizationSource` is the immutable decoded-pixel contract beneath asset
provenance. It owns RGBA, grayscale, white-composited grayscale, alpha, an
optional source-neutral eligibility mask, and a content-derived pixel key. With
eligibility, excluded pixels do not enter Otsu and can never become foreground;
the nearest-neighbor 4× eligibility gate is applied again after component-hole
reconstruction, so interpolation cannot resurrect an excluded pixel.
`RasterVectorizationSource` wraps those same pixels
with a legitimate `RasterAssetIdentity`; only that wrapper performs exact
encoded-byte, path, format, size, and SHA-256 verification. Camera Trace's
normalized dark/light rasters enter through the source-neutral contract; the
corrected photograph and its background model remain in the separate temporary
camera-normalization result, and neither layer synthesizes an asset identity.
`PixelVectorizationResult` likewise owns shared mask, contour, native path,
hierarchy, error, bounded hole-cleanup aggregates, and preview data, while
`RasterVectorizationResult` adds imported-asset provenance and preserves
existing project metadata.

`RasterVectorizationOptions` is a frozen validated value. Automatic detection
uses Otsu thresholding over the white-composited image and applies alpha as an
independent mask gate; manual mode uses the selected 0–255 threshold; alpha mode
is available only when decoded opacity contains spatially useful variation.
When eligibility is absent—as it is for ordinary imported rasters—the histogram,
source key, mask, hierarchy, and geometry retain their prior behavior exactly.
For camera Contrast, that image is the selected normalized response. Manual uses
the operator's byte. Camera Auto uses the bounded selector above and then passes
its exact winning byte through the same manual-threshold mask semantics, so the
production mask measures local contrast rather than absolute exposure while
ordinary imported Auto remains Otsu-compatible.
Inversion changes foreground polarity. Connected-component cleanup interprets
minimum foreground feature area and optional minimum/maximum enclosed-hole area
in square millimetres from the selected image's displayed size. An omitted
minimum-hole option inherits minimum feature area, and an omitted maximum is
unbounded; therefore existing imported-raster callers preserve their former
small-island/pinhole cleanup and do not begin filling large legitimate holes.
Explicit callers can preserve only holes within inclusive physical bounds.
Background connected to the image border is never filled by the maximum-hole
rule; background connected to source-neutral ineligible pixels is equally
protected and excluded from cleanup counts. Preview requests use a
160 ms debounce by default. Quick and exact work each retain at most one running
request plus the latest pending options, so slider input cannot build an
unbounded task queue. A newer request immediately makes the prior result
ineligible for creation; stale quick or exact completion cannot replace it. The
quick stage decodes the source once, builds the production 4× mask and raw
contour tree, and derives a bounded display-only approximation. The exact stage
reuses that immutable preparation for identical settings, but ignores the quick
geometry and performs the complete native fit and validation itself. The overlay
is a cached Qt vector path drawn over the exact source image. Its
magenta, cyan, yellow, white, or black preset and 0–100% opacity are display-only
state: changing them repaints locally without changing options, metadata,
geometry, project layers, or output authority. The dialog and portable
vectorizer do not call `DesktopController`, `MachineService`,
camera, planning, G-code, or execution paths.

`geometry.foreground` owns source-neutral binary connected-component cleanup,
bounded full-hierarchy `RETR_TREE` and exterior-only `RETR_EXTERNAL` extraction,
deterministic outer-tree decomposition, and
even-odd tree rendering. It also owns conservative post-extraction pruning of
non-geometric contour nodes. `project.raster_vectorize` locks homogeneous
cleaned-mask 3×3 interiors to their source classification before contour
extraction, while retaining bicubic localization in the transition band. This
prevents a reproduced all-foreground threshold plateau from ringing into a
positive-area child hole and applies symmetrically to homogeneous background.
Real holes, gaps, component/hole cleanup, and source boundaries retain their
explicit cleaned classification. Bicubic reconstruction can still overshoot
near a retained edge and create an isolated threshold pixel; OpenCV then reports
a one- or two-point,
zero-area contour even though base-resolution component cleanup already ran. Pruning
removes only contours with fewer than three distinct trace points or zero
trace-pixel polygon area. It retains every positive-area contour, rebuilds the
complete `next`/`previous`/`first_child`/`parent` array in original sibling order,
and rejects a complete root when a degenerate ancestor has a non-degenerate
descendant instead of changing even-odd depth by reparenting. Quick Preview and
exact vectorization consume the same repaired tree, so imported images, manual
camera Contrast, and Auto raster attempts receive identical behavior and
diagnostics. The imported dialog and camera Trace UI remain separate consumers
of the same portable result.

The one authoritative fitter remains in `project.raster_vectorize`:
hard-corner and rotation-independent straight-run classification, persistent
line decisions, constrained cubics, bounded Newton reparameterization/centering,
continuous error proof, frame/extrema checks, self/adjacent-arc validation,
compound clearance, and outer/hole hierarchy are identical for imported and
camera pixels because both now enter the complete pixel pipeline.
`project.native_contour_fit` remains the source-neutral adapter for specialized
Color and grid detector masks that already exist as ordered physical contour
trees; Auto's conditional Color attempt uses that adapter, while Auto's raster
attempts use two `PixelVectorizationSource` values derived from one immutable
camera-normalization result. The adapter does not reconstruct non-grid raster
geometry.

After the ordinary constrained line/cubic fit and adjacent merging, that same
source-neutral fitter runs one conservative geometric primitive-recovery stage.
It evaluates compatible baseline spans against the ordered source-edge evidence
already supplied to the fitter; it does not rotate or deskew the raster and does
not change normalization, thresholding, mask reconstruction, source-edge
localization, smoothing, corner classification, or hierarchy. Candidate lines
use robust total least squares at their observed angle. Candidate circular arcs
use one conceptual center, radius, direction, and sweep, then encode the accepted
arc as bounded canonical cubic Bézier spans. It performs no OCR, glyph, logo, or
template recognition. Source-pixel normal pitch and the
existing fitting tolerance jointly bound maximum and RMS residual, endpoint
movement, and join adjustment, so a wide tolerance cannot silently promote
resolved curvature or freeform detail.

Hard-corner classifications anchor the initial partitions. A bounded circular
hypothesis may bridge adjacent partitions only when an isolated defect is
identified and every removed corner lies within four source pixels of its
rejected samples. Substantial proven straight runs remain boundaries. Defects
are capped at the existing native tolerance and 1.5 source-normal pixels; each
run is at most four source-tangent pixels and 5% of angular support, with at
most eight runs and 8% total unsupported support. Independent supported halves
must agree on the circle. Closed-circle fitting has no artificial anchored
endpoint at the contour storage seam. Up to 64 bridge hypotheses share the
existing 256-hypothesis ceiling; broad and local candidates share that budget.

Retained joins may use a nearby model intersection only within both endpoint
allowances, and smooth joins still require tangent agreement. Each initial
source-index-exact partition tries a line, then a circle, then its original
fitted objects. A proposed union must not increase the replaced segment count,
and recovery never increases the complete contour's segment count. No parallel-edge, constant-width, rectangle, or
symmetry constraint is applied. The resulting native sequence must still pass the
existing frame, continuous error, self/adjacent-arc, compound-clearance,
even-odd, and rasterized-hierarchy validators. A rejected hypothesis, unsafe
join, budget exhaustion, or failed composition leaves the corresponding
baseline fitted pieces unchanged. If authoritative compound or rasterized
topology rejects a contour set containing accepted primitives, the complete
source-identical fit is rerun once with recovery disabled; topology complexity
errors remain fatal. Recovery therefore changes neither the native
path format nor downstream consumers:
conceptual arcs remain ordinary `PathCubicSegment` values in
`NativePathGeometry` version 1, and preview flattening, planning, G0/G1 output,
and post-Create Straighten continue to consume ordinary line/cubic geometry.

Recovery work is deterministic and bounded by the existing one-million raw
contour-point limit, at most 64 hard-corner partitions, at most 256 primitive
hypotheses per contour, six robust fitting iterations, at most 4,096 nearby
source samples in each smooth-boundary search direction, and at most 64
canonical cubics for one conceptual arc. Exceeding a primitive-local search or
representation bound rejects recovery; existing authoritative topology-work
limits are not weakened. `recover_primitives=False` is a non-persistent
development/test comparison seam, not a Trace-panel option.

Auto strategy failure and candidate failure are separate. A failed attempt is a
bounded diagnostic and does not stop later strategies. Raster Auto asks the
shared vectorizer for root-isolated results; Color Auto isolates fitting at the
same root-tree boundary. In Full detail, one root plus every hole and island
descendant is indivisible. In Outer silhouette, each externally extracted root
alone is indivisible and descendants are never presented to fitting. A rejected
compound tree is never split into fake objects. The raster forest first runs
each ordinary global validator. Only a
non-complexity global failure starts per-root diagnosis; complete surviving
trees are rebased and the unchanged global validator runs again. A cross-root
failure for which every tree passes alone and every complexity-limit failure
remain fatal to the strategy. Valid independent roots may therefore remain
without weakening the frame/extrema, continuous fitting-error,
self/adjacent-arc, compound-clearance, even-odd, or rasterized-hierarchy
authority.

Completed strategies are scored without rewarding raw candidate count. For
normalized terms `V` (valid-root ratio), `F` (useful foreground occupancy), `B`
(non-foreground border quality), `A` (useful retained physical area), `S`
(non-microscopic-root fraction), and `W` (in-frame fraction), the score is
`40V + 20F + 15B + 10A + 10S + 5W - P`. `P` is 35 when foreground and border
occupancy both reach 75%; a result at or above 95% foreground with at least 75%
border foreground is rejected outright. More exactly, with foreground fraction
`f`, minimum feature area `m`, and frame area `r`, the useful floor is
`u = min(0.08, max(0.002, 0.25m/r))`. `F` is `f/u` below `u`, `1` from `u`
through `0.60`, `(0.95-f)/0.35` between `0.60` and `0.95`, and `0` afterward.
`B = 1 - border_fraction`; `A = min(1, valid_area / max(4m, 0.01r))`;
`S = 1 - roots_below_4m / valid_roots`; and
`W = roots_inside_frame / valid_roots`. `V` is the valid-root count divided by
valid plus unusable roots. Any score below 70 is rejected. Exact-score ties have
stable priority: dark raster,
light raster, then Color. The selected result records compact attempt status,
reason, threshold/polarity or hue, occupancy, root counts, invalid counts, score,
and score terms; the operator sees only the selected-strategy summary.

`RasterVectorizationTiming` is opt-in development/test instrumentation and is
never attached to project data. It accumulates inclusive elapsed time and call
counts for image decode/preparation, threshold, mask generation, contour extraction,
corner classification, source-edge refinement, cubic fitting, Newton
reparameterization, continuous fit validation, adjacent merging, primitive
recovery, authoritative topology, preview flattening, and rasterized hierarchy
validation. Timing does not select algorithms or relax a budget. The five-million-step
continuous-validation limit remains authoritative;
profiling the Coleman stencil showed that proof was inexpensive compared with
Newton refinement, so it was not weakened or bypassed.

Contour extraction interpolates the immutable pixel source to a 4× internal mask
and maps contour samples into physical coordinates before fitting. Full detail
uses the existing `RETR_TREE` hierarchy. Outer silhouette uses `RETR_EXTERNAL`
before contour-count validation and fitting, creates a flat root hierarchy, and
never enumerates or fits ignored internal topology. In both cases the extracted
contour set remains the topology authority for the selected detail. For an
independent contour, the exact stage estimates a local normal
over 1.25 source pixels and samples the original composited grayscale and alpha
fields at 0.125-pixel intervals over ±1.25 source pixels. The foreground margin
uses the same manual/Otsu/alpha threshold and inversion semantics as mask
generation. A sample moves only when it has one strong foreground-to-background
crossing, sufficient endpoint margin, contrast and slope, bounded reverse
variation, and a displacement no larger than 0.6 source pixel. Sampling is
chunked to 8,192 contour points. Flat, noisy, multiple-crossing, out-of-frame,
and otherwise unsupported profiles stay at their threshold position. Contours
that participate in nesting are not refined. For imported assets those pixels
come from the verified bounded payload; for non-grid Camera Trace they are the
exact normalized-polarity pixels already used for thresholding, not a second
sample of the raw photograph. Threshold, mask, hierarchy, source-edge evidence,
and native fitting are otherwise the same computation.

Hard corners and their adjacent support samples, along with every persistent or
hard-anchor-promoted straight run, remain fixed. Corner and straight-run
classification for fitting is still performed against the original threshold
contour, so source localization cannot erase a corner or bend a known line. The
source-edge maximum displacement is included in the conservative deviation
envelope. Existing native frame, continuous-error, topology, clearance, and 4×
raster-hierarchy validation remains authoritative. The user-facing 0.10 mm
tolerance and fixed 0.08 mm internal fit budget are unchanged; there is no local
per-span tolerance rule.

Each closed contour is rotated to a coordinate-canonical start
before anchor selection, so OpenCV's arbitrary cyclic start index cannot change
the fit. Corner classification compares turns and straight-arm support across
multiple physical arc-length scales; isolated raster steps are not hard anchors,
while persistent stencil corners retain their exact samples. Before smoothing or
anchor selection, every contour also classifies generic persistent straight runs,
even when hard corners already exist. The evidence combines physical fit
tolerance, source-pixel pitch, oversampled contour pitch, full-run chord residual,
and directional change, so it is rotation-independent and does not mistake a
short pixel plateau on a curve for a source line. Nearby raster-step fragments
merge only when the complete combined run passes the same evidence. Run
boundaries become seam-independent anchors and are protected from smoothing.
Smooth anchors and recursive non-corner splits share tangent directions across
joins. A classified span becomes a native line only after the ordinary
continuous fit validation passes again; absent that positive classification, a
shallow arc remains cubic even if its endpoint chord alone falls within the fit
tolerance. Other spans use bounded cubic Béziers. Cubic candidates use a
positive, tangent-constrained handle solve followed by bounded Newton
reparameterization.
Before accepting a material cubic at its chord-length point correspondence, the
fitter also measures arc-length-weighted RMS error, signed normal bias, and the
fraction of error lying on one side of the curve. A maximum-error-compliant but
materially biased distribution is sent through up to three existing bounded
Newton reparameterizations. This centering gate does not lower the requested
tolerance, add raster stair-step anchors, or replace the continuous proof.
Every accepted line or cubic has a conservative continuous error proof: each
target edge and the corresponding restricted Bézier interval form a difference
cubic whose control hull bounds all between-sample deviation. A candidate with
a hidden lobe, a current-main exact cubic self-topology ambiguity, or excessive
error is split instead. Adjacent like-kind pieces may merge only after a fresh
solve, the same continuous proof, current frame constraints, and the current
adjacent-native-arc topology check all pass. Those fitted segments are stored as
the authoritative native subpath. Separate adaptive flattening supplies only
overlay, topology, diagnostics, and complexity estimates. Source-supported
straight runs therefore remain native lines while curved regions, rounded
corners, and adjoining transitions remain cubic segments. The
result reports raw contour points, fitted segments, preview-flattened points,
validated maximum/mean/RMS fit error, detected hard corners, recursive splits,
verified merges, longest smooth-span size, and maximum estimated deviation.
Compact primitive diagnostics additionally report baseline/final segment counts,
recovered line and circular-arc counts and lengths, canonical arc-cubic and
freeform-cubic counts, rejected hypotheses, maximum point residual, worst
accepted-primitive RMS residual after final endpoint/join reconstruction (each
reported as the worse of raw-contour and eligible source-edge evidence), maximum endpoint adjustment, and source-pixel
scale. The separate timing snapshot records recovery time. They are bounded fit
diagnostics, not persisted primitive semantics or physical-accuracy evidence.
That deviation includes accepted source-edge displacement, optional smoothing,
fitting error, and preview flattening; it is not a
physical-accuracy certification of the source image. Highly pixel-constrained
glyphs remain an accepted first-release quality limitation because
narrow counters and curved shoulders can still vary with raster phase and
threshold; those cases require a cleaner or higher-resolution source.

Digital boundary transitions are counted at source resolution before the 4×
workspace and again before full-point contour extraction, so a single connected
maze or jagged photographic mask cannot defer the raw-point rejection until
after an oversized contour allocation. Corner non-maximum suppression uses a
bounded circular exclusion window rather than pairwise corner comparisons.
After fitting, exact native cubic extrema are checked against the image-local
frame; an excursion is rejected rather than hidden by clipping only the preview.
Preview points are regenerated from that authoritative native path in physical
millimetres. Duplicate/zero-area contours are rejected. Bounded exact checks
reject cubic self-intersections and ambiguous adjacent native arcs; adaptive
flattening then requires more than the combined curve-error envelopes between
non-adjacent and inter-contour boundaries while verifying the extracted ancestry
in float64. E3 finally rasterizes the transient flattening at the capped 4×
resolution and compares the complete parent/child hierarchy signature with the
extracted tree.

The option, contour, and result records are frozen validated values. Result
validation checks immutable preview arrays, source identity, normalized contour
coordinates, hierarchy/count consistency, and the reported maximum deviation.

The created object is one schema-3 `NativePathGeometry` with `path_version: 1`,
explicit `fill_rule: "evenodd"`, and one closed native subpath for each retained
contour. Each subpath stores only line and cubic segments; an accepted conceptual
circular arc is represented by one or more canonical cubic segments rather than
introducing an arc segment or changing the path version. It is normalized to
the image-local frame and the source image `Transform` is copied, preserving
displayed width/height, center, rotation, and horizontal/vertical mirrors.
Parent/depth/hole provenance is retained in metadata. Outer contours and holes
remain separate closed subpaths in one PATH; downstream containment planning is
winding-independent and schedules nested contours deepest-first. Preview and
topology polylines are ephemeral analysis data and are never persisted beside
the native path.

The portable vectorizer rejects work above these production limits and returns
guidance to increase minimum feature size or native fitting tolerance, adjust
threshold, or use cleaner artwork:

- 67,108,864 pixels in the 4× internal contour workspace;
- 4,096 retained connected foreground components;
- 8,192 extracted contours;
- 1,000,000 total extracted raw contour points before simplification;
- 100,000 fitted line/cubic segments;
- 5,000,000 bounded continuous fit-validation steps; and
- 250,000 preview/topology flattened points.

The native path model independently caps one object at 8,192 subpaths and
100,000 segments, a project at 250,000 native segments, one flattening result
at 250,000 points, recursion at 18 subdivisions, JSON nesting at eight levels,
and coordinate magnitude at 1,000,000. Limit failures reject deterministically
and recommend simplifying the source artwork.

Replace removes the IMAGE and adds the PATH in the same undo command. Keep adds
the PATH after the IMAGE so it is visually above the unchanged source, and can
hide the source in that command. The new PATH is selected and its layer becomes
active. The active layer is reused only when it is visible `LayerMode.LINE`, 0% power, and
output-disabled; otherwise the transaction creates a visible
`<image name> trace` layer with exactly those non-output settings. This is an
ordinary editable Line layer whose swatch uses the existing layer color picker;
preview-overlay color remains independent. Vectorization
does not generate or authorize a program, enable output, connect to hardware,
Home, move, arm, or start a job. Subsequent output still enters ordinary
Generate, exact Preview, preflight, and guarded execution.

`JobPlan` models the final stream rather than a second approximation of the
project geometry. It records motion order, elapsed time, feed, controller power,
layer/pass/source context, and the physical laser-spot coordinates recovered
from the generated offset comment. Preview-only choices such as travel
visibility, playback speed, color inversion, and power shading never mutate the
program. Project revision changes invalidate both the program and its Preview.
Start Here replacement programs carry the configured photography pose in job
metadata, so their rebuilt plan includes the actual laser-off approach from the
controller's Home/park position to the reviewed move boundary.

Desktop table headers use one `configure_resizable_columns` policy: one-time
readable widths, Interactive resize mode for every column, no stretched last
column, and native horizontal scrolling/divider double-click sizing. Data
refreshes do not reset the operator's widths. The lifetime is the view itself;
this does not add a project field or a separate settings persistence domain.
Preview starts near a 48/52 canvas/details split and orders names, speed, and
power before less common technical fields. Small summaries do not reserve
large empty table areas, while long tables scroll.

`PercentageSpeedSpinBox` presents relative speed while its Python `value()` and
`setValue()` boundary retains canonical mm/min. Work controls use the running
machine's maximum work feed and Jog uses its maximum travel feed. The configured
ceilings remain physical engineering inputs. Exact loaded feeds survive rounded
display text, focus changes, and reference changes, including pre-existing
over-limit values, which are shown honestly rather than silently reduced.
Relative editing requires an explicit finite positive reference; all normal
machine preflight and feed-limit checks remain authoritative. Project/material
persistence and generated programs contain physical feeds, never percentages.

The Preview is a window-modal UI gate, not a machine-authority layer. Its
**START JOB** signal closes the dialog synchronously so STOP is available, then
calls the existing guarded main-window run path. Main-window controls can reopen
Preview but cannot submit a job directly. Start Here remains a non-executing
replacement operation and the replacement enters the same exact-preview gate.

The desktop supports line, fill, and raster operation layers. Fill and binary
vector raster convert closed silhouettes into angled scanlines. Raster angles
are measured from machine X, while fill angles retain the active project frame.
A honeycomb-local raster subtracts the support rotation during local planning;
the later rigid placement restores the requested machine direction. At 0° each
sweep holds machine Y constant even when the support or artwork is rotated.
Imported images are alpha-composited onto white, sampled on that exact
physical-pitch lattice, area-prefiltered when the lattice minifies the source,
and converted with deterministic 8x8 ordered grayscale dithering. The source
top edge follows the same positive-project-Y, mirror, and rotation transform
shown by the canvas. This changes raster sampling orientation, not artwork
placement. Existing numeric raster angles acquire this machine-relative meaning
when a job is regenerated; project serialization and already prepared immutable
programs are unchanged. The browser single-SVG pipeline is unaffected.
One shared PNG/JPEG/BMP contract bounds encoded bytes, dimensions, bit depth,
channels, and conservative decoded bytes before decode; TIFF is rejected. The
pre-import scan uses that encoded-payload/metadata contract without decoding
pixels or constructing a project object, then reports pixel and display-sizing
facts through the shared manifest. `read_raster_asset_payload` returns metadata,
SHA-256 identity, and the exact bounded stable encoded bytes from one read, and
can require the reviewed digest before desktop import proceeds. Qt workspace
pixels and toolpath identity therefore cannot come from different file
versions. Workspace items retain that
displayed identity across unrelated project refreshes and share their decoded
memory budget across current project sources. Project jobs carry exact raster
identities for later authority checks and must match the canvas identities before
desktop acceptance.
Aggregate row, sample, vector-edge, span, and stream-command work is also capped
before or during planning. Missing,
undecodable, empty, over-resolution, or over-budget assets are rejected. Raster
rows retain serpentine source order instead of entering the nearest-path
planner. Each row traverses its complete image or silhouette span; lead-in,
white gaps, and lead-out remain laser-off at the engraving feed. Both desired
motion and spot-corrected controller motion are bounds checked. Image bounds
also participate in zero-power framing, including rotation and mixed vector projects.
Vector nearest-path planning falls back to recorded source order above 512
paths rather than entering an unbounded quadratic search. Closed vector paths
are grouped by geometric containment independently of winding. Participating
contours run deepest-first and complete all layer passes per contour before a
parent begins; unrelated paths retain pass-major source/nearest scheduling.
Text-to-path, selectable dither algorithms, and calibrated grayscale power
curves remain unsupported and must never be silently dropped.

Native cubic authorization is checked before output in every relevant
coordinate domain. Rectangular authorities use exact cubic derivative extrema.
The arbitrary guarded convex polygon uses recursive de Casteljau subdivision
and the Bézier convex-hull property, with the flattening error envelope included
in the proof. Local project geometry, honeycomb-placed beam geometry, and
spot-corrected controller geometry are checked independently; the ordinary
flattened-path, final G-code, and `MachineService` checks still run and cannot
be bypassed by planning-cache reuse.

For a selected rectangle, the Transform inspector edits width, height, and the
absolute corner radius. `UpdateObjectShapeCommand` validates and applies the
transform and geometry together, so a resize that constrains the radius remains
one undoable document revision. The radius cannot exceed half the smaller
dimension.

Reusable label-sheet geometry follows a separate portable flow:

```text
RectangleGridSpec                         visible output SceneObjects
  | validate <= 500 cells                    | clone project geometry
  | derive pitch and centered cells          | normalize combined bounds
  | store editable authoring metadata        |
  +----------------------+-------------------+
                         v
             normalized cut objects and features
                         |
                         v
             versioned .e3template library item
                         |
                         v
             resilient catalog and file diagnostics
                         |
                         v
       manual selection or ranking on one frozen frame
                         |
                         v
            reviewed rigid center and rotation
                         |
                         v
       one AddObjectsCommand into the active project layer
```

Templates preserve cut geometry and relative spacing but do not preserve a
project's operation-layer settings. The target project's active layer owns the
created objects and its speed, power, and pass settings. The optional
`marker_id` field is reserved metadata; no marker detector consumes it yet.
Independent closed outer contours inside one imported SVG path become separate
matching features; contained hole contours do not. The UI excludes malformed
or duplicate-ID library entries without hiding unrelated valid templates.

`RectangleGridSpec` is Qt-independent. It stores edge gaps as the canonical
spacing and derives center pitch and footprint. The desktop designer may accept
either edge gap or center pitch, but converts to one unambiguous portable recipe.
Grid authoring metadata is optional: templates built from a project retain
arbitrary cut geometry and are not inferred or relabeled as editable grids.
Editing a grid uses exact-ID atomic replacement so a renamed template cannot
leave a second file with the same persistent ID.

Template matching features contain center, dimensions, and orientation, not
rounded-corner radius. Templates that differ only in radius cannot be separated
by geometry ranking and require explicit user selection and overlay review.
See [CUT_TEMPLATES.md](CUT_TEMPLATES.md) for the format and verification
boundary.

Material recipes remain a separate authoring input over the existing
`MaterialPreset` / `MaterialDatabase` implementation:

```text
SQLite MaterialPreset
  -> exact stable machine/tool-head profile compatibility
  -> explicit compatible recipe selection
  -> one UpdateLayerCommand
  -> ordinary portable OperationLayer values
  -> structured preflight and exact planning inspect those values normally
```

Legacy and unscoped custom rows are universal. Scoped rows use exact stable
motion-platform and tool-head profile IDs; no local machine UUID, fuzzy match,
power conversion, or speed scaling participates. Exact machine/tool matches are
shown first, followed by tool-only and universal recipes. Incompatible rows can
remain visible for editing but cannot be applied. Applying a recipe updates the
complete controlled operation settings and an optional recommended color while
preserving the layer ID, authoring name, visibility, priority, and current
`output_enabled` value. It creates no geometry and carries no recipe ID into the
project schema. Hand-authored layers remain fully supported, and
`JobPreflightReport`, the exact planner, `MachineService`, and the guarded start
path continue to inspect only the resulting concrete layer/program state.
The controlled settings already include the existing `OperationLayer.air_assist`
Boolean, so execution support requires no recipe schema or application-path
change.

The 13 operator-supplied E3 10 W new-project operations and their matching
machine/tool-scoped built-in recipes project from one curated value source.
New-project layers retain their historical field values and output state;
recipe application deliberately does not copy that default output bit. SQLite
schema migration retains legacy row IDs and values, assigns deterministic
defaults only to newly introduced fields, treats old rows as universal, and
uses insert-only default seeding so newer user edits are not overwritten.

Both pipelines generate conservative G-code that is revalidated by
`MachineService` before execution.

## Coordinate conventions

- Machine X increases to the right.
- Machine Y increases toward the top/back in the rectified workspace.
- Browser and image pixels increase downward, so UI/image Y conversion is
  inverted.
- SVG coordinates normally increase downward. Import/placement flips SVG Y so
  artwork appears visually upright in the active project coordinate domain.
- Positive project rotation is counter-clockwise in the active project frame.
- Machine-project coordinates describe the desired physical laser-spot
  location directly. Honeycomb-local project, camera, and template coordinates
  first describe that location in the rigid support frame. Generation places
  local geometry in machine coordinates before applying
  `laser.spot_offset_*_mm`, which is the physical spot relative to the commanded
  controller reference. Local geometry, placed spot geometry, and shifted
  controller motion are checked in their respective boundaries. G-code
  comments carry the offset so Preview can recover the physical spot path.
- Corrected-image coordinates address pixel centers: OpenCV pixel `(i, j)` maps
  directly through the bed transform. The desktop offsets the Qt pixmap by
  `(-0.5, -0.5)` local pixels so its displayed centers, vector overlays, color
  picking, and vision output share that convention.
- Template feature coordinates are local to the center of the combined cut
  bounds. Placement rotates those local coordinates and then translates them
  into the active project domain; it never applies scale.
- CSS display rotation uses the opposite sign because browser Y is inverted.

The project's work area and coordinate-space kind are stored in `.e3laser`.
Machine projects retain the historical requirement that their area match the
configured machine area. Honeycomb-local projects instead require X0..width,
Y0..height to match the current rigid support frame. Their placed beam and
spot-corrected controller paths are checked against the separately configured
fixed convex polygon when that polygon is explicitly carried by the
support-bound preflight; without it, the guarded machine rectangle remains the
execution authority.

## Machine transport and controller dialect boundaries

The machine core separates communication mechanics, controller semantics, and
execution authority:

| Boundary | Responsibility | Explicitly not responsible for |
|---|---|---|
| `MachineTransport` | Open/close, exact endpoint identity, raw/line writes, line reads, drain mechanics, and bounded input synchronization evidence; local POSIX transport additionally owns kernel/process serial exclusivity | Controller command meaning, identity decisions, safety gates, retries, or execution authorization |
| immutable `ControllerDialect` | Pure GRBL or Marlin primary-controller identity, response classification, same-controller command policy/capabilities, and parsing semantics | Opening or writing transports, locking, secondary-controller ownership, mutable service state, authorization, or starting work |
| local `MachineService` | Primary-controller safety and authorization gates, connection/probe timing, transport ownership, serialized command/ACK exchange, job orchestration, STOP/cancellation, and cleanup | Persisting machine/profile data, opening a configured Pi-only secondary endpoint on Windows, or delegating authority to a transport or dialect |
| Windows `RemoteMachineService` | Exact local preflight, upload/START client, acceptance recovery, cached monitoring, reconnect identity, and priority STOP RPC | Owning Pi serial, streaming an accepted program, or falling back to raw bridge execution |
| Pi `PiJobStore` / `PiJobService` | Atomic verified program/state persistence, repeat local preflight, immutable auxiliary-schedule validation/interception, one local primary `MachineService`, durable ownership, progress/result retention | Trusting client paths/metadata, forwarding E3-only instructions to primary GRBL, or resuming interrupted execution |
| Pi `CrealityControllerOwner` | One persistent, serialized Creality/Marlin secondary connection; exact command/ACK/timeout exchange; startup/restart OFF; bounded cleanup | Primary laser/motion streaming, deciding job authority, or allowing a second concurrent owner; the same owner must later be shared with S1 Z-homing/CR Touch work |

`create_machine_transport(backend, port, baudrate)` is the single explicit,
construction-only factory for direct and explicitly legacy raw serial carriers.
`AppContext` recognizes `e3bridge://` first and selects the high-level remote
facade, so Windows can use the Pi job service while local POSIX serial remains
unavailable there with the same clear failure. POSIX and legacy network transport
implementations remain lazy imports, and the former `machine.serial_backend`
exports remain compatibility entry points. The current combined node does not
construct `NetworkSerialTransport` or host the legacy raw server.

The frozen controller-dialect registry contains only the already supported
GRBL and Marlin policies. Each open is a private candidate with a new monotonic
session generation. After the configured startup settle, its transport purges
kernel RX, queued lines, and any partial receive fragment, then proves a bounded
continuous quiet interval. Auto-detection requires positive identity payload. For an
explicitly configured GRBL candidate, `$I` must terminate cleanly but its optional
identity payload may be absent; acknowledgement alone is not treated as GRBL proof.
The candidate must then complete acknowledged `M5`, `$$` with a valid finite `$1`
repair when needed, parsed `$G` and `$#`, and a valid realtime `?` frame. These later
responses are the capability evidence required before publication. None of these
commands homes, moves,
arms, enables output, enables Air Assist, or resumes work. Only the final
compare-and-set publishes the candidate as `READY_HOME_REQUIRED`. Failed or
ambiguous candidates are closed; bounded retry creates a wholly new transport
and generation rather than continuing on the same response stream.

After handshake, a session-owned `ControllerReceiver` must start before public
readiness. It serializes receive dispatch with transaction admission/write and
latches idle ALARM/restart/transport faults before later commands can enter.
Its short authority guards also cover arming and terminal job publication.
Unowned replies retire that exact generation; harmless realtime/ESP-IDF frames
remain asynchronous. Every published GRBL STOP or quarantine attempts realtime
abort before bounded M5/close. Successful completion retains the existing
barriers and verified hold. See [primary session authority](PRIMARY_SESSION_AUTHORITY.md)
for the lock boundaries, untagged-ACK limitation, and physical validation.

The GRBL receive classifier also recognizes only bounded, structurally valid
ESP-IDF `E`/`W`/`I`/`D`/`V (timestamp) tag: message` firmware-log frames.
Optional ANSI CSI framing is stripped only from such candidate diagnostics for
classification and presentation. A recognized diagnostic is recorded with its
session generation and active transaction but is not command payload, a terminal
acknowledgement, realtime state evidence, or a reason to extend a deadline.
Everything outside that narrow grammar continues through the ordinary strict
GRBL classifier.

The one authoritative controller-session state is one of `DISCONNECTED`,
`OPENING`, `SYNCHRONIZING`, `READY_HOME_REQUIRED`, `READY_MOTION`,
`JOB_RUNNING`, `STOPPING`, `RECOVERING`, `RECONNECT_REQUIRED`, `FAULTED`, or
`SHUTTING_DOWN`. An explicit transition graph rejects impossible lifecycle
edges. Compatibility booleans are projections of that state, so an ordinary
command cannot see a half-open candidate or an ONLINE plus reconnect-required
combination. Coordinate reference, jog position, arming, job authority, command
transactions, and UI results are bound to the exact session generation.

Remote profiles reject `auto` before controller/network operations and require
the same explicit GRBL or Marlin policy on both hosts. `E3MACHINE/2` carries
versioned controller-session capabilities and Pi build/boot/state metadata;
protocol-compatible revisions need not be identical, while missing required
capabilities fail with a structured explanation.

`MachineSettings.air_assist` is the constrained object
`{mode, fan_index, port, baudrate}`. Existing `grbl_coolant` and `marlin_fan`
modes retain their same-primary-controller literal pairs (`M8`/`M9` and
`M106 P<n> S255`/`M107 P<n>`) and explicit matching dialect requirements.
`secondary_marlin_fan` instead requires an explicit primary protocol and fixed
`fan_index = 0`; it keeps a separate Pi-local Creality/Marlin serial endpoint.
The current E3 deployment retains its separate explicit GRBL primary:

```json
{
  "mode": "secondary_marlin_fan",
  "fan_index": 0,
  "port": "/dev/serial/by-id/usb-1a86_USB_Serial-if00-port0",
  "baudrate": 115200
}
```

That secondary mapping has exactly `M106 S255` ON and `M106 S0` OFF. It never
uses a `P` parameter or `M107`. Windows may persist the endpoint as opaque
Pi-local configuration but never opens it. The primary laser/motion controller
remains a separate GRBL device; its exact Pi-local serial path is not yet
confirmed and must not be inferred from the secondary endpoint.

Generated secondary-assist jobs use the exact strict non-comment grammar
`E3AIRASSIST <mapping-sha256> ON|OFF` in the immutable canonical program bytes.
The SHA-256 binds the exact mapping; any mapping or schedule change changes the
program digest. The Pi validates and intercepts these instructions before the
primary stream; they are never primary-controller G-code. Invalid, forged,
mismatched, or unsupported instructions fail closed in E3. The E3-specific
program is not portable controller G-code and must not be submitted outside an
E3-aware executor. No mode broadens the manual-command surface or permits
arbitrary auxiliary G-code.

A saved machine profile supplies reusable physical motion-platform defaults,
including backend, protocol, connection, envelope, homing, and feed settings. A
tool-head profile supplies laser/tool defaults such as power mode/range, feeds,
spot offset, and guarded-boundary settings. The saved machine instance retains a
complete validated snapshot of both. These are configuration and compatibility
identities only: neither profile grants motion, arming, output, or execution
authority.

### Saved-machine and authoring-default lifecycle

The profile and runtime identities have deliberately different lifetimes:

| Term | Meaning |
|---|---|
| `MachineProfile` | Reusable motion-platform/controller starting values |
| `ToolHeadProfile` | Reusable laser/tool starting values |
| `MachineInstance` | Operator-owned, validated concrete saved snapshot |
| running machine | Immutable instance resolved once into the current `CoreRuntime` |
| next-launch machine | Registry persistence choice; it cannot hot-swap current settings or authority |
| curated material recipe | Authoring suggestion scoped by stable profile IDs; never execution authority |

Machine Manager creates a fresh instance by deep-copying the selected machine
and tool defaults. Later profile selection changes identity only unless the
operator explicitly loads that profile's defaults into the editable form and
saves. Creating, editing, duplicating, or choosing the next-launch instance
does not call `MachineService` and cannot connect, Home, jog, arm, move, emit, or
execute. Machine Manager duplication asks whether the copy represents the same
physical machine/camera setup. Explicit same-machine selection preserves the
camera/calibration profile IDs and physical honeycomb span; different-machine
selection (the default) clears them. Both modes deep-copy machine/laser settings
into a new saved ID; neither copies live session authority or machine-ID-scoped
reach evidence. Calibration validity checks still apply, including camera
endpoint changes. Profile-created instances have no calibration associations
and are motion-disabled. Machine Setup may
explicitly persist the active optical/calibration profile IDs onto the running
saved instance for a future launch, but the frozen current runtime identity is
not rewritten and existing calibration/support validity gates still apply.

First-run uses the same built-in physical profiles and schema-1 `MachineRegistry`.
It stores a safe-off real profile snapshot and existing bridge/camera endpoints
without contacting either one.
This adds no controller compatibility beyond the existing GRBL and Marlin
dialects.

New-project authoring defaults are resolved separately from coordinates. A
Qt-neutral resolver reads only source-curated operation records and selects one
highest compatible tier: exact machine+tool, tool-only, universal, or a neutral
fallback. It never reads user SQLite recipes and never mixes tiers. The exact
Ender-3 S1 Pro / generic 10 W match preserves the historical 13 layers. An
unmatched running identity receives one 0%-power, output-disabled Line layer
whose positive speed is capped by the running maximum work feed. The actual
running work area and existing bound honeycomb-support logic continue to choose
the project bounds and coordinate space; a next-launch selection is irrelevant
until a new process resolves it.

This boundary refactor has automated verification only. Existing historical
physical evidence remains historical; the refactored paths have not been
re-verified against physical GRBL or Marlin hardware. No new machine or
controller support is claimed.

## Machine safety boundary

`MachineService` is the only normal path to the controller. It:

- requires process hardware authority before serial access; every normal product
  launcher grants that authority, while the internal guard remains available to
  reject unauthorized callers and tests;
- blocks motion until configuration allows it;
- blocks serial motion and arming until homing/parking establishes the current
  connection's absolute coordinate reference;
- limits diagnostics to read-only queries and `M5`;
- requires temporary arming for positive-power jobs;
- restricts primary-controller jobs to a conservative absolute-millimetre
  G0/G1/M3/M4/M5 subset plus the exact same-controller auxiliary pair where
  configured; strict E3AIRASSIST instructions form a separate E3 program grammar
  and are validated/intercepted before any primary write;
- validates every destination against the guarded machine rectangle, or the
  exact configured convex polygon carried by a support-bound preflight;
- exposes incremental desktop jogging only as absolute, feed-controlled `G1`
  laser-off moves from a Home / park-established position; jogs deliberately
  bypass project/work-area
  geometry for physical limit measurement and invalidate their tracked position
  after STOP, disconnect, jobs, or motor release;
- validates offset-corrected controller destinations as well as uncorrected
  physical spot geometry;
- prevents rapid travel while laser state is active;
- serializes ordinary write/ack ownership and complete Home / park or scoped
  camera-hold sequences so concurrent desktop workers cannot consume each
  other's controller replies;
- binds every ordinary transaction to one exact session and command sequence,
  and diverts realtime status frames from line-command acknowledgements; a
  partial write, read failure, timeout, cancellation after write, startup frame,
  or framing ambiguity permanently quarantines that generation;
- permits the Coordinate Audit GRBL `?` sampler only under ordinary command
  ownership and rejects it before transmission while a streamed job is running;
- revokes authorization on stop or disarm;
- attempts primary `M5` on stop, disarm, disconnect, job failure, and scoped
  motor-release cleanup even when mutable configuration or controller state is
  already untrusted; secondary-controller OFF is bounded independent cleanup and
  never moves ahead of or delays primary STOP/laser-off authority;
- detaches the exact stopped session before recovery, so its delayed replies,
  worker, cleanup, request, or client callback has no route to a replacement;
  successful automatic recovery is communication-only and publishes
  `READY_HOME_REQUIRED`, while failure publishes one actionable
  `RECONNECT_REQUIRED` state.

Generated powered-job programs establish `G21`, `G90`, laser off, and configured
Air Assist off before work. For `secondary_marlin_fan`, fail-off and transitions
are immutable E3AIRASSIST instructions rather than Marlin commands in the GRBL
stream. The layer planner emits ON only immediately before the first powered
Line, Fill, or Raster output that requests it, holds it across paths, rapid
travels, passes, and adjacent requesting layers, and emits OFF before later
powered non-requesting work. Output-disabled, empty, and zero-power layers never
enable it. Normal termination retains a standalone final `M5`; the Pi
acknowledges primary laser-off before secondary OFF and before completion motion.
The same canonical bytes feed `JobPlan`, Preview, finalization/digest, and
Pi-owned execution, and Start Here reconstruction preserves both mapping digest
and schedule.

After durable START acceptance, the Pi owns execution even when the Windows
monitor detaches; detachment sends no secondary transition. Its single
persistent `CrealityControllerOwner` serializes secondary commands and validates
every ACK/timeout. A secondary failure fails the job while primary `M5`/STOP
remains authoritative. STOP performs the primary action first and then bounded,
independent secondary-OFF cleanup. Pi service restart changes a persisted active
job to interrupted, never resumes it, and attempts acknowledged secondary OFF.
At the prepared-to-start boundary, the store atomically retains a private typed
recovery binding for the accepted secondary endpoint. Startup reconstructs only
the mode's hard-coded OFF command, reconciles and acknowledges that exact binding
before opening either primary execution or network service, and clears it with a
compare-and-swap only after success. Pending recovery survives failed restarts,
configuration changes, and terminal-job retention; it blocks later START rather
than redirecting cleanup through mutable configuration. Future S1 Z/CR Touch work
must share this one controller owner rather than open another Creality serial
connection.

The common guarded job-start seam performs `M5 → home → park → idle wait → arm
→ run`. Direct serial executes that seam in the desktop process. Remote serial
first uploads and commits the exact program; the Pi repeats current local
preflight and executes the seam in its local `MachineService`. The durable
`starting` state is not an ownership transfer. The later atomic
`ownership_accepted = true` / `start_accepted_at` record makes the job Pi-owned;
the subsequent START response only reports that durable fact. After START is
sent, a lost or failed response is ownership-uncertain, so Windows queries the
same UUID and never retries START blindly.

The execution-policy SHA-256 remains the only cross-host policy authority.
When the node advertises the versioned diagnostic capability and Windows
recognizes it, Windows repeats the fixed bounded policy preimage on FINALIZE and
START. The Pi verifies that
preimage against the supplied opaque digest before comparing it with its own
independent profile, and logs only fixed mismatching field labels. The payload
is omitted for older nodes; it cannot authorize execution, weaken a mismatch,
or expose values through an unauthenticated interface.

After successful powered streaming, the job remains active through
`M5 → planner-complete barrier → home → G21/G90 → park → motion-complete
barrier → verified continuous stepper hold`. Stream acknowledgements use a cancellation-aware
completion timeout because GRBL can delay `ok` while its planner drains; the
short interactive-command timeout is not evidence that a queued job failed.
For Pi-owned execution this sequence is local and survives monitoring-client or
Windows-network loss. Zero-power jobs and stop, local failure, emergency, or
controller-disconnect paths do not request this completion motion. A Pi process
restart marks persisted `starting`, `running`, or `stopping` state interrupted
and never resumes it. Controller reset, reconnect, emergency stop, motor release,
or job failure invalidates the session reference. Connection status remains
non-ready throughout protocol detection and the complete GRBL alignment
handshake. GRBL startup cleanup ordinarily requires an acknowledged `M5`; only
the exact consumed alarm-lock rejection `error:9`, with mandatory Home / park
configured, permits `$X` followed by a second required `M5`. Connect and
automatic recovery perform no homing or motion and leave coordinate state
untrusted. Explicit Home / park accepts idle, disarmed `READY_HOME_REQUIRED`
and `READY_MOTION`; repeat Home invalidates the previous reference before I/O,
rejects concurrent controller work, and publishes
`READY_MOTION` atomically after its continuous GRBL hold, full homing, coordinate,
mode, optional park, planner, and final coordinate validation succeed. The
separate job-start preparation operation retains its one-Home contract. Desktop
machine snapshots and supplemental job freshness are independent; bounded
observation expiry and retired boot identities prevent old state becoming fresh.
Job observations also have a local lifecycle sequence so delayed reads cannot
replace new upload/Start records at an unchanged controller revision. Pending
START does not invalidate a fresh machine snapshot; actual response loss does.
Raw controller job diagnostics remain separate from durable Pi job identity.
Desktop errors require fresh terminal records and deduplicate by Pi job UUID.
Raw serial readiness waits run outside the queue/framing gate, with readiness
rechecked under that gate before reading. The primary receive worker gives
pending admission and boundary consumers the next ingress turn instead of
repeatedly reacquiring it for another blocking poll. See
[serial receive timing](SERIAL_RECEIVE_TIMING.md).
See [Pi status authority](REMOTE_STATUS_AUTHORITY.md). Every other rejection or
ambiguous exchange fails and quarantines the exact session. A fully received,
grammar-valid terminal `error:x` or `ALARM:x` is a consumed controller
rejection and does not by itself make reply ownership uncertain; a partial or
failed write, read failure, timeout, cancellation after write, restart banner,
malformed frame, unowned reply, or response-boundary ambiguity does quarantine
the exact session. Emergency stop
intentionally bypasses ordinary operation serialization, then fresh
communication recovery waits behind old-session unwinding without waiting in
the priority STOP caller.

This is an accidental-command boundary, not functional safety.

## Persistence map

| Data | Current location |
|---|---|
| Main configuration | `config/default.json` plus ignored `config/local.json` |
| Calibration JSON/images | configured `app.data_dir` |
| Captures, logs, generated G-code | configured `app.data_dir` |
| Pi-owned uploaded jobs/results | Pi-local configured `app.data_dir/pi_machine_jobs` (bounded metadata and G-code retention) |
| Desktop projects | user-selected `.e3laser` paths |
| Project backups | adjacent `.e3laser.bak` files |
| Autosaves | OS-native per-user data root under `backups/` by default |
| Material recipes | OS-native per-user data root as `materials.sqlite` by default |
| Cutting templates | configured application data directory under `templates/` |
| Window geometry, dock topology, and active desktop tab | Qt `QSettings`; current topology is `v7`, opaque `v6` dock state is ignored, and compatible geometry/tab fallbacks migrate independently |

Autosaves, packaged-config fallback data, and material recipes share the
`storage.default_user_data_dir()` platform abstraction. When the native root
differs from the pre-portability `~/.local/share/e3-positioning-system` root,
autosave recovery files and the material database are copied forward once
without deleting or overwriting the legacy source. Migration failure falls back
to that source so existing operator data does not disappear.

## Platform boundary

The portable core and authenticated `E3MACHINE/2` `e3bridge://` client run on
Windows and Linux. Direct local serial and camera hardware remain Linux-only:

- `machine.transport` exposes the neutral byte/line protocol.
- `machine.transport_factory` still constructs direct/legacy serial-family
  transports, while `AppContext` routes `e3bridge://` to the high-level remote
  facade before any local POSIX platform gate.
- `machine.serial_backend` retains its compatibility exports and imports the
  POSIX implementation only when local serial hardware is selected.
- Unsupported systems report no local serial ports and reject local serial
  selection clearly; an authenticated Pi job endpoint remains supported on
  Windows.
- Camera enumeration and controls use `/dev/video*`, V4L2, and `v4l2-ctl`.
- Linux shell launch/install assets support the direct local-hardware path.
  Windows packaging and update assets support the normal hardware-capable
  desktop and authenticated remote-Pi clients; they do not add direct local
  POSIX serial or V4L2 support. The installed frozen E3-to-visible-Inno handoff
  remains package-unverified.
- Fast Development CI runs Windows Python 3.12 Ruff, desktop dependency/
  bytecode validation, and the complete desktop-enabled suite with four bounded
  workers for `fix/**`, `feature/**`, `agent/**`, `cleanup/**`, and
  `architecture/**` pushes. Compatibility CI runs serial pytest on Windows
  Python 3.10 without desktop extras and Windows Python 3.12 with desktop extras,
  plus repository Ruff, for `main` pushes, pull requests targeting `main`, and
  manual dispatch. Linux/Pi components receive focused verification when
  changed; there is no standing Ubuntu compatibility matrix.

Platform implementations must remain lazy so unavailable hardware backends do
not prevent portable libraries from importing or create fake availability. See
`CURRENT_STATE.md` for the verification record and recommended next sequence.

Pi Start now synchronizes idle secondary RX before a fresh acknowledged
`M106 S0` and uses the existing bounded framing-rejection reopen policy.
Startup/restart OFF and exact typed mappings remain unchanged. Failed Start
preserves bounded secondary diagnostics; cleanup STOP no longer manufactures an
operator STOP. Desktop rejection returns promptly and reports the error once,
including when controller cleanup invalidates its session. Physical retesting
remains required; the original physical exception was not retained, so idle RX
contamination or a framing rejection cannot be confirmed from that log alone.

## Pre-start secondary OFF recovery

Before admission, PiJobService rechecks pending terminal-job recovery bindings
using its existing exact-owner acknowledged-OFF predicate. This reconciles late
STOP cleanup or later operator recovery without opening serial or restarting
the node. Active records are excluded; mismatched or unconfirmed OFF and failed
durable compare-and-clear still block. Ordinary pre-start OFF and session guards
remain required after reconciliation.

Pre-start secondary OFF permits exactly one fresh-session recovery after a
persistent-session synchronization, write, acknowledgement, or framing failure.
The existing owner closes the uncertain session, reopens, settles, synchronizes,
and requires a new acknowledged `M106 S0` before primary streaming. Failure of
that sole retry preserves both bounded diagnostics and rejects Start. Air Assist
ON is never automatically replayed. Startup/restart, STOP, mapping validation,
and primary GRBL readiness/stepper-hold behavior are unchanged.

### Continuous raster power switching

The desktop project raster emitter establishes M3/M4 S0 after each laser-off rapid to a row, before lead-in. Powered G1 spans carry inline S values; white gaps and overscan carry S0 at the same operation feed. M5 follows lead-out before any subsequent rapid, reversal or operation. Zero-effective-power rows never enable laser mode. Existing bounds, arming, focus, power and command-budget validation remain authoritative.

Both shared G-code preview parsers track enabled mode separately from positive power, so M4 S0 followed by inline S correctly alternates powered and unpowered motion. Start Here preserves inline raster switching, including power correction and air assist. The browser single-SVG generator is unchanged; its shared preview parser is covered by G-code tests. No Pi service/controller change is needed: the existing guarded G1 inline-S allowlist already supports these commands.
