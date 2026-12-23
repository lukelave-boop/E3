# Current repository state

## Raster generation with shared calibration

The desktop planner handles rounding in a repeated honeycomb fit while keeping
the exact verified beam polygon in the job. The regression reproduced the
generation failure on 0.8.68. Local testing passed 529 focused checks including
offscreen Qt, Home profile handling, planner and travel rejection cases.
Across four OpenBLAS CPU kernels, all 400 synthetic jobs generated with their
original verified boundaries. The old comparison rejected 200. Repository
Ruff and application compilation passed. Windows release checks run in CI.
The household PCs, camera, controller and laser have not been tested with the fix.

## Home profile installation on Windows

Home imports use private staging and Windows extended paths for long camera identity files. Existing unlinked installations can select a separate Home setup on restart. Empty installed directories can recover without replacing saved data. Local focused tests passed (121 passed, one Windows-only skip), including offscreen Qt, scoped updates, sync, credential and identity checks, and rollback. Changed-file Ruff and compilation passed. Windows packaging and live household import require separate verification. No hardware tests performed.

## First-run Home discovery

The Windows wizard retries discovery across private IPv4 interfaces and accepts a direct LAN address. Eleven focused tests passed locally including offscreen Qt with simulated responses. Ruff and compilation passed. Windows CI and a live second-PC import still need verification. No physical operation tested.

## Pi calibration synchronization candidate

An opt-in Home node stores versioned optical profiles. A Windows owner helper
stages the active installed calibration over SSH. Matching clients fetch on
startup and save stable edits with revision checks. Older installations can
still use one-time onboarding. See [Home setup](docs/HOME_SETUP.md).

Local Linux verification passed 239 focused tests with one Windows-only skip,
including offscreen desktop setup and status, simulated two-PC synchronization,
TLS loopback, rollback and Pi installer staging. Ruff and compilation passed.
Windows packaging, a live LAN deployment, camera alignment and physical
operation remain unverified. No hardware commands were issued.

## Packaged first-launch repair

The release entry point now distinguishes an automatic default template from a
caller-supplied configuration. A fresh PC reaches machine setup, cancellation
leaves setup available, and a completed setup is loaded on relaunch. Existing
saved configuration and token selection retain their original behavior.

The focused startup, deployment, state-isolation, first-run and package-gate
checks passed locally (102 passed, ten Windows-only skips), along with repository
Ruff, application compilation and diff checks. A regression reproduced the old
launcher skipping setup before the fix. Explicit configuration tests include a
caller-selected file named `default.json`.

Windows package validation and publication require exact frozen source/profile
verification plus an actual EXE launch in a disposable profile: observe setup,
cancel, verify exit, and observe setup on relaunch. Full compatibility remains a
separate release gate. This automated GUI check does not complete a real machine
setup or verify a controller, camera, motion or laser operation.

## Existing Home PC update candidate

The regular desktop candidate carries the guarded jog, lift-first Home and sequential probe controls. Its source and test changes are isolated from the private Pi setup and calibration. The earlier second-PC package is version 0.8.47 and uses the regular development update manifest. An in-place update on that PC has not yet been verified.

Windows core CI passed 7,669 tests. The POSIX controller suite and Marlin probe build and tests also passed. The Windows desktop run passed 9,786 tests and identified five layout expectations for controls that moved. The updated layout tests check the visible Home and probe buttons and text wrapping at two dock widths and two font sizes. Physical motion, camera operation and an upgrade on the configured second PC still require operator verification.

## 2026-11-14 - Automatic saved material focus: verified build, installation pending

Implemented on authoritative main without importing unrelated shared-tree work.
A clean Z checkpoint now optionally retains measured/manual material dimensions,
spacers and focus policy. Successful Home / park XY selects them automatically;
there is no Reuse button or routine startup confirmation. Clear/update height
when material or supports change. Existing fault, reference and arming guards
remain. See [workflow and schema compatibility](docs/SAVED_MATERIAL.md).

Windows Python 3.14 source tests: all 45 feature tests pass, including a complete
fake-controller restart/job for measured and manual heights. The broader runs
passed 438 focus/retention/backend/offscreen-widget checks and 183 additional
manual-height/operation/remote-focus regressions. Ruff and compileall pass.
Socket-dependent cases are excluded locally because this sandbox rejects their
loopback listeners; CI must cover them. Real controllers/cameras, physical
power cycles and interactive GUI operation have not been tested. No installed
application, Pi service, firmware or permanent launcher has been changed by this
source work.

The feature is integrated into main by PR #67 (merge 4a31037d11462e23b27e8f2cf57f4ec393dc6e11).
[Final compatibility CI](https://github.com/lukelave-boop/E3/actions/runs/43629116114)
passed Windows Python 3.10 (7,640 passed / 190 skipped), Windows Python 3.12
desktop (9,718 passed / 69 skipped), POSIX (1,641 passed / 2 skipped), and Ruff.
Two existing tests received larger scheduling time allowances; assertions and
application behavior were unchanged. The exact application revision
6dab8e87b056e9a56e72ad20eb87dc5d12da3a2a was frozen as **0.8.49** by the
[canonical Windows build](https://github.com/lukelave-boop/E3/actions/runs/43627215505),
including package identity and native-library verification. The later test-only
commit and workflow cleanup do not change application bytes.

Installation remains pending: the local artifact download and Pi SSH were
blocked, and the permanent E3 DEV TEST pointer still selects 0.8.47. A verified
artifact installer and exact-baseline Pi companion are prepared locally; no
successful deployment or firmware-capability check is claimed. The existing
restore-capable Ender firmware requirement remains. Physical acceptance is
still required. Material saving begins with the first clean shutdown under
the updated companion; legacy checkpoints retain only Z.



## Approved Twin Sans lettering (2026-11-01)

The operator approved the original Twin Sans sample after rejecting earlier
Hershey specimens and experimental automatic centerlines. Twin Sans is now the
source default for single-line text. Its unmodified upstream SVG, attribution
and Open Font License are bundled. Existing font choices remain selectable.
Curve flattening tolerance is normalized to cap height for equal precision with
Twin Sans' small coordinate units; line spacing handles its positive descent.
Only desktop text creation changes. Saved PATH geometry, project schema, browser
SVG and controller behavior are unchanged. Windows/Python 3.14 focused checks
passed 602 tests, plus three final open-path/multiline checks after extending
coverage to Twin Sans. Repository Ruff and application compileall passed. The
initial sandbox temporary-folder errors were resolved by using a workspace test
directory. Offscreen default and multiline dialogs were rendered and inspected.
[Compatibility CI](https://github.com/lukelave-boop/E3/actions/runs/41342043101)
passed Windows Python 3.10 (7,604 passed / 189 skipped), Windows Python 3.12 desktop
(9,673 passed / 69 skipped), Ruff and POSIX recovery (1,641 passed / 2 skipped).
[Windows packaging](https://github.com/lukelave-boop/E3/actions/runs/41342045841)
passed the canonical builder and frozen source/resource/native-profile checks:
202 application modules and 18 resources. Downloaded font/license bytes and EXE
SHA-256 match the report: `eb1f4b92786bb8467de1cd69c63742e9b132036c5ac0d6bc845d88a0e59c5168`.

E3 DEV TEST now selects **0.8.47**, branch **main**, frozen revision
`eacd129e12cac87acd5a22c66fb7338656fb2904`. Target:
`C:/Users/lukel/.codex/worktrees/text-engraving-modes/E3/build/twin-sans-eacd129/E3.exe`.
The canonical updater atomically selected the exact verified build. The permanent
launcher hash is unchanged; normal E3 and running processes were not changed.
The tested code is integrated into main. The selected bundle must remain here.
Evidence, offscreen previews and the previous pointer are in ignored
`build/free-font-samples`; the frozen report is beside the EXE.
No frozen application launch, interactive GUI acceptance, camera/controller
connection, laser output or physical engraving was performed. The font specimen
is operator-approved; application/operator and material testing remain pending.

## Correcting single-line lettering (2026-11-01)

Historical handoff, superseded by 0.8.47 above: E3 DEV TEST selected
**0.8.45**, branch **main**, frozen revision
`c149e476372134f7a987ef6c3ea269ef841cfb4d`. Target:
`C:/Users/lukel/.codex/worktrees/text-engraving-modes/E3/build/proper-stroke-c149e47/E3.exe`.
The canonical pointer updater validated the adjacent metadata and selected this
build atomically. The permanent launcher hash is unchanged. The selected bundle
must remain in this worktree; normal E3 and running applications were not changed.

The operator rejected the crude hand-drawn glyphs shipped in 0.8.43. They have
been removed from new text creation. Relief SingleLine is now the default;
Hershey Sans and Hershey Script are selectable in an actual Font dropdown.
Unmodified upstream SVG font resources and licenses are bundled. Original
curves use the existing bounded SVG parser, with original advance widths,
kerning where provided and NFC normalization. Missing glyphs and unknown fonts
reject; text and aggregate geometry are bounded. Saved PATH geometry is not
regenerated, so existing projects are unchanged. Machine/planner and browser
SVG behavior are unchanged; no hardware commands are involved.

Windows/Python 3.14 checks: 502 focused tests passed across font data,
all printable ASCII glyphs in each font, desktop text geometry/dialogs,
stencil regression, guarded toolpaths and frozen resource verification.
Repository Ruff and application compileall passed.
Offscreen screenshots of all three choices were rendered; the corrected Relief
E3 preview was visually inspected and shown to the operator. The corrected
frozen build passed the canonical Windows builder and archived source/resource
and isolated native-profile verification.

[Compatibility CI](https://github.com/lukelave-boop/E3/actions/runs/41336518074)
passed Windows Python 3.10 (7,601 passed / 189 skipped), Windows Python 3.12 desktop
(9,572 passed / 69 skipped), Ruff and POSIX recovery (1,641 passed / 2 skipped).
[Windows packaging](https://github.com/lukelave-boop/E3/actions/runs/41336520535)
verified 202 application modules and 16 resources, including all five font and
license files. The downloaded EXE hash and bundled font/license bytes match the
report and source. EXE SHA256:
`06f794867c1c3e870964bf49d80e33c8693c7b0373289ae93e86849e3d2036f0`.
Evidence, offscreen previews and the previous pointer are retained in ignored
`build/font-reference`; the frozen report is beside the selected EXE.

The tested code is integrated into main. No frozen desktop launch, interactive
GUI acceptance, camera/controller connection, laser output or physical engraving
was performed. Operator acceptance remains pending. Existing saved text must be
recreated to use the replacement fonts.

## Single-line and filled text (2026-11-01)

Historical handoff, superseded by 0.8.45 above: E3 DEV TEST selected **0.8.43**,
branch **main**, frozen revision
`4313d6b36638f4ec4311fa86dad9724ea4a373de`. Target:
`C:/Users/lukel/Documents/E3/build/text-engraving-4313d6b/E3.exe`.
The canonical pointer updater validated the adjacent build metadata and wrote
an atomic selection. The permanent launcher hash is unchanged; no running app
was closed and the normal E3 launcher was not replaced.

Desktop Text now offers Single-line engrave, Filled engrave, and Outline +
filled engrave alongside outline/stencil modes. E3 Single Stroke supports
English uppercase/lowercase, digits and ASCII punctuation, spaces and multiple
lines; unsupported glyphs reject rather than substitute. Explicit stroke paths
remain open sequences even when returning to their starting point. Filled text
uses ordinary font contours and preserves empty counters. Combined text groups
two aligned copies on Raster then Line operations with independent settings.
Existing matching layers retain their settings; new layers start at zero power
with Output off. Creation and new layers are one undoable edit, saved as normal
PATH geometry. Browser SVG, project schema, planner and machine code are unchanged.

Verification: 296 focused Windows/Python 3.14 tests passed both in the shared
checkout and against the isolated integration source; repository Ruff and
compileall passed on the isolated source. Tests cover all 94 non-space ASCII
glyphs, counter preservation, grouping, atomic undo/redo, save/load, dialog/action
acceptance and cancellation, unsupported glyphs, mismatched layers, disabled
motion and out-of-bounds rejection. Offscreen Qt widgets and rendered dialog/font
visuals were checked; this is not interactive operator or physical verification.

[Compatibility CI](https://github.com/lukelave-boop/E3/actions/runs/41328760197)
passed Windows Python 3.10 (7,589 passed / 189 skipped), Windows Python 3.12 desktop
(9,366 passed / 69 skipped), Ruff and the POSIX controller-session tier.
[Windows packaging](https://github.com/lukelave-boop/E3/actions/runs/41328762848)
passed the canonical builder and frozen source/resource/native-profile checks.
The downloaded bundle matches its report: 202 application modules, including
all new text modules, plus resources and entrypoint. EXE SHA256:
`36b7db64947a8329915c073e78c01b1ecf2871e6cfeba3d17fa16ded46dfd5e9`.

The tested code is integrated into main. Unrelated shared-tree edits were
preserved. Evidence and the prior launcher selection are in ignored
`build/text-feature-integration`; the frozen report is beside the selected EXE.
No frozen desktop launch, camera/controller connection, laser output or physical
material verification was performed. Operator testing remains pending.

## Stop job retaining independent Z (2026-10-18)

Normal desktop Stop job now uses a capability-gated priority request that still
aborts/resets GRBL queued XY motion and requests M5. The Pi may retain a memory-only
candidate for a stationary, separately controlled Ender datum with a last verified
job Z. Primary recovery reads unchanged Ender generation/firmware, known Z,
consistent stowed-probe flags and final position, with unchanged rig/calibration
bindings. Only then is the border datum restored. Old workpiece selections,
previews, program bindings, XY authority and arming are discarded. Red STOP,
active Z operations, stale/missing evidence or failed continuity checks discard Z.

Explicit Home / park XY may raise this verified retained Z to its previous
clearance before homing, without a border probe. The daily/setup panel offers
that path at a lowered height instead of the unreferenced XY-recovery path.
Reapply manual material/spacer height (or measure) and regenerate before Start.
Old companions receive the existing full emergency STOP; no negotiation delays
the stop request. Browser STOP behavior and project schemas are unchanged.

Windows Python 3.14 focused checks: 828 passed with one unrelated transient
Windows access-denied replacement in a pre-existing disk-checkpoint test. Final
affected cohort passes 310, including that test. The additional automatic recovery
acceptance check passes; new tests cover pending ACK interruption, retained Z and
clearance/Home without probing, stale-job rejection, changed position/known state/
firmware/probe/generation/configuration, red STOP races, uncertain Z fallback,
strict RPC validation and cached-capability fallback. Qt coverage is offscreen
widget testing; no interactive or physical stop test is claimed. Ruff, compileall
and diff checks pass. The source panel was also rendered and visually inspected
at a narrow width with retained Z below clearance; its text is readable and the
Home / park XY path appears without the unreferenced recovery prompt.
Final retained-stop tests pass (15), including automatic recovery with different
configured serial aliases and resolved device paths. Retention binds the stable
configured endpoint used by recovery, while keeping a distinct primary/Ender gate.

Read-only Pi inspection found a pre-existing local CPU cooling patch in service.py;
the installed update preserves it. The companion updates four existing modules
and adds stopped_z.py. The work is isolated from the dirty primary checkout.

Merged through [PR66](https://github.com/lukelave-boop/E3/pull/66) at
`26f1feb80e03b13a7bf78bcb7a2c25eebcd4821d`; its tree exactly matches tested candidate
`0fbc0647c582835b004913ea741241ed94128cb3`. The feature branch is deleted locally
and remotely; its detached worktree remains for the selected executable.
[Compatibility CI 39136701024](https://github.com/lukelave-boop/E3/actions/runs/39136701024)
passes: Windows Python 3.12 desktop 9,247 passed / 69 skipped; Windows Python 3.10
core 7,589 passed / 188 skipped; POSIX 1,641 passed / 2 skipped; Ruff passed.
[Canonical packaging 39136696757](https://github.com/lukelave-boop/E3/actions/runs/39136696757)
produces **0.8.39** at the exact candidate revision. Downloaded verification
matches all 200 archived modules, 11 resources and the entrypoint, with native
profile equality and native-library checks. EXE SHA256:
`bf4187fa0244ff9923eb416c76bd7fb31913389496e3d86565119f276310fe06`.

The canonical pointer tool selects **E3 DEV TEST 0.8.39**, branch main, at
`C:\Users\lukel\Documents\E3\.codex-worktrees\stop-retain-z\build\hosted-0fbc064\E3.exe`.
Adjacent metadata matches; the permanent launcher hash is unchanged. Normal E3
and any running desktop remain untouched. No frozen application was launched.

The matching five-file Pi kit was installed from
`/home/greenhouse-climate/e3-pi-stop-z-0fbc064`. Its service.py preserves the exact
pre-existing CPU cooling patch, verified against the observed installed baseline;
all other changed modules match the candidate. The source variant passes 177
fake-controller tests on Windows and 177 on the Pi; the final alias correction
passes 15 additional Pi tests. Staged imports against installed dependencies,
known-baseline dry-run installation, unknown-change rejection, and read-only
idle/disconnected/disarmed/unowned prechecks pass. After explicit operator approval
and repeated fresh state checks, the five-file update was installed with backups
of all four replaced files and e3-hardware-node.service was restarted. Read-only
verification at 2026-10-18 14:56 UTC confirms the service active, all five installed
hashes matching, protected configuration/service/cooling files unchanged, and
`pi-job-stop-retain-z-v1` advertised. New boot ID:
`2f7b63c8-d12a-494f-ad23-acf22830941a`. The controller remains disconnected,
disarmed, idle and unowned. No controller was instantiated by import verification,
and no live motion/arming/stop command or physical acceptance test was performed.
Installation and verification receipts remain under `build/stop-z` and in the Pi
kit directory. Physical Stop and Z-retention acceptance remain pending.

## Stop job interruption and Z status layout (2026-10-18)

The operator reports manual height working in 0.8.32 (4 mm material, no spacers),
but Stop job displayed Stopping and let the short path finish. Red STOP was not
pressed. Read-only authenticated Pi status records that run as stopped, 12/15
lines, about 38.64 seconds, no error, controller READY_MOTION/disarmed. This is
consistent with the old normal-cancel contract draining already accepted motion;
it is not evidence that the red STOP path failed. The controller remained owned
by the desktop and was not connected, stopped or reconfigured by diagnostics.

Desktop Stop job now directly invokes the existing priority
request_stop(emergency=True), emits the existing queued-operation invalidation,
and bypasses ordinary worker admission. It interrupts rather than drains the
planner, never resumes a paused job, and preserves the existing controller/Z/
focus authority revocation and recovery requirements. The red STOP remains
independently available. The existing Pi job.stop protocol and all backend code
are unchanged; no Pi update or restart is required. Legacy job.cancel remains
available for older clients. This affects desktop controls, not browser dispatch.

The operator also reports clipped Z text. An offscreen real-window regression
reproduced a wrapped paragraph allocated 81 pixels when 133 were required at a
narrow width. Z/focus labels now reserve their current wrapped height as text,
font and width change, allowing scrolling. Narrow/wide and 10/14-point layout
checks pass, including manual height and the previous compact panel regressions.

Windows Python 3.14 focused regression coverage: 565 passed across desktop
layout/focus, runtime controls, real MachineService fake-transport interruption,
streaming, cancellation and remote facade tests. The final priority-stop handler
checks pass again (22). Tests with all four short-path moves queued and ACKs
withheld show abort/reset and M5 without queue completion, no paused cycle-start,
revoked authority and rejected restart. Repository Ruff, compileall and diff
checks pass. Source widgets were rendered and visually checked offscreen;
interactive GUI and physical stop acceptance remain pending. All work is isolated
from the dirty shared checkout.

Merged through [PR65](https://github.com/lukelave-boop/E3/pull/65) at
`7ae29f2e8c457fe5159ec98c00195903b25d6c75`; the merge tree exactly matches tested
candidate `ff402009f9167be9a234be7fff5ab887c3fd399b`. The completed branch is deleted
locally and remotely; the worktree remains to retain its selected executable.
[Compatibility CI 39134185907](https://github.com/lukelave-boop/E3/actions/runs/39134185907)
passes: Windows Python 3.12 desktop 9,224 passed / 69 skipped; Windows Python 3.10
core 7,568 passed / 188 skipped; POSIX controller recovery 1,596 passed / 2 skipped;
repository Ruff passed. [Canonical packaging 39134185124](https://github.com/lukelave-boop/E3/actions/runs/39134185124)
passes and produces **0.8.35** at the exact candidate revision above.

Downloaded verification matches all 199 archived modules, the entrypoint and 11
resources, native profile equality and native-library checks. EXE SHA256:
`84095f457a478d4c157a2ab48993a497376158982c1f36cb57b2625b478c0b23`.
The canonical pointer tool selects **E3 DEV TEST 0.8.35**, branch main, exact
candidate revision above, at
`C:\Users\lukel\Documents\E3\.codex-worktrees\stop-job-recovery\build\hosted-ff40200\E3.exe`.
Adjacent metadata matches and the permanent launcher hash is unchanged. Normal
E3 and the running application are untouched. No Pi installation, service restart,
connection request, motion, arming or physical stop test was performed. No frozen
application runtime was launched. Local CI/build/selection receipts and the
read-only Pi observation remain under the worktree's `build/stop-diagnostics`.

## Manual workpiece height (2026-10-18)

Merged through [PR64](https://github.com/lukelave-boop/E3/pull/64) at
`530e00942249c6da85b9136443f47ed8fbfbeb85`; its tree exactly matches tested candidate
`9b1cabe9f4b7173677e8f2eb26fdbec55b160987`. The completed feature branch was
deleted locally and remotely; its worktree and selected build remain available.
Unrelated shared-checkout edits are preserved. Daily Workpiece focus adds direct
material thickness plus optional spacer height, using the saved honeycomb datum
and current border/gauge calibration. Apply is idle/disarmed and sends no probing
or positioning. It requires known current Z at clearance and ordinary XY authority;
both cut and raster focus targets must fit existing clearance and Z bounds.
Manual provenance is explicit and cannot become gauge-teaching probe evidence.
Existing job binding, motion, arming, STOP, and disconnect guards remain active.
The Pi advertises `pi-manual-workpiece-height-v1`; older nodes reject the new action.

Windows Python 3.14 verification: 556 focused focus/remote/lifecycle/operation
regressions and 39 material/calibration/desktop checks pass (595 total). Repository
Ruff, compileall and diff checks pass. Tests include accepted no-probe application,
guarded execution, old-job rejection, capability negotiation, invalid dimensions,
reference/calibration/clearance rejection, STOP/disconnect invalidation and rejection
of manual values as gauge/bed-survey/camera-calibration evidence. Offscreen Qt
controls are exercised; this is not interactive GUI, camera, controller or laser
verification. First compatibility run 39128557248 exposed three compact-panel
regressions; shortened labels fix them, and all 48 focused layout/manual-height/
daily-focus checks pass, including a new real-window manual-mode fit case.

[Compatibility CI 39129502512](https://github.com/lukelave-boop/E3/actions/runs/39129502512)
passes: Windows Python 3.10 core 7,568 passed / 187 skipped; Windows Python 3.12
desktop 9,211 passed / 69 skipped; POSIX controller recovery 1,596 passed /
2 skipped; repository Ruff passed. [Canonical packaging 39129500636](https://github.com/lukelave-boop/E3/actions/runs/39129500636)
produces **0.8.32** at the exact candidate revision above. The downloaded bundle
matches all 199 archived application modules, the entrypoint and 11 resources.
Bundled native Windows profile checks and native-library guards pass. EXE SHA256:
`db70d063a8dd705d605e08e66432489d24a11a1423c4fbfbb61e1d2ecf1aa0e5`.
Earlier 0.8.31 / 410cd3a was never selected; the correction changes only UI labels
and layout coverage, with identical Pi companion bytes.

The operator approved the two-file Pi installation after tests passed. Installed
and read-only verified on 2026-10-18 at 07:14 MDT: exact predecessor checks,
repeated DISCONNECTED/disarmed/idle/unowned checks, adjacent backups, atomic file
replacement and service restart succeeded. The service is active with a new boot
ID and `pi-manual-workpiece-height-v1`; both installed hashes match. Configuration,
calibration sidecars, cooling overrides and unrelated controller sources are
unchanged. Status remains disconnected, disarmed and unowned with no active job.
No controller connection, motion, arming or laser test was performed.

The exact kit remains at `/home/greenhouse-climate/e3-pi-manual-height-410cd3a` and
under the feature worktree's `build/manual-height/e3-pi-manual-height-410cd3a`.
Manifest SHA256: `49d5e49c238cd535a2ef7d22b603ba9cd4b12026b0605c41f2b4ed0a4a108d18`.
Local installation/verification, CI, archive and selection receipts are retained
under `build/manual-height`. The installer receipt's `service_started=false`
describes the file installer only; the deployment wrapper restarted the service
and the separate verification receipt confirms it active.

E3 DEV TEST now selects **0.8.32**, branch main, exact revision 9b1cabe above, at
`C:\Users\lukel\Documents\E3\.codex-worktrees\manual-workpiece-height\build\hosted-9b1cabe\E3.exe`.
The canonical pointer tool validated matching adjacent metadata and preserved the
permanent launcher hash. Normal E3 remains unchanged. No canonical EXE or hardware
runtime was launched during verification. Operator interactive GUI and physical
focus/laser acceptance remain pending; use the permanent **E3 DEV TEST** launcher.

## Normal job controls and running-job reattachment (2026-10-17)

The operator reported Pause was not clickable. Read-only authenticated Pi status
showed JOB_RUNNING, job_pause.available=true and no control owner. Desktop
reattachment admitted only paused jobs, so an unowned running job had no route
back to Pause. The new Take control action reattaches the existing running or
paused job without reconnecting its serial transport; another owner's lease and
boot/session checks remain authoritative.

A separate Stop job action ends command admission, drains the accepted controller
tail, acknowledges M5/auxiliary OFF and the motion barrier, then verifies the
existing focus-clearance lift. Successful cancellation reports stopped without
a success receipt, reset, emergency protocol or automatic Home. It retains only
verified position/focus authority; a fresh Start still validates and arms the
edited program. Paused cancellation requires explicit confirmation to resume the
buffered tail, which may emit output. Faults and the existing red STOP still
revoke authority. Both features require the pi-job-controls-v1 companion.

Merged through [PR63](https://github.com/lukelave-boop/E3/pull/63) at
`9c1ec60773e6a9c17e9e55005e363af3046f52a9`; the merge tree exactly matches
verified candidate `c2fff5986cf36df057998bc6405a4e1a6be91312`. The completed
branch was deleted locally and remotely. Compatibility run 39089318344 passes:
Windows Python 3.10: 7528 passed/186 skipped; Windows Python 3.12 desktop:
9158 passed/69 skipped; POSIX controller recovery: 1521 passed/2 skipped; Ruff
passed. Canonical Windows packaging run 39089325759 also passes. Local focused
coverage included 746 machine/runner/focus/remote/desktop cases and 77 ownership,
RPC and widget cases. Compileall and diff checks pass.

Initial Windows desktop CI exposed three native Qt worker crashes. The mixed
widget cohort reproduced them; explicit deferred deletion in pause/confirmation
tests fixes the cohort (44 passed, then 59 with runtime-strip coverage) and the
full compatibility run. Frozen archived controls were also checked offscreen
with bundled Qt 6.12. This is not interactive full-application startup or hardware
verification.

E3 DEV TEST now selects 0.8.27 at the exact candidate revision above, from
`.codex-worktrees/job-controls-dev/build/hosted-c2fff59/E3.exe`. The canonical
pointer tool validated adjacent metadata; the permanent launcher hash remained
unchanged. Download verification matched the executable SHA256, 199 archived
modules and 11 resources; final bundled-Qt offscreen checks show Take control,
Pause/Resume, normal Stop and independent emergency STOP in their expected
states. Neither the canonical EXE nor a hardware runtime was launched by these
checks. Evidence is retained in that worktree's `build/job-controls` directory.

The approved Pi update was installed on 2026-10-18 at 06:31 MDT after the operator
brought the Pi online. SSH used its known LAN address; the Windows Tailscale
backend was stopped. Authenticated preflight confirmed no active job, no owner,
disarmed and DISCONNECTED. All four exact predecessor files matched before
replacement. The hardware-node service was stopped, the files atomically
replaced with adjacent backups, and the service restarted successfully.
Read-only authenticated verification confirms `pi-job-controls-v1`,
`job_controls_supported=true`, a new service boot ID, no active job and a
disarmed/disconnected controller. All four installed checksums match; configuration,
service cooling overrides and unrelated cooling/focus/serial sources are unchanged.
No controller connection, motion, arming or laser test was performed.

The exact four-file kit and local receipts are retained under
`.codex-worktrees/job-controls-dev/build/job-controls/e3-pi-job-controls`;
manifest SHA256 is `c8ae21973ccb2629406ee3b15dab62215af911b52aa70eaa639e6ee622e92677`.
The Pi retains `/home/greenhouse-climate/e3-job-controls-c2fff59`, including
`installation-result.json` and `verification-result.json`. Local verification
evidence is `build/job-controls/pi-verification-result.json` in the feature
worktree. Use E3 DEV TEST 0.8.27 for operator acceptance; both sides now contain
the job-control update.

No physical pause, cancellation, restart or laser behavior is qualified by these
automated checks. Existing shared-checkout edits remain untouched.

## Pause retains the active Pi controller session (2026-10-17)

A 0.8.19 operator screenshot reports Pause failing with "Cannot connect to the
controller while Pi-owned job ... is active". The desktop worker called
ensure_connected before every Pause/Resume; the remote facade issued Connect,
which the Pi correctly rejects during running execution. Pause/Resume now skips
that connection step while retaining the worker gate, operation/STOP generation,
request-time boot/session/state checks and the job run/pause-revision binding.
The Pi pause RPC and all controller, arming and laser behavior are unchanged.

Seven real-worker regressions cover running/paused requests, rejected RPCs without
retry, and queued requests invalidated by boot, controller session or state changes.
All four valid-session regression variants fail against unchanged 0.8.19 code.
Focused Windows offscreen/reconnect/pause/setup/focus coverage: 153 passed.
Ruff, compileall and whitespace checks pass. The fix is merged through
[PR62](https://github.com/lukelave-boop/E3/pull/62) at
`2f63bbb869a75cc110019f6dee73c96f2163e328`; its tree exactly matches tested candidate
`cc13e8c7ca9db42e59afaf2449f03c067d77d925`. The completed branch was deleted locally
and remotely. Existing combined feature behavior is retained.

Read-only checks using the selected 0.8.19 profile authenticate to the Pi and camera.
Four Pi status requests succeed in 0.044-0.109 s and initially report no active job
and a disconnected controller. Four camera statuses show advancing frames aged
0.007-0.041 s; an actual 1920x1080 image arrives in 0.353 s. Logs show the service
started at 10:29 MDT and a subsequent successful operator controller connection.
These observations do not reproduce or resolve the reported intermittent camera
loss or establish that the desktop live overlay is enabled. No service restart,
connection request, pause/resume, settings change, motion or laser operation was
performed by this investigation. The operator subsequently confirmed that a real
job was running and that the camera feed was back. Interactive/physical Pause/
Resume acceptance remains pending; the running application and job were untouched.

[Compatibility CI 39049981560](https://github.com/lukelave-boop/E3/actions/runs/39049981560)
passes: Windows Python 3.12 desktop 9,132 passed / 69 skipped; Windows Python 3.10
core 7,509 passed / 186 skipped; POSIX recovery 1,502 passed / 2 skipped; Ruff passes.
[Canonical packaging 39049981908](https://github.com/lukelave-boop/E3/actions/runs/39049981908)
produces **0.8.22** at `cc13e8c7ca9db42e59afaf2449f03c067d77d925`. The frozen verifier
checks 199 application modules, the entrypoint, 11 resources and native/private
profile behavior. Downloaded hashes/resources/native guards and bundled Qt 6.12.0
offscreen controls pass. EXE SHA-256:
`3875843dbd5fd5ca8e45197edda9e8d952374fa012ede01e44ec52167adbaf61`.

The permanent E3 DEV TEST pointer is atomically selected and validated: version
0.8.22, branch main, revision `cc13e8c7ca9db42e59afaf2449f03c067d77d925`, target
`C:\Users\lukel\Documents\E3\.codex-worktrees\arc-recovery-dev\build\hosted-cc13e8c\E3.exe`.
This supersedes the 0.8.19 selection below. The previous pointer and verification
receipts remain under ignored build/pi-connection-recovery. The permanent launcher
hash is unchanged (`2d6102c3aa1c52b11890bd4c64fb15143daa20a39d42c0d0a85b847401a605b9`).
The operator should finish the current job before reopening E3 DEV TEST. Normal
E3, hardware services/configuration and unrelated unfinished edits remain untouched.

## Combined completed desktop fixes (2026-10-17)

Completed probe-selection refresh, faster raster/vector generation, arc recovery/
Fit arc, movable linked image/vector pairs and native Windows folder repair are
merged into main through [PR61](https://github.com/lukelave-boop/E3/pull/61), merge
revision `95e133b128b25c343cd22ddb5df8f6d676f34144`. Its complete tree matches tested
candidate `8d01de7ff8e6f936495bdf7c99e3959f8f090b7c` exactly. PR59 and PR60 are also
marked merged. The four completed feature branches were deleted locally and
remotely; their clean worktrees and build evidence remain available.

Only additive documentation conflicts needed reconciliation. Performance modules
match the speed branch; probe, arc and linked-pair modules retain their verified
implementations. Newer main updater/versioning behavior is preserved. Older
completed branches are already ancestors of main. Unfinished browser diagnostics
(PR54) and all pre-existing shared-checkout edits, including cooling/diagnostics,
remain separate and untouched.

[Compatibility CI 39038626680](https://github.com/lukelave-boop/E3/actions/runs/39038626680)
passes: Windows Python 3.12 desktop 9,125 passed / 69 skipped; Windows Python 3.10
core 7,509 passed / 186 skipped; POSIX recovery 1,502 passed / 2 skipped; Ruff
passes. Local focused Windows coverage has 1,137 passing cases and one expected
symlink-privilege skip. Five initial sandbox filesystem failures pass outside the
sandbox (all affected files: 67 passed / one skipped). Compileall and diff checks
pass. PR packaging, Linux identity and permanent-launcher CI also pass.

[Canonical retained packaging 39038848575](https://github.com/lukelave-boop/E3/actions/runs/39038848575)
builds **0.8.19** at candidate `8d01de7ff8e6f936495bdf7c99e3959f8f090b7c`.
Its verifier checks 199 archived application modules, the entrypoint, 11 resources,
normal/private native Windows folder equality and private E3 storage. Downloaded
EXE hash, resources and native-library guard pass. Bundled Qt 6.12.0 controls render
offscreen locally; no full application runtime or hardware service is constructed.
EXE SHA-256: `4af0df36c2e0714068e408ab0ed3596bbcd295358260d0d03d249c4ebfd30f7d`.

Exact archived code with Windows Python 3.12.10, surface binding and desktop
cancellation passes three-sample offline timing: dense 811,800-move raster median
6.466 s / maximum 6.760 s; 228,928-move vector median 2.606 s / maximum 2.663 s.
Timestamp-normalized program hashes match the original speed build. Earlier
combined-source samples varied (11.304 s raster median); adjacent single-sample
controls gave 6.176 s for original speed source and 6.104 s for combined source.
These measurements exclude GUI painting, upload, Start and physical execution.

The permanent **E3 DEV TEST** pointer was atomically selected with the canonical
setter and validated against adjacent build-info: version 0.8.19, branch main,
revision `8d01de7ff8e6f936495bdf7c99e3959f8f090b7c`, target
`C:\Users\lukel\Documents\E3\.codex-worktrees\arc-recovery-dev\build\hosted-8d01de7\E3.exe`.
This frozen candidate is contained in main; the merge commit has identical files.
The prior pointer is retained under ignored build/combined-fixes. Permanent
launcher SHA-256 remains
`2d6102c3aa1c52b11890bd4c64fb15143daa20a39d42c0d0a85b847401a605b9`.
Normal E3, shortcuts, launcher executable and machine configuration are unchanged.
This selection supersedes all historical separate-feature pointers below.

Interactive probe/camera acceptance and physical controller/laser behavior remain
unverified. Intermittent camera dropouts remain unexplained. No Pi configuration,
firmware update, controller command, motion or laser operation was performed.

## Probe selection refresh recovery (2026-10-17)

Position probe now requests fresh corrected camera images while selection is
active, even with the normal Live overlay paused or slow. It leaves placement
capture review when explicitly selected; trace/template/calibration review
holds remain respected. A delayed or expired frame no longer silently cancels
the crosshair mode. The panel explains that it is refreshing; a valid fresh
click changes the same button to Move probe here. Expired targets are cleared
and require another click. Selection never sends motion; the separate move
retains freshness, mapping, machine-session and normal motion checks.

The supplied 0.8.7 video shows stale/unavailable image feedback. The operator
also reports camera online/offline flapping. Twelve read-only authenticated
camera status samples all succeeded in 0.092-0.187 s with advancing frames;
three 1920x1080 snapshots took 0.441-0.472 s. This does not explain or repair
intermittent network/camera dropouts. No camera restart, settings change,
controller command, motion or laser operation was performed.

Implemented on the existing isolated codex/arc-recovery branch, retaining its
arc and movable-pair changes. The shared checkout remains untouched. Focused
Windows offscreen widget/mapping/lifecycle coverage passes 335 cases (330 in the
combined cohort plus all 32 metadata/review tests after adding five cases).
Both new refresh/expired-frame regression cases fail against the unchanged
0.8.7 implementation. Repository Ruff, application compileall and whitespace
checks pass. Interactive operator acceptance and physical behavior remain
unverified; the existing feature branch remains pending operator review.

[Compatibility CI 39031168799](https://github.com/lukelave-boop/E3/actions/runs/39031168799)
passes on exact runtime revision `126a91ac71e101a76c70f95c349ede17cd9a46f7`:
Windows Python 3.12 desktop 9,062 passed / 69 skipped; Windows Python 3.10 core
7,448 passed / 186 skipped; POSIX 1,502 passed / 2 skipped; repository Ruff passes.
[Canonical Windows packaging 39031170403](https://github.com/lukelave-boop/E3/actions/runs/39031170403)
passes and produces version **0.8.9**. The frozen verifier checks 198 application
modules, the entrypoint, 11 resources, normal/private Windows folder equality
and private E3 storage. Downloaded EXE hash/resources and native-library guard
pass locally. EXE SHA-256:
`d794729b53749f96838b27549cc39e800de03c9b783645688b20f81ee1dbafd5`.

The canonical atomic pointer setter now selects **Probe selection refresh -
arc tools and movable pairs**, 0.8.9, codex/arc-recovery, at that exact revision:

```text
C:\Users\lukel\Documents\E3\.codex-worktrees\arc-recovery-dev\build\hosted-126a91a\E3.exe
```

Save work, close the old test instance, and reopen the permanent **E3 DEV TEST**
launcher. Pointer readback matches and its previous contents are backed up in
ignored build/probe-fix. The permanent launcher hash is unchanged. No application
or installer was launched; normal E3, Pi software and hardware state were unchanged.
Read-only Pi diagnostics also show zero node/camera-forwarder service restarts,
no recent USB disconnect entries, and no throttling flags. The intermittent
camera-dropout cause remains unresolved. Evidence is under build/probe-fix.


## Movable linked engraving image/vector pairs (2026-10-17)

The operator reports that creating a linked vector in Edit image for engraving
makes both objects seem immovable. The vector is above the image in canvas hit
testing, but its former linked-state rules disable dragging and handles. The
repair allows pure transform commands and previews to start at either member,
propagating exactly one transform to the image and all linked outlines. Selecting
a linked pair also shows shared resize/rotation handles. Explicit locking of any
member anchors that family. Conflicting requests reject atomically; geometry
replacement retains the stricter source-only rule. Detachment, layer/output
settings, schema 6, frozen path geometry and ordinary Undo/Redo are preserved.

This continues the isolated codex/arc-recovery worktree and retains the arc and
Windows-profile fixes. The shared checkout is untouched; freshly fetched
origin/main (`a7d2dae`) is an ancestor of this feature head. Source tests cover
real offscreen mouse dragging
of the topmost vector, simultaneous pair selection without double movement,
non-mutating previews/cancellation, numeric transforms, locks, hidden/multiple
members, conflicting requests, persistence, detachment and single-step Undo/Redo.
Windows Python 3.14.4 focused verification covers 384 cases. The initial combined
run passes 383 before adding paired-selection handles; the final combined run
passes 383 with one native Qt worker crash in the unchanged engraving-editor
rectangle gesture test. The complete editor module passes all 36 cases in an
isolated process. The final shared-handle/rectangle cohort also passes 24 tests.
Repository Ruff, application compileall and whitespace checks pass. Evidence:
build/linked-pair-focused-final.xml and build/linked-pair-editor-isolated.xml.
[Hosted packaging run 39027084738](https://github.com/lukelave-boop/E3/actions/runs/39027084738)
passes on exact runtime revision `b45be6e022f7e99395f83d540b0ecf24b3341b92`.
The canonical Python 3.12 bundle is **0.8.7**. Its frozen verifier checks all
**198 application modules**, the actual entrypoint and **11 resources**, plus
normal/private Qt folder equality and private E3 state paths. The downloaded
EXE hash and every reported resource match; the local native-library guard passes.
Target:

```text
C:\Users\lukel\Documents\E3\.codex-worktrees\arc-recovery-dev\build\hosted-b45be6e\E3.exe
```

EXE SHA-256: `d1d21aeb266333d97de6d5f3719c515b73a874211a2d01a74da4e33c055c38c7`.
This uses the documented hosted-bundle handoff, preserving managed accounting,
older bundles and both permanent launchers. Evidence is retained under
build/linked-pair-handoff/. An offscreen paired-selection resize/rotation capture
was visually inspected; its aligned preview and shared handles are correct.
The synthetic source and images remain ignored under build/linked-pair-qa/.

[Compatibility run 39027085053](https://github.com/lukelave-boop/E3/actions/runs/39027085053)
passes on the exact runtime revision: Windows Python 3.12 desktop **9,055
passed, 69 skipped**; Windows Python 3.10 core **7,448 passed, 186 skipped**;
POSIX transport/recovery **1,502 passed, 2 skipped**; repository Ruff passes.
The supported Windows compatibility gate is green; the local Python 3.14 Qt
worker crash above remains recorded rather than claimed fixed.

The canonical atomic setter selects **Arc tools - movable image/vector pairs**,
version **0.8.7**, branch `codex/arc-recovery`, at the exact revision and EXE above.
The previous pointer is backed up in build/linked-pair-handoff/; validated
readback matches and the permanent launcher hash is unchanged. The operator
should save and close the current test instance, then reopen the permanent
**E3 DEV TEST** shortcut. No E3 EXE, hardware service or installer was launched
by this verification; interactive operator acceptance and physical verification
remain separate. The feature branch remains pending operator review.

## Arc DEV TEST native file browsing follow-up (2026-10-17)

The operator's screenshot confirms canonical arc build `8627ac0` starts, but its
native import dialog resolves Desktop inside the launcher's redirected profile.
Its exact private home lacked Desktop. A local directory junction now maps only
that build's home/Desktop to the real Windows Desktop; both directory listings
match. The operator subsequently reopened v0.8.0 and reports the error is gone;
the follow-up screenshot still shows the private home with only AppData and the
Desktop link. That workaround does not restore normal Explorer navigation. The
replacement below supplies the profile correction; interactive import success
in the replacement remains unverified.

The existing `codex/dev-test-file-dialog` history (`6070780`, `ca95eba`) is
integrated into `codex/arc-recovery`. It restores the validated original Windows
profile before Qt starts while retaining explicit E3 private state, config,
credentials and build identity. Both features' documentation/history are kept.
The permanent launcher, normal E3 and running application are unchanged.

A new local build fails read-only admission: 6,723,197,847 measured bytes plus a
2,147,483,648-byte request exceeds the fixed 8,589,934,592-byte managed cap.
No reservation was created and no artifact or accounting was removed. The
documented manually dispatched hosted Windows packaging workflow produced the
exact portable bundle below. Canonical build, identity and frozen-profile
verification passed before changing the feature pointer.

Combined focused Windows Python 3.14 verification passes **170 tests**, with one
expected Windows symlink-permission skip. Coverage includes state scope, launcher,
packaged-entry ordering, preferences, deployment, startup/recovery, saved raster
settings, arc core/dialog and downstream geometry. Repository Ruff, application
compileall and whitespace checks pass. Independent startup/private-storage review
found no blocking issues. Ignored evidence: build/arc-browsing-fix/ and
build/arc-desktop-alias-repair.json.

Packaging now compares frozen application code/resources to the exact checkout
and runs normal/DEV TEST profile probes using archived startup code and bundled
QtCore before uploading artifacts. Eighteen focused verifier tests and the source
Qt profile regression pass. A real negative control against `8627ac0` reaches both
isolated archived-code probes and fails specifically because Desktop/Documents/
Downloads/Pictures still resolve inside the redirected profile. Private E3 paths
and build identity remain intact in that control. This catches the reported bug
without starting the EXE, constructing services or writing real settings.
Evidence: build/frozen-profile-old-control.json.

[Hosted Windows packaging run 39024233626](https://github.com/lukelave-boop/E3/actions/runs/39024233626)
passes on exact runtime revision `0ee7fab141decb0bc5f173e95108421aadf916c0`.
The canonical Python 3.12 frozen bundle is version **0.8.5**. Its archived
**198 application modules**, actual entrypoint and **11 packaged resources**
match source. Archived startup code plus bundled QtCore passes normal/DEV TEST
Home, Desktop, Documents, Downloads and Pictures equality while all E3 storage
and the disabled-updater build identity remain private. This starts no EXE,
application services or hardware connection. The downloaded EXE SHA-256 matches
the hosted report, packaged resources match source locally, and the local native
library guard passes. The exact downloaded bundle is retained at:

```text
C:\Users\lukel\Documents\E3\.codex-worktrees\arc-recovery-dev\build\hosted-0ee7fab\E3.exe
```

EXE SHA-256: `a9828d0c8a44ade1bbcc566f953c7873ee23e37473aef0245639a329a4d1755f`.
No installer was run; local managed accounting and all earlier artifacts remain
unchanged. That handoff selected **Arc recovery and Fit arc -
Windows browsing fixed**, version **0.8.5**, branch `codex/arc-recovery`, at that
exact runtime revision and EXE. Selection is for native file browsing and arc UI
operator testing. The previous pointer is backed up in
build/arc-browsing-fix/previous-feature-pointer.json; pointer readback and the
unchanged permanent launcher hash are verified in selection.json. No application
was launched or closed. Save and close the old test application, then reopen the
permanent **E3 DEV TEST** launcher; its first 0.8.5 start copies the prior private
0.8.0 test state using the existing newer-version snapshot rule.

[Compatibility CI run 39024231796](https://github.com/lukelave-boop/E3/actions/runs/39024231796)
passes Windows Python 3.10 (**7,439 passed, 186 skipped**), POSIX transport/session
recovery (**1,502 passed, 2 skipped**) and repository Ruff. The first Python 3.12
attempt has **9,038 passed, 69 skipped and one failed** assertion in the unchanged
millisecond duplicate-ack test. The simulated command is rejected with a missing
quiet-boundary error and the log records session quarantine; the test expects the
later duplicate-response rejection text. Its 20 ms transaction budget includes a
10 ms quiet boundary, so scheduling can choose the earlier rejection. The final
close assertion was not reached in that run. Relevant tests and controller paths
are unchanged from both pre-feature main and the previous arc build. A focused
local check passes both duplicate tests. The exact-revision second attempt passes
that test but reports **9,038 passed, 69 skipped and one failed** assertion in
`test_manual_home_failed_lift_never_homes[stop]`. Its expected error and no-`$H`
assertions pass; `requires_clearance` is false. The test starts STOP on a daemon
thread while the fake completes its lift immediately. Verified clearance can
therefore finish before STOP latches; the later primary M5 is then rejected for
its retired session, matching the CI log. All machine code, relevant fixtures and
tests are unchanged from both `a7d2dae` and `8627ac0`. The two existing focused
modules cover **275 cases**: 272 pass initially, and three loopback-only cases
blocked by sandbox socket permissions pass on the narrowly elevated rerun. The
Home acceptance/three rejection cases and existing synchronized pending-focus
STOP check pass independently (**5 tests**). An ignored exact-lift diagnostic
holds the Z30 acknowledgement, requests STOP after the write-entry barrier, and
passes **5 cases** confirming an error, no Home command, M112, retained clearance
and cleared surface. Both duplicate-response checks pass again (**2 tests**).
These are simulator/automated checks on local Windows Python 3.14.4. No tracked
test or controller guard was changed. Both CI attempts and all focused JUnit
reports remain under build/arc-browsing-fix/; full Python 3.12 compatibility CI
is not green. The selection receipt records that failure explicitly. This limited
UI feature-test handoff does not claim release readiness or clear the compatibility
failure; main integration remains deferred while operator review and the existing
timing-sensitive test issues are outstanding.

Interactive file-picker acceptance and real camera/controller/laser or physical
accuracy verification remain pending; automated/frozen Qt checks do not establish
them.

## Arc recovery and Fit arc implementation (2026-10-16)

Isolated branch `codex/arc-recovery` starts from authoritative `origin/main`
`a7d2dae`. Existing unrelated changes in the shared checkout are preserved.
Automatic native tracing fits circular arcs across narrowly bounded isolated
edge defects, including across defect-created corner partitions, while retaining
native tolerance, source-pixel limits, strong remaining support and final topology
validation. Larger notches, corners, incompatible curvature and ambiguous fits
fall back to the existing contour. Imported rasters and camera-native tracing
share this stage; the browser single-SVG pipeline is unchanged.

Shape → Fit arc opens a reviewed selected-span editor for one unlocked PATH or
POLYGON. Endpoint selection, closed-outline alternate spans, physical dimensions,
mirrors/rotation, original/proposed overlays and radius/deviation are supported.
Apply uses one ordinary shape command with stale project/object/selection guards;
Cancel is inert and Undo/Redo restores the exact original/reapplied object.
The pure project operation retains endpoints, untouched segments and subpaths,
holes, orientation and native topology. Existing native line/cubic schema and
normal bounds/G-code/execution guards remain in force.

Final combined focused verification passes **510 tests in 58.58 seconds** on
Windows Python 3.14.4 with four workers. Coverage includes complete imported
raster/camera pipelines, defect acceptance/rejection, closed-contour seam
invariance, a local arc among 16 exact retained corners, the real Coleman fixture,
manual spans, anisotropic fitting, mirrored/rotated save/load, holes and ordinary
job-generation acceptance/rejection. Historical source-centering assertions stay
intact with recovery explicitly disabled for that one fixture; a separate
recovery-enabled Coleman check retains every hard corner and the fit-error bound.

Offscreen Qt interaction verifies preview, Apply/Cancel, stale review guards and
exact Undo/Redo. A hidden Windows-widget capture was visually reviewed at 960 x
710 logical pixels / 125% DPI. The final independent reviews found no remaining
actionable issues after adding tiny-hole clearance and closed-seam regressions.
Repository Ruff, application compileall and whitespace checks pass. The separate
seven raster-performance tests pass. Required Compatibility CI passes on exact
runtime revision `8627ac0a6219724b47e20932f853f7753e1aa08a`:
Windows Python 3.12 desktop **9,014 passed, 69 skipped**; Windows Python 3.10
core/non-desktop **7,415 passed, 185 skipped**; POSIX transport/recovery
**1,502 passed, 2 skipped**; repository Ruff passes. Evidence:
[Compatibility CI run 38997560235](https://github.com/lukelave-boop/E3/actions/runs/38997560235).
Ignored evidence is under this feature worktree's build/arc-final-stable.* and
build/arc-fit-qa/fit-arc-preview.png. These are automated/offscreen checks only.
No interactive operator, real camera/controller/laser or physical accuracy test
has occurred. The supplied screenshot demonstrates the requested behavior but is
not an original source fixture; synthetic end-to-end defect cases are used.

The initial storage check refused packaging because an abandoned camera-roaming
reservation consumed the remaining capacity. The user explicitly approved
releasing only `windows-860f6bed16644f8cb4ab8718821b51fa`. After rechecking that its
owner and related processes had exited, the exact accounting bytes were backed up
adjacent to the state file, then that one reservation was removed atomically under
the existing lock. All build files, other accounting and the fixed eight-GiB cap
were retained. The canonical builder subsequently passed admission and completion;
its seven generated outputs are recorded and its reservation is released.

The initial **E3 DEV TEST** handoff selected **Arc recovery and Fit arc**,
version **0.8.0**, branch `codex/arc-recovery`, exact frozen runtime revision
`8627ac0a6219724b47e20932f853f7753e1aa08a`. Target:

```text
C:\Users\lukel\Documents\E3\.codex-worktrees\arc-recovery-dev\.e3-builds\windows-windows-2de4562732c34b1893522a0753e6a0c7\dist\E3\E3.exe
```

`packaging/build_windows.ps1` produced this EXE and the managed installer
using Python 3.14.4, PyInstaller 6.22.3 and Inno Setup 7.1.0. The native-library
guard passed. All **198 archived application modules**, the actual entrypoint,
**ten resources** and packaged default configuration match the frozen commit;
metadata validates as packaged Windows x86-64, schema 1, version 0.8.0. The EXE
SHA-256 is `c71545070461f24596c582f80706d7ca91058357220e15e3a8dcf2251f6c0302`.

An isolated offscreen process loaded the archived Fit arc/project code and exact
bundled Qt 6.11.2 native libraries. Defect preview, unsuitable-span rejection,
Apply, Cancel and exact Undo/Redo passed; its screenshot was visually reviewed.
This does **not** constitute canonical EXE/main-window startup, interactive GUI,
camera/controller/laser or physical accuracy verification. The check constructed
no runtime/services or application QSettings. Operator review remains pending;
keep the feature branch and selected bundle available for that review.

The pointer was set through `packaging/set_dev_test_feature.py`, validated by
readback against the adjacent build metadata, and the previous pointer backed up.
The permanent launcher EXE hash is unchanged. Normal E3, shortcuts and installed
application state were not changed. Ignored receipts in this worktree include
build/approved-reservation-release.json, build/arc-windows-build-result.json,
build/arc-frozen-qa/, and build/arc-dev-test-selection.json. Subsequent verification
documentation does not change the exact frozen runtime revision above.

## DEV TEST native file browsing correction (2026-10-16)

The earlier Desktop junction only removed the missing-folder error. The
launcher's redirected USERPROFILE and AppData still made the native file picker
show an isolated home with incomplete Explorer navigation. Scope-aware startup
now restores the launcher's validated original profile environment while keeping
E3_USER_STATE_DIR, configuration, credentials and build identity private. Frozen
startup performs this before importing the desktop and creating QApplication.
Legacy executables retain their existing launcher isolation until rebuilt.

Focused Windows Python 3.14 verification passes 89 tests with one expected
Windows symlink-permission skip. This includes two independent Qt subprocesses
confirming normal and DEV TEST Home/Desktop/Documents/Downloads/Pictures/AppData
locations match, state/private-storage checks, malformed-profile rejection,
launcher compatibility, packaged-entry ordering and startup/recovery checks.
Scoped Ruff, application compileall and whitespace checks pass. Initial test
setup lacked its temporary parent directory, and one new test used an incorrect
helper name; both were corrected before the passing runs. No hardware behavior
or machine values changed. Frozen build and interactive validation are pending.

## Toolpath generation performance (2026-10-17, feature verification)

**Operator handoff:** permanent `E3 DEV TEST` selects version **0.8.2**, exact
implementation **5aaf7f02fb5881367bbb06a30abc919a61f088db**, from
`.codex-worktrees/toolpath-speed/build/hosted-5aaf7f0/E3.exe` in the shared E3
checkout. The canonical hosted Windows packaging run **39031824505** passed;
the installer was extracted without installation. Its 196 archived application
modules, entrypoint and ten resources match the commit. Bundled Qt 6.12 controls
and the complete 726,664-move workspace/dialog canvases pass offscreen checks.
The pointer was updated atomically with `packaging/set_dev_test_feature.py`;
the normal installation and previous test bundle were preserved.

Final archived-code benchmarks use isolated Windows CPython 3.12.10 with the
bundle's dependencies, synthetic placement/travel authority, surface binding
and desktop cancellation callbacks. Three runs each report:

| Workload | Preparation median | Maximum |
| --- | ---: | ---: |
| Retained 726,664-move emblem | 6.174 s | 6.190 s |
| Dense 811,800-move raster | 6.688 s | 6.834 s |
| 3,136-contour / 228,928-move vector grid | 2.825 s | 2.848 s |

All timestamp-normalized command hashes match the comparison programs.
Preparation includes snapshot/preflight, exact generation/indexing, summary
preparation and asset verification; drawing, upload and Start are separate.
One further archived-code offscreen run takes 6.237 seconds to prepare the emblem
and 2.930 seconds to build both complete preview canvases (9.168 seconds combined).
This is not canonical EXE/full application startup, interactive or physical
camera/controller/laser verification. Compatibility CI **39031820668** passes
Windows 3.10, POSIX recovery and Ruff. Windows 3.12 reports **8,983 passed,
69 skipped and one failure**: the unchanged secondary-channel isolation test
exhausted its 20 ms simulated query deadline while establishing the unchanged
10 ms quiet boundary. Both that test and all 146 controller-session tests pass
locally. The test-only follow-up gives that isolation query 500 ms scheduling
margin; it does not change production timing, quiet-boundary rejection or any
application module in the selected 5aaf7f0 binary. Fresh full CI is required on
the test/documentation follow-up. PR60 stays draft pending CI/operator acceptance.

Isolated `codex/toolpath-speed` starts from released main a7d2dae and preserves
all unrelated work in the shared setup-wizard checkout. Desktop raster coordinate
operations, rectangle/polygon bounds checks and vector containment candidate
filtering are batched. Exact preview indexing has a fully matched canonical
linear fast path with general-parser fallback, shared metadata/timing values and
unchanged named move values. PlannedMove now uses immutable tuple storage;
golden serialization keeps the existing named-field schema. Bounds reductions
and recurrent numeric words avoid repeated Python work and duplicate floats.
Raster run clipping and serialized-coordinate collection use batch arrays.
Unchanged spans are shared read-only, and coordinate formatting has a bounded
cache. Encoder temporaries are released before
preview allocation. Material-surface binding happens before the one exact index;
request/surface/capture invalidation and execution guards remain authoritative.

Initial revision 9d780bb Windows Python 3.14.4 offline measurement of the retained 162.901 x 154.308 mm
barrel-emblem project at its original 0.1 mm pitch produces 726,664 moves.
Three runs including snapshot/advisory preflight, surface binding, exact plan,
preview summaries and asset verification take 8.836 / 9.071 / 9.109 seconds
(median 9.071, maximum 9.109). The matched baseline takes
42.035 / 42.735 / 44.264 seconds (median 42.735): 4.71x faster.
All six runs have the same timestamp-normalized program SHA-256
`c7d271b753fb6d1ff8b7d28316a3e627678c537969bb3b53f7c486ad16c4a881`.
The 180 x 180 mm, 0.2 mm-pitch dense raster (811,800 moves) measures
9.605 seconds median / 9.731 maximum across three runs.
A 3,136-contour, 228,928-move vector grid over 192 mm measures
3.143 median / 3.175 maximum over three runs, versus one matched
36.930-second baseline. Its program hash also matches exactly.
Placement/travel authority and surface metadata are synthetic; no controller is
constructed, and the retained project is unchanged. GUI drawing, upload and Start
are excluded. These initial source results meet the ten-second target for these workloads,
not every possible program below the command cap.

Initial focused Windows source verification passes 533 tests across desktop async
and preview widgets, material surface, exact plan, browser/shared G-code, goldens,
raster continuity/overscan/axes and new performance regressions. This includes
offscreen single-index and stale-surface rejection, scalar-parser equivalence,
chunk-boundary acceptance/rejection and temporary-geometry lifetime checks.
Revision 9d780bb also passes full Compatibility CI run 39030144674 (Windows
3.10 core, Windows 3.12 desktop, POSIX controller/session recovery and Ruff).
Its canonical hosted Windows package passes run 39030322851. Local read-only
verification matches 196 archived modules, the entrypoint and ten resources to
that commit, and bundled Qt 6.12 controls pass an offscreen widget smoke test.
Its packaged-runtime raster benchmark exceeded ten seconds, prompting the
additional allocation and batch changes above. Follow-up source verification
passes 548 focused tests, including immutable-record roundtripping, unchanged
golden previews, numeric-cache/modal transitions, signed-zero/NaN extrema and
geometry-reuse offset/rejection paths. Ruff, compilation and whitespace checks
pass. Python 3.12.10 with packaged dependencies and desktop cancellation enabled
takes 8.596 / 9.536 / 9.601 seconds for the 811,800-move dense raster, with the
same timestamp-normalized program hash. Final rebuilt-package verification is
recorded above; the first revision's CI remains separate evidence.
No interactive GUI, camera, controller or laser verification is claimed.
Ignored evidence is under build/toolpath-speed in the isolated checkout.
See docs/TOOLPATH_PERFORMANCE.md for reproducible measurement and scope.

## 0.8.0 integration candidate (2026-10-16)

The confirmed three-chat scope combines update download progress `986525a` and
version-state isolation `7ec26b6` with the earlier main `718e931` (which already
contains the UI, startup identity and installer corrections). The isolated
`codex/release-0-8-0` candidate preserves both source histories and all historical
documentation. The user has now explicitly authorized this integration, upload,
merge and existing main-triggered publication; the earlier progress-branch push
denial recorded below is historical. PR54 browser diagnostics remains excluded.

Concurrent main update [PR #57](https://github.com/lukelave-boop/E3/pull/57)
merged at 20:36:06 UTC as `50b279809ed8171ebdaafbea2c3e9a2cf6990a89`.
The candidate incorporates that main revision and preserves its newer bounded,
cancellable updater operations and rejection of late completions alongside the
0.8.0 version-state isolation. Checks on prior candidate `8929f5a` do not validate
this combined tree. Fresh full Windows and POSIX compatibility checks, independent
review, and real package identity checks are required on the final combined head
before merge. The final `v0.8.0` tag, packages and update manifest must identify
the same final main revision.

Combined-tree focused verification reports 179 passed and one Windows symlink-
permission skip. The loopback check was initially denied by sandbox networking;
the unchanged check passed its single approved retry with loopback access. These
focused results do not replace fresh full compatibility and package validation
on the final combined head.

Candidate `6483322` passed the PR compatibility run `38964812658` and all
four Windows/Linux package-identity checks. Its manual exact-head compatibility
run `38964835132` failed one desktop real-socket test: the expected 300 ms
expiry occurred before any progress callback. These results remain distinct;
the green PR result does not override the failing exact-head run.

The deadline test now checks its unchanged 200 ms socket timeout, 300 ms total
budget, expected time-limit error, original two-second bound and absent output.
A separate real-socket handshake withholds the body after one byte until a
progress callback releases it. This tests early progress without requiring
connection startup and diagnostic file I/O inside 300 ms. A runtime-only
negative control replacing `HTTPResponse.read1` with buffered `read` fails the
new test after ten seconds because the incomplete body cannot verify.
No production deadline, updater behavior or accepted error was changed.

Cloud recovery reconstructs this test correction after the original local
executor disconnected before commit/push. The cloud candidate also preserves
documentation-only main `5447c09` / PR #58 and its verified PR #57 publication
record below. Linux/Python 3.12.14 with PySide 6.12 passes 102 focused updater,
version and state tests with two Windows-boundary skips, plus 173 updater and
release-metadata/publisher tests. The focused runs overlap and are not a full
compatibility pass. Independent review, repository Ruff, compilation,
dependency integrity and whitespace checks pass. Fresh final-head Windows
compatibility and Windows/Linux package validation remain required.

The release automation now establishes the immutable `v0.8.0` baseline in the
existing content-write publication job after compatibility and package identity
checks, before channel publication. It verifies the exact main revision, complete
Git ancestry, both packages and staged manifest, then creates only an absent tag
and reads it back. Existing tags are never moved or deleted; later versions must
match the baseline-derived commit count. First bootstrap requires unambiguous
prior-series publication evidence, so an absent tag after a successful 0.8
publication fails closed instead of resetting the version sequence. Repository
and updater destination checks bind the inputs to this same release channel.
No new credential, workflow permission, hardware behavior or deployment is added.
The final focused baseline/release/publisher/metadata/version run passes 362
tests. An additional raster-dialog/version/package-boundary run passes 49 tests
with nine expected Windows-only skips. These selections overlap earlier checks.
A read-only live-service preflight verifies the current 0.7.308 stable manifest
and its published predecessor `50b2798` against the bootstrap guard. Present
local baseline tags must agree with the remote peeled commit, including when
divergent ancestors would coincidentally produce the same version count.
Independent review, repository Ruff, compilation and whitespace checks pass;
final remote compatibility and package validation remain required.
The existing POSIX compatibility selection also passes locally: 1,481 passed
and 23 skips in 192.10 seconds. Twenty-one skips require PowerShell unavailable
in this cloud environment; two cover Windows-only junction/redirector behavior.
This does not substitute for the hosted POSIX run with its full installed tools.

The source series advances to 0.8, with immutable `v0.8.0` intended for the exact
final main release revision. Untagged preparation and that final tagged revision
both resolve to 0.8.0; subsequent commits increment the patch. Frozen older builds
continue to report their own embedded metadata. Packaging checks compare the
Windows installer product version and bundle metadata, the Linux AppImage's
extracted metadata, and the final manifest against the expected version and exact
revision. Both package validation workflows run without starting E3 or publishing.
The publisher retains its full compatibility gate and verified manifest switch.

The three PR55 autosave failures were reproduced in the original test order.
The packaged-entry test failed to own environment variables that were initially
absent, leaking its temporary state scope into subsequent tests. Correcting that
test's environment lifetime changes the ordered result from 2 passed/3 failed
to 7 passed; focused persistence/startup coverage reports 112 passed/1 Windows
symlink-permission skip. Production migration guards and original autosave
assertions are unchanged. Version/identity/updater rollover coverage reports
41 passed. These are focused local Python 3.14 results, not full compatibility.
The combined focused integration run then passed 234 tests with the same one
symlink skip; download progress, all historical project fixtures and the unchanged
raster-dialog module passed another 43 tests. Repository Ruff, application and
changed-test compilation, and whitespace checks passed. The initial package-test
attempt hit sandbox temporary-directory setup errors; an explicit writable
workspace base directory resolved those setup errors without test changes.

The first remote candidate `e250d65` ran both PR and manual exact-head checks.
Both POSIX runs passed 1,502 tests with two skips; both Linux AppImages compiled
and passed their embedded 0.8.0/revision checks. Both Windows core runs reported
7,093 passed, 169 skipped and one failure: the setup runbook still named 0.7.x.
That applicability label is now 0.8.x. Both Windows installers compiled, but
the new identity gate rejected Inno Setup's fixed-width ProductVersion padding.
Read-only inspection of an existing Inno 7.1 installer and the compiler source
confirmed trailing ASCII spaces; the shared PE reader removes only that padding
and logs the raw value. JSON identity checks stay strict. These failed attempts
remain recorded; fresh full CI and package checks are required for the correction.
Both first desktop runs on Python 3.12/Qt 6.12 completed with 8,656 passed,
69 skipped and only the same runbook assertion; neither reproduced the earlier
native crash. No failed run was retried or cancelled to obtain these results.
The correction passes 71 focused metadata/gate/runbook checks and nine real
Inno/helper checks, including relative and long PE paths and both PowerShell
versions. Independent review, Ruff, compilation and whitespace checks pass.

Corrected candidate `063a6b5` passed both real Windows and Linux package checks,
both Windows core runs (7,100 passed/169 skipped), both POSIX runs (1,502
passed/two skipped) and lint. Its PR desktop run passed 8,663 tests with 69
skips, but its manual exact-head run reproduced the native raster-dialog crash
(8,662 passed/69 skipped/one failed). This remains a blocking result, despite
the passing PR run; neither attempt was retried or cancelled.

Investigation identified the documented PySide 6.12.0 nested-layout ownership
regression [PYSIDE-3479](https://github.com/qtproject/pyside-pyside-setup/commit/34adf9a2b0229f7f314de49347a7647485c647c8).
The raster dialog used the affected populate-then-attach construction pattern.
Its two empty inner layouts now attach to the dialog's outer layout before
adding their groups, avoiding that faulty ownership-transfer path. Regression
coverage inspects original group wrappers before any hierarchy query can repair
ownership. This source-level match does not by itself prove the native crash's
cause; fresh complete Qt 6.12 CI and package validation remain required. No
dependency pin, worker retry, assertion removal or test skip is introduced.
All 11 dialog tests, including the ownership regression and ten unchanged
preview/acceptance/worker tests, pass with installed Python 3.14/Qt 6.11.2.
Repository Ruff, compilation and whitespace checks pass. These local results
do not replace the pending Qt 6.12 compatibility run.

Both first-attempt desktop suites for `eb73f67` completed on Qt 6.12 without
the native crash, including the new ownership regression. Each passed 8,663
tests with 69 skips and one controller-test failure: the status-diversion
scenario exhausted its 20 ms command budget, while the duplicate-ACK scenario
quarantined at the post-terminal deadline before classifying the third frame.
Those two queries now use a one-second test budget, retaining their exact
payload/error, state and quarantine assertions. Shared fixture defaults,
missing/late-ACK tests and every production deadline remain unchanged.
The manual core run passed 7,100 tests/169 skips; the PR core run passed 7,099
with the same skips and one PowerShell helper process timeout. Its bounded
test budget is now 60 seconds with timestamped stderr phases and captured
timeout diagnostics; the original slow phase is unknown. No retries or skips
were added. Both POSIX runs passed 1,502/two skips, both lint runs passed,
and all four actual package identity checks passed. These failed attempts
remain recorded; the test corrections require fresh complete validation.
The focused correction run passes all 146 controller-session tests and nine
real Inno/helper tests with installed Python 3.14 dependencies. Independent
review, Ruff, compilation and whitespace checks pass.
These controller-query and PowerShell budgets are test scheduling allowances;
they do not relax production controller deadlines, package identity checks or
controller safety assertions. PR #57 separately corrects product updater
operations with bounded and cancellable behavior. Two Qt 6.12 runs without the
native crash do not establish its cause or prove an intermittent fault eliminated.

Candidate `8929f5a` passed its complete manual compatibility run: Windows core
7,100 passed/169 skipped, desktop 8,664 passed/69 skipped, POSIX 1,502 passed/two
skipped, and lint. All four real package checks passed. Its PR core, POSIX and
lint checks passed, but the desktop run had one browser-placement harness
timeout (8,663 passed/69 skipped). Node remained alive after 20.047 seconds;
file-backed stdout/stderr were empty, including the first JavaScript startup
marker. The runtime version and slow phase are unknown. That positive scenario
now has a bounded 60-second process allowance, retaining natural zero exit,
exact completion and all behavior assertions. The helper's default 20 seconds
and deliberate hang/negative tests remain unchanged. This is not a proven
Node hang repair and changes no browser product code. Neither full desktop
run had a native Qt failure. All these results precede the PR #57 reconciliation
and do not validate the new combined tree.
All six browser-harness checks pass locally with Python 3.14/Node 24.19,
including the unchanged real 20-second hung-child rejection and cleanup.
Independent review, Ruff, compilation and whitespace checks pass.

Review also found that Linux updater restart inherited the previous build's
state overrides. Both platforms now prepare a fresh update-process environment,
preserving the genuine user profile while removing prior per-launch state,
config, credential and build overrides before the new version selects its scope.

The pre-existing native raster-dialog crash seen on Windows Python 3.12/Qt 6.12
has not been reproduced with installed Python 3.14/Qt 6.11.2 dependencies:
10 original dialog tests and a separate 50-lifecycle probe passed. No proven
native-crash repair, retry policy, assertion weakening or test skip was added.
Exact candidate CI, package builds, independent final review, main merge, tag
and publication verification remain pending. Historical project schema 1-5
fixtures remain intact. No installed app, launcher selection, calibration,
hardware or Pi deployment was changed by this integration.

## Updater stall recovery - published as 0.7.308 (2026-10-16)

This is the verified PR #57 baseline, recorded by documentation-only PR #58
at main `5447c0927f65a1832ecb6d1cf2c6d89bc2f3c03e`. It supersedes the earlier
source-only checkpoint; combined 0.8.0 candidate validation remains separate
and is tracked above.

PR #57 is merged into main at 50b2798 after compatibility and packaging passed.
The repair starts from main 718e931 and includes existing progress change 986525a
without replacing newer main behavior.
The unchanged installed normal E3 0.7.153 had repeatedly remained at Downloading
and verifying for ten minutes per the operator. Its retained older package
partial is 63,963,136 / 220,077,007 bytes. A later real in-app retry fetched and
verified 0.7.301 in about 29 seconds. That retry did not establish a repair;
installation was not approved or performed in this investigation.
The operator subsequently confirmed the progress animation kept moving during
failed attempts, consistent with a blocked background operation rather than an
observed whole-UI freeze. Read-only Windows network logs show a disconnect at
13:14:42 and reconnects at 13:15:30-36, after the retained partial's 13:12:33
last-write timestamp; this does not establish the cause of that earlier stall.

A concrete timeout defect is reproduced against a loopback TCP server using
the exact historical download_update function from bc86c8912ef2: bytes arriving
every 50 ms keep a 200 ms socket timeout alive, and the 1 MiB buffered read
delivers no progress until all 32 test bytes finish at 1.579 seconds (1.583 total).
There is no overall deadline, independent dialog watchdog or cancellation in
that installed updater. This establishes a reproducible mechanism for a
long-lived downloading dialog, not proof of the original network condition;
those attempts lack download-stage logs. No lost worker completion is reproduced. The manifest check has the same
unbounded response-read exposure; its UI now has a 75-second deadline, Cancel
check, and stale-result rejection, including while queued behind another task.

The corrected source combines the existing available-data progress reads with
a 45-second no-progress GUI watchdog, a 15-minute overall bound, Cancel download,
cooperative worker cancellation, unique partial files and active-dialog callback
checks. The same trickling server now delivers progress at 3 ms and expires at
306 ms with a 300 ms test budget. A blocked connection/header worker cannot keep
the dialog open, initiate a late install or delete a subsequent attempt's partial.
Network/disk calls may unwind later; the UI does not wait for them before returning
control. Size/SHA-256 acceptance and normal installer handoff remain mandatory.
Per-attempt .download.json records retain phase/byte counts/time/outcome, while
<package>.last-failure.json records GUI failures even if the worker is stuck.
The desktop update pipeline is the only affected product behavior; project,
browser, machine, motion, arming and laser paths are unchanged.

Windows Python 3.14 focused verification passes 98 tests including 24 new stall,
cancellation, overlap and actual queued Qt-worker checks, existing installer
handoff, and controller-task shutdown. The initial sandbox run passed 66 checks
and failed the loopback test because Windows sandbox networking forbids its
socket; the unchanged test passes with loopback access. Repository Ruff,
application compileall and whitespace checks pass. Real-network retrieval through
the corrected downloader verifies all 220,121,914 bytes of public 0.7.301 with
SHA-256 9ee5a6fe3e48e29b94d25cffdbebae3ac2ba5d102cf9d4bf60243d251681cecf
in 33.491 seconds. The deterministic before/after script is
scripts/reproduce_update_trickle.py; ignored measurements and downloads are under
build/updater-stall-evidence. This is source/offscreen and real-network
verification; no frozen corrected GUI or physical hardware test is claimed.
Compatibility CI run 38961543555 passed: Windows Python 3.12 desktop 8,577
passed / 69 skipped; Windows Python 3.10 core 7,003 passed / 182 skipped;
POSIX 1,502 passed / 2 skipped; repository Ruff passed. Main publication run
38963421297 passed for merge revision 50b2798 and published normal development
update 0.7.308. The public manifest selects that exact revision and offers it to
the installed 0.7.301 metadata. A fresh public download through the corrected
updater verified 220,107,788 bytes in 30.230 seconds with SHA-256
4bba175d6e16d27ead27fb58681a3591b9b07ce45ccb94d4f1d3ee70c2eb9a17.
That installer was not run; installation through E3 remains an operator action.
The repaired branch has been deleted after merge.
Review also covers delayed timer delivery at result
acceptance and blocked diagnostic writes: deadlines are rechecked before
acceptance, and failure-log writes never run on the GUI thread. Offscreen visual
inspection with the installed Segoe UI font passes. No installed bundle, permanent launcher selection,
configuration or hardware was modified by this repair.

A canonical local build attempt was refused before admission because managed
container trc/E3/.e3-builds changed metadata during inventory; no guard was
bypassed and no cleanup was performed. Hosted packaging at intermediate
3166c7c passed (run 38959853245). Final packaging at 6b98f16 also passed
(run 38961534822): installer metadata and PE ProductVersion both report
0.7.307, metadata names exact revision 6b98f16dd97a5903854332c2d239eafefbe1bc6c,
size is 220,076,933 bytes and SHA-256 is
386a76916c51b71de7e34d2d75c7b297ddbaafa8ad45096fe5c216fa0421250c.
The standalone installer was inspected but not run. Normal installed E3 now
reports 0.7.301; that build predates this repair. Reproduce the loopback evidence
from the checkout root with python -m scripts.reproduce_update_trickle so an
editable installation from another worktree cannot shadow the corrected source.


## Update download progress (2026-10-16)

Isolated branch codex/update-download-progress replaces the desktop download
spinner with manifest-sized progress, downloaded/total bytes, percentage and a
rolling three-second transfer speed. The offer shows total size before download.
Available-data reads report slow transfers promptly; speed falls to zero during
a stall. A full bar says verification/saving is pending, never that an unchecked
package is ready. Exact size/SHA-256 rejection and installer handoff are preserved.

Windows Python 3.14 focused updater coverage passes 51 tests, including actual
offscreen Qt dialog construction, worker reporting, large byte counts, rate/stall
rendering, success/failure cleanup, corrupt/truncated/oversize rejection and
existing installer handoff. Repository Ruff, application compileall and visual inspection of the offscreen
dialog with the installed Segoe UI font pass. No interactive GUI, frozen installer,
real network
download or hardware verification is claimed. Compatibility CI/integration pending.
Automatic approval review blocked the GitHub push because uploading repository
source/documentation to origin requires explicit user authorization. No push,
remote CI, main merge, publication or installed application replacement occurred.
Existing shared checkout changes and other branches remain untouched.

## Permanent DEV TEST folder repair installed (2026-10-17)

The recurring native Import raster image error was a missing Desktop under each
new version/revision's private USERPROFILE. Earlier one-scope junction repairs
were workarounds and did not repair the launcher. The permanent launcher now
prepares native Desktop/Documents/Downloads/Pictures/Music/Videos junctions for
every profile using Windows known-folder targets, preserving OneDrive redirects
and original user-folder identity on launcher re-entry. AppData/config/data
remain isolated. Conflicting existing paths are never replaced.

Installed launcher source is codex/dev-test-known-folders / 934e893a860c7d3f421221aca677683c9041d94d,
built successfully by Windows CI run 39034148895. Exact installed EXE SHA256:
2d6102c3aa1c52b11890bd4c64fb15143daa20a39d42c0d0a85b847401a605b9.
Backup: C:/Users/lukel/Documents/E3 Dev Test/launcher-backups/known-folders-20261017T125212Z.
The permanent path, orange identity, shortcut, selected 0.8.2 feature pointer,
selected application EXE and build-info were preserved; the open E3 process was
not closed. Its missing Desktop junction and other user folders were repaired
in place so the current dialog can retry immediately.

Verification: 59 focused Windows launcher/state/folder tests passed; one existing
symlink-privilege test skipped. Ruff/compileall passed. CI built the actual frozen
launcher; a harmless C# child verified native shell folder availability through
two successive isolated versions (0.7.153 and 0.8.999), all real folder targets,
and unchanged seeded application state. This is frozen-launcher/native-shell
verification, not an interactive click test of the user's open import dialog.
Evidence: ignored build/known-folder-frozen-smoke-final/result.json and
build/launcher-known-folders-install.json. The first smoke harness used a fake,
nonexistent Windows profile and timed out at an error; the corrected harness
retained real Windows profile identity while isolating all application state.

Local packaging was refused by the 8 GiB managed build budget, so the normal
hosted-CI packaging path was used without deleting unrelated artifacts or
bypassing local storage checks. An initial push was rejected by automatic review;
read-only verification of the user's authenticated GitHub ownership and existing
AGENTS push instruction allowed the retry. No secrets or local state were pushed.
The isolated repair branch extends the installed version-isolation branch;
merge into main remains gated on integration and full compatibility CI.


## DEV TEST native folder repair (2026-10-17)

The isolated launcher's USERPROFILE omitted Desktop, causing recurring native
file-dialog failures for each new build identity. Launch preparation now creates
native junctions to the user's actual Windows Desktop, Documents, Downloads,
Pictures, Music and Videos when available, using known-folder APIs so OneDrive
and other redirections are respected. AppData, config, calibration and legacy
application state remain isolated. Existing conflicting paths fail without
replacement. No per-version hard-coded folder workaround is needed.

58 Windows launcher/state/folder tests pass; one pre-existing symlink test skips
because symlink privilege is unavailable. Ruff and focused compileall pass.
The installed 0.8.2 scope's missing Desktop junction was repaired without closing
E3. Local build admission hit the managed pool budget; Windows CI packaging and
frozen two-version verification are pending. This branch extends the installed
version-state-isolation launcher and carries the ctypes HRESULT portability fix.


## Regular E3 0.7.153 restored; launcher isolation installed (2026-10-16)

Regular E3 opens again at its existing version **0.7.153**, revision
`bc86c8912ef2919ca5f5938153539cbab2ba2580`. The installed executable and adjacent
build metadata are unchanged. Recovery restored only `config/network-local.json`
and `data/machines.json` from their verified `before-x-clearance-20261015.bak`
files. The only semantic differences were four added
`machine.raster_travel_envelope` fields that the old version cannot parse.
The selected machine, every supported machine/laser/camera setting and all
calibration files were preserved. Newer raster-travel evidence remains in the
separate test state.

The repair backed up all **245 non-cache regular-state files** under
`C:\Users\lukel\Documents\E3 Dev Test\recovery-backups\20261016T184144549918Z-regular-0.7.153`.
Its `recovery-report.json` confirms that only those two files changed during the
transaction and all other regular state was unchanged. Installed EXE SHA-256:
`a28bf86ef5a272a92840d35f10782a2985a58bdb047664fefcf7ed1acb86fd54`.
Build-info SHA-256:
`693b561408653df73408e3cec16d891c0ed7679a6a7024061423bd5bad58ebf6`.

The actual installed EXE was then launched interactively. Its main workspace
displayed version 0.7.153 / build bc86c891 with the existing Ender 3 Tailscale
profile. Camera status was ONLINE with a rendered bed image; the Pi was reachable
in VIEW ONLY. No controller connection, Home, arming or job action was requested.
The application was left open. A subsequent inventory check confirmed unchanged
configuration, registry, calibration and binary hashes. Normal startup rewrote
the SQLite materials file, but a read-only logical comparison found all 14
material rows (13 built-ins and one custom), all 13 seed-history entries, the
sequence record, schema and indexes unchanged. These are interactive startup
and remote-view observations, not physical motion, laser or calibration-accuracy
qualification. No Pi software or firmware was changed.

Modern settings and calibration were copied and verified under the permanent
launcher's `state/` directory for 0.7.292, revision
`c5cb9d5b16f740c087aac58894307c6ac508c65b`. The existing selected 0.7.300 scope,
revision `d154784fadf9ab6b4a2e157724d584d926017697`, inherits that copy. Neither
selected feature executable was rebuilt or upgraded by this repair.
Each actual state root is `state/<version>-<revision>/local/E3 Positioning System/`
beside the permanent launcher. Installed future runtime scopes remain under
the native LocalAppData root.

The repaired **E3 DEV TEST** launcher is installed at its existing permanent
path. Its SHA-256 is
`1a0150044c72eed8ac36563b4be2f631930db3d258bb8453c0fd2222198c3da4`;
the previous launcher is preserved under
`C:\Users\lukel\Documents\E3 Dev Test\launcher-backups\20261016T184135650812Z`.
An actual frozen-launcher run against a harmless C# probe verified private child
profile/config paths, copied calibration, unchanged source state and private
build metadata with an empty update-manifest URL. The selected application's
original binary and metadata remain intact. Evidence is in the original
checkout's ignored `build/regular-e3-repair/frozen-launcher-smoke-01/result.json`.

Exact 0.7.153 source also passed three real Qt offscreen window scenarios:
an unreachable Pi, an incompatible `E3MACHINE/999` response and a missing
Pi-owned-job capability. Each runtime stayed RUNNING with controller controls
disabled; rectangle create/undo/redo/save/reload worked and all calibration
loaded. Original copied config/data hashes were unchanged. Fake RPC/camera
responses, connection blockers, hardware-disabled operation, laser lockout and
owned test INI preferences kept these checks isolated; zero network connections
were attempted. This is separate exact-source/offscreen evidence, not a claim
that the installed binary was exercised against those three Pi failures.
Report: `build/legacy-pi-probe-436e754037264aa7a3ee32b07819acac/result.json` in
this isolated worktree. Eleven recovery-helper acceptance/rejection/rollback
tests, helper Ruff and compilation also pass.

Source now implements one-time state copies per desktop build/source checkout,
a successful-installed-state pointer, private new Qt preferences and scoped
credential loading before packaged startup. The launcher's separate
`last-prepared-test.json` carries settings only to strictly newer numeric test
versions after a complete snapshot, before the child starts. It records
preparation, not application or physical-test success; exact older scopes remain
independent. Existing frozen Qt window/trace registry preferences remain shared.
User-selected project documents retain their versioned schema behavior, and
explicit deployment overrides remain explicit.

The complete local Windows Python 3.14 run (`pytest -q -n 4`) passes
**8,590 tests / 44 skipped** in 715.40 seconds. Collection preceded the two new
packaged-entry tests; the separate entry/deployment/state run passes **23 tests /
1 Windows permission skip**, covering the final credential-ordering change and
explicit process overrides. Repository Ruff, compileall and whitespace checks
pass on the final source. Full Windows Python 3.10/3.12 compatibility CI and
source integration remain pending at this local checkpoint. Live recovery,
permanent-launcher installation and interactive regular-EXE startup are complete.

## DEV TEST 0.7.300 - selected; startup compatibility verified (2026-10-16)

Permanent **E3 DEV TEST** now selects **Desktop UI and cleaned-image tracing**,
version **0.7.300**, exact frozen revision
`d154784fadf9ab6b4a2e157724d584d926017697`, from `codex/dev-test-startup`.
Target:
`C:\Users\lukel\.codex\worktrees\desktop-ui-polish\E3\.e3-builds\windows-windows-9f3bfbb0ce8c44a79be1c11b40ba0e2f\dist\E3\E3.exe`.
The atomic pointer script and launcher-validator readback pass. The permanent
launcher executable and Desktop shortcut have unchanged SHA-256 hashes; their
previous pointer is backed up in the worktree's ignored `build/` directory.
Reopen the permanent launcher to try the new UI and cleaned-image tracing.

Selecting the latest CI installer exposed a Windows Python 3.12 startup defect:
`ctypes.wintypes.HRESULT` is unavailable there (and on Python 3.13). Both app and
launcher now use the signed Windows `ctypes.c_long` result declaration, retaining
the existing error handling. No permanent launcher rebuild was needed.
Windows Python 3.12 and 3.14 each pass all **40 focused identity/launcher tests**;
Python 3.10 passes four real native API/signature probes. Tests cover isolated
shell32 identity assignment/readback and signed failure results. Ruff, application
compileall and whitespace checks pass. Full
[compatibility CI 38946664841](https://github.com/lukelave-boop/E3/actions/runs/38946664841)
passes: Windows Python 3.12 desktop **8,545 passed / 69 skipped**, Windows Python
3.10 core **6,989 / 164**, POSIX **1,502 / 2**, and repository Ruff. The first
Windows desktop attempt had one unchanged controller timing assertion fail with
the fail-closed quiet-boundary diagnostic instead of the expected unowned-response
diagnostic. Five focused reruns and the unchanged full CI retry pass; a separate
exhausted-deadline probe confirms transport closure and reconnect-required
quarantine. No controller code or rejection assertion was changed.

[PR #53](https://github.com/lukelave-boop/E3/pull/53) merged as
`1661f50c7628b7bfdf41c419e66b6cfbd22dc074`; its tree exactly matches the verified
build source. The final handoff record changes this document only. The completed
feature branch is retired while the detached worktree and selected frozen bundle
remain available to the permanent launcher.

The canonical Windows builder produced the Python 3.14.4 / Qt 6.11.2 app and
successfully compiled its installer with Inno Setup 7.1.0. All **194 frozen
application modules**, the entrypoint and **ten resources** match the committed
revision. Archived controls rendered offscreen using bundled native Qt and passed
ten indicator-state checks and inspector navigation; the render was visually
reviewed. This is frozen-code, native-import and offscreen-widget verification,
not canonical EXE startup, interactive operator or hardware acceptance. No user
QSettings or physical camera/controller services were opened by those checks.

The installer contains exactly all **4,193 bundle files / 860,104,916 bytes**, with
every path and size matching the bundle, including **282-character source paths**.
Its complete compressed-payload integrity test passes. It was neither installed
nor executed. Installer SHA-256:
`cae087f6d403bb624cf67017fe4a4a9819f49b8a0b81c78d235156c3cb1ab69b`.
EXE SHA-256:
`f6cd776cf1c7bd71d6789b9e039cdecf68e4dc08b54571c83b4128655b6e8d16`.

Explicit user-approved recovery removed only the two exited UI/tracing build
reservations (37ab0dd... and 6790c59...), retaining all 8,423 files and the then
current launcher selection. The exact prior accounting state is backed up under
`E3 Build Storage/state-before-ui-trc-reservation-recovery-472e2949669d8e8d.json`.
The new build's final accounting step refused to finalize after detecting changed
metadata in the older trc container, so the canonical command exited unsuccessfully after
successful installer compilation. Its new two-GiB reservation remains retained;
no further recovery or deletion was performed. Twelve later trc snapshots and
full pool inventories were stable, and the old tree fingerprint still matches
its earlier review; the transient writer/cause is unverified. Actual managed
usage is 5,583,915,600 bytes plus 2,147,483,648 reserved, within the unchanged
eight-GiB cap. Independent payload and launcher validation passed as above.

## Windows installer long paths — verified (2026-10-16)

[PR #52](https://github.com/lukelave-boop/E3/pull/52) repairs Windows packaging
with Inno Setup 7+ preflight and explicit portable compiler support. Inno 6.7.3
reproduction confirmed both failure opening a 269-character source and silent
omission beneath long directories. Inno 7 handles source paths; compiler output
paths receive the explicit Windows extended prefix without changing canonical
storage identities. Windows PowerShell 5.1 help-output handling is covered too.

The separate dependency helper pins official Inno 7.1.0 by SHA-256 and valid
publisher signature, then checks the signed compiler's engine version. Builders
still consume existing dependencies and preserve the storage admission policy.

Complete [packaging CI 38942917965](https://github.com/lukelave-boop/E3/actions/runs/38942917965)
passed **17 focused checks** and built **E3 0.7.297** in 7m53s. The exact build
revision is `1fa87be27ce025297561bb6acaf8212d97a8d572` (PR merge ref), whose source
tree matches verified branch head `239feed6a7d8fe08e4b89e7dc48978559e53259c`.
The [installer artifact](https://github.com/lukelave-boop/E3/actions/runs/38942917965/artifacts/12063499803)
contains E3-Setup.exe and build-info.json and expires October 23. Archive SHA-256:
`e8dda14360cdd4d6e70dc9750794f203b1f1dd4542922bcb47bbfc642b6368b3`.

Full [compatibility CI 38942917930](https://github.com/lukelave-boop/E3/actions/runs/38942917930)
passes: Windows Python 3.12 desktop **8,541 passed / 69 skipped**, Windows Python
3.10 core **6,985 passed / 164 skipped**, POSIX **1,502 passed / 2 skipped**, and
repository Ruff. Local Windows also passed **51 builder/storage-entrypoint tests**,
six real compiler/path checks, ten dependency/workflow checks, Ruff and compileall.
An actual Windows PowerShell 5.1.26100.9711 probe selected the compiler, retained
ErrorActionPreference and compiled four fixtures into a 321-character output path
with exact manifest hashes. Hosted tests include that regression plus long source
filenames/directories, spaces, Unicode, missing-payload rejection and drive/UNC paths.

The implementation incorporates cleaned-image tracing from main `b1c6c4b`.
The later main `af0fc78` update and final evidence edits affect CURRENT_STATE.md
only; application, packaging, workflows and tests remain identical to the fully
verified revision. This repair did not change DEV TEST selection, any existing
artifact or lease, or machine behavior. The generated installer was not installed
or run; no physical camera, controller or laser verification is claimed.

## Cleaned-image tracing correction - integrated; previous DEV TEST selection (2026-10-16)

PR #51 merged as `b1c6c4b67a847dd0850acd2f16e15599ea2ce9d9`; the completed
`codex/cleaned-image-trace` branch was deleted locally and remotely.
Automatic preview snapshots the current cleaned grayscale image rather than the
original source. Both outline modes use bounded subpixel mask boundaries, preserving
diagonal foreground connectivity without retracing thin pixel features. Existing
native fitting and intersection rejection remain mandatory. Invalid edits block
both previews. No schema, browser SVG, machine or Pi behavior changes.

Windows Python 3.14 verification passes 183 focused tests, including all
marching-square cases, nested holes/islands, frame edges, noisy masks, one-pixel
whiskers, work limits, cancellation and an actual offscreen automatic-preview
button click on a cleaned gray-background image, image/outline persistence,
linked vectors and raster integration. Repository Ruff, application compileall
and whitespace checks pass. Both actual offscreen preview buttons on the unchanged
operator JPEG produce valid two-contour / 1,790-segment outlines (barrel and
remaining shadow) with unchanged native topology validation. Preview does not
accept the candidate or modify source bytes.

Full [compatibility CI 38939968958](https://github.com/lukelave-boop/E3/actions/runs/38939968958)
passes: Windows Python 3.12 desktop **8,522 passed / 65 skipped**, Windows Python
3.10 core **6,966 passed / 160 skipped**, POSIX **1,502 passed / 2 skipped**, and
repository Ruff.

The previous **E3 DEV TEST** selection was **Cleaned-image tracing**, version
**0.7.292**, exact frozen revision `c5cb9d5b16f740c087aac58894307c6ac508c65b`,
built from `codex/cleaned-image-trace`. Target:
`C:\Users\lukel\.codex\worktrees\trc\E3\.e3-builds\windows-windows-6790c59473ef45a68fb9f546a10af998\dist\E3\E3.exe`.
The canonical Windows builder used Python 3.14.4, PyInstaller 6.22.3 and Qt 6.11.2.
All **194 frozen application modules**, entrypoint and **ten resources** match
the committed revision. The actual EXE passed an isolated offscreen startup:
native Qt Widgets loaded, no traceback or startup-error log, camera autostart
off, motion disabled, and no hardware-enabled process. Atomic pointer update and
launcher-validator readback pass. Save work, close the older application, and
reopen the permanent launcher; no image replacement or re-import is needed.
Source editor renders were visually reviewed. No interactive operator, real
camera, controller or laser acceptance is claimed. Evidence is in the retained
source/build worktrees' ignored `build/` directories. Inno Setup again failed
at the bundled Qt `objects-RelWithDebInfo` path-length limit. No installer is
claimed; the independently verified app bundle is selected. Its files and build
reservation remain retained and counted. EXE SHA-256:
`6ff2cb1fb7e1f10651ae26a08a30cd6adce15fe74b15b9c420b070c76d20f1e1`.

The first packaging attempt used ambient Python 3.13.15 and produced a rejected
EXE: actual startup exposed the existing `ctypes.wintypes.HRESULT` compatibility
gap in `identity.py`. Inno Setup also hit a bundled Qt path-length limit. That
EXE was never selected. Rebuilding the unchanged source in the shorter `trc`
checkout with the established Python 3.14 environment passed startup; this does
not establish support for Python 3.13 frozen startup.

With explicit user approval, identity-checked recovery released only the two
stale two-GiB reservations for completed machine-axis raster and transparency
builds, after verifying their owner processes had exited. The rejected attempt's
own exited build reservation was subsequently released with the same checks.
All artifacts remain and count toward measured usage; no files were deleted.
Accounting backups are `state.before-cleaned-trace-recovery.json` and
`state.before-rejected-trace-build-recovery.json` under
`C:\Users\lukel\AppData\Local\E3 Build Storage`. The running older E3 application,
its reservation, permanent launcher and shortcut, and production E3 were preserved.

## Desktop UI clarity — integrated, previous DEV TEST selection (2026-10-16)

The previous **E3 DEV TEST** selection was **Desktop UI clarity**, version **0.7.283**,
exact frozen revision `ba488ec9fcce4b547464aff0ad563d8823e142ca`, built from
`codex/desktop-ui-polish`. Target:
`C:\Users\lukel\.codex\worktrees\ui\E3\.e3-builds\windows-windows-37ab0dd160f6487b9e35d537fc13d104\dist\E3\E3.exe`.
The atomic pointer script and launcher-validator readback both pass. Reopen the
permanent launcher to inspect the UI. Its launcher, shortcut and production E3
were not replaced. The isolated checkout preserves unrelated shared-tree work.

[PR #49](https://github.com/lukelave-boop/E3/pull/49) merged into main as
`43134e69cfc1a275fa84e6b5204e48b2475311f6`; the completed feature branch was
deleted locally and remotely. It incorporates main through `2420808`, including
transparency and the browser-test completion fix. Runtime source and packaging
at verified head `5dee1dc455bb3881eedf38f98af37fc2969ed1df` match the frozen
`ba488ec` source; subsequent changes were tests and documentation only.

Complete [compatibility CI 38932473837](https://github.com/lukelave-boop/E3/actions/runs/38932473837)
passes on that integrated head: Windows Python 3.12 desktop **8,498 passed /
65 skipped** (963.23 seconds), Windows Python 3.10 core **6,946 passed /
160 skipped**, POSIX **1,502 passed / 2 skipped**, and repository Ruff.
Local Windows Python 3.14 passed the complete desktop selection: **1,616 tests**,
four workers, at `85a1114`. Final trace sizing, normal/enlarged-font navigation,
compact layout, isolated theme probes, application compileall and whitespace
checks also pass. Focused test counts overlap.

The desktop has packaged visible dropdown/stepper indicators, clearer hover,
focus and selected states, a matching dark native palette and a Panels menu
exposing every inspector. Drawing and job actions show names. Cuts labels its
selectors, layer actions, job inclusion and canvas visibility. Units,
transparency percentages and trace-slider values accommodate visible arrows
at normal and enlarged font sizes. The engraving editor groups Clean image,
Outline and Cut path, with named tools, Exclude/Restore choices, contextual
instructions and explicit preview/draft feedback. Source pixels, processing,
persistence/schema, machine authority and the browser SVG pipeline retain their
behavior. See [UI guide](docs/DESKTOP_UI.md) and [editor guide](docs/ENGRAVING_IMAGE_EDITOR.md).

Frozen verification matches **193 application modules**, entrypoint and **ten
resources** against the committed build source. Native bundled Qt 6.11.2 imports
pass. Archived theme/controls render offscreen with all four SVG indicators,
ten enabled/disabled indicator checks, confirmation filter and Panels navigation
passing. EXE SHA-256:
`eb5a0c7640eff0abbe215e25803879553c4899bdcd00afa2425bd59e44d85a83`.
Source simulator renders were inspected at 900x680, 1080x780 and 1600x900, plus
compact image-editor and enlarged-font checks. Settings/data were isolated,
camera autostart off, motion disabled and hardware_enabled=False. The initial
archive harness crash was reproduced as its replacement of native QSettings;
retaining native Qt types and isolating settings paths resolves it without a
product change. Evidence remains under the source checkout's ignored `build/`.
These checks did not launch the canonical frozen EXE or establish interactive
operator, real camera, controller or laser verification. No Pi update occurred.

The canonical Windows builder produced the selected app bundle, but Inno Setup
failed at a bundled Qt dependency's Windows path-length limit. No installer is
claimed. That failed build's files and reservation remain counted and retained;
storage policy was not bypassed. Before this build, the user explicitly approved
recovery of this task's earlier verified-empty reservation
`windows-53d8a8f697e5425eb10a20167b300e99`. The identity-checked recovery backed
up accounting and removed only that reservation, preserving every artifact and
other state field. No artifacts were deleted.

Test reliability work retains all behavior assertions: new Qt probes isolate
global styles/fonts and delete only owned widgets; the compact-layout regression
specifies its enlarged font and settles startup; the probe failure fixture uses
a deterministic clock instead of a 2ms wall-clock deadline. The latter's 75
focused checks pass with explicit timeout/rejection evidence. Earlier CI failures
are recorded in runs [38926805559](https://github.com/lukelave-boop/E3/actions/runs/38926805559)
and [38929737660](https://github.com/lukelave-boop/E3/actions/runs/38929737660).
No production controller code changed, and the original native Qt cleanup crash's
sole cause remains unproven despite subsequent passing isolated/full runs.

## Browser CI subprocess completion (2026-10-16)

PR #47 merged as `fc9a0e369d7a9f05a1770b8f8b892205a7832300`. Its
[publisher run 38918868217](https://github.com/lukelave-boop/E3/actions/runs/38918868217)
passed its compatibility gate and published Windows/Linux packages. Separate
[main CI 38918868369](https://github.com/lukelave-boop/E3/actions/runs/38918868369)
failed the Windows Python 3.12 browser placement test at its 20-second Node
subprocess deadline after 8,458 passed and 65 skipped tests. The same timeout
predates PR #47 (see the PR #44 outcome in `docs/RELEASE_REVIEW.md`).

The failed log stops while Python joins a stdout pipe reader. Its displayed
return code 1 is recorded after timeout termination, not evidence of a JavaScript
assertion failure. It does not establish whether Node startup, child execution,
or pipe completion stalled. Seventy-two unchanged local harness runs passed;
the lower-level cause of that historical timeout remains unproven.

An injected unresolved Promise exposed a separate confirmed defect: the original
return-code-only harness could pass without finishing its asynchronous assertions.
The test now requires an explicit completion marker and a natural zero exit,
rejects unfinished/rejected scenarios, and records Node version/start, elapsed
time, process status before termination and bounded cleanup diagnostics. File
captures remove the Windows pipe-reader EOF dependency. The 20-second deadline
and every original browser scenario assertion remain unchanged. Real-child and
injected cleanup-failure regressions cover the timeout/reaping contract.

The revised original scenario passed another 60 local serial/concurrent runs on
Windows Python 3.14.4 / Node 24.19.0. Seven focused placement/numeric-entry tests,
repository Ruff and application compileall passed. Independent diff/safety review
passed. Full Windows 3.10/3.12 plus POSIX CI results are tracked by the fix PR.
These local checks do not
establish the historical timeout cause or replace the supported CI tier.
This change affects only test infrastructure and this evidence record; runtime,
project formats, machine configuration and the selected DEV TEST are unchanged.

## Previous transparency DEV TEST handoff and integration (2026-10-16)

The previous **E3 DEV TEST** handoff selected **Selected-object transparency**, version
**0.7.272**, exact frozen revision `5fa335baa43f98a5510f010352aa2718b635cf1c`,
from branch `codex/selection-transparency`. Target:
`C:\Users\lukel\.codex\worktrees\selection-transparency\E3\.e3-builds\windows-windows-102bb1d638804e238374e298ac2df49b\dist\E3\E3.exe`.
The validated atomic pointer script and launcher-validator readback both pass.
Reopen the permanent E3 DEV TEST launcher, select artwork and adjust Transparency
above the viewer; 0% is fully visible, 100% hides artwork but keeps selection
cues, and Reset all restores every object. This changes viewing only.

[PR #48](https://github.com/lukelave-boop/E3/pull/48) merged into main at
`2748f7b101136348684f106b3cb50af3773910e6` after complete
[compatibility CI 38922995164](https://github.com/lukelave-boop/E3/actions/runs/38922995164)
passed on the exact runtime revision: Windows Python 3.12 desktop **8,487 passed /
65 skipped**, Windows Python 3.10 core **6,941 passed / 158 skipped**, POSIX
**1,502 passed / 2 skipped**, and Ruff. The local 78 focused Windows offscreen
checks, repository Ruff and application compileall also pass. Synthetic viewer
screenshots were visually inspected at normal and compact widths. No interactive
operator, real camera, controller or laser test was performed.

The canonical Windows builder produced the direct frozen EXE. All **193**
archived E3 modules, its entrypoint, three resources and metadata match the
committed source. EXE SHA-256:
`c7b71fbfbad042873b550f3003711f7b820fe9227ca7d6135c78b039b42f3db5`.
Isolated archived-code and bundled native Qt 6.11.2 imports pass, including the
new viewer control. That smoke constructed no QApplication/runtime, opened no
QSettings and launched no E3 executable; full frozen GUI startup is unverified.

Initial build attempts were refused before admission while a Python process
could not be inspected. After process inventory recovered, the unchanged guard
admitted the canonical build. Inno then hit the previously recorded long Qt
assetdownloader `.cpp.obj` path error. Both source files exist; no installer was
produced. The failed managed lease/reservation remains intact. This installer
limitation is separate from the verified direct EXE selected for DEV TEST.
No protection was bypassed, existing processes were not stopped, and the normal
E3 launcher, permanent DEV launcher executable and shortcuts were unchanged.
The integrated feature branch can be removed while retaining this selected build
and ignored evidence under the attached worktree's `build/` directory.

## Main viewer object transparency (2026-10-16)

Branch `codex/selection-transparency` starts from integrated main `fc9a0e3`.
The main desktop viewer now has a Transparency slider/percentage field and
Reset all. Percentages apply to selected images and vectors, including multiple
or locked selections; differing values display Mixed. Viewer-only state survives
same-document refreshes, deselection and delete/undo, then resets on project
replacement. Painter opacity leaves hit testing and selection cues usable at
100%. Camera opacity and toolpath overlays are independent. No project schema,
history, image processing, generated program or machine behavior changes.
The browser single-SVG pipeline is unaffected. Unrelated shared-checkout edits
and existing feature checkouts are preserved.

Local Windows Python 3.14 verification: 28 new focused tests pass, including
actual raster/fill/line rendering, fully transparent click selection, mixed-value
numeric and slider input, invalid input rejection, lifecycle retention/reset,
and unchanged serialized project/G-code. Existing workspace raster/native-path/
trace selection coverage passes 19 tests; context bar/dock layout/object handles/
drafting coverage passes 31 tests. Repository Ruff and application compileall
pass. Synthetic viewer renders were visually inspected at 900 and 570 pixels
wide; controls fit and artwork fades while selection handles remain clear.
Independent review found a mixed-selection keyboard Home edge, corrected and
covered by an actual key-event regression. No further actionable issue remains.
These are automated offscreen widget checks, not interactive operator,
real camera, controller or laser tests. Frozen build, remote compatibility and
operator verification are pending at this source checkpoint.

## Machine-axis raster generation (2026-10-16)

Branch `codex/machine-x-raster` retains the integrated surface-travel and
upload/pause/Start work. Integration PR #46 is merged; raster
[PR #47](https://github.com/lukelave-boop/E3/pull/47) now targets `main`, whose
integrated source tree matches the prior `6d078f3` base. Runtime revision
`47b381bc05cce422f49e50edff2d8e4bc9d30d0e` generates raster scan angles relative
to machine X: 0 degrees holds Y constant through each sweep while image/vector
artwork retains calibrated honeycomb placement. Explicit nonzero raster angles
remain selectable. Fill stays project-relative. Persisted values/schema and
already prepared or running programs are unchanged. The browser single-SVG
pipeline is unaffected.

A shared angle resolver feeds exact image/vector sampling, aggregate limits,
and advisory preflight. Exact cardinal trigonometry retains boundary rows;
placed cardinal rows share one perpendicular coordinate to avoid output-rounding
micro-steps. Real direction mismatches reject. Local, placed, spot-corrected,
verified-surface and travel-envelope checks remain authoritative, as do laser-off
runout and existing machine execution gates.

Local Windows Python 3.14 verification passed 174 toolpath/machine-axis tests
and 118 advisory-preflight tests. Raster/surface/continuity/golden/power coverage
passed 276 checks; its historical-angle fixture was adjusted explicitly and
verified in the subsequent 105-check surface/desktop/preflight run, including
offscreen widgets. These suite counts overlap. Repository Ruff and application
compileall passed. Independent static review found no actionable issues.

Offline regeneration of the latest saved project with its saved calibration
and configuration produced 1,681 alternating raster rows at 0.100 mm pitch.
All 1,216,331 sweep segments had exactly zero Y change. The digest of all 2,274
powered cut segments matched the baseline, and input/model hashes were unchanged.
Commands changed from 1,223,350 to 1,223,660 (+0.0253%); bytes from 37,042,686 to
37,323,927 (+0.759%). Baseline/feature timings were 112.28/107.40 seconds during
concurrent packaging and do not establish a speed improvement. This is offline
regeneration, not inspection of the exact program currently running.

The frozen **0.7.267** bundle matches runtime revision `47b381bc`: 192 archived
E3 modules, its entrypoint, three packaged resources and build metadata passed
exact committed-source verification. EXE SHA-256 is
`8a52d48444b74fef7e49c0116dd3436faca40decbe5a61c60c6ed9204b443106`.
An isolated Python child imported the archived code and bundled native Qt 6.11.2
extensions successfully. This import smoke constructed no QApplication/runtime,
opened no QSettings and requested no hardware or network access. The canonical
EXE and full frozen GUI were not launched: native QSettings are shared with the
current application, and this packaged entrypoint ignores CLI flags.

PyInstaller completed the bundle, but Inno Setup failed while compressing the
long Qt QML `QmlAssetDownloaderPrivateplugin_init.cpp.obj` path with "The system
cannot find the path specified." Both collected Debug/RelWithDebInfo files exist;
installer publication is not verified. The failed managed-build lease is not
reported as successful or removed. This installer failure is separate from the
verified direct EXE used by DEV TEST; no packaging guard was bypassed.

The permanent **E3 DEV TEST** pointer was selected through
`packaging/set_dev_test_feature.py` and its validated atomic readback matches
version 0.7.267, runtime revision `47b381bc`, and this exact target:
`C:\Users\lukel\.codex\worktrees\machine-x-raster\E3\.e3-builds\windows-windows-74fb916504dc4676bcbe689659f1dd75\dist\E3\E3.exe`.
Selection applies to the next launcher invocation only. No EXE was launched,
no current process was replaced, and the current job remains untouched.

[Compatibility run 38912570992](https://github.com/lukelave-boop/E3/actions/runs/38912570992)
passed Windows Python 3.10, repository lint and POSIX checks. Its initial
Windows Python 3.12 desktop job failed with a native Qt access violation in
`test_raster_vectorize_dialog.py::test_dialog_previews_controls_stats_and_acceptance_contract`
after 8,458 passed and 65 skipped tests. A test-only cleanup change now delivers
DeferredDelete to each owned dialog while QApplication remains alive; all ten
focused dialog tests pass with zero surviving dialogs, and 28 related checks
pass. That does not establish
the cause of the CI crash. The complete compatibility merge gate for the final
test/documentation head is tracked by PR #47; no full-green claim is made here.
The frozen application retains runtime revision `47b381bc` because subsequent
changes concern test cleanup and evidence only.

Interactive GUI, real camera, controller, laser and physical engraving
acceptance remain pending. No active machine configuration, calibration, Pi
software or running application was changed. Use E3 DEV TEST after the current
job has finished to test the selected build.

## Integration context (2026-10-16)

Draft integration PR: https://github.com/lukelave-boop/E3/pull/46.
The integration preserves all three remaining remote histories and the exact
surface candidate, with a narrow receiver fix found during independent review:
validated paused Door telemetry no longer fills an ordinary command's bounded
reply queue during a long pause. ACKs, payloads, resume status, malformed/fault
handling and the queue bound remain intact. Simulated long-pause Resume/STOP and
receiver tests pass 45 checks, including eleven new regression cases. No physical
pause behavior is established by these tests.

Five static project fixtures were produced by the original schema 1-5 serializers;
25 new tests cover forward reading, data/geometry preservation, explicit saves,
backups and autosave. Together with current project IO/model tests, 156 checks
pass on local Windows Python 3.14.4. Canonical preview goldens pass all 36 checks
without changing main's expected files. These focused/local results are not the
required full Windows Python 3.10/3.12 or expanded POSIX CI result.

The main CI investigation also found fragile Qt test lifetimes and shared OS
cursor dependence. Tests now explicitly destroy dialogs while their application
and event filter live, and deliver the same polygon mouse event deterministically.
All 51 focused offscreen widget tests pass locally; the Qt 6.12 CI crash was not
reproduced on local Qt 6.11.2, so final exact-head CI remains mandatory.

This integration combines current main with the remaining feature work.
Merge-wide verification, the exact pushed-head CI result and publication outcome
must be recorded separately; the dated branch results below are historical
snapshots, not a claim that this integration has passed or been published.

The operator-supplied context identifies the installed desktop/Pi pair as
DEV TEST 0.7.237 with surface-travel revision
`e067cf04361fa20cd9238a9be6538dfddf8bce8b`, including pause/upload/Start runtime
`99544e44ae0e50f37101fba4053a584d3b723942`. This integration has not independently
inspected that installation or changed calibration, launcher selection, Pi
software or hardware. Older handoff statements below refer to their recorded
revision and date, not to the current selected build.

Newer versions must continue opening projects from every older supported schema.
Saving schema 6 is allowed; older binaries are not required to open schema 6.
Main's exact-commit compatibility gate, gated release publisher and preview
metadata contract remain authoritative.

## Default packaging storage guard (2026-10-16)

The normal Windows installer, private home-installer call chain and DEV TEST
launcher use a shared **eight-GiB managed-output admission budget**. All new
local outputs go into `.e3-builds/<mode>-<build-id>` under the source checkout.
The complete enrolled containers count, including temporary files, caches,
private payloads, failed builds and unknown or protected children. Each build
reserves two GiB within that budget, with a separate two-GiB physical free-space
floor. This admission policy is not a filesystem quota. Hosted CI uses verified
fresh-workspace handling; intermediate uploaded packages have seven-day retention.

Ordinary explicit builds may replace only their own previously successful,
unchanged generated outputs. Selected, running and pinned output trees are
protected, including supporting runtime files. Managed directories can be reused
only after exact ownership, source/mode, identity and protection checks. Builders
keep source inputs in the checkout, contain generated files, caches and temporary
files in the chosen output root, and print exact resulting paths. They use
installed dependencies; normal local builds do not automatically upgrade Python
packages or install Inno Setup. Launcher selection stays unchanged. Inaccessible,
missing, linked or unstable enrolled containers stop admission. Linux retains its
separate legacy accounting and strict output checks.
Private outputs use metadata-only ownership and capacity accounting; secret
payloads never enter the prunable registry. Failed builds retain their lease;
no automatic pruning is enabled.

Normal local Windows builds initialize schema-2 managed state on their first
admission without a legacy inventory. Historical output usage remains explicitly
unknown (`legacy_total_bytes: null`) and outside the managed budget. Existing
virtual environments and source copies are inputs outside that budget, although
their disk impact affects the physical free-space check. Schema-1 state is never
silently reset or reinterpreted. The explicit metadata inventory helper remains
available for legacy diagnostics; it is not a prerequisite for managed builds.

Verification of the final managed-only policy: 232 focused tests passed across
the guard, inventory, managed outputs, launcher, artifact registry and normal
entrypoints. The two sandbox-skipped hardlink/junction cases passed separately
using isolated fixtures. The normal Windows builder completed against the real
guard with synthetic compiler tools, recording schema-2 ownership and releasing
its lease. Environment restoration, dependency failures, enrollment races and
default CLI routing are covered. Affected Ruff, compileall, diff checks and
PowerShell parsing passed. No real E3 packaging, dependency installation,
launcher change, hardware connection or physical qualification was performed.
See [local build storage](docs/LOCAL_ARTIFACT_RETENTION.md).

Final storage handoff for `e6e9efee33aa7f342f059aa018b124bd60734eed`
(`managed-policy-final-deliverables.json`, 2026-10-16) reports **234 unique focused
tests passed** including the two isolated link cases, plus **six activation fault-
injection tests passed**. The storage worker recorded its approved build-code
installation in the primary checkout and a successful live, read-only admission-
readiness check. That check created no reservation, state, lock or managed pool,
read no private payload contents, and traversed no legacy inventory; protected
launcher and bundle metadata remained unchanged. This is readiness evidence,
not an executed build or this integration's full compatibility result.

Real E3 Windows/Home packaging was not verified by that worker because Inno Setup
was absent from its checked environment. No compiler installation was attempted.
The synthetic-tool packaging check does not qualify a real packaged application.
No launcher selection, machine settings, calibration, Pi deployment or hardware
activity was performed as part of the storage activation or readiness check.

Follow-up census verification: path deduplication now uses ancestor-set
membership, preserving the exact inventory scope without quadratic comparisons
across hundreds of roots. All 62 focused guard/inventory/managed-output tests
pass, including four added scope-equivalence/scale checks. The synthetic
296-root/3,552-path selection takes 0.072 seconds; this is not whole-census timing.
An approved metadata-only live initialization over 296 explicitly enumerated
roots refused to initialize: historical generated test directories were
inaccessible or changed during enumeration, and several legacy virtual
environments are links/reparse points. No baseline or ownership was adopted.
Those filesystem conditions remain unresolved and no historical total is
claimed. The explicitly approved managed-only policy avoids those legacy scopes;
it does not omit failed entries from a claimed complete historical census.
## Historical confirmed surface-travel candidate record (2026-10-16)

This source-branch checkpoint predates the supplied paired-installation context
above. It preserves that candidate's software verification and pending work;
it does not establish verification of this integration or new physical acceptance.

Isolated branch `codex/verified-surface-travel` is based on selected upload/pause
source `21273d01` and incorporates the later Start-validation optimizations
from upstream `99544e44`. Combined source passes 476 focused safety, geometry,
planner, validation-proof, remote-preflight and installer tests plus seven
offscreen desktop calibration/execution-binding checks. Repository Ruff,
compileall and independent integration review passed. At this checkpoint, broader
machine checks and frozen packaging were in progress; earlier timings below
belong to their stated revisions.
The recorded 191 x 191 surface reaches machine Y229.7643,
while the separate old carriage rectangle ends at Y210. Operator confirmation
of the whole surface is represented by an exact calibration/offset-bound polygon,
combined with the unchanged old rectangle. It does not authorize the bounding
rectangle's unverified corners or outside runout.

Geometry, planner, Start Here, measured-focus and Pi validation use complete
segments. Laser-off transfers may route through a verified intersection waypoint;
powered samples remain unchanged. Old schemas retain their format and digest.
The new Pi capability and matching local record are mandatory for surface jobs.
`scripts/prepare_surface_travel_record.py` creates a separate proposal with source
hashes and prior-envelope digest; it never applies settings.

Before incorporating `99544e44`, offline Windows checks passed 363 integrated
geometry/planner/project/profile, proposal and runtime/focus tests, plus 97
simulated Pi server/E2E/focus checks.
Three additional rounding-route regressions pass in the final 25-test planner run.
The frozen saved barrel job reproduces the old Y224.436
failure and generates with the proposed surface record at unchanged placement.
Full 191 x 191 synthetic images with contained runout retain all powered samples.
Rotated full-bleed edges can still reject if G-code rounding crosses the exact
powered boundary; no powered clipping or tolerance expansion was introduced.
Final runtime/regression counts are recorded in the task handoff. No physical
test, active profile change, build selection, Pi installation or deployment was
performed at this checkpoint. The candidate was not yet installed; matching
desktop/Pi review and configuration application were still pending.

## Remove redundant validation work (2026-10-15)

This section records upstream `99544e44` results before surface-travel integration.

The operator requested a fix and E3 DEV TEST build without interrupting the
running job. Desktop remote preflight now reuses its exact result when attaching
focus does not change the source. Changed focus-prefixed programs still receive
full validation. An immutable program proof stores parsed focus, operation,
raster and material facts; current policy, session, material measurement, focus
selection/targets, capabilities and arming checks remain live. Cache misses,
changed fields/line identity and changed policy still require validation or fail.
Snapshot publication and eviction races have explicit rejection tests.

Within one full validation, only successfully checked identical endpoints are
reused. Initial approach, power transitions, physical spot offsets, travel and
powered geometry remain guarded. The exact bounded decimal raster grammar uses
scalar parsing; other syntax retains the complete allowlist and finite checks.
Pi Start still rereads/hashes the committed canonical bytes before execution.

The retained 729,269-line / 22,099,480-byte job gives identical validated output
against installed revision 21273d0. Paired local Windows validation means are
10.037 to 7.175 seconds (28.5% less elapsed time; CPU 9.969 to 7.148 seconds).
Machine load affects these timings; this is not a live Pi or total Start result.
A subsequent complete-preflight comparison includes new metadata extraction and
canonical hashing: two-pair means are 9.042 to 6.090 seconds (32.7% less), with
identical complete ValidatedProgram results. Ten unchanged integrity checks per
sample average 39.60 to 2.45 ms per check (about 16x faster). This offline run
uses an unconnected machine with no live focus plan and failing stubs for transport,
connection, commands, arming and execution; it is not a real Start measurement.
1,800 implementation differential cases and 1,200 independent review cases
match prior acceptance and exact rejection messages. The independent review's
124 focused tests pass with no remaining actionable findings. Combined focused
verification passes 502 tests. Core/stream checks pass 284 and expose one older
cleanup test that expects admission after a policy mutation; the new metadata
check correctly rejects earlier. The adjusted late-mutation cleanup test passes,
and explicit early-admission rejection coverage is added. The twelve-file
companion is pinned to exact installed 21273d0; four installer tests pass.
The final 16 metadata-proof tests pass, including early policy mutation rejection;
repository Ruff and compileall pass. Compatibility CI 38846925424 passes at
exact revision 99544e44ae0e50f37101fba4053a584d3b723942: Windows 3.12 desktop
7,875 passed / 65 skipped, Windows 3.10 core 6,358 passed / 157 skipped, POSIX
serial/controller recovery 656 passed, and Ruff. No rerun was required.
No Pi access, service restart, controller action or live benchmark was performed
for this change. The existing job and its open Windows bundle remain untouched;
the matching companion will remain staged until an idle installation is possible.

Frozen Windows version 0.7.239 is built in the separate managed checkout
C:\Users\lukel\.codex\worktrees\job-validation-build\E3 from exact revision
99544e44ae0e50f37101fba4053a584d3b723942. All 191 application modules and three
resources match that commit. Isolated offscreen startup passes with a synthetic
saved profile, nonexistent serial port, camera off, motion disabled and production
QSettings writes denied by the sandbox. No interactive camera/controller test
was performed. Matching companion e3-pi-job-pause-26c8c6b8 passes local read-only
inspection against all twelve exact predecessor files: service.py and job_focus.py
need updates, ten are already current. It has not been copied to or installed on
the Pi. Canonical Windows installer packaging completes successfully. The permanent
E3 DEV TEST pointer now selects this exact EXE through packaging/set_dev_test_feature.py;
the permanent launcher, shortcut, production E3 and running application were not
replaced or restarted. Operator testing and real Pi timing must follow idle
companion installation; physical pause/laser-off/continuation remain unverified.
The feature branch remains isolated pending that operator qualification.

## Remaining Start-delay diagnosis (2026-10-15)

Read-only authenticated status for the operator's subsequent running job
7ebb0aa5-e01e-4579-ab3d-92ebd869226b reports 399,777 lines / 12,148,801 bytes,
verification_seconds=43.805338 and start_latency_seconds=7.287502. Record creation
to prepared is 47.571357 seconds, leaving approximately 3.766 seconds for upload
and timing-boundary overhead. Creation to local started_at is 55.168391 seconds.
The job was observed streaming with Pause available; this is software status,
not physical pause/laser-off verification. No controller actions were requested.

The verification timer covers finalize lock acquisition, uploaded-file hashing,
full preflight, canonical-byte comparison and durable commit. Source audit and
an offline profile identify substantial per-command parser, powered-endpoint and
travel-bound computation. The retained older 729,269-line job performs 45.98
million Python calls; uninstrumented local validation is 5.17 seconds wall/CPU.
Instrumented shares are about 29% validator loop, 26% raster parser, 20% powered
endpoint checks; 2.17 million polygon and 1.45 million travel-point calls occur.
These local older-job profile shares are not a live Pi CPU breakdown.

Start reuses prepared full validation, but still rereads/hashes canonical bytes
and repeatedly scans immutable material/focus/raster metadata. Windows remote
preflight also validates the complete program twice, before and after attaching
focus. That desktop stage was not timed for this job; the filename timestamp is
generation/preview time, not a Start-click timestamp. started_at precedes worker
clearance/approach/focus moves, so it is not first laser output. Further Pi journal
reads timed out; exact CPU/storage/lock and hardware-preparation shares remain
unmeasured. No runtime changes or new feature build were made in this diagnosis.

## Faster upload and preparation follow-up (2026-10-15)

The operator requested removal of upload delay as well as the earlier Start fix.
The exact 22,099,480-byte raster used 338 fresh authenticated requests and durable
chunk writes. Negotiated compression now uses 22 chunks and 3,531,069 compressed
bytes (0.31 seconds local compression), preserving original bytes and offsets.
Compressed input is bounded at 256 KiB, expansion at 1 MiB, frames at 512 KiB;
raw legacy chunks remain 64 KiB. Finalization and explicit Start remain required.

Prepared polygon edges preserve reference arithmetic and tolerances. The stream
size check now proves already-fitting ASCII source lines without full compaction;
long eligible source still takes the exact stateful scan. On the operator's exact
file, offline original/new validation was 12.505/6.704 seconds with identical
validated output, and the first stream check was 3.818/0.045 seconds. These are
local preparation timings; the live upload measurement below was performed after
the operator subsequently disconnected and closed E3.
Focused protocol/store/server/remote tests: 194 passed; codec/remote: 92 passed;
stream/geometry/codec: 145 passed. The combined run passed 488 checks and exposed
one stale installer fixture; the corrected installer checks pass (2), and the
modal replay/source-byte upper-bound checks pass (76). Ruff and compileall pass.
The installer now includes eleven files, pinned to installed e649a22.

Initial compatibility CI 38842586933 passes Windows 3.10 core (6,250 tests),
POSIX serial/session (656 tests), and lint. Windows 3.12 passes 7,765 tests but
reports a browser Node subprocess timeout and a retained-Z reconnect assertion.
Their focused files pass all 25 checks; four-worker coverage alongside compression
and polygon checks passes all 59. The reconnect test now reports its checkpoint
and retention status on failure (focused check passes). The unchanged-revision
rerun passes: Windows 3.12 desktop 7,767 passed / 65 skipped. Full compatibility
CI is green; neither affected runtime path was changed here.

Frozen Windows 0.7.235 uses exact revision
21273d01cb9409b9aea0733c57f0387f387a720a in the separate managed build checkout
C:\Users\lukel\.codex\worktrees\job-upload-build\E3. All 191 packaged application
modules and three resources match that commit. Isolated offscreen startup with
a synthetic saved profile passes; no interactive camera/controller test was run.
The permanent E3 DEV TEST pointer selects this exact EXE via the validated atomic
pointer script. Canonical Windows installer packaging also completes successfully.
The first rebuild was interrupted after it removed unlocked support files from
the still-open older bundle. Its original EXE was retained, missing dependencies
were restored only after comparison with retained dependency contents, and its
original committed resources/metadata were restored. The original bundle also
passes isolated offscreen startup with its unchanged EXE hash. Future rebuilds
must use a separate output checkout while an operator has a bundle open.

Companion e3-pi-job-pause-459a399c is installed after the operator disconnected
and closed E3. Repeated authenticated preflight confirmed disconnected, disarmed,
idle, unowned state with no attached clients. Six source files were updated with
backups, five were already current; all eleven were verified after installation.
The service restarted and advertises both pause and compressed-upload support.
Configuration and service drop-in hashes were unchanged.

Real Windows-to-Pi Tailscale upload benchmark, same 22,099,480-byte job and
updated node: forced legacy raw transfer took 58.922 seconds / 338 chunks;
negotiated compressed transfer took 6.346 seconds / 22 chunks (9.29x faster,
89.2% less elapsed time). Base64 payload fell from 29,466,872 to 4,708,120 bytes.
Timing includes job.begin, compression and durable chunk acknowledgements;
neither upload was finalized, armed or started. Both temporary jobs were deleted.
The controller remained disconnected and disarmed throughout both benchmarks,
with no motion requested. A subsequent final read-only check observed a new
client reconnect (READY_HOME_REQUIRED, disarmed, no active job); it was left alone.
This verifies real upload performance, not total Start latency or physical
pause/continuation, which remain unverified. Permanent E3 DEV TEST still selects
the exact matching 0.7.235 Windows build listed above.

## Pause / resume feature verification (2026-10-15)

Isolated branch codex/job-pause-resume starts from authoritative main 7e86608
and retains the selected engraving editor from e768590/d21145c while preserving
main's newer raster-travel and streaming behavior. Unrelated changes in the
shared working tree are preserved.

Desktop/Pi pause uses GRBL laser-mode suspend, requires reported $32=1 and
verified motor holding, and retains the exact job/stream/ACK ownership. The
original job authorization survives suspension only for that immutable job.
Transition/status watchdogs, stale job/session/revision checks and independent
STOP fail-off remain active. Explicit reattachment to an unowned paused job
claims control without serial reset. See docs/JOB_PAUSE.md.

The operator explicitly approved support for the installed controller's omitted
optional firmware identity. The existing GRBL handshake and reported laser mode
remain required, contradictory reported versions reject, and Resume requires
confirmed Door:0. Exact physical firmware identity remains unknown.

The operator's subsequent dense-job Start failure was traced using read-only Pi
logs and the retained program: 729,269 commands/22,099,480 bytes, about 59 seconds
upload, 173 seconds validation, then 105 seconds Start and expired authorization.
Start repeated its stream-size scan after arming. It now reuses only a completed
check of the same immutable commands/capacity; changed inputs still recheck.
Unused legacy-area raster predicates are skipped, preserving powered endpoint
and travel checks. Offline exact-file validation improved 10.9 to 8.3 seconds;
the repeated stream check improved 2.8 seconds to below 1 ms. Pi timing unverified.

Latest focused Windows 3.14 run: 422 tests passed, covering pause/continuation,
STOP races, controller/session/stream regressions, authenticated Pi reattachment,
offscreen controls, secondary-controller STOP and exact companion installer
behavior. Repository Ruff and compileall pass. Initial CI exposed a primary
STOP lock held across a secondary ACK wait; separate admission locking fixes
that regression. CI run 38837488585 passes Windows 3.10, POSIX and Ruff;
Windows 3.12 reports 7,726 passed and one native Qt teardown crash. The outline
and deleted-scroll-anchor tests now drain only their own deferred deletion instead
of other tests' objects; 18 outline/confirmation and 20 scroll/outline checks pass.
A broader local desktop rerun has 1,575 passed, one five-second startup timeout,
and no native crash; that startup check passes separately in 2.16 seconds.
Final compatibility CI [38838991061](https://github.com/lukelave-boop/E3/actions/runs/38838991061)
passes against the exact frozen runtime: Windows 3.12 desktop 7,730 passed,
65 skipped; Windows 3.10 core 6,213 passed, 157 skipped; POSIX serial/session
654 passed; Ruff passes. The subsequent scroll test cleanup and this record do
not change runtime files. The feature branch remains for operator acceptance.

Candidate 0.7.232, source e649a22d62020dc751656d6a8f78a09b4c55cc96,
passes exact comparison of 191 application modules and three resources against
the commit. The frozen offscreen saved-profile startup smoke constructs and
shows the main window without an error modal. It uses an unavailable synthetic
serial port, disabled motion/camera and isolated persistence with registry
writes denied. It includes the approved identity compatibility and Start fixes.
This is not interactive GUI, camera or physical hardware testing.

Matching Pi companion e3-pi-job-pause-fbd51fa7 is installed on the Pi after
the operator reported E3 disconnected and closed. The first preflight rejected
a retained idle controller connection without changing files or restarting.
No client, owner or active job remained; normal session-bound connect claimed
the existing session without resetting it, then normal disconnect closed it.
The guarded idle-only installer then updated seven files (streaming dependency
already matched), retained backups, verified all eight exact source hashes, and
restarted the service. Authenticated capability discovery confirms pi-job-pause-v1;
post-install status is disconnected, disarmed, unowned and without an active job.
Configuration and systemd drop-in hashes are unchanged. No motion was requested;
normal disconnect performed its existing output-off cleanup. Both Pause and the
Pi-side Start fix are now installed. Upload speed is unchanged; new total Pi
preparation time and physical pause/continuation still require operator testing.
The canonical Windows installer completed and the permanent E3 DEV TEST pointer
now selects version 0.7.232 at this worktree's dist/E3/E3.exe. Adjacent build-info
and pointer match e649a22d62020dc751656d6a8f78a09b4c55cc96; EXE SHA-256 is
2e696077baca2d24bd7341fcfbfa4abd3cd36e5d5558762cc25d8d66a3f524b8.
No hardware output or new physical verification is claimed.


## Streaming fix merged into main (2026-10-15)

At the operator's explicit request, [PR #45](https://github.com/lukelave-boop/E3/pull/45)
was merged into main at `b240c59111944479a0c0f4fb578d26e3595b3cab`.
The exact PR head `1dd7f172e6eae9191de9095d1a2a112068664f2a` passed all four
[Compatibility CI checks](https://github.com/lukelave-boop/E3/actions/runs/38831982371)
before merging. Both local and remote `codex/steady-raster-streaming` branches
were deleted after verifying the full history is in main. The detached checkout
and ignored verification evidence were preserved; the clean local main checkout
was fast-forwarded. Unrelated working trees and DEV TEST selection were preserved.

The merge started [main CI](https://github.com/lukelave-boop/E3/actions/runs/38833778102)
and [gated development publication](https://github.com/lukelave-boop/E3/actions/runs/38833778104).
Those post-merge results and publication are not yet verified by this record.
This documentation-only follow-up does not trigger a second publication.
The previously installed Pi companion remains the tested runtime. Physical
steady-speed, laser output and Stop acceptance remain unverified; merge approval
does not constitute physical qualification. No hardware action occurred during
this integration step.

## Detailed-path command streaming fix (2026-10-15)

The video slowdown is consistent with command starvation: the saved raster
contains 173,663 G1 moves at the same F6000, mostly 0.1 mm segments, while the
previous sender imposed a 10 ms quiet interval and receive-thread handoff after
each acknowledgement. Offline full-queue-timeout measurements reproduced only
32.35-32.42 admitted moves/s. This is software evidence, not calibrated motion.

Consecutive canonical G1 runs now use continuous receive ownership, lossless
modal wire encoding, and bounded FIFO acknowledgement accounting. Only strict
handshake OPT capacity evidence permits multiple outstanding commands; unknown
capacity keeps one pending line. All other commands remain fences. Original
immutable program validation and per-write safety checks remain authoritative;
Stop/session/motion/hardware/authorization gates are checked again after input
draining immediately before a physical write. Oversized stream lines reject
before Start can arm, Home or move focus. See [command streaming](docs/COMMAND_STREAMING.md).

Verification: 573 Windows start/focus/cancellation/stream tests pass;
111 Pi ownership/failure/focus tests pass; 1,344 Linux controller/Pi/focus tests pass,
including the new actual serial-backend PTY cases. Packaging regressions passed
205 checks plus 48 focused checks and three explicit historical/shallow fixture
checks. Repository Ruff and compileall pass. Tests use fake controllers or PTYs,
not physical controllers or laser output. Desktop coverage is automated/offscreen;
no interactive GUI or camera test was performed for this fix.

The initial local full run produced 7,562 passed, 38 skipped and 25 failed.
Failures exposed stale compact-wire test expectations and premature size-check
ordering; fixtures now preserve canonical program bytes while asserting actual
wire bytes, and the original focus/STOP/disarm guard precedence is restored.
Three unrelated local failures were changing Git-derived identity during the
run and a loaded watchdog timing check; all six diagnostic checks passed on
rerun without changing product timeouts. Initial CI also exposed one shallow
historical-fixture assertion, now split from exact implementation verification.
The corrected runtime revision `34902b8` passed
[Compatibility CI 38830190975](https://github.com/lukelave-boop/E3/actions/runs/38830190975):
Windows 3.12 desktop **7,562 passed, 64 skipped** (752.93 s), Windows 3.10 core
**6,086 passed, 151 skipped** (388.79 s), POSIX controller/session **652 passed**
(107.43 s), and repository Ruff. The additional local Linux gate passed all
1,344 checks in 145.74 s against that committed runtime.

The immediate-ACK benchmark at the earlier 2f58d9c candidate measured median
8,212 moves/s with unknown capacity and 7,078 moves/s with advertised capacity
for 100 moves, versus 32.36 moves/s previously. Synthetic motion bytes fell from
2,100 to 590 without changing endpoints/feed. These are software-admission and
synthetic encoding measurements, not physical speed or actual-job compression.

The exact `34902b8` Pi companion `e3-pi-command-streaming-d2f71570` is installed.
Immediately before applying, authenticated state proved disconnected, unarmed,
idle and unowned; all predecessor hashes matched. The installer validated the
whole payload, applied with the service inactive, and retained both predecessor
files as verified backups. Imports passed on Pi Python 3.13.5. The restarted
service is active; fresh authenticated status remains disconnected, unarmed and
idle, with no control owner. All three installed hashes match the manifest, and
a subsequent dry run reports every file already current.

All 23 configuration/calibration/support-file hashes are unchanged. The separate
24th runtime file, the one-use Z-retention checkpoint, received its expected new
session claim on restart with `clean: false` and `snapshot: null`; no old position
authority was restored. No firmware, baud, feed, power or sampling changes were
made. Physical motion, laser output and Stop qualification remain unverified.

The existing Windows image-editor DEV TEST selection remains active
(0.7.211, ca6af327); network execution now uses the updated Pi companion.
No replacement Windows executable is required. Serial bandwidth and
controller acceleration can still constrain F6000 on dense patterns; steady
physical speed at every setting is not yet verified.
The implementation was prepared on `codex/steady-raster-streaming` and
[PR #45](https://github.com/lukelave-boop/E3/pull/45), then merged at the operator's
request as recorded above. The unrelated shared working tree was preserved;
installation itself made no production-release or Windows-launcher change.

## Development 0.7.220 published and verified (2026-10-15)

[PR #44](https://github.com/lukelave-boop/E3/pull/44) was merged into main at
`30f23b2a652fc8c918b2fce89e731322abafc4b6`. The gated
[publication run 38816996249](https://github.com/lukelave-boop/E3/actions/runs/38816996249)
succeeded: exact-commit compatibility, Windows installer, Linux AppImage and
publication all passed. Release **0.7.220** is live on the
[development channel](https://github.com/lukelave-boop/E3/releases/tag/e3-development).
The merge commit's gate passed Windows 3.12 desktop (7,376 passed, 54 skipped,
594.20 s), Windows 3.10 core (5,900 passed, 141 skipped, 482.87 s), POSIX
controller/session (652 passed, 104.70 s) and Ruff.

The independent main CI run 38816996596 also passed after one failed-job rerun.
Its first Windows 3.10 attempt timed out a Node browser-placement subprocess
at 20 s; the same test passed in the release gate and locally in 0.47 s.
No product code, timeout or safety test was relaxed.

Both published packages were downloaded without execution. Their exact byte
counts and SHA-256 hashes match the live manifest and GitHub asset metadata;
the stable manifest, release metadata and development tag all identify the
merge commit. E3's unauthenticated public manifest fetch also passed. Full
package verification details are in [release review](docs/RELEASE_REVIEW.md).

All 35 protected machine/calibration hashes remain unchanged. No controller
connection, motion, laser output, Pi deployment, package installation or DEV TEST
selection change occurred. Physical run-up, engraving quality and installed
update handoff qualification remain outstanding. The merged raster feature
branch was deleted locally and remotely; its frozen DEV TEST checkout and
unrelated working checkouts were preserved. This documentation-only release
record does not trigger another package publication.

## Release gate and integration review (2026-10-15)

Release preparation is on `codex/raster-overscan`, [PR #44](https://github.com/lukelave-boop/E3/pull/44).
The publisher now invokes the complete reusable Compatibility CI workflow from
its exact commit before building either package. Publication requires that gate
and both packages; failed, cancelled or skipped prerequisites block release.
Only publication has contents-write permission. At this pre-merge review, main
and the release channel had not changed; the publication outcome is recorded above.

The integration review covers the accumulated 60-commit, 215-file feature branch,
including raster/local/Pi safety, setup/placement, persistence, desktop/browser
boundaries, performance and packaging. Details, corrections and remaining physical
and installed-update qualification are in [release review](docs/RELEASE_REVIEW.md).
The stale pre-activation raster inspection is now explicitly historical.

Gate/update tests: **71 passed in 0.91 s**; Ruff, compileall, whitespace and
checksum-verified actionlint checks passed. Compatibility CI **38809353488** on
`69d80c8` passed Windows 3.12 desktop (**7,376 passed, 54 skipped, 628.98 s**),
Windows 3.10 core (**5,900 passed, 141 skipped, 498.16 s**), POSIX controller/session
(**652 passed, 103.40 s**) and Ruff. Both firmware compilation workflows passed.
Local Python 3.14 diagnostics and final-candidate results are documented in the
review and PR; no shutdown timeout or safety check was weakened to make tests pass.

All 35 protected settings/calibration hashes matched. No machine connection,
movement, laser output, Pi deployment, settings/calibration change, or DEV TEST
selection change occurred during release preparation. Runtime source still
matches the installed companion revision. Preserve the selected frozen build
checkout while its permanent launcher pointer remains active.

## Preview approach separation: E3 DEV TEST selected (2026-10-15)

E3 DEV TEST selects **Raster boundary and park approach**, version **0.7.216**,
branch `codex/raster-overscan`, frozen revision
`764f85d381bc76ace98720af51c64b87aaa73601`. Exact executable:
`C:\Users\lukel\Documents\E3\.codex-worktrees\raster-preview-frozen\dist\E3\E3.exe`.
The existing bundle had a locked OpenCV DLL; a fresh detached build checkout
was created without stopping the operator's process. The canonical Windows
builder produced the new executable. Its SHA-256 is
`c9b2cc6cb59275b111d641d4e858642706a6fd00cb3b9eca7859813003566437`.
The permanent pointer was updated through `packaging/set_dev_test_feature.py`.
No production launcher, machine settings, calibration, or Pi software was changed.

Desktop preview draws the initial laser-off approach as a persistent red dashed
line and excludes it from the orange movement box. Row/pass/layer transfers after
that approach remain included. Full travel extents still drive scene fitting and
safety validation; the immutable JobPlan and executable output are unchanged.
The head marker is amber for laser-on motion and cyan for laser-off; the playback
status names the direction and explicitly identifies LASER ON. This is preview
state from the planned program, not live laser telemetry.

Windows offscreen preview/layout checks passed **60 tests in 6.44 s**; focused
raster continuity/focus/overscan checks passed **45 tests in 7.14 s**. Ruff and
compileall passed. An offscreen render of the saved barrel job confirmed the
separate approach and compact orange box. Frozen verification matched all 185
application modules, startup entry, six resources and default configuration to
the exact commit. Isolated hidden native-Windows startup passed in **15.121 s**,
with a nonexistent serial port, camera disabled and motion disabled. All 35
protected local settings/calibration hashes and shared QSettings remained
unchanged. No live controller connection, movement or laser output occurred.

The offline barrel audit confirms **319 powered forward / 318 powered reverse
rows**: no one-way firing defect. The existing per-segment acceleration estimate
reports 103.92 minutes versus an ideal distance/feed lower bound of 19.03 minutes;
neither is a measured physical runtime. Command volume is 180,135 commands /
5,490,419 bytes; stop-and-wait controller throughput remains unmeasured. Ranked
findings and limits are in `docs/RASTER_PERFORMANCE.md`. No speculative motion,
laser-control, retry or throughput optimization was made.

Compatibility CI for the exact build, run **38801385074**, passed Windows 3.10,
Windows 3.12 desktop, Ruff and POSIX controller/session checks.
This feature branch remains separate from main for operator acceptance. The
selected frozen checkout must remain available while its pointer is active.

## Pi raster companion and verified X clearance applied (2026-10-15)

The Pi is online again. The operator reports physically verifying 6 mm extra X
clearance on both sides and requires all Y settings/calibration to stay unchanged.
The matching Pi runtime from selected Windows revision
`aac45cdb58f1e746ecfd4c08624fd74230c172f4` is now installed. All 64 runtime
source hashes match; 12 files were updated with adjacent byte-for-byte backups.
Every replaced predecessor matched a known Git revision. The existing guarded
installer accepted the complete reviewed baseline before installation and
required the service to be inactive. The original shared working tree and the
selected E3 DEV TEST 0.7.210 executable were not changed.

Actual Raspberry Pi Linux/Python 3.13 staged safety, focus, protocol, store and
server tests passed **167 tests in 49.03 s**, using simulated transports. Staged
compileall passed. A further **106 tests passed in 8.84 s** against the actual
installed runtime (simulators only). Read-only authenticated status before and after installation
shows disconnected, disarmed, no active job and no control owner. The restarted
service advertises `pi-raster-travel-envelope-v1`. No controller connection,
Home, motion, arming, probe operation or laser firing was requested.

All 34 protected Windows settings/calibration hashes are unchanged. On the Pi,
18 of 19 protected configuration/calibration JSON hashes are unchanged; only the
saved-Z retention status file changed during normal service shutdown/restart.
The main configuration, all calibration files, Y limits, offsets and park settings
are unchanged. Saved Y remains **10..210 machine mm** on both sides. No Y clearance
was added. Normal focus/reference/start safeguards still apply after restart.

The operator confirmed the ESP32 firmware has not changed since the physical X
clearance test and explicitly authorized activation. The identical verified
raster travel record is now saved in Windows network-local.json, the active
Ender 3 Tailscale profile and Pi pi-hardware.json. Record SHA-256:
`867afc67d438fe7b06013da6ed4c6b45507c85ed57faab98fdc764a92ac2d174`.
It records the installed ESP32 USB identity, operator-confirmed unchanged
GRBL-compatible firmware (version not re-read), configuration/calibration hashes,
zero beam/head offsets and the operator's physical X test dated 2026-10-15.

Saved calibration maps carriage surface X to 27.5065275307..219.7672592962 mm.
Six millimetres beyond each edge gives X21.5065275307..225.7672592962;
retaining existing X10 travel yields **X10..225.7672592962, Y10..210**.
Only `raster_travel_envelope` was added; structural comparison against atomic
backups confirms every other setting, all other profiles, all Y values and all
calibration files are unchanged. No newly verified Y extension is claimed.
The service restart can update saved-Z retention metadata; normal reference,
focus, homing, arming and start checks remain required.

Focused Windows raster safety tests passed **43 tests in 2.93 s**. An initial
sandbox temporary-directory failure was resolved by using a workspace basetemp.
Offline preflight using the saved configuration and configured guarded polygon
accepted laser-off X overscan and rejected excessive X travel, powered output
outside the calibrated surface, and a row transition beyond unchanged Y210.
The desktop and Pi envelope digests match. No job was uploaded or started; no
controller connection, motion, probing, arming or laser firing occurred. The Pi
was read back disconnected, disarmed and idle after restarting. Regenerate any
previously prepared jobs; jobs still must fit the unchanged Y limits. Physical
run-up performance at the selected feed remains operator validation.

Ignored `build/` artifacts hold before/after source and protected-file hashes,
installer receipts, the reviewed baseline, read-only status and the deployment
plan. The old Pi version label remains its historical packaged metadata; installed
source hashes and the new capability are the deployment evidence.

## Raster overscan frozen DEV TEST handoff (2026-10-15)

E3 DEV TEST now selects **Raster overscan and saved Z**, version **0.7.210**,
branch `codex/raster-overscan`, exact frozen application revision
`aac45cdb58f1e746ecfd4c08624fd74230c172f4`. Target:
`C:\Users\lukel\Documents\E3\.codex-worktrees\raster-overscan-dev\dist\E3\E3.exe`.
The permanent pointer was updated atomically with `packaging/set_dev_test_feature.py`
and read back through the launcher validator. The permanent launcher EXE and
Desktop shortcut hashes are unchanged. Save current work, close the older E3
window, and reopen the permanent **E3 DEV TEST** launcher to use this build.

[Compatibility CI run 38774940560](https://github.com/lukelave-boop/E3/actions/runs/38774940560)
passed all jobs on that exact revision: Windows Python 3.12 desktop **7,365 passed,
54 skipped in 764.58 s**; Windows Python 3.10 core **5,895 passed, 141 skipped in
598.38 s**; Linux serial/controller **652 passed in 106.35 s**; Ruff passed.
Local Windows offscreen layout/focus tests passed 180 cases in 49.67 s, and
cleanup plus parser-duplication regression tests passed 35 in 2.22 s. Application
compileall and diff checks passed. The saved-Z failure was a stale daily-panel
assertion: Saved Z remains in Machine Setup -> 7 - Z / laser focus. Seven new
setup-dialog cases verify visibility and disabled-action rejection. No production
UI, retention behavior, cleanup default or hardware safeguard changed in this
follow-up.

The canonical Windows packager produced the EXE with Python 3.14.4/PyInstaller
6.22.3 and passed its native-library guard. All **185 application modules**, the
frozen entry, six resources and packaged default configuration match the exact
commit. EXE SHA256:
`ef5291a78a83e30307cdc57ebf18fb1f2c49ba200cd475be600025ef213acbea`.
The 15.205-second hidden native Windows startup smoke observed the exact DEV TEST
main-window title and loaded Qt, with no startup-error dialog/log. It used fresh
isolated configuration/state/data, camera autostart off, motion disabled, and a
confirmed nonexistent serial device. The desktop process hardware gate itself
remains enabled as designed; no connection or UI action was invoked. Only the
owned smoke process was terminated. The actual machine configuration and registry
files, and the shared Windows QSettings registry, were byte/hash unchanged.
Installer compilation also completed successfully in 186.578 s. The installer
was not executed.

[The cleanup diagnosis](docs/BACKGROUND_CLEANUP_DIAGNOSIS.md) records the actual
barrel image and saved-project evidence: cleanup was saved **disabled** at
tolerance 5. Enabling it in an in-memory comparison whitened 578,173 pixels and
removed all 120 powered moves in the clear outer 1 mm border of the 80 mm job.
The actual engraving previews were rendered and visually inspected. Source image,
autosave and operator settings were unchanged; an unsaved checkbox state or an
older open preview cannot be established from saved files. Enable the checkbox,
review the nonzero whitening summary, Apply and regenerate the preview.

No controller/Pi connection, machine movement, laser output, real camera test,
interactive operator acceptance or Pi deployment occurred. Active settings still
have no verified raster travel envelope. This build fails clearly until the
current whole travel envelope and evidence are configured and the matching Pi
companion is deployed; no historical/provisional limit was adopted. Physical
calibration, offsets, cable clearance and speed/run-up acceptance remain as listed
in [RASTER_OVERSCAN.md](docs/RASTER_OVERSCAN.md). The feature branch remains for
operator validation; main integration is not claimed. The original shared checkout
remains on `codex/setup-wizard` at `8e58ae5` with its 77 pre-existing modified files.

Ignored receipts: `build/raster-frozen-verification.json`,
`build/raster-frozen-smoke.json`, `build/windows-build.log`, the three
`build/ci-38774940560-*.log` files, and `build/cleanup-diagnosis/` preview images.

## Saved-Z compatibility correction and DEV TEST preparation (2026-10-15)

Follow-up work remains isolated on `codex/raster-overscan`; the original shared
checkout and active machine settings are preserved. The remaining saved-Z CI
failure was an obsolete daily-panel assertion. The daily Machine panel deliberately
omits setup status, including Saved Z; Machine Setup -> 7 - Z / laser focus retains
those controls. The corrected test follows that documented layout. Seven additional
cases open the real setup dialog and verify restored/reference-required visibility
and unavailable, missing, malformed, armed and stale rejection. Rejected requests
emit no action. No application visibility, motion, laser or retention behavior was
changed to make the test pass.

Read-only inspection of the latest barrel-project autosave found schema 5 with
`background_cleanup.enabled=false` and tolerance 5. The earlier enlarged-image
reproduction was schema 4 without cleanup. On the original 1289 x 1221 barrel source,
enabled tolerance 5 whitens 578,173 of 1,573,869 pixels; native-grid outer-20-pixel
border dither marks fall from 320 to zero. The dialog already states that disabled
cleanup uses the original. Cleanup behavior and the operator's project are unchanged.
Additional actual-size offline verification and the final CI/build receipt follow.

Focused Windows offscreen layout and laser-focus tests: 180 passed in 49.67 s.
Repository Ruff, application compileall and diff checks pass. Compatibility CI and
the requested exact frozen build/DEV TEST selection are pending this revision.
No controller connection, machine movement or laser output was performed.

## Raster overscan surface/travel separation (2026-10-15)

Work is isolated on `codex/raster-overscan`, based on completed background-cleanup
commit `52f25b4f7dec67f8ecfb6b69d7b39e627edc8573`. The original shared checkout
remains on `codex/setup-wizard` at `8e58ae5` with its pre-existing uncommitted work.
The selected E3 DEV TEST remains Background cleanup 0.7.206 at `dcaa217`; this
source change has not rebuilt, installed or selected another executable.

Desktop raster preparation now requires `machine.raster_travel_envelope`, an
explicit verified machine-carriage rectangle with controller, firmware,
configuration, coordinate-reference and physical-test-date evidence. It defaults
to unavailable and machine duplication clears it. No active settings were changed.
The current calibrated local surface is rigidly placed to machine beam coordinates;
controller targets subtract the configured beam offset. Positive output remains
inside that surface and the existing configured beam/head output authority.
All serialized carriage motion, including park/start approach and row/pass/layer
transfers, must stay within the independently verified travel envelope. Failures
identify the boundary and extra clearance; there is no path clamping.

One strict canonical `E3RASTER` directive binds the surface, travel rectangle and
complete evidence digest into immutable program bytes. MachineService and the Pi
revalidate it; it never reaches GRBL. Positive M3/M4 checks the current point and
positive G1 checks both ends, including inline S enable. New jobs require the Pi's
`pi-raster-travel-envelope-v1` capability and matching settings. Legacy unconfigured
programs retain their original restrictive bounds and wire policy; new travel is
GRBL-only with existing homing/zero-work-offset checks. Arming, feed/power ceilings,
rapid restrictions, STOP/disconnect/failure M5 and process/motion gates remain.

Sampling, Bayer indices, edge coverage and serpentine parity precede blank-margin
trimming and remain unchanged. The retained run-up/out is at least the greater
of the requested percentage of original row width and configured v²/(2a) distance.
The model is not physical acceleration qualification. Measured raster focus now
finishes before M4 S0/run-up instead of pausing at the first powered pixel.
New-mode Start Here rejects mid-row selection that would omit the complete lead-in.
Exact Preview separately displays engraving surface, powered bounds and the full
movement footprint, with frame/offset conversion and no independent regeneration.

Read-only saved-state inspection: active Ender 3 Tailscale has 191 mm support,
work area X/Y10..210, park X15/Y195, zero spot offset and no verified carriage
record. The saved frame maps the reported footprint to approximately machine
X25.4432..216.4313/Y40.4895..223.3424: Y exceeds historical selected Y215 by
8.3424 mm. Historical X5..245 evidence and provisional Y235 do not qualify a
current whole envelope. Current calibration bindings match in saved files;
physical accuracy and current hardware/configuration have not been verified.

Focused source, simulated-service and offscreen-widget verification is passing.
The complete Windows Python 3.14.4 four-worker run reported 7,348 passed,
29 skipped and 13 failed in 476.31 seconds. Follow-up verification is recorded
below. The actual offscreen Preview was rendered and visually inspected.
The prior aggregate-command golden and browser command-budget fixtures were
below today's two-million-command ceiling; fixture inputs and expected rejection
alone were corrected after reproducing both baseline failures. Legacy generated
program/preview goldens remain unchanged.

Known baseline failure: the saved-Z visibility assertion in
`test_machine_embeds_reference_and_retention_without_focus_dialog` fails on
both this feature and clean `52f25b4` after Qt events. The baseline two-test
check was one failed/one passed in 3.46 s; Start Here authority passed there.
The Start Here fixture now explicitly includes the new optional travel field
and asserts it survives context capture; all 83 asynchronous desktop tests
pass in 138.21 s. All 49 browser G-code tests pass, and three Pi diagnostic
policy tests prove legacy 25-field and configured 26-field compatibility.
No retention UI or application safeguard was altered to address the baseline
visibility failure. No complete green-suite claim is made.

All 149 tests across five affected Pi companion installer suites pass, including
eight imports from exact archived predecessors, plus four dependency-selection
tests. Those eight import cases also failed on clean `52f25b4` because sparse
packages omitted `gcode.limits`; this feature additionally needs `raster_safety`.
The required shared modules are now selected from the exact payload revision,
with absent-only guards for new modules and unchanged predecessor hashes.
Seven historical partial builders reject coupled raster-travel source before
writing an incomplete bundle. Their 34 affected tests pass; five revision-based
builders also packaged their exact historical source revisions successfully.
All 14 actual-builder acceptance/rejection matrix cases pass; rejected source
creates no output bundle and accepted historical payload hashes remain exact.
No new deployment bundle was installed and no Pi connection was made.
Repository Ruff, application compileall and diff checks pass. The existing
Compatibility CI workflow is retained: GitHub rejected the proposed Linux
test-list edit because the publishing OAuth login lacks workflow scope.
The focused Linux gap was closed separately: on local Ubuntu 22.04 WSL /
Python 3.10.12, `test_raster_safety.py` and `test_raster_safety_focus.py`
reported 45 passed in 11.30 s. An isolated ignored build environment used
pytest 9.1.1, NumPy 2.2.6 and OpenCV contrib headless 4.14.0.94; all controller
interactions were simulated. This is Linux verification, not a physical Pi
or controller test. The existing cloud Linux controller suite also passed
652 tests in 102.43 s, including the extended policy diagnostic tests.
Cloud [Compatibility CI run 38771495195](https://github.com/lukelave-boop/E3/actions/runs/38771495195)
completed on implementation commit `1f633ddcadd56882829cefbec1f74a05eb37ae16`.
Windows Python 3.10 core passed 5,895 tests with 141 skips in 432.62 s;
Windows Python 3.12 desktop reported 7,357 passed, 54 skipped and one failed
in 727.02 s. The only failure is the same saved-Z visibility assertion at
`test_desktop_machine_layout.py:59`, reproduced on clean `52f25b4` locally.
Cloud Ruff and the 652-case Linux job passed. No additional CI failure
appeared. Local archived-predecessor package tests cover imports skipped by
the shallow CI checkout. Final follow-up changes only record verification.

The offline performance audit and reproducible script are in
[RASTER_PERFORMANCE.md](docs/RASTER_PERFORMANCE.md). The earlier parser duplication
fix has a call-count regression; ranked remaining findings are repeated raster
regeneration, duplicate unchanged-text remote preflight, and durable preparation
I/O. No unrelated optimization was added. Complete powered endpoint/power/feed
hashes match baseline for white-border, near-white-border and dense dither jobs.
Final three-run medians: dense generation 3.305 -> 3.840 s, one static
preflight 0.589 -> 1.021 s; the added safety checks cost CPU time. White-border
laser-off travel fell 87.0%, near-white travel 49.3%. The earlier parser fix
retains its measured 406 -> 9 generic parse calls for a 134-command sample.

No controller connection, machine movement, laser output, live camera test,
interactive GUI acceptance or Pi deployment was performed. Record current whole
XY travel and cable/fixture clearance with identified controller/firmware/config,
verify offsets/calibration and run-up at intended speeds, deploy the matching Pi
companion, then perform supervised physical acceptance. See
[RASTER_OVERSCAN.md](docs/RASTER_OVERSCAN.md). Physical validation remains pending.
The branch is pushed and retained without main integration while the known
baseline desktop failure and operator acceptance remain unresolved.

## Historical engraving editor startup repair (2026-10-15)

The editor branch repaired startup with existing saved
`machine.raster_travel_envelope` records by retaining the strict parser and
coupled job/policy validation. Read-only validation accepted the saved config
and three profiles while preserving all 39 protected file hashes. The exact
0.7.211 build at `ca6af32752c95c4e8c5f02c20f6fa50bc58a1af4` passed isolated
frozen offscreen startup; the same fixture detected the old 0.7.209 failure.
These were software checks, not physical acceptance.

That branch's compatibility run 38818112075 failed 16 Windows 3.10 checks and
17 Windows 3.12 checks; its POSIX tier passed 652 tests and Ruff passed. A later
expectation-only correction passed 49 focused checks with two known cases
deselected, without a full CI rerun. Those historical counts do not establish
integration readiness. The branch added preview metadata expectations that
current main intentionally omits; the current main contract is retained here.
The exact build hashes, test records, prior launcher targets and original
handoff text are preserved in the
[historical startup record](docs/history/ENGRAVING_EDITOR_STARTUP_2026-10-15.md).

## Engraving image editor development (2026-10-15)

Active branch codex/engraving-editor was created from committed background-cleanup
52f25b4 in .codex-worktrees/engraving-editor-dev. The shared codex/setup-wizard
working tree and all unrelated pre-existing changes are preserved. No existing
feature branch tip was already merged into main at the initial hygiene check.

Implemented desktop first-stage reversible image editing, automatic/manual native
outlines, region/brush cleanup, editable nodes/handles, schema-6 persistence,
transform-linked frozen vectors and reviewed physical offsets. New vectors have
power zero/output off; image edits never modify an existing cut snapshot. Shared
image processing preserves retained grayscale and propagates separate eligibility
through post-dither output gating. See docs/ENGRAVING_IMAGE_EDITOR.md for operation,
accuracy boundaries and deferred tools. Browser single-SVG behavior is unchanged.

Windows Python 3.14 verification at e768590: all 472 focused tests passed, with
repository Ruff and compileall. Compatibility CI run 38813160637 completed:
Windows Python 3.10 had 5882 passed, 144 skipped and three failures; Windows
Python 3.12 desktop had 7360 passed, 54 skipped and four failures. All failures
were reproduced on clean baseline 52f25b4: three stale command-budget checks
and the retained-Z group visibility assertion. Ruff and the POSIX controller
tier passed. CI is not green and this branch is not ready for main integration.
The sandboxed local full run stalled at 91% without a final summary; it was
interrupted and all owned pytest workers exited. It is not a passing suite.
With workspace TEMP/TMP, planning checks passed 83 tests with the two confirmed
baseline aggregate-budget cases deselected.

Final UI hardening releases closed dialogs and their decoded image planes,
owns the initial fit timer, and clears or rejects stale node selections after
reset, undo/redo and outline replacement. All 486 focused tests pass after this
hardening, along with repository Ruff and compileall. Final-commit compatibility
run 38814874623 completed: Windows Python 3.10 had 5882 passed, 144 skipped and
the same three baseline failures; Windows Python 3.12 desktop had 7374 passed,
54 skipped and the same four baseline failures. Lint and the POSIX controller
tier passed. No new compatibility failures were introduced; full CI remains red.
The branch is pushed and retained for operator verification and separate baseline
repairs before integration. Source
fixtures are synthetic barrel-like grayscale with lettering and separate shadow;
no original barrel asset is claimed. Core 0.8MP benchmark median: committed mask
render 1.075 ms; unique node change plus render 2.081 ms; automatic rectangular
trace 32.977 ms. Instrumentation observed zero source decodes or toolpath builds
inside edit rendering. Offscreen Qt event measurements on a 1.57MP synthetic image: brush movement
p95 1.343 ms / commit 7.877 ms; 192-node editing p95 4.284 ms / commit
40.398 ms. Movement caused zero full-image processing and zero job generation.
Interactive operator latency is not yet verified.

Ignored demonstration project: build/editor-demo/engraving-editor-demo.e3laser,
with its original PNG under build/editor-demo/assets and a local README.txt.
It has original and edited synthetic images side by side at 100 x 75 mm, all
layers output off and power zero, and no cutting paths or prepared jobs. Two
save/reopen roundtrips preserve source bytes, asset references and retained
grain/lettering pixels exactly. Keep this local demo folder in place because
the existing importer stores absolute asset references.

Records in the feature checkout include build/final-hardened-validation.log,
build/frozen-verification.json, build/engraving-editor-frozen-smoke.json,
build/windows-build.log, build/editor-responsiveness.json,
build/image-editor-performance.json and build/engraving-editor-dialog.png.
Final CI logs are build/ci-final-windows310.log and build/ci-final-windows312.log;
the retained-Z baseline reproduction is build/baseline-machine-layout.log.
The usage guide and deferred tools are in docs/ENGRAVING_IMAGE_EDITOR.md.

No camera/controller/laser test, machine setting or calibration change, Pi
installation, motion or laser output was performed. This feature remains under
software/operator verification and is not merged into main.

## Historical background cleanup frozen DEV TEST handoff (2026-10-15)

At that handoff, E3 DEV TEST selected Image background cleanup, version 0.7.206, branch
codex/background-cleanup, exact frozen application revision
`dcaa217a019bfab986af2bb28506264c830e7a24`. Target:
`C:\Users\lukel\Documents\E3\.codex-worktrees\background-cleanup-dev\dist\E3\E3.exe`.
The permanent current-feature.json pointer was selected atomically with
packaging/set_dev_test_feature.py and read back through the launcher validator.
Save current work, close the old E3 window, reopen the permanent E3 DEV TEST
launcher and select one image. In Objects → Image, Clean background appears
immediately above Trace image to vectors. Start tolerance at 5 for the supplied
near-white barrel background. Original source bytes remain unchanged.

The build starts from the previous active 8ce10c1 revision and retains its
camera aliases, raster continuity/capacity, readiness and axis-readout behavior.
All 450 focused Windows Python 3.14 tests passed, plus a final seven-widget-test
rerun for the verified label-encoding correction. Repository Ruff, application
compileall and focused final Ruff passed. The actual Objects panel was rendered
and visually inspected. The canonical Windows packager produced the frozen EXE
and passed the native DLL guard; all 184 application modules and three
resources match the exact committed revision. Isolated frozen offscreen startup
loaded native Qt with camera autostart off, motion disabled, isolated config/data
and a nonexistent serial port. EXE SHA256: `748f7843b8affe2d9dccaa6e5da179592710f025c52158c4ad871ee2fb0945eb`.

The canonical script's later installer autodetection could not see the installed
Inno Setup path in the sandbox; installer compression was resumed using that
existing compiler and remained running at this handoff record. The selected EXE
and validated pointer are complete independently of installer compression.
No interactive operator, physical camera/controller/laser, Pi update, remote CI
or main integration is claimed. Operator and compatibility verification remain
pending; the feature branch is retained. Existing shared-tree edits and the
operator's currently running application were preserved.

Records in the feature checkout: build/windows-build.log,
build/installer-build.log, build/frozen-verification.json,
build/background-cleanup-frozen-smoke.json, build/objects-cleanup-button.png.

## Background cleanup feature build preparation (2026-10-15)

The operator was still running Camera aliases and raster readiness v0.7.198.
The cleanup changes are now ported onto that exact frozen revision
8ce10c123114412dcb6c5be7ca53f6cca0b58bcc in codex/background-cleanup, preserving
its newer camera, raster-streaming, capacity, readiness and axis-readout fixes.
The isolated branch passed all 450 focused Windows Python 3.14 tests covering
cleanup, persistence, source verification, raster continuity, workspace, import,
controller-state projection and job-preview widgets. Repository Ruff and
application compileall passed. An initial test invocation lacked the temporary
parent directory; after creating it all tests passed without code changes.
Canonical frozen packaging and isolated startup verification are next. No
interactive GUI or physical hardware verification, Pi update, remote CI or main
merge is claimed. The running operator process is left under operator control.

## Image background cleanup (2026-10-15)

Implemented in the desktop project pipeline: select one unlocked image and use
Objects → Image → Clean background. Cleanup defaults off; tolerance 0–64 means
brightness >= 255 minus tolerance, with a starting tolerance of 5 (250–255).
Four-neighbour flood fill starts from all image edges at full resolution after
alpha-to-white compositing. Only connected light pixels become pure white;
enclosed highlights remain unchanged. Settings apply before physical resampling
and dithering. The canvas, before/after dialog and generated raster use the same
mask. Cache entries and recovery distinguish copies with different settings.
Apply is one undoable edit and uses normal project/job invalidation. The original
asset and its SHA identity remain unchanged. Replaced sources and stale review
are rejected. Trace-to-vector continues to review the original source independently.

Schema 5 persists optional image.geometry.background_cleanup with exact boolean
"enabled" and integer "tolerance" fields. Schemas 1–4 migrate with cleanup off;
cleanup fields in older schemas and malformed settings are rejected. Older E3
builds reject schema 5 rather than silently engraving without cleanup. Atomic
save, backup, autosave, controller gates and browser single-SVG behavior remain
unchanged.

Verification: 356 distinct focused Windows tests passed across the broader
raster run (354) and final cleanup run (28), including cleanup acceptance/
rejection, raster generation and guards, project persistence, source identity,
workspace caching and offscreen widgets. The supplied barrel source was inspected
in the actual offscreen dialog: tolerance 5 whitened 578,173 of 1,573,869 pixels
without changing source bytes. The rendered offscreen dialog was visually
inspected. Final checks also verified rotated/mirrored minification equivalence,
alpha compositing, decode bounds and variant-specific preview quality recovery.
Repository Ruff and application compileall passed; scoped Ruff passed after
the final tests. Ruff reported existing inaccessible temporary directories.
No interactive operator, camera, controller or physical engraving test was run.
No frozen EXE rebuild, DEV TEST selection, remote CI or main merge is claimed.
Pre-existing shared-tree changes and unmerged branches remain intact; no branch
tips other than main were already merged into main at the initial hygiene check.


## Camera aliases, raster capacity and start readiness (2026-10-15)

Active branch codex/camera-alias-raster-capacity preserves unchanged camera
calibration across authenticated LAN/Tailscale aliases. A per-mapping sidecar
binds the stable camera by-id path and shared credential using HMAC; enrollment
requires the endpoint already accepted by the saved mapping. Different/missing
identity, corrupt binding, changed optics and unknown unbound aliases fail
closed. Calibration matrices, provenance, mapping digest and visual references
are not rewritten. Same-machine duplicated profiles may share this binding.

The common bounded stream ceiling is two million commands (64 MiB file bound
unchanged). Raster planning counts the shared M3/M4 and M5 once per row instead
of overcounting them per span. Existing exact output validation is retained.
Preview reports project checks separately from machine readiness, displays the
current start-block reason, and disables START when a powered job lacks required
measured focus. Pi submission still revalidates authoritative machine state.

Offline validation on the installed 1 GiB Pi, with process-local new limit and
controller creation forbidden, accepted 1,116,717 commands / 32,302,640 bytes.
Preflight took 89.13 s, finalize 89.69 s, cached policy/file recheck 4.32 s;
peak process RSS was 301,696 KiB. Maximum status latency across 7,111 samples
was 0.0203 s. This is offline Linux/Pi evidence, not physical execution.
All 262 distinct focused Windows cases pass across camera provenance/identity,
remote camera, preview/preflight, controller-state projection, raster generation,
command-cap acceptance/rejection and companion installation guards. Loopback
camera cases were rerun outside the socket-restricted sandbox. These include
offscreen widgets and simulated services, not interactive/physical testing.
Affected Ruff and compilation checks pass. Canonical Windows packaging and
the Pi companion installation are complete.
Full compatibility CI and integration into main remain pending.

The existing operator camera was authenticated over Tailscale and its mapping
identity sidecar enrolled. LAN-alias provenance checks pass with the same live
identity; bed calibration, visual reference, registry and network configuration
hashes are unchanged. This checks identity/provenance, not live LAN routing.
The preview's missing-measurement banner was rendered and visually inspected.
The v0.7.198 frozen bundle matches all 182 application modules and three
resources at 8ce10c123114412dcb6c5be7ca53f6cca0b58bcc. Isolated offscreen startup
passes with camera autostart and motion disabled. Canonical packaging, native
DLL checks and installer creation passed. The permanent E3 DEV TEST pointer was
updated atomically and read back, selecting Camera aliases and raster readiness
v0.7.198 at C:\Users\lukel\Documents\E3\.codex-worktrees\camera-alias-build\dist\E3\E3.exe.
The matching Pi companion is staged at
/tmp/e3-pi-two-million-2bf54224, manifest SHA-256
2bf542241c6986018e08135bda81c456ab4c5e7cc6c4efd8cefa60a29a779717.
After the user confirmed E3 closed and the machine idle, fresh authenticated
disconnected/disarmed/idle checks and no-client checks passed. The guarded
installer updated only gcode/limits.py, backed it up, preserved configuration/
focus/calibration/retained-Z hashes and restarted the hardware service. All
three manifested source hashes and the two-million-command limit were read
back. Authenticated Tailscale machine/camera access passed afterward: controller
disconnected, disarmed, no running job; camera online with fresh 1920x1080
manual-focus-10 frames. No controller connection, motion or laser was requested.
Ignored evidence: build/pi-two-million-installed.log and
build/pi-two-million-verified.log. Interactive operator and physical engraving
verification remain pending; the source branch is pushed, not merged into main.

## Duplicate machine calibration choice (2026-10-15)

Branch codex/duplicate-calibration adds a Duplicate dialog with a name and
same-machine/different-machine choice. Explicit same-machine selection retains
camera/calibration profile IDs and honeycomb span; the different-machine default
clears them. Machine/laser settings are deep-copied; no running session,
machine-ID-scoped reach evidence, or hardware authority is cloned. Existing
camera-provenance checks remain unchanged. All 72 focused Windows machine-manager
and registry tests pass, including both choices, persistence, unchanged source
and running identity, and cancellation. These are offscreen widget/simulator
checks. A first attempt hit temporary-folder ACL errors; the fresh workspace
temporary-directory run passed. Affected Ruff and compilation checks pass.
The requested follow-up enables Out by default on newly created raster image
layers. Existing raster-layer choices and saved-project values remain unchanged.
All seven raster-import tests pass, including existing On/Off persistence and
invalid-import rejection, bringing the focused set to 79. Affected Ruff and
compilation checks pass. Canonical Windows packaging and installer creation
passed for v0.7.197 at exact application revision
9983442b36d9cf271f150856a6996bf1d31ced29. All 181 frozen modules and three
resources match that revision. Isolated frozen offscreen startup passed with
camera startup and motion disabled; the duplicate dialog was also rendered and
visually inspected with native Windows fonts. The permanent E3 DEV TEST pointer
selects Calibration copies and raster output defaults at
C:\Users\lukel\Documents\E3\.codex-worktrees\raster-capacity-dev\dist\E3\E3.exe.
No Pi update was needed. Interactive operator/hardware verification and full
Windows compatibility CI remain pending; the feature is not merged into main.

## Pi Tailscale access (2026-10-15)

The installed hardware node remains bound to 192.168.5.18:8765/8766. Added
e3-tailscale-8765.socket and e3-tailscale-8766.socket, enabled at boot, listening
only on 100.84.214.111. Matching DynamicUser systemd-socket-proxyd services
forward TCP to the existing LAN endpoints, preserving E3 authentication.
The hardware service was not restarted and its machine configuration was not
changed. Read-only authenticated Windows requests through both Tailscale ports
passed: controller disconnected/disarmed, camera connected with fresh frames.
No controller connection, motion or laser command was requested. This verifies
network access, not physical operation. The proposed all-interface binding was
rejected by automatic approval review and was not applied.

## Large-job start and honest progress follow-up (2026-10-15)

The reported 279,180-command/8,075,693-byte Pi submission required 212.24 s
for verification and exceeded the 130 s client deadline. An isolated,
unconnected validator using the exact recorded program now takes 18.59 s on
the same Pi. Strict canonical raster parsing avoids duplicate parsing and
per-line configuration reconstruction; other syntax retains the allowlist.
Validation yields periodically for other Python workers. One locally validated
immutable proof is reused only with unchanged fields and current safety policy.
Pi START still reads/hashes the committed file and compares its exact bytes;
restart loses the proof and requires full revalidation.

Explicit START intent spans inert upload/verification, with the temporary
one-use authorization created only after preparation. STOP/disarm/session
changes invalidate it. Pre-armed legacy submissions retain expiry behavior.
Preparation/START RPC budgets scale from 130 to at most 900 seconds; monitoring
and STOP deadlines are unchanged. This is a fallback, not the speedup.
Progress retains its local preparation stage even when machine polling fails,
labels sent files as not ready while checking, and displays explicit failures.
No physical execution or controller access has been performed for this fix.
386 focused Windows Python 3.14 tests pass after the policy-drift diagnostic
regression was corrected and its five related cases rerun. The prior focused
Pi-owned loopback and air-assist tests also passed. Tests use simulated
controllers and offscreen widgets. Repository Ruff and compileall pass.
Final START RPC pins the pre-preparation controller session through request
serialization. All 69 remote-service cases pass, bringing the focused set to
387 distinct passing cases. No full-suite run is claimed.

Packaging resumed after the Windows shutdown handoff. The permanent E3 DEV TEST
pointer now selects Responsive large-job preparation v0.7.196, branch
codex/large-job-start, exact application revision
fdfe9b22cbaa92e8c541b45cde3e558669bab4e2. Target:
C:\Users\lukel\Documents\E3\.codex-worktrees\large-job-start-build\dist\E3\E3.exe.
Canonical Windows packaging and installer creation passed, including the native
DLL guard. All 181 packaged application modules and three resources match that
revision. Frozen offscreen startup passed with isolated configuration/data,
camera autostart disabled, motion disabled, and no controller access. The
launcher pointer was updated atomically using set_dev_test_feature.py and read
back. Interactive GUI and physical engraving verification remain pending.

Full offline preparation of the recorded job measured preflight 21.91 s,
durable chunk storage 0.67 s, finalize/verification 22.34 s, and cached file/
policy recheck 1.06 s. Across 1,769 status samples the maximum call took
0.0021 s. Controller creation was explicitly forbidden. This is not physical
execution or interactive GUI verification. Evidence is in the source checkout's
ignored build/pi-preparation-benchmark.log. The guarded companion for the final
revision is dist/e3-pi-large-job-start-9dc978fb; the earlier staged Pi bundle
85cf832c contains identical Pi source but references the preceding commit.
After fresh disconnected/disarmed/idle checks and confirming no connected E3
clients, the final companion was installed over Tailscale at
greenhouse-climate@100.84.214.111. Its three manifested source hashes matched;
machine configuration, calibration and retained settings hashes were preserved.
The hardware-node service restarted active/running and remained disconnected,
disarmed, with no running job. No controller connection, motion or laser output
was requested. Installation evidence is in ignored build/pi-large-job-installed.log
and build/pi-large-job-verified.log. Full Windows compatibility CI and integration
into main remain pending; the feature branch is retained for operator testing.

## Raster capacity and preview work (2026-10-15)

Isolated branch codex/raster-capacity starts from the currently selected Escape
DEV TEST baseline. Shared-tree pending work is untouched; no prior feature tip
was already merged into main. Command capacity is raised from 250,000 to
1,000,000 through a shared generator/planner/MachineService constant. Existing
row, sample, asset, byte and hardware validation gates remain in place.
Raster previews default to high-contrast powered detail; the laser-off display
toggle now hides feed gaps as well as rapids, including active overlays.
Verification: 597 focused Windows Python 3.14 tests passed, covering larger
raster generation/indexing/validation, exact-cap acceptance, above-cap and
unsafe-tail rejection, browser generation, machine guards, Pi protocol/store,
planning goldens, preview widgets and the guarded companion installer. Repository
Ruff and application compileall passed. The final preview was rendered offscreen
and visually inspected with native Windows fonts. Initial sandbox test runs
were interrupted by local socketpair restrictions and temporary-directory ACLs;
the complete focused run outside the sandbox passed. A dense checker stress
check exposed an initial-render ownership regression from the new default;
display toggles now update visibility without scheduling geometry, and the
2,500-move deferred-ready regression test passes. Frozen version 0.7.195 at
f8c4bd3a2c311682fcab52193df1068a7867a9f6 is selected by the permanent
E3 DEV TEST pointer. Canonical packaging, exact packaged-source comparison,
native DLL guard and isolated offscreen startup passed. The tests-only
d619604 follow-up fixes shallow-checkout fixture handling without changing
the frozen application source.
The Pi passed 406 isolated focused tests in 861 seconds. With explicit operator
approval and fresh disconnected/disarmed/idle checks, the two-file companion
was installed at greenhouse-climate@192.168.5.18. Source hashes and protected
configuration hashes matched; e3-hardware-node.service restarted active/running.
No controller connection, motion or laser output was requested.
Remaining tests were stopped at the user's request. Interactive GUI, camera,
controller and physical engraving verification are pending. Very large jobs
may still exceed the existing 130-second remote preparation request timeout
or temporary START authorization lifetime; these were not extended in this
change, and end-to-end large-job execution is not verified.
The Pi companion is source-only and checks the recorded operation-focus
predecessor before replacement. Complete compatibility CI and integration
remain pending; the feature is not merged into main.

## Escape fix frozen DEV TEST handoff (2026-09-18)

E3 DEV TEST selects Escape cancels tools, version 0.7.192, branch
codex/escape-cancel, exact frozen application revision
`19d29ee4502925e588d919ee2aacfdb12f326dbb`. Target:
`C:\Users\lukel\Documents\E3\.codex-worktrees\escape-cancel-dev\dist\E3\E3.exe`.
The permanent pointer was updated atomically with set_dev_test_feature.py and
read back through the launcher validator. Reopen the permanent E3 DEV TEST
launcher to test. The prior stencil, polygon and rotation features are included.

Escape cancels drawing/polygon prompts and point picking, clears selection, and
rolls back unfinished object movement/resize/rotation without an undo entry or
machine stop request. The dedicated Stop action retains its controller path.
All 239 focused Windows Python 3.14 offscreen tests, repository Ruff and
application compileall passed. The canonical Windows packager and installer
completed successfully. The frozen bundle's 180 application modules and
three packaged resources match the exact committed revision; the native DLL
guard and isolated frozen offscreen startup smoke test passed. Camera startup
and motion were disabled in that smoke configuration. No interactive operator,
real camera, controller or laser verification was performed. Windows
compatibility CI remains pending the earlier private-repository push approval;
this feature branch is not merged into main. Prior working-tree work is retained.


## Escape cancellation fix (2026-09-18)

Escape now cancels local authoring, including the polygon sides prompt, and
clears selection instead of requesting software Stop. Unfinished object moves,
resizes and rotations restore their original state without a history entry.
The dedicated Stop action retains its existing controller connection.

Initial focused Windows offscreen verification: 87 tests passed covering
polygon cancellation with prompt focus, repeated Escape, all drawing stages,
selection, point picking and transform rollback. Tests assert no stop request
on Escape and verify explicit Stop still invokes the stop handler. Scoped
Ruff passed. The isolated checkout subsequently passed all 239 focused Windows
tests, repository Ruff and application compileall. Frozen-build, interactive
and physical verification pending.

## Drawing tools frozen DEV TEST handoff (2026-09-17)

E3 DEV TEST now selects Stencil, polygon and rotation tools, version 0.7.190,
branch codex/drawing-tools, exact frozen application revision
`4f0f2270e1212eb7e559570082662253f3e0d020`. Target:
`C:\Users\lukel\Documents\E3\.codex-worktrees\drawing-tools-dev\dist\E3\E3.exe`.
The permanent pointer was updated atomically with set_dev_test_feature.py and
read back through the launcher validator. Reopen E3 DEV TEST to load this build.
The normal launcher and permanent DEV launcher executable/shortcut were unchanged.

Includes aligned top/bottom stencil bridges, center-first polygon creation
with live 3–12-side preview/rejection above 12, and Ctrl-held axis rotation
snapping across object kinds, template placement and polygon drafting. The
baseline preserves the previous Saved gauge recognition feature build.

All 231 focused Windows Python 3.14 tests, repository Ruff and application
compileall passed in the isolated checkout. The canonical Windows packager and
installer completed successfully with a restricted build PATH. The DLL guard
passed; all 180 packaged application modules and three resources match the
frozen commit. Frozen offscreen startup loaded native Qt with isolated config/
data, camera autostart off, motion disabled and a nonexistent serial port.
This is not interactive operator, camera, controller or laser verification.
EXE SHA256: `456ee973ec4ef3797772d7fd60dbb04ec6b210ed901da2646e8dce54415c7361`.
Records: build/clean-build.log, build/frozen-verification.json and
build/frozen-smoke.json in the feature checkout. No Pi update was performed.

Branch upload and GitHub compatibility CI were rejected by automatic approval
review because they export repository contents beyond the local dev-build
request. Explicit approval was requested and remains pending; no push, CI run
or main integration is claimed. The feature branch is retained for operator
and compatibility verification. Unrelated shared-tree edits were preserved.

## Drawing tools feature source (2026-09-17)

Isolated feature based on the current Saved gauge recognition development build.
Adds consistent top/bottom stencil bridges, center-first regular polygon drawing
with a live 3–12-side prompt, and Ctrl-held horizontal/vertical rotation snapping.
Ctrl works across all object kinds, template placement and initial polygon
orientation; Shift retains 15-degree object rotation. Invalid side counts are
rejected, Create commits once, and Cancel discards the draft. Native POLYGON
paths preserve the picked circumcenter; no project schema change is required.

All 231 focused tests passed on Windows Python 3.14 in this isolated checkout.
Repository Ruff and application compileall passed. Desktop checks are offscreen
widgets. Frozen-build verification and compatibility CI remain pending. Hardware configuration, machine motion/arming/stop
behavior, Pi deployment and the normal launcher are unchanged. No physical
hardware or interactive operator verification is claimed by these source edits.
The original shared-tree edits and selected build remain intact during packaging.

## Saved gauge recognition frozen handoff (2026-09-17)

E3 DEV TEST selects Saved gauge recognition v0.7.185, branch codex/gauge-status,
frozen revision `a617f3af73c1f4997902f0aa7e850232d9dbb997`. Target:
`C:\Users\lukel\Documents\E3\.codex-worktrees\gauge-status-dev\dist\E3\E3.exe`.
The validated permanent pointer was updated atomically and read back. Reopen
E3 DEV TEST and click Check progress; do not repeat gauge teaching for missing
status. The saved Pi focus file's SHA256 remains
`3e66e7806863a340a5ae964f535875c8a68751c3631b8ddba5ab7e0b6b8dd9c8`.

The canonical Windows packager produced the EXE and passed its DLL guard.
All 178 packaged modules and three resources match the frozen commit. Isolated
offscreen startup passed with camera autostart off, motion disabled, isolated
settings/data and a nonexistent serial port. This is not an interactive or
physical hardware verification. No probing, gauge teaching or laser output was
performed. Installer compression and compatibility CI run 35222475908 were
still running at handoff verification; lint and POSIX recovery passed.
No merge to main is claimed while compatibility remains incomplete.

The isolated source passed all 59 focused tests, repository Ruff and compileall.
The same tests in the original working folder passed after bringing its older
focus-workspace test double up to date (58 passed initially; the affected
10-test wizard file then passed). Unrelated working-tree changes were preserved.
Records: build/clean-build.log, build/frozen-verification.json,
build/frozen-smoke.json. The first startup-check helper could not locate
PowerShell on the restricted PATH; using its absolute path completed the check.

## Saved gauge recognition fix (2026-09-17)

The wizard's Check progress now requests read-only machine status in its existing
background worker before reading setup evidence. Remote focus replies invalidate
that evidence cache; previously the wizard could mistake the resulting gap for
an incomplete gauge calibration. Unknown status and reported incompatibility
now have separate messages and do not send the operator to reteach the gauge.
A compatible saved gauge offset remains complete independently of the bed survey.
The cached setup-guide read stays free of network I/O. No calibration data,
controller behavior, motion gates or measurement authority is changed.

Focused Windows Python 3.14 tests: 59 passed (gauge status, setup snapshots,
precision evidence and offscreen setup wizard). Repository Ruff, compileall and
diff checks passed. Frozen-build verification remains pending. No physical probing, gauge teaching or laser test is part of this fix.
The saved Pi gauge file was observed read-only; it was not changed.

## Base-map containment frozen handoff (2026-09-17)

E3 DEV TEST now selects Base-map grid containment, version 0.7.184, branch
codex/base-map-containment, exact frozen application revision
`1d62304d855d6a07cf8c48de4d4ebd2353f53121`. Target:
`C:\Users\lukel\Documents\E3\.codex-worktrees\base-map-containment-dev\dist\E3\E3.exe`.
The permanent pointer was updated atomically and read back through the launcher
validator. Reopen E3 DEV TEST and prepare a NEW base-map job; an already prepared
preview retains the old coordinates. No physical setup, normal E3 launcher,
Pi installation or firmware was changed.

The canonical Windows packager/installer completed after building outside the
sandbox with a verified restricted PATH. Two sandboxed attempts were rejected
by the native DLL guard because sandbox child processes restored injected
Poppler library paths. The final bundle passed that guard; all 178 application
modules and three resources match committed source. Frozen offscreen startup
passed with isolated settings/data, camera autostart off, motion disabled and
a nonexistent serial port. EXE SHA256:
`01b266b16b4862713255bdb5edd208d895e1c6a3166af2c4f230515690dd665d`.
Records in the feature checkout: build/clean-build.log,
build/frozen-verification.json and build/frozen-smoke.json.

Focused local checks passed as recorded below. Approved compatibility CI run
35214103484 passed lint and POSIX controller recovery. Windows Python 3.10:
5669 passed, 133 skipped, three installer-fixture errors due to missing pinned
Git history. Windows Python 3.12: 7004 passed, 51 skipped, the same three errors
and one existing retained-Z visibility test failure. That visibility failure
was reproduced unchanged on the previous raster/readout source checkout.
Thus full compatibility CI is NOT green; these separate baseline issues and
main integration remain pending. No interactive GUI, camera, controller or
laser test was performed. Physical calibration accuracy remains unverified.


## Base-map recalibration containment fix (2026-09-17)

Base-map recalibration now fits its keyed grid inside the current saved
four-corner honeycomb with boundary clearance for the largest mark. The UI
and generated program share the target calculation. Prepared jobs bind the
support/map and reject changed geometry at Start and capture. First-time
mapping without current support retains its machine-bounded bootstrap path.
No machine bounds, physical configuration, Pi service or firmware was changed.

Verification: 163 focused Windows Python 3.14 tests passed (base mapping,
registration, offscreen Machine Setup/wizard, height acquisition). Three
containment cases additionally passed with zero/nonzero laser-spot offsets
and nonoverlapping support. Repository Ruff and application compileall passed.
Two stale wizard fakes were updated to expose existing focus-workspace busy
methods. No interactive GUI, camera, controller or laser test was performed.
Frozen build and operator validation are pending; compatibility CI and main
integration remain pending. The isolated feature starts from the selected
0.7.183 raster/readout source; unrelated shared-tree changes are preserved.


## Continuous raster and fixed XYZ readouts frozen handoff (2026-09-16)

E3 DEV TEST now selects Continuous raster and fixed XYZ readouts, version
0.7.183, branch codex/raster-steady-readouts, exact application revision
`ed516c024c2e5a66591602e14453b221db051e49`. Target:
`C:\Users\lukel\Documents\E3\.codex-worktrees\raster-steady-readouts-dev\dist\E3\E3.exe`.

The isolated feature source retains the selected 7 mm raster-focus behavior.
Raster uses inline zero/nonzero power through each row and explicit M5 before
row transfers. Start Here and both preview parsers preserve this behavior.
Fixed 154 x 38 logical-pixel X/Y/Z boxes sit above their controls. X/Y report
completed Home/jog positions, clearing during motion or unavailable status;
Z retains its established live/readback freshness and reference qualifications.
No Pi update or firmware change is needed for this command sequence.

Verification: 433 focused Windows checks passed, plus the expanded 26-case
raster continuity run, 80 browser/simulation checks, 10 hardware-authorization
unit tests and 46 final readout/telemetry tests. These counts describe runs and
overlap. Repository Ruff, compileall and scoped whitespace checks passed.
Native Segoe UI offscreen rendering was visually inspected. All 178 packaged
modules and three resources match committed source. The canonical packager's
DLL guard and frozen offscreen startup passed with isolated configuration/data,
camera autostart off, motion disabled and a nonexistent serial port. No
interactive GUI, camera, controller, or physical laser test was performed.

The feature pointer was atomically updated and read back through the launcher
validator. The normal E3 application, permanent launcher EXE and shortcut were
unchanged. EXE SHA256:
`8cadea6770450dd84668cd5108195df1ed084927112dfeda354918be3b57bd4e`.
Local records in the feature worktree: build/final-focused.log,
build/frozen-verification.json, build/frozen-smoke.json,
build/axis-readouts.png and build/raster-readouts-build.log (untracked).
The canonical Windows packager and installer completed successfully.

Push and Windows compatibility CI were rejected by automatic approval review,
which requires explicit user approval to upload the private branch/source to
origin. Approval is pending; no push or CI dispatch occurred. Main integration
and physical raster validation remain pending. Existing shared-tree changes
are preserved; this task's implementation lives in the named feature worktree.


## Continuous raster and fixed Machine coordinate boxes (2026-09-16, source verified)

Feature branch codex/raster-steady-readouts is based on the selected raster-focus
DEV TEST source, preserving the pending ancestor features and shared-tree edits.
Raster M3/M4 S0 is established before lead-in; inline G1 power changes retain
one feed through engraving, gaps and overscan. Standalone M5 remains at every
row end before rapid travel. Zero-power output never enables the laser.
Shared preview parsers and Start Here now track modal enable separately from
power, preserving powered spans, air assist, correction and laser-off gaps.
The browser single-SVG generator is unchanged. Existing MachineService inline-S
validation supports this output; no Pi service or firmware update is required.

Machine X/Y readouts show existing completed Home/jog coordinates above the
jog controls, clearing during motion, stale/error/disconnected or unreferenced
status. Z retains its existing live telemetry/freshness and authority rules.
All three boxes are fixed 154 x 38 logical pixels. Z qualifications are shown
below the box and in its tooltip rather than making the box grow.

Verification: 433 focused Windows Python 3.14 checks passed, plus 26 raster
continuity cases covering M3/M4, zero/nonzero overscan, power correction,
passes, air assist, Start Here, preview agreement and rejection guards.
The existing MachineService test run passed all selected controller tests;
its earlier raster failures were resolved by the preview fix and passed in the
433-check run. Repository Ruff and application compileall passed. UI checks
are offscreen widgets; physical motion/laser behavior remains unverified.
Frozen build, operator testing, compatibility CI and main integration pending.


## Raster surface focus Pi deployment complete (2026-09-16)

The user explicitly confirmed greenhouse-climate@192.168.5.18 and authorized the
update. Companion `e3-pi-operation-focus-c018c2e8`, from application revision
`1e904823e134c49f319f9379b4bca665bac7bcae`, is now installed. E3 DEV TEST remains
selected at version 0.7.181 with the matching desktop build recorded below.

All 322 isolated Linux/Pi fake-controller tests passed in 112.45 seconds on
Python 3.13.5 ARM64 (NumPy 2.5.3, OpenCV 4.14.0, pytest 8.4.2). The test source
manifest is 6a79cf83c5fbb23fcc98e4c0f59e1a3c173bfa8892792d59bbc1eaa4996d4b01.
All 20 companion files match the exact tested source bytes after LF normalization.

The guarded installer freshly confirmed disconnected, disarmed, idle and no
connected E3 clients before stopping the service. Five existing files were
replaced with adjacent backups and one new operation-focus module was added.
All 20 installed source hashes were then verified. Configuration, probe XY
calibration, taught gauge offset, saved honeycomb, Z limits and cooling settings
have identical before/after hashes. No firmware flash, Home, probe, travel,
job or laser-output request was issued.

After restart the service reports active/running, PID 6005, NRestarts 0,
ActiveEnterTimestamp Wed 2026-09-16 18:07:15 MDT, and pi-operation-focus-v1.
Authenticated status confirms disconnected/disarmed with no active or running
job. Records: build/raster-pi-tests.log, build/raster-pi-install-applied.log,
build/raster-pi-installed-verification.log. The previous upload block is resolved.

Reopen E3 DEV TEST, reconnect, establish any required references, and measure
the workpiece again. Raster/image uses a 7 mm measured surface gap; cut/vector
and Fill retain their previous focus rule. Physical focus qualification and
interactive operator checks remain pending, as do compatibility CI and main
integration. The Windows build itself was not rebuilt or changed by this deploy.

## Raster surface focus frozen build; Pi upload pending (2026-09-16)

E3 DEV TEST now selects Raster 7 mm surface focus, version 0.7.181, branch
codex/stable-panel-scroll, exact application revision
`1e904823e134c49f319f9379b4bca665bac7bcae`. Target:
`C:\Users\lukel\Documents\E3\.codex-worktrees\raster-surface-focus-dev\dist\E3\E3.exe`.

The canonical Windows packager and installer completed. All 306 focused Windows
checks passed in the isolated source checkout; repository Ruff and compileall
passed. All 178 packaged application modules and three resources match committed
source. Frozen offscreen startup loaded native Qt with isolated settings, camera
autostart disabled, motion disabled and a nonexistent serial port. The permanent
feature pointer was updated atomically and validated. Normal E3 and the permanent
launcher executable/shortcut were unchanged. EXE SHA256:
`e26512ab19d1b7e7cc68d1d9a5e95f669f40bf95f8a7fa83770c5230eefbc0ea`.
Records: build/raster-focus-build.log, build/raster-focus-frozen-verification.json,
build/raster-surface-focus-frozen-smoke.json, build/raster-frozen-source-tests.log.

Matching companion is `dist/e3-pi-operation-focus-c018c2e8`, frozen from the
same revision. Its 20-file manifest SHA256 is
`c018c2e8c5b5b14b2c345afe05f9a3433e8daea08f41a9fbc86b43780a4b2fe0`.
Three exact-predecessor/idempotence/unknown-edit installer checks passed. Read-only
SSH verified all 19 installed precision-companion files against their recorded
baseline. Pi service was active with zero restarts, idle and disarmed. The user
subsequently confirmed both desktop clients were closed.

Pi source upload was rejected by automatic approval review because the review
requires explicit confirmation that greenhouse-climate@192.168.5.18 is the user's
trusted destination for the update and tests. That confirmation is pending.
No upload, source replacement or service restart occurred; no motion or laser
command was requested. The prepared Linux fake-controller test archive has source
manifest SHA256 6a79cf83c5fbb23fcc98e4c0f59e1a3c173bfa8892792d59bbc1eaa4996d4b01
but has not been uploaded or run. Raster execution requires the matching Pi
update and remeasurement. Physical focus qualification, interactive operator
checks, compatibility CI and main integration remain pending.

## Raster surface focus source work (2026-09-16)

Active shared-tree change: raster/image operations use a fixed 7 mm gap above
the measured surface. Cut/vector and Fill retain the existing focus rule.
Strict immutable E3OPFOCUS instructions select targets in MachineService; mixed
jobs lift/refocus only across laser-off, drained, verified-clearance boundaries.
Original measurement/calibration and cut focus retention remain unchanged.
Preview and Start Here preserve operation modes; remote jobs require the new
`pi-operation-focus-v1` companion capability and current measured workpiece.

Verification: 291 existing focus/toolpath/restart checks passed. The 403-check
integration run passed 400 immediately; its three stale test expectations were
corrected and passed in focused reruns. Final checks include 75 operation/UI/golden
checks, 69 operation/UI checks after the last guard additions, and all three
Pi-owned upload cases (cut, raster, mixed) over authenticated loopback with fake
controllers. Repository Ruff, compileall and scoped whitespace checks passed.
Golden executable commands, geometry, power and timing are unchanged apart from
the new focus directive pair; preview metadata and line numbers reflect it.
All checks used Windows Python 3.14.4. Desktop checks were offscreen widgets;
Windows 3.10/3.12 compatibility CI has not run for this uncommitted source work.
No new frozen build, Pi installation, real camera or physical controller/laser
test has been performed for this change. Existing unrelated shared-tree work is
preserved. This is not a merged/released or physically verified feature.

## Simplified Machine panel frozen handoff (2026-09-16)

E3 DEV TEST selects Simplified Machine panel, version 0.7.179, branch
codex/stable-panel-scroll, exact application revision
`92a746ff3e94af4a55a0d9f801060e136644da20`. Target:
`C:\Users\lukel\Documents\E3\.codex-worktrees\machine-panel-cleanup-dev\dist\E3\E3.exe`.

Includes both daily panel removals and the guarded Z-maximum editor in Machine
Setup -> 7 - Z / laser focus, retaining prior scrolling, profile and distribution
features. 486 focused Windows offscreen desktop/backend/remote/launcher tests,
repository Ruff and application compileall passed in the isolated source checkout.
177 packaged modules and three resources match committed source. The canonical
packager's native DLL guard and isolated frozen startup check passed: camera
autostart off, motion disabled, nonexistent serial port. No interactive operator,
camera, controller or laser test was performed for this build.

The permanent feature pointer was selected atomically and read back through the
launcher validator. Normal E3 and the permanent launcher/shortcut are unchanged.
EXE SHA-256: 9e6ff59b18e2621006d1f2785f3ae231466104c6be96f28e1d04168d31d8dcdd.
Local records: build/machine-panel-cleanup-frozen-verification.json and
build/machine-panel-cleanup-frozen-smoke.json (intentionally untracked).
Operator validation, compatibility CI and main integration remain pending.


Build preparation: 486 focused Windows offscreen desktop/backend/remote/launcher
tests passed in the isolated checkout; repository Ruff and compileall passed.

## Daily Machine panel cleanup and setup Z maximum

The daily panel omits the two spot-transfer buttons and the complete marked
maximum/duplicate focus status/Ender reconnect/Saved Z section. Manual Z jog,
reference/measurement, workpiece focus and actionable errors remain. Machine Setup
-> 7 - Z / laser focus -> Maximum Z height provides the existing guarded host-side
maximum editor; setup retains recovery and saved-Z controls. Backend limits,
controller routes and persistence are unchanged. The setup editor observes modal,
busy, suspension and shutdown gates. 455 focused Windows offscreen desktop/backend
and remote tests passed in the shared tree; operator validation is pending.


## Stable button positions frozen handoff (2026-09-16)

E3 DEV TEST selects Stable button positions, version 0.7.177, branch
codex/stable-panel-scroll, exact application revision
`dcd935e70c3c2f6693be6225c79d2136a2b2f46b`. Target:
`C:\Users\lukel\Documents\E3\.codex-worktrees\stable-panel-layout-dev\dist\E3\E3.exe`.

The 0.7.175 recording shows remaining layout movement when status notes appear
and the Z readout wraps. This follow-up anchors the clicked button across those
layout changes, while deliberate navigation releases it. The previous frozen
build is preserved. This recording supports UI diagnosis only; it does not
qualify controller, firmware, configuration or physical motion behavior.

407 focused Windows offscreen desktop/launcher tests passed; all 15 scrolling
regressions also passed in the isolated feature checkout. Repository Ruff and
application compileall passed. The canonical packager's native DLL guard passed;
177 packaged modules and three resources match the committed source. Frozen
startup passed with isolated data, camera autostart off, motion disabled and a
nonexistent serial port. No new interactive or physical hardware test was done.
The permanent pointer was atomically updated and validated; normal E3 and the
permanent launcher executable/shortcut were unchanged.

EXE SHA-256: e647e81d40475d3de7ffb899da9aef8151a55cb89b76699bbf17fc59c9763719.
Local verification records: build/stable-panel-layout-frozen-verification.json
and build/stable-panel-layout-frozen-smoke.json (intentionally untracked).
Operator validation, compatibility CI and main integration remain pending.


Verification: 407 focused Windows offscreen desktop/launcher tests passed;
15 scroll tests also passed in the isolated feature checkout. Repository Ruff
and application compileall passed. New operator validation remains pending.


### Follow-up: keep the clicked button stationary during status layout changes

The 0.7.175 operator recording still shows movement as live Z text wraps and a
telemetry note appears. StableScrollArea now anchors the clicked button's viewport
position across asynchronous layout changes, including disabled controls. Wheel,
scrollbar, Tab and explicit reveal navigation release the anchor. Content remains
fully readable and controller behavior is unchanged. Regression coverage includes
the actual Home/reference layout, narrow/wide forms, disappearing controls, and
user navigation; the recording is UI evidence, not physical hardware qualification.


## Stable panel scrolling frozen handoff (2026-09-16)

E3 DEV TEST selects Stable panel scrolling, version 0.7.175, branch
codex/stable-panel-scroll, exact frozen application revision
`d8cd8daf7dfb09abd030774cd010007608087e81`. Target:
`C:\Users\lukel\Documents\E3\.codex-worktrees\stable-panel-scroll-dev\dist\E3\E3.exe`.

This isolated checkout retains profile Save/highlighting, confirmation colors,
and distribution changes. 398 focused Windows offscreen desktop/launcher tests,
repository Ruff and application compileall passed. All 177 packaged application
modules and three changed resources match committed source; the canonical packager's
native DLL guard passed. Frozen offscreen startup passed with isolated data,
camera autostart disabled, motion disabled and a nonexistent serial port.
No interactive operator, camera, controller or laser test was performed.
The permanent feature pointer was selected atomically and read back through the
launcher validator. The normal application and permanent launcher are unchanged.

EXE SHA-256: cf2d90042e37ec44a2a67911d0c77aef8cd3eac6318d9ad551c758673b4b32bb.
Local records: build/stable-panel-scroll-frozen-verification.json and
build/stable-panel-scroll-frozen-smoke.json (intentionally untracked).
Compatibility CI/main integration remain pending. Reopen E3 DEV TEST to check
Home/reference and other buttons retain panel position during busy transitions.


Verification: 398 focused Windows offscreen desktop/launcher tests, repository
Ruff and application compileall passed. No hardware or interactive GUI testing.

Desktop scroll stability: all form scroll areas preserve their position when
action buttons disable and Qt transfers focus, including Home/reference.
User scrolling, Tab/Shift+Tab and explicit setup-guide navigation are retained.
Windows offscreen regression tests cover the real focus panel busy transition.
Interactive operator validation and compatibility CI/integration remain pending.


## Confirmation/profile feedback frozen handoff (2026-09-16)

E3 DEV TEST now selects Confirmation colors and profile Save highlight, version
0.7.173, branch codex/profile-feedback, exact frozen application revision
8f07bb97f268bb866d04e3fe2a390e741a66a21f. Target:
`C:\Users\lukel\Documents\E3\.codex-worktrees\profile-feedback-dev\dist\E3\E3.exe`.

The isolated checkout retains the previous saved-profile and distribution features.
81 focused Windows tests, repository Ruff and compileall passed. The canonical
Windows packager used a restricted PATH and passed the native DLL guard. All 176
packaged application modules and changed resources match the committed source.
Frozen offscreen startup passed with isolated data, native Qt, camera autostart
disabled, motion disabled and a nonexistent serial port. No interactive operator,
camera, controller or laser testing was performed. The permanent feature pointer
was selected atomically and read back through the launcher validator. The normal
E3 application and permanent launcher executable/shortcut were unchanged.

EXE SHA-256: c7b00d22c1f1e7e756b20dc08e9ef0d3217b95c54fb47ba9b4ebb31349691f3d.
Local records: build/profile-feedback-frozen-verification.json and
build/profile-feedback-frozen-smoke.json (intentionally untracked).
Compatibility CI/main integration remain pending. Reopen E3 DEV TEST to test
Yes/No/Cancel colors and Save highlighting after editing a selected profile.


Desktop confirmation and profile feedback: Yes is green, No red and Cancel
gray regardless of the default choice. Profile Save is green when the current
ordered layer settings differ from the selected saved profile, and clears after
saving, loading or reverting. Cancelled/failed saves retain the highlight.
Existing defaults and hardware behavior are unchanged.

Source verified by 42 focused Windows offscreen tests, affected-code Ruff and
compileall; frozen build verification and interactive review are pending.


## Save existing layer profiles (2026-09-16, source verified)

The Cuts profile controls now include Save, which overwrites the selected saved
profile only after a named Yes/No confirmation (No is the default). No selection
disables Save. Save As remains create-only. Saving commits pending numeric edits
before confirmation, validates the full layer set, requires the existing profile
and matching running machine/tool scope, then atomically publishes the library.
Cancellation, missing profiles, incompatible scope and write failures preserve
the saved library. The controls wrap below the selector in narrow inspectors.
No project schema, controller, browser, motion or laser-output change is involved.

Verification: 68 focused Windows Python 3.14.4 profile, layer-edit, menu, dock and
launcher tests passed. Repository Ruff and application compileall pass. The
900 x 680 and 1080 x 780 full-window layouts and the real overwrite popup were
rendered offscreen with native Segoe UI and visually inspected. Tests cover
Yes/No/dismissal, committed numeric edits, other-profile preservation, same-name
replacement, scope/missing/invalid-data rejection and atomic publication failure.
The dock fixture now uses an isolated profile library rather than operator data.
No interactive operator, camera, controller or laser testing was performed.

The isolated codex/profile-save branch starts at e0ae0eb and retains the verified
distribution-area, layer-profile and setup changes. Compatibility CI and main
integration remain pending.

Frozen handoff: E3 DEV TEST selects **Save layer profiles**, version **0.7.171**,
branch `codex/profile-save`, exact application revision
`50a09adbbdaf7f18f2c98df16228cb99e182146c`.
Target: `C:\Users\lukel\Documents\E3\.codex-worktrees\profile-save-dev\dist\E3\E3.exe`.
The canonical packaging/build_windows.ps1 completed with a restricted build PATH;
the native DLL guard passed. All 176 packaged application Python modules and
three changed resources match the exact committed source. EXE SHA-256:
`0b0f7eb31ff59b4118f61f0011e70d9ef4b9515eae8b2b9fd308f46c3c4f56ac`.
Frozen offscreen startup loaded native Qt using isolated data, camera autostart
disabled, motion disabled and a nonexistent serial port. The pointer was selected
atomically with set_dev_test_feature.py and read back through the launcher
validator. The permanent launcher and regular E3 were not modified. Local records:
build/profile-save-frozen-verification.json and build/profile-save-frozen-smoke.json
(intentionally untracked). Reopen E3 DEV TEST, select a profile, edit its layers,
then Save and confirm Yes; No leaves the saved profile unchanged.


## Distribution areas (2026-09-16 UTC, frozen feature verification)

Desktop Distribute horizontally/vertically opens an area chooser. Full bed uses
project work-area bounds; Chosen rectangle uses a square-cornered, axis-aligned
native rectangle, fixed and excluded from movement. Both use equal bounding-box
edge gaps including end margins, retain sizes, and move on the other axis only
as needed to fit. Current selection span preserves the previous center-spacing
behavior. Invalid and already-even layouts are explained. Apply is one undoable
project edit and Cancel changes nothing. Browser/controller paths are unchanged.

Verification: 99 focused Windows Python 3.14.4 checks passed in the isolated
checkout: alignment, distribution acceptance/rejection, offscreen dialog/history,
menus, layer profiles and DEV TEST launcher. Repository Ruff and application
compileall passed. Offscreen dark-theme dialogs were inspected at 560 x 330 with
Windows Segoe UI. No interactive operator, camera, controller or laser testing
was performed. Compatibility CI and main integration remain pending.

Frozen handoff: E3 DEV TEST selects **Distribution areas and layer profiles**,
version **0.7.169**, branch `codex/distribution-areas`, exact application revision
`2f1edd70ff81377780d5f8353c10a5749831fecc`.
Target: `C:\Users\lukel\Documents\E3\.codex-worktrees\distribution-areas-dev\dist\E3\E3.exe`.
This branch starts at the verified layer-profile branch revision 9c07f2b;
that feature and the previous setup/precision changes are retained. The canonical
packaging/build_windows.ps1 generated the bundle using a restricted build PATH;
its native DLL guard passed. All 176 packaged application Python modules and
three changed resources match the exact committed source. EXE SHA-256:
`1c6b1e9bdd6647a1b2635eb0426a4083190a79fbb4b3d6d8c96c0a0182b2b24f`.
Frozen offscreen startup loaded native Qt with isolated user data, camera
autostart disabled, motion disabled and a nonexistent serial port. The permanent
pointer was selected atomically with set_dev_test_feature.py and read back
through the launcher validator. The permanent launcher and normal E3 were not
modified. Local records: build/distribution-areas-frozen-verification.json and
build/distribution-areas-frozen-smoke.json (intentionally untracked).

## Cut/layer profiles and Tools cleanup (2026-09-16, source verified)

Desktop-only implementation adds Profiles above the Cuts layer table, with
Load, Save As and Delete. Whole layer sets are stored atomically in the native
user-data directory as layer-profiles.json (library schema 1), separately from
projects, material recipes and Qt settings. Profiles are scoped to the running
machine/tool profiles. Loading preserves matching layer IDs, otherwise matches
unique colors; missing/ambiguous used layers and many-to-one reassignment reject.
Loading is one undoable project command and invalidates prepared jobs through
the existing revision/history path. Saved settings include output/show flags.
The seven drawing/template/trace duplicates are removed from Tools; sidebar
actions and keyboard shortcuts remain.

The user authorized verification and a frozen DEV TEST build after reviewing
the implementation. All 98 focused profile, layer editing/assignment, material
recipe, menu, compact dock and launcher tests pass on Windows Python 3.14.4.
Repository Ruff and application compileall pass in the isolated feature checkout.
Offscreen full-window checks at 900 x 680 and 1080 x 780 use native Segoe UI
13 pt text. The profile row remains usable above the table; saved settings,
object matching, undo/redo, prepared-job invalidation and failed atomic
publication are covered. Screenshots were visually inspected. The GUI test
restores its temporary font registration to avoid affecting other layout tests.
No interactive operator, real-camera or hardware test has been performed.

Build branch codex/layer-profiles starts at 8e58ae5 (the current setup-wizard
feature); it excludes concurrent Arrange/distribution edits in the shared tree.
The earlier setup/precision compatibility CI and integration remain pending;
no GitHub upload or main merge is part of this local operator-test handoff.
Frozen handoff: E3 DEV TEST selects **Cut and layer profiles**, version
**0.7.167**, branch `codex/layer-profiles`, exact application revision
`9f8159306e2abf710f1bd0585eeb6553d796318a`.
Target: `C:\Users\lukel\Documents\E3\.codex-worktrees\layer-profiles-dev\dist\E3\E3.exe`.
The canonical packaging/build_windows.ps1 completed in the isolated checkout.
All 175 packaged application Python modules and three changed packaged resources
match the exact committed source. EXE SHA-256:
`316c238836b04abba9105c7a5470a6963f3556fe934d9b725f03af60cc85c2fd`.
The first sandboxed build was rejected by the existing DLL guard because the
sandbox re-injected tool-runtime DLL search directories. Rebuilding outside the
sandbox with a restricted PATH passed the same guard. No guard was weakened.
Frozen offscreen startup loaded native Qt using isolated application data,
camera autostart disabled, motion disabled and a nonexistent serial port.
No interactive operator, real-camera, controller or laser test was performed.
The permanent current-feature.json was updated atomically using
set_dev_test_feature.py and read back through the launcher validator. Regular E3
and the permanent launcher EXE/shortcut were not changed. Local verification
records: build/layer-profiles-frozen-verification.json and
build/layer-profiles-frozen-smoke.json (intentionally untracked).


## Clearer setup wizard (2026-09-15, operator feedback)

Operator testing of 0.7.163 found the wizard unclear: Step 5 requested "datum",
but Step 4 did not visibly reveal the Honeycomb height controls or explain how
to complete the step. This is interactive operator feedback, not a physical
calibration result. Earlier offscreen tests did not establish usability.

The wizard now uses plain-language titles, numbered instructions, Check progress
and named prerequisite buttons. Technical status reasons move to Troubleshooting
details. Instruction links reveal and highlight the exact nested reference,
probe-position, surface-measurement, gauge and Save honeycomb height controls.
Bed leveling measurements explains the five-measurement sequence and the
separate copy-average and explicit-save actions. Existing step IDs, completion
rules, file schemas, controller handlers and safety gates remain unchanged.
Desktop navigation only; no browser or Pi companion changes.

Verification: 270 focused Windows desktop/setup tests passed, repository Ruff
and compileall passed. Offscreen simulator screenshots at 900 x 680 show Step 4
instructions, navigation and the highlighted save control without overlap;
STOP remains visible. The bed-measurement dialog was also visually inspected
offscreen. Interactive operator acceptance and real hardware testing are pending.

Frozen handoff: E3 DEV TEST selects Clearer setup wizard, version 0.7.165,
branch codex/setup-wizard, revision 29c42e2fabcfa91176092171494eeb19e2db2032.
Target: `C:\Users\lukel\Documents\E3\.codex-worktrees\setup-wizard-clear-dev\dist\E3\E3.exe`.
Built using packaging/build_windows.ps1 in an isolated checkout with installed
dependencies and a restricted build PATH. All 33 changed packaged Python modules
and changed application resources match that revision. SHA-256:
`b573eb33916f639420be1510a06677d347fa88982d16d1227a5066fefb1dec98`.
Frozen offscreen startup passed with native Qt loaded, isolated simulator state,
camera autostart disabled and motion disabled. Permanent pointer updated with
set_dev_test_feature.py and read back through the launcher validator.
Local verification records: build/setup-wizard-clear-frozen-verification.json
and build/setup-wizard-clear-frozen-smoke.json (intentionally untracked).
No hardware commands or physical calibration tests have been performed here.
Compatibility CI/integration still await the earlier GitHub upload approval.


## Step-by-step setup wizard (2026-09-15 UTC, feature verification)

The desktop now has Machine Setup > Setup wizard: eight shared setup stages,
Back/Next navigation, explicit secondary-tool buttons and a final evidence
review. All setup tools returns to the full tabs; reopening resumes the same
wizard stage. Navigation does not mark evidence complete. The original guide
and existing calibration controls remain available. No machine protocol,
geometry, arming, motion, project schema or Pi companion change is required.

Evidence reads run under the existing background operation owner with an
observational mode that preserves focus-panel evidence. Busy navigation is held,
the selected tab remains stable during local work, and software STOP remains
available. Results after either dialog or external STOP are discarded; stale
qualification remains visibly stale. These controls are not safety-rated.

Verification: 106 focused Windows offscreen wizard, setup, asynchronous setup,
precision and evidence tests passed; all 161 focused laser-focus tests passed.
Repository Ruff and application compileall pass. Normal 1080x780 and compact
900x680 layouts were rendered offscreen with Windows Segoe UI and inspected.
This is offscreen widget verification only: no interactive operator GUI trial,
real-camera acquisition, physical probe or laser qualification was performed.
The inherited 0.10 mm placement target remains physically unqualified.

Frozen E3 DEV TEST **0.7.163**, feature **Step-by-step setup wizard**, branch
`codex/setup-wizard`, exact application revision
`cdaf7ce5448b3638158c0af63cf6b6cb84f97313`, is selected atomically through
`packaging/set_dev_test_feature.py`. Target:
`C:\Users\lukel\Documents\E3\.codex-worktrees\setup-wizard-dev\dist\E3\E3.exe`.
Adjacent metadata matches; EXE SHA256 is
`af6be88f4034352d8777e45fe4cb586d3482ed739dc3ef49990b7158c52e15ef`.
All 32 changed packaged Python modules match the exact committed source as code
objects, and all three changed packaged resources match. Frozen offscreen
startup loaded native Qt under an isolated simulator configuration, camera
autostart and motion disabled. The initial canonical build's guard rejected
foreign tool-environment DLLs; rebuilding with a restricted PATH passed that
same guard. The installed precision Pi companion is reused. Regular E3 and its
launcher are unchanged. Open E3 DEV TEST > Tools > Machine Setup > Setup wizard.

Main is unchanged; the prior destination-specific GitHub upload approval remains
unanswered, so compatibility CI and integration remain pending.

## Precision placement and guided setup (2026-09-15 UTC, feature verification)

The active feature implements the approved 0.10 mm maximum radial XY placement
target, including measurement uncertainty, on one flat parallel surface through
an intended interval reaching 20 mm above the honeycomb including spacers. The
target and interval are **not physically qualified**. No motion, probing,
camera calibration acquisition or laser placement test has been performed for
this feature. Historical fitted-point passes do not satisfy this target.

Implemented: native-detail precision captures; continuous rigid template
placement and snapping suspension; reviewed alignment against a frozen capture;
explicit trace-tolerance evidence; an immutable selected measured surface;
non-destructive schema-2 lower/upper/middle observations; consistent material
mapping for photographs, probe clicks, detection and template/trace placement;
separate fixed support bounds; stale asynchronous/capture/job rejection; strict
E3SURFACE v1 job metadata and Pi capability validation; schema-4 project provenance
with schema 1–3 geometry migration; a UI-neutral checklist/evidence foundation;
five-position leveling survey and explicit datum saving; measurement/return/gauge
grouping; one-height repeatability and independent XY qualification records.

An initial unmeasured probe-selection view is explicitly approximate and supplies
no placement authority. Precision placement also works at a valid single-plane
base map before height calibration. Browser placement shares the same mapping,
frozen capture identity and stale-job validation. Old Pi services reject jobs
requiring the new surface capability; their ordinary legacy jobs remain supported.

Focused Windows simulator, geometry, migration, fake-controller, remote protocol
and offscreen widget tests have passed during development. The broad local
Windows Python 3.14 run reported 6,723 passed, 29 skipped and 13 failures; these
exposed integration fixtures, companion dependency closure and a disarm-lock
regression that were repaired and rechecked with focused acceptance/rejection
tests. The final material/workspace/machine guard batch passed 307 tests. A second
complete four-worker Windows Python 3.14.4 run reported 6,840 passed, 29 skipped
and two version-identity failures because the feature commit changed the Git
version while tests were running. Both affected files plus the final setup
snapshot tests passed in a fresh 35-test run with the revision held fixed.
Ruff, compileall and JavaScript syntax checks pass. Additional verification
includes 58 setup/evidence checks, 83 desktop async checks, 213 browser/server/
material checks (one Windows privilege skip), browser capture/Arm concurrency,
and 48 exact companion installation checks. Offscreen small-window layouts and
resizable columns were inspected. No interactive operator GUI session,
real-camera test, physical probe test or laser accuracy qualification is implied.

Full compatibility CI on Windows Python 3.10 and 3.12 is pending before
integration. Automatic approval review rejected uploading the source to the
existing GitHub remote without explicit destination-specific consent. The user
has been asked to approve the branch push/PR; no push or merge occurred.
`main` and regular Windows E3 remain at the historical state below. The matching
Pi companion was subsequently installed with explicit operator approval.

Linux verification: 394 isolated fake-controller and camera-model tests passed
on the actual Pi in 102.80 seconds, using Python 3.13.5 ARM64, NumPy 2.5.3,
OpenCV 4.14.0 and pytest 8.4.2. Source manifest SHA256 is
`0c877eb19897255dc5be3652c98ffa30620c4b8a73af7660c047144d5eba756c`.
All 19 companion runtime files match the frozen feature source. The installed
service, installed source and hardware were untouched during those tests. An earlier 371-test
subset also passed under WSL Ubuntu 22.04 / Python 3.10.12; the final observational
setup snapshot is covered by the additional Pi tests.

Frozen Windows feature: **E3 DEV TEST 0.7.159**, exact application revision
`d8766fbc393dbd302718a9e431227fcfc2ed18a0`, branch
`codex/precision-surface-placement`. The canonical `packaging/build_windows.ps1`
completed in the isolated `.codex-worktrees/precision-surface-dev` checkout.
The permanent pointer selects
`C:\Users\lukel\Documents\E3\.codex-worktrees\precision-surface-dev\dist\E3\E3.exe`.
Adjacent build metadata matches. The EXE SHA256 is
`599b9747c7855ce39eba99843c4c5d01cdc26f21ac2ad37eac155f4413550174`.
All 31 changed packaged Python modules were compared as code objects against
their exact committed source; three changed packaged resources also match.
Frozen offscreen startup loaded native Qt under isolated simulator configuration,
camera autostart disabled and motion disabled. The normal E3 executable,
launcher, shortcuts and configuration were not changed.

Matching companion: `dist/e3-pi-material-surface-a019f383`, frozen from the same
application revision, with the packaging-only predecessor correction committed
at `70a080b`. Manifest SHA256 is
`a019f383069eb52b71108d3edc9f3ef23b26305a61bfd1b44df7b6b3ade27655`.
Read-only installation preview accepts the exact installed STOP recovery source
plus historical preview bytes from `7da9843`; unknown edits still reject. Seven
source files required updates, twelve already matched. The final idle check reported
disconnected, disarmed, no active job and no connected clients. The guarded
installer helper `/tmp/apply_precision_idle_pi.py` was then applied after explicit
operator approval. All seven replacements succeeded, all 19 source hashes were
verified, replaced existing files received adjacent backups, and the service
restarted. Before/after hashes confirm configuration, probe XY offset, taught
gauge, saved honeycomb, Z limits and cooling configuration preserved. No Home,
probe, travel, job or laser-output command was requested. Post-restart service
checks report active/running PID 3887, restart at 2026-09-14 19:39:08 MDT,
`pi-material-surface-v1` advertised, and disconnected/disarmed with no running
job. All 19 installed source hashes match. A further 238 focused fake-controller
tests passed in 77.56 seconds against the actual installed modules; all four
workers verified their imported E3 module paths are under the installed project,
with test data isolated under `/tmp/e3-installed-fake-tests-6h2ivoci`.
Reconnect through E3 DEV TEST,
establish the required reference, and measure again; workpiece authority does
not survive the service restart.

Operator qualification: establish one-height sampling and ten still/ten Home-park
captures first; independently measure laser-center errors and uncertainty across
corners, edges and center; repeat at lower, middle and upper heights. Every
`hypot(X error, Y error) + uncertainty` must be <=0.10 mm for the published area
and interval. Diagnose the limiting contribution on failure and retain the
threshold. Arbitrary outline tracing and finished cut dimensions are separate.
See [the implementation and test procedure](docs/PRECISION_PLACEMENT.md).

## STOP Air Assist recovery reconciliation (2026-09-14, installed and verified)

Operator reports successful cuts using regular E3 0.7.153, then STOP followed
by Ender recovery, Home/reference and a fresh measurement. The next Start rejects
with unresolved secondary Air Assist OFF recovery. Pi PID764 journal at 05:23:28
records the OFF exchange interrupted during STOP and job 5ba7c57a marked stopped.
Authenticated read-only status later reports READY_MOTION, disarmed, no active
job, exact secondary owner ready with acknowledged OFF, and a reusable measured
focus still present. The terminal watcher checked OFF before later recovery;
Start never rechecked the pending durable binding. This is separate from the
previous Home/cooling lock inversion. Initial diagnosis used read-only requests.

Start now reconciles terminal jobs through the existing exact typed owner OFF
check before rejecting unresolved bindings. Active records, unconfirmed OFF,
changed endpoint/baudrate/mapping and failed persistence remain blocked. It
sends no controller command and leaves ordinary preflight and temporary arming
requirements intact. The new acceptance regression fails on previous source;
113 focused Windows Pi-service/store/secondary/end-to-end tests pass corrected.
Ruff and compileall pass. All 52 installer tests pass, including exact installed
de6cdc1 acceptance and unknown-edit rejection. On Pi Linux/Python 3.13.5, all 11
new recovery cases pass with fake controllers in isolated committed source under
/tmp; test dependencies do not modify the service environment. Frozen companion
e3-pi-thickness-focus-b9940a5c (54f199e) is installed after operator authorization,
fresh disconnected/disarmed idle checks and no machine/camera client sockets.
Only machine/pi_job_service.py changed; all 17 source hashes verified. The backup
is adjacent pi_job_service.py.e3-backup-0en5c3cj.py. Compatibility CI 34839057759
passed all Windows 3.10, Windows 3.12 desktop, POSIX controller and lint jobs.
Existing regular
E3 0.7.153 and E3 DEV TEST 0.7.150 remain compatible; no Windows rebuild or pointer
change is needed. The prepared ignored helper build/apply_stop_air_idle_pi.py
requires disconnected, disarmed idle state and no machine/camera client sockets,
protects calibration/configuration hashes, resets failed state before applying,
and starts the service after source verification. Before/after protected hashes
confirm gauge calibration, saved honeycomb, XY offset, Z limits, configuration
and cooling drop-in preserved. Service restarted at 06:03:53 MDT, PID20912;
startup acknowledged OFF for the persisted matching secondary binding at
06:03:57. Authenticated status responds DISCONNECTED/disarmed with the expected
pi-thickness-focus-v2 capability. Cooling resumed with FAN1 255 and FAN2 0.
All 11 new regression cases also pass against the actual installed module with
fake controllers (1.86 seconds). Temporary-file datum persistence and thickness
policy checks pass. No remote Home, probe, job or laser-output command was issued.
Physical STOP/recover/new-job retest remains pending. Source is integrated into
main and its completed development branch removed.

## Captured Home/cooling deadlock (2026-09-13, installed and verified)

After operator use of saved-height build 0.7.150, the desktop reports Pi timeout
and failed software STOP. Read-only SSH at 13:28 finds Pi uptime four minutes,
service PID758 alive, and last completed RPCs at 13:27:24 after primary $H.
Nonblocking py-spy stacks capture Home preserve_through_park.guard waiting for
Ender.ready while holding secondary write gate and STOP epoch lock; CPU cooling
holds Ender and waits on those gates. Status and STOP threads wait on the STOP
epoch lock. Camera and serial reader threads remain alive. This is a captured
application lock inversion, not evidence of a Wi-Fi outage. The earlier teaching
fix missed this shared Home path.

Correction acquires Ender before the write/STOP gates in Home preservation,
job Z movement and completed-job focus retention. The last path also called
the locking readiness check from inside the gates. No motion sequence, bounds,
datum, protocol or desktop UI changes. Deterministic fake-controller regression
forces cooling overlap after $H is written; it fails on the installed source
and passes after correction. The same coverage exercises completed-job retention
and verifies both success and real request_stop cancellation. All 382 focused
Windows controller/job/cooling checks passed; all 12 exact-predecessor installer
checks passed. On the Pi, an isolated committed-source copy under /tmp passed
all 27 cooling and forced-overlap tests with fake serial controllers on Python
3.13.5. Test dependencies live only under /tmp; the service environment was not
modified. That run emitted only a pytest cache-path permission warning. Ruff,
compileall and diff checks passed. Compatibility CI 34778330454 passed:
Windows 3.10 has 5,251 passes/121 skips; Windows 3.12 desktop has 6,495 passes/47
skips; POSIX has 632 passes; lint passed. An optional workflow edit was not
published because the GitHub credential lacks workflow scope; it was removed,
and the focused Linux regression was verified directly on the Pi instead.

Pi-only companion e3-pi-thickness-focus-1ccd58e0 is frozen at
de6cdc1ed1530522321298c3965cf91fa9bfcdf7 and installed in /home/greenhouse-climate/
Projects/laser-camera-aligner after operator authorization and closed-client
checks. Only machine/job_focus.py changed; all 17 companion hashes verified.
The adjacent backup is job_focus.py.e3-backup-29_pzmni.py. Windows E3 DEV TEST
0.7.150 and its permanent pointer remain unchanged. Before/after hashes confirm
gauge, saved honeycomb, XY offset, Z limits, config and cooling drop-in preserved.

The first recovery attempt stopped captured PID758 after systemd's 90-second
timeout, but the installer refused the resulting failed service state before
any source write. Its cleanup restarted the old service. Fresh disconnected,
disarmed, idle status and closed-client checks then allowed a clean stop,
reset-failed, install and restart at 14:35:36 MDT (PID5349). Authenticated status
and pi-thickness-focus-v2 capability requests succeed; service is active,
DISCONNECTED and disarmed. CPU cooling resumed (FAN1 255, FAN2 0).

All four forced Home/completion overlap tests also passed against the actual
installed application modules using fake controllers (7.17 seconds). An initial
extra run selected stale test helpers from the Pi checkout and failed fixture
homing before reaching the regression; explicitly selecting the committed test
helpers resolved that harness mismatch. Temporary-file gauge/datum persistence
and thickness acceptance/rejection checks passed. No physical Home, probe, job
or laser command was issued. Physical validation of corrected Home/completion
behavior remains pending operator retest. Stack/log captures and recovery helpers
are ignored local artifacts. Source is integrated into main and its completed
branch removed; installation is complete.


## Paper measurement datum mismatch (2026-09-13)

Operator confirms paper is directly on bare honeycomb, with spacers 0.000 mm.
Pi journal at 12:06:23 reports elevation -1.981 mm and rejected derived thickness
-0.481 mm against the fixed -1.500 mm honeycomb datum. Earlier rejected readings
at 11:55:04 and 11:56:32 were -2.054 and -2.056 mm elevation; their exact target
surfaces are not independently established. The fixed datum is inconsistent
with these contact results; actual bed elevation and paper deflection still
need distinguishing before changing the datum. Do not infer paper thickness or
silently clamp the result from these observations.

Direct read-only status confirms READY_MOTION, disarmed, Ender ready with no
fault, no active job and jobs blocked by the numeric thickness result. Operator
completed the probing sequence and saved new gauge teaching: taught Z2.500,
contact Z-2.045, offset4.545 mm. This records operator-observed probing and saved
calibration, not independent dimensional verification. No remote movement or
configuration changes were made during this investigation.

## Next revision: group the gauge measurement workflow (2026-09-13)

Add an explicit **Bed leveling and datum** stage within Step 7 (Z / laser focus),
after border reference and before gauge teaching. Guide a survey of four bed
corners plus the center using a rigid target of known thickness. Show measured
heights and differences so the operator can distinguish an overall datum offset
from corner tilt or center deviation, adjust the four leveling screws manually,
and repeat the survey before saving the measured bed datum. Replace the assumed
bed height only through explicit calibration; do not silently infer a datum
from paper measurements. Continuous mesh compensation is separate future scope,
not an automatic consequence of this survey. Survey positions and all movement
must use the existing MachineService bounds, probe offsets, clearance, laser-off
and operator-confirmation guards. Implementation and physical validation are
pending for the next revision.

Operator-requested UI requirement, deferred to the next revision: in Machine
Setup's Z / laser focus tab, place Measure surface and Return laser to measured
spot together in the same measurement step, immediately before 7 mm gauge
teaching. The separate XY-offset editor must not interrupt that sequence.
Show the required next action beside the measurement/teaching controls so a
successful measurement followed by disabled Z/teaching controls explains itself
without external instructions. Preserve explicit movement and existing guards.
No UI code or feature build was changed for this deferred request.

## Invalid thickness disconnect correction (2026-09-13)


## Saved honeycomb height (2026-09-13, installed feature build)

Operator reports successful manual leveling; latest screenshot is elevation
-1.532 mm, derived thickness -0.032 mm against the existing -1.500 mm datum.
The requested small-negative tolerance was explicitly canceled. No tolerance
or automatic datum adjustment is implemented. Step 7 now exposes a signed
Honeycomb Z relative to border editor and explicit Save honeycomb height.
The Pi persists this separately from gauge calibration, bound to the controller
port, defaulting to the existing -1.5 mm only when no saved file exists. Invalid
saved files reject. Save clears surface/preview/job selection and requires a new
measurement; it preserves gauge teaching and border reference and sends no
motion. The daily panel displays the controller's saved datum. Thickness policy
and capability are v2 so old companions reject before measurement or saving.
Verification: 634 focused controller/protocol/job/desktop cases passed, followed
by all 37 datum-specific acceptance/rejection/offscreen UI cases on the final
source. All 10 exact-predecessor installer cases passed. Ruff, compileall and
diff checks passed. The Step 7 editor was rendered offscreen with Windows Segoe
UI and inspected; no interactive application, camera, probing or laser trial
was performed. Compatibility CI 34775118723 passed: Windows Python 3.10 has
5,247 passes/119 skips; Windows Python 3.12 desktop has 6,491 passes/45 skips;
POSIX controller coverage has 632 passes; Ruff passed.

Frozen E3 DEV TEST 0.7.150, feature Saved honeycomb height, is built from exact
revision ff0786080eaaaf5f8bb711c36fe0506aa1f2937a. All 163 bundled Python source
files match that revision. Target: dist/E3-honeycomb-height-0.7.150/E3.exe.
The permanent pointer is selected using packaging/set_dev_test_feature.py;
normal launcher and production E3 are unchanged. Pi companion
e3-pi-thickness-focus-c8f0fe1d is installed after the operator confirmed both
clients closed and fresh idle/disarmed/disconnected checks. Five source files
were replaced with adjacent backups; all 17 package hashes verify. Gauge
calibration, probe XY offset, Z limits, config and cooling drop-in were preserved.
Service PID 34835 starts and returns authenticated disconnected/disarmed status
and advertises pi-thickness-focus-v2. Isolated temporary-file persistence and
positive/negative thickness checks passed on the installed Pi module. No
hardware connection, homing, probing or laser firing was requested.

The saved honeycomb height remains the previous -1.500 mm until the operator
explicitly saves a new value in Step 7. Physical accuracy is unverified. Source
is integrated into main; the completed development branch is removed. The
measurement-button grouping and bed survey below remain next-revision work.

Initial direct SSH verified all 17 installed files matched
ef005aa / e3-pi-thickness-focus-5f770c81.
The running Pi service started after that installation. At 11:11, a completed
probe/clearance sequence reached thickness derivation, rejected the derived
value and invoked the generic post-motion STOP path. Retained machine.status
reports Invalid material thickness and Ender emergency stop requested; primary
status RPCs remained responsive. The old code discarded the measured values, so
the exact rejected thickness/datum/spacer combination is unavailable.

The correction treats only thickness derivation rejection after verified
clearance as a blocked measurement result. It discards surface/preview/job
selection, retains the valid reference and connection, and reports and logs
elevation, fixed honeycomb datum, spacer value and rejected thickness. Invalid
thickness still cannot authorize jobs or be reused through manual focus.
Probe, clearance, communication and STOP failures retain their stop paths.
Windows focused verification: 432 controller/protocol/job-focus cases passed;
185 installer and offscreen desktop cases passed. The regression fails against
the exact prior Pi implementation. Ruff, compileall and diff checks passed; an
offscreen Windows-font render confirmed the numeric blocked-result message fits.
Compatibility CI 34771495219 passed Python 3.10, POSIX and Ruff. Its initial
Python 3.12 run had 6,453 passes and one unchanged lens-dialog shutdown timing
failure (0.547 s against 0.5 s); that test passes in isolation. The failed-job
rerun passed, completing all compatibility tiers successfully. No lens-management
code/test changes were made. The correction is integrated into main and the
completed development branch is removed.

Pi-only companion e3-pi-thickness-focus-c9917851 is frozen at
30e05ac and installed directly at 11:39 MDT after idle/disarmed/disconnected
checks and exact source preflight. Only machine/laser_focus.py changed; backup
laser_focus.py.e3-backup-jgh33hda.py is adjacent to the installed source.
All 17 desired source hashes verify. Configuration, gauge calibration, probe XY
offset, Z limits and cooling drop-in hashes are unchanged. The restarted service
PID 15684 serves authenticated status and starts the camera bridge. Ender
initially reported HALTED from the earlier stop. After the operator confirmed
laser isolation, secure Z and probe-pin clearance, one guarded MachineService
recovery succeeded at 11:44 MDT: Ender ready=true, fault=null, Z unknown, reference
false; primary READY_HOME_REQUIRED and disarmed. Diagnostic control was released.
Fresh M115 identifies Marlin 2.0.8.24F4 Sep 13 2026 05:52:19, F401 MCU 0x423 /
256 KiB, SURFACE_HEIGHT_V2, Z_SETUP_SPEED_V1 and Z_RESTORE_V1; geometry is probe Z0,
retract5, contact min-10/max65, ceiling80. Existing host maximum is 40 mm.
Saved gauge teaching is bound to Sep 12 2026 14:14:00 firmware, and fresh
calibration_compatible=false requires explicit re-teaching. No axis homing,
travel, probing or laser firing was commanded. Recovery may cycle the probe pin;
its physical behavior and focus accuracy are not newly qualified. Pure thickness
acceptance/rejection and import checks also passed on the installed Pi module.
CPU cooling resumed with FAN1=255, FAN2=0; observed temperature fell from
70.9 C at recovery to 56.9 C. Existing Windows E3 DEV TEST 0.7.133 and its
permanent pointer are unchanged and compatible; this is a Pi-only correction.

## Direct Pi SSH verified (2026-09-13)

Direct read-only SSH works from Windows to greenhouse-climate@192.168.5.18.
Plain batch SSH reproduces Permission denied (publickey,password): the existing
non-default key is not automatically selected, and no SSH config file is present.
The restricted execution sandbox also cannot read the Windows .ssh directory.
Use approved execution outside that sandbox and explicitly select the existing
key; do not interpret a default-login failure as rejection of this specific key:

```powershell
ssh -o BatchMode=yes -o ConnectTimeout=10 -o StrictHostKeyChecking=yes -o IdentitiesOnly=yes -i "$env:USERPROFILE\.ssh\greenhouse_pi_ed25519" greenhouse-climate@192.168.5.18 "hostname; uptime"
```

Repeated explicit-key logins succeeded; saved host identity matched and Pi sshd
recorded accepted public-key authentication. No credentials, SSH configuration,
service state or hardware state were changed. The prior note that key
authentication was rejected did not establish rejection of the Pi-specific key.
The earlier pre-reboot SSH outage remains unexplained; only this boot's journal
is available. Direct logs show the 11:11 focus request failed and the controller
became disconnected while subsequent machine.status RPCs continued succeeding.
Current read-only observations: SSH and E3 services active, 493 MiB available
memory, no swap use, 22 GiB disk free; temperature 63.9 C and get_throttled=0x80008.
These observations do not establish the cause of the earlier outage or qualify
physical motion. Future diagnostics should use direct SSH with the command above.

## Focus/cooling deadlock correction (2026-09-13)

Operator reports: teaching Z moves twice produced no movement and an unresponsive
app; SSH later stopped responding. The old boot journal was volatile and lost.
The rebooted Pi reports throttled=0x0, 565 MiB available memory, no swap use and
22 GiB free storage. These current-boot readings do not explain the SSH failure.

A deterministic simulated concurrency regression reproduces a separate software
deadlock: focus's initial primary M5 takes the secondary write gate before its
Ender readiness check, while CPU cooling owns Ender and waits for that gate.
Focus now takes Ender before the write gate and STOP epoch lock, consistently
with cooling and normal owned secondary exchanges. Connection/session/deadline
checks remain inside the guard, after waiting. The regression also rejects a
lost monitoring connection without any Z motion. No firmware/calibration change.

Windows focused verification: 370 focus/cooling/thickness/recovery tests passed,
plus both final concurrency cases after adding lost-connection rejection. Linux
WSL Ubuntu 22.04: all 371 final focused cases passed with simulated controllers.
All six installer acceptance/rejection cases passed on Windows. Repository Ruff,
compileall and diff checks passed. No GUI or physical hardware tests were run.
Full Compatibility CI 34766133437 at ef005aa passed: Windows Python 3.12
6,450 passed / 41 skipped; Windows Python 3.10 5,213 passed / 114 skipped;
POSIX 632 passed; Ruff passed. The fix is integrated into main; the completed
feature branch is removed. CI does not physically qualify teaching or explain
the lost SSH connection.

Pi-only companion `dist/e3-pi-thickness-focus-5f770c81` is frozen at
`ef005aa236e12d213acfa58b9dfa54d1aaa303b1` and compatible with the existing
E3 DEV TEST 0.7.133. Its 17 payload files match the exact Git revision; only
`machine/service.py` differs from the previous 2528c9d0 companion. The third
accepted predecessor matches that original companion's complete manifest.
Use its INSTALL.md for read-only preview and guarded backup/apply. The Windows
EXE and permanent feature pointer are unchanged. No update has been installed
on the operator's Pi; hardware behavior and SSH failure attribution remain
unverified.

## Automatic thickness focus verified and selected (2026-09-13)

The permanent E3 DEV TEST pointer selects **Automatic thickness focus**, Windows
**0.7.133**, exact application revision
**7ef632d4246bbe4aab9d64a65b1c55af60aaa2fd**, at
`dist/E3-thickness-focus-0.7.133/E3.exe`. Adjacent build-info.json matches the
pointer. The permanent launcher hash remains
1828b10b2a96e9a032428e650c463d9ab9104bbf4739ed3f05bf3caf7677232b;
normal E3, its launcher and shortcuts were not replaced.

The operator-confirmed rule is gap=max(3, 7-2*thickness/3) mm. Sheet thickness
is probed elevation above the black border + 1.5 mm minus entered spacers.
The -1.5 mm honeycomb datum is the operator-reported value explicitly selected
for this rig, not a newly verified dimension. Daily focus displays thickness,
automatic gap and target Z instead of a manual gap selector. Clear measurement
before editing spacers. Negative thickness rejects and removes prior focus.
The Pi-owned measure_workpiece action binds the computed gap to reusable jobs;
job admission rechecks it and manual gap overrides reject. Gauge teaching and
legacy manual calibration remain separate. Shared backend changes affect both
desktop and browser execution; new controls are desktop-only. No new firmware,
project schema, bounds, arming, laser, stop or persistent configuration change.

Matching Pi companion **e3-pi-thickness-focus-2528c9d0** is in `dist/`; its
INSTALL.md supplies exact copy, read-only preview and guarded apply commands.
All 17 payload files match the frozen revision. It accepts the recorded
568b1cc9 installation or the integrated speed/priority predecessor at 14c62d0,
preserves operator data, backs up replaced bytes and rejects unknown edits.
The desktop requires pi-thickness-focus-v1 for daily measurement. Existing
setup-speed firmware and gauge/reference compatibility requirements remain.
Pi installation for this feature is pending; no hardware was operated.

Compatibility CI **34760989302** passed at **6374bb3**: Windows Python 3.12
**6,448 passed / 39 skipped**, Windows Python 3.10 **5,211 / 112 skipped**,
POSIX controller/session recovery **632 passed**, and repository Ruff passed.
Earlier desktop CI exposed five obsolete gap/capability fixture assertions;
the test-only correction preserves cancellation and stale-response checks and
passed all 76 related offscreen cases. No runtime source changed after 7ef632d.
Local Windows focused verification passed 605 cases. Exact 7ef632d source passed
428 focused Linux/Pi cases on WSL Ubuntu 22.04; final installer checks passed
four cases on both Windows and Linux, including the real integrated predecessor.
Compileall and whitespace checks pass. A compact offscreen Segoe UI panel render
was visually inspected. No interactive GUI, real camera, controller/laser,
physical focus-accuracy or material-cutting test has been performed.

All 163 collected application source modules, all 163 embedded compiled modules
and the entrypoint match the frozen revision; the native-library guard passed.
EXE SHA256: 548e5c116a303145162a4e9650d51fbf1975a2f576ecf4533e27ea0e7518e59c.
Installer SHA256: 80107a47e7b25f85a17865c2937bb2d607e9724d2256f34b79541b1edcc08248
(217,234,190 bytes), at installer-dist/E3-Setup-thickness-focus-0.7.133.exe.
Evidence is under build/thickness-focus. Existing untracked scratch files are
preserved. The 0.7.132 handoff below is superseded for desktop focus testing.

## Previous combined Windows/Pi handoff (2026-09-13)

Priority, Z setup speed and the latest updater correction are integrated on
origin/main through 8e65d9e. Both completed development branches were deleted;
the detached worktrees and their exact build/install artifacts are retained.
The permanent E3 DEV TEST pointer now selects **Pi priority and faster Z setup**,
Windows **0.7.132**, exact revision
**92a7a6149713c7218fdc49de42336d660f24c48a**, at
`.codex-worktrees/pi-first-priority-integrated/dist/E3/E3.exe`.
Pointer version/revision match adjacent build-info.json. The permanent launcher
SHA256 remains 1828b10b2a96e9a032428e650c463d9ab9104bbf4739ed3f05bf3caf7677232b;
the normal E3 launcher and shortcuts were not changed.

The guarded Windows build passed verification of all 162 collected source
modules, all 162 embedded compiled modules, the entrypoint, metadata and native
library guard. EXE SHA256 is
65a6f0dd24dcc524bfdea692004e0158c835cccf795ec3e729c863415d4199d2;
installer SHA256 is
757b1cad801ee281d4e9417032746bc0ef20c4aaf84801650aa71468979ef0c1
(217,217,721 bytes). Evidence is under that worktree's `build/priority/`.
Cross-version acceptance uses archived client source verified to match this
bundle; the packaged GUI itself has not been launched for interactive testing.

Use the single combined Pi companion **e3-pi-z-setup-speed-c7318c6e** and matching
**e3-mainboard-f401-usb-a7b5c9de** firmware in the z-setup-speed worktree's `dist/`.
The earlier priority-only 9493b885 and speed-only 42da33fe kits are superseded
for this handoff. The combined INSTALL.md and firmware README give the exact
guarded installation and operator checks. Pi/firmware installation and physical
two-app, motion and laser verification remain pending. Final combined CI and
Linux results are recorded below; operator data and existing scratch files
were preserved.

## Faster Z setup travel candidate (2026-09-13)

Work is isolated at .codex-worktrees/z-setup-speed and integrates Pi client
priority 92a7a61 and authoritative main 89d4a2e, including the installer launch
correction. Previously probe positioning had a private 1,200 mm/min feed cap;
Z host moves used 300 mm/min and the compact firmware's 5 mm/s planner ceiling
prevented a host-only increase from improving actual Z speed.

The candidate removes that XY cap while keeping all configured feed ceilings,
uses Z raise 1,200 / lower 600 / fine downward gauge 120 mm/min, and requires
the exact new speed firmware capability for normal Z motion. Initial/reference,
post-contact, clearance and job lifts share the faster raise feed. Native stock
diagnostics retain their historical feed. The matching compact/mainboard
firmware supplies a 20 mm/s travel ceiling while preserving the previous
effective native G28/G39/probe-point cycle ceiling. Shared backend changes affect desktop and browser
execution. No project schema or installed configuration is changed.

Focused Windows offscreen desktop, main-view positioning, recovery, bounds and
saved-Z tests passed 426 cases. Pi installer checks passed 85 cases, including
real reconstruction/upgrade/import of the recorded installed 568b1cc9 package,
configuration preservation and unknown-edit rejection. Both firmware variants
compile. Compiled CPU/fake-I/O checks cover actual planner 20/10 mm/s travel,
overspeed capping, settings-load/M203 limits, capability rejection and scoped
native-cycle limits. Independent host review corrected native callback feed
invalidation and direction selection for accepted post-contact readback.

Speed revision bd60c01 passed Compatibility CI 34756725327: Windows Python 3.12
desktop 6,315 passed / 31 skipped, Windows Python 3.10 core 5,094 passed /
103 skipped, POSIX recovery 632 passed, and repository Ruff passed. Exact-source
WSL Ubuntu 22.04 / Python 3.10.12 focused checks passed 656 with zero skips.
The initial full run exposed one companion guide assertion; package-specific
guides corrected it without changing the application or firmware source.
Compact, mainboard and material firmware CI 34756148519 / 34756149691 /
34756150844 passed at application/firmware revision 903c63a.

The frozen 0.7.128 speed-only candidate matches all 163 application modules and
embedded bytecode at 903c63a. It remains unselected. The coordinated remote Pi
handoff instead uses the priority task's 0.7.132 desktop at 92a7a61: its desktop,
remote facade and protocol match integrated sources, while the Pi chooses setup
feeds. Direct/local-controller 0.7.132 still uses the earlier setup feeds.
Integrated Windows checks passed 704 motion/ownership/desktop cases. Combined
installer/ownership checks passed 193 cases, and all 38 legacy workpiece
installer checks passed after correcting two merged file-count expectations;
both protocol and motion helper imports are explicitly covered.
Four cross-version tests at e359161 passed with zero skips: a separate process
imports the exact archived 92a7a61 client and drives the combined Pi through
authenticated TCP. The tests exercise every setup feed, two Pi-owned jobs,
laser-off/lift/Home ordering, observer rejection and unsupported firmware with
no Z travel. These use fake controllers, not physical hardware.
Combined companion e3-pi-z-setup-speed-c7318c6e contains 17 source paths matching
192c926, with the priority trio matching 92a7a61 and other paths matching 903c63a.
The final isolated artifact upgrade updated nine source files, backed up eight,
left eight already-current files intact, imported all 17 modules, and preserved
operator data. Exact e359161 passed 746 focused Linux tests with zero skips on
WSL Ubuntu 22.04 / Python 3.10.12, using a fresh archive/temporary environment
and historical Git mapping for the frozen client and recorded Pi baseline.
Final combined revision 192c926 passed Compatibility CI 34757562565: Windows
Python 3.12 desktop 6,417 passed / 33 skipped; Windows Python 3.10 core 5,178
passed / 106 skipped; POSIX controller/session 632 passed; repository Ruff
passed. Follow-up e359161 adds only the four passing frozen-client tests and
changes no runtime, package or firmware source. Final handoff selects the
already-verified 0.7.132 desktop with the combined Pi companion and speed
firmware; it does not rebuild or replace the normal E3 launcher.
Firmware e3-mainboard-f401-usb-a7b5c9de is built and verified against 903c63a,
including pinned sources, compiled images, updater, archive and manifest hashes.
Use its application-only USB update instructions with the installed updater.
New speed firmware is required; Windows/Pi source updates alone cannot lift
the previous firmware's 5 mm/s ceiling.
No interactive GUI, real camera, physical controller/laser, speed, missed-step or
focus-accuracy test has been performed. New firmware identity will require a
fresh border reference and gauge teaching. No hardware has been operated.

## First-connected Pi app priority (2026-09-13)

The separately verified installer-launch fix landed on main during validation
and is included in the selected 0.7.132 / 92a7a61 build. The earlier
0.7.126 / 402c56f candidate remains unselected. The combined Pi speed companion
uses exactly the same priority server, protocol and remote client modules.

The operator reports that opening E3 DEV TEST while normal E3 is connected
causes normal E3 to disconnect. Source inspection confirms two ownership gaps:
PiMachineServer discarded the supplied client UUID for admission, and a facade
that only observed globally idle status could disconnect that controller during
cleanup. The exact launch-time sequence was not physically reproduced or logged.

Implemented first-client ownership in the Pi server, independent of the USB
session and durable Pi job ownership. Competing control/cleanup requests reject;
status and authenticated STOP remain available. Updated clients negotiate a
30-second reservation renewed by identifiable status. Admitted operations pin
ownership until they unwind. Explicit detach releases only operator admission;
expiry/release never writes M5, disconnects, or changes accepted job execution.
Legacy owners do not expire from anonymous polling: they retain control until
explicit Disconnect or Pi service restart. A crashed legacy owner may therefore
require an idle service restart before another app can take control.

Updated desktop UI shows PI IN USE / VIEW ONLY, gates ordinary actions, allows
explicit Connect to an unowned existing controller, and suppresses non-owner
physical focus polling. Remote cleanup uses its own claim, not global connected
status; this also protects observer cleanup against older Pi servers. Shared
remote facade/server behavior affects desktop and browser/core execution; no
geometry, project schema, motion generation, arming or laser limits changed.

Local Windows verification: 756 focused tests pass, covering authenticated TCP
competition/STOP, remote cleanup, 65 installer cases, and offscreen desktop
controls. Repository Ruff and compileall pass. Source whitespace checks pass;
the firmware patch retains required unified-diff context markers on blank lines.
Exact priority-source Linux verification passed 402 focused cases, including
all real predecessor checks after explicit Git mapping. No interactive GUI,
camera, controller/laser, sustained connection or physical two-app test has run.
Pi installation remains pending. Existing untracked scratch artifacts and the
separate update-launch-deadline worktree are preserved.


The first full compatibility run exposed old authenticated fixtures that bypassed
Connect ownership and stale fault-matrix test names. Test/document-only updates
preserve the original safety assertions; all 317 directly affected Windows
cases pass. These test-only corrections did not change the priority runtime.
Exact frozen-source Linux checks cover 402 cases; all seven real predecessor
checks were rerun successfully with an explicit Git-directory mapping (65
installer cases, zero skips). A redundant local full run collected the earlier
fixtures and was cancelled after its known failures; full CI is the clean gate.
Offscreen compact/normal control-strip and machine-panel renders were visually
inspected with synthetic status, with no clipping of the ownership message.
The selected 92a7a61 application's CI passed 6,287 desktop cases and 617 POSIX
cases. Its core run had one benign telemetry acceptance failure at the fixture's
20 ms scheduling deadline (5,047 passed); test-only 8dc0af8 gives that positive
exchange 0.5 seconds while preserving fault-injection deadlines. All 30 focused
acceptance/timeout checks passed, followed by the entirely passing combined CI
34757562565 recorded above. Runtime controller timeout settings are unchanged.

## Installer launch and shutdown deadline correction (2026-09-13)

Release 0.7.127 at 590b032 published successfully in workflow 34755865547.
Its Windows installer matched the manifest and GitHub asset size 215,723,437
and SHA256 53c53e4ae8fc5a7ef7b1add66efed7440e18c8378087fe62fa59ae46a659b071.
The corrected production launcher, invoked from source, created the real Inno
process in 8.388 seconds with no injected delay; its visible 0.7.127 setup
window was observed. That measured creation time exceeds the old four-second
shutdown deadline and corroborates the reproduced race. The original attempt
was not logged, so its exact timing remains unknown. The operator must complete
the open wizard to install this correction; completion is not yet verified.
Launch and setup logs are retained under build/updater/published in the isolated
worktree. All updater commits are on origin/main and the feature branch was
removed; the main checkout's separate active Pi edits were left untouched.

The operator reports regular E3 0.7.13 downloaded an update and closed after
approval without showing the installer. The cached 7b66881966a5 package matched
the published SHA-256 and size; a direct launch opened its 0.7.125 wizard, and
the installed build metadata subsequently confirmed 0.7.125. The original
attempt produced no retained launch evidence, so its exact failure is unknown.

A production MainWindow subprocess regression reproduces a matching defect:
the shutdown watchdog was armed before external process creation. A launch
delayed beyond the shutdown budget was terminated before creating the child.
The pre-fix test failed with no launch marker. Creation now completes after
unsaved-project approval but before committing Close or arming the watchdog.
Creation failure leaves the desktop running and reports the error; successful
creation still enters the unchanged bounded teardown. Local launch-stage JSON
and an explicit Inno Setup log are retained alongside the downloaded package.

Focused Windows updater/handoff/watchdog tests pass 47 cases, including slow
launch, failed launch without teardown, and the ordinary stuck-worker deadline.
A PyInstaller windowed/onedir harness exercised the production MainWindow
pre-close hook, updater, Win32 DLL boundary and a real detached marker-writing
child. An injected 0.8-second process-creation delay exceeded the 0.4-second
test shutdown budget; creation completed in 1.013 seconds, the child ran, and
the parent then exited within its teardown deadline. Embedded bytecode for all
three changed runtime modules matched the committed sources. Four foreign
Poppler DLLs were removed from this isolated test bundle after an initial Qt
import failure; the existing bundle guard then passed. Evidence is under
build/updater in the update-launch-deadline worktree. This is a frozen-process
test, not an end-to-end installed-app-to-Inno wizard test. Exact application
revision fdbe913 passed Compatibility CI 34755229137: Windows Python 3.12
desktop 6,188 passed / 30 skipped; Windows Python 3.10 core 4,967 passed /
102 skipped; POSIX controller/session 617 passed; repository Ruff passed.
Local compileall and whitespace checks also passed. No controller, motion,
laser or user configuration changes are part of this correction.

## Correct the installed Pi companion baseline (2026-09-12)

The operator's read-only dry run of e3-pi-workpiece-focus-29a79a73 rejected
remote_service.py with LF SHA256
d9a8165484133bd720dbb03515590b5de28890ff8f32cf02baa73d7052bf21aa.
No installation was attempted. The hash exactly matches Git revision 050498c
and the retained e57adbb5 package. Installation records show the later 12dbb3d
and 59c31d7 Pi patches replaced only four and two files respectively, leaving
that remote client unchanged. Reconstructing all 15 paths from the recorded
manifests matches the bb37be7 baseline except that one file; z_retention.py was
absent. The first companion incorrectly assumed a complete later Git tree.

The corrected packager adds that exact complete installed combination as a
third pinned predecessor. Installer validation, service guards and application
payload are unchanged. Unknown edits still reject. Windows 0.7.120, its frozen
671b235 application revision, the E3 DEV TEST pointer, firmware and calibration
remain unchanged. Replacement e3-pi-workpiece-focus-568b1cc9 has all 15 payload
files byte-identical to 29a79a73; its installer differs only in the authenticated
manifest hash. The complete added baseline matches the three retained package
manifests exactly. Windows packaging/upgrade tests pass 43 cases with zero skips,
including all three real predecessor upgrades/imports and rejection of unknown
remote-client edits. Ruff and compileall pass. Exact revision 86b6ec47 also
passed all 43 installer tests with zero skips on WSL Ubuntu 22.04 / Python
3.11.15, using a fresh Git archive and temporary environment. Compatibility
CI 34735197073 passed: Windows Python 3.12 desktop 6,157 passed / 30 skipped;
Windows Python 3.10 core 4,944 passed / 101 skipped; POSIX controller/session
617 passed; repository Ruff passed. Independent package review found no issues.

The operator subsequently supplied successful dry-run and apply output for
568b1cc9: the recorded installed combination was accepted, nine files were
updated (eight existing files backed up), and six were already current. The
following systemctl start command returned without an error. This records
operator-reported source installation, not sustained service health or physical
job-focus verification; those remain unverified.
Existing main-checkout edits remain
separate in the isolated packaging worktree.

## Automatic workpiece-focus build verified and selected (2026-09-12)

Exact application revision 671b235f272b8a0e910ff5039006c0d431bb9cd8 passed
Compatibility CI 34733993415: Windows Python 3.12 desktop, 6,145 passed /
28 skipped; Windows Python 3.10 core, 4,932 passed / 99 skipped; focused POSIX,
617 passed; repository Ruff passed. Only this verification record changed after
that application revision.

The final local Windows focused run passed 1,082 tests. Offscreen Qt checks
include compact ready/blocked views of daily Workpiece focus. A separate real
authenticated TCP loopback exercised RemoteMachineService → PiMachineServer →
PiJobService → MachineService with fake primary/Ender controllers: two jobs
focused at Z28 from one measurement; a fresh client recovered the retained datum;
a new measurement changed the third job to Z26. All positive-output commands
followed completed XY approach at the expected Z, and jobs returned to Z30.
No preview/use_job request was issued. This is software verification, not
physical motion or dimensional validation.

A fresh exact-source archive passed 510 focused Linux/Pi tests with zero skips
under WSL Ubuntu 22.04 / Python 3.11.15, including actual upgrades/imports from
both pinned companion predecessors. Local Windows Python is 3.14.4. Ruff,
compileall and whitespace checks pass. The optional CI workflow extension was
removed because the GitHub login lacks workflow-edit scope; the unchanged
compatibility workflow and separate focused Linux run provide the recorded gates.

Windows 0.7.120 is frozen from that application revision. All 162 application
source and embedded compiled modules match it; executable/installer hashes and
the native-library bundle guard passed. E3 DEV TEST selects Automatic workpiece
focus at .codex-worktrees/daily-job-focus/dist/E3/E3.exe with matching metadata.
The permanent launcher, shortcut and production E3 were not replaced.

Matching Pi companion e3-pi-workpiece-focus-29a79a73 is under that worktree's
dist directory. All 15 payload files match the frozen revision; INSTALL.md
contains exact copy, dry-run and guarded installation commands. Pi installation
is pending with the operator; no new firmware or gauge teaching is required by
this correction. Establish a fresh reference/measurement after updating the Pi.
No interactive GUI, real camera, physical controller/laser or focus accuracy
test was performed. Evidence is under build/daily-focus in the frozen worktree,
including test/CI logs, synthetic Qt renders, source/bundle/package verification,
the previous pointer and byte-for-byte preservation previews for main's edits.

## Automatic reusable workpiece focus correction (2026-09-12)

The operator reports that completing only Machine-tab reference/measurement
in 0.7.118 allowed XY positioning and laser output without a focus Z move.
Source inspection confirms the missing handoff: that UI created a surface but
did not select the separate Setup-only one-use job plan, so the program carried
no E3FOCUS binding. This is a code-path diagnosis; no command trace or physical
reproduction was captured during this correction.

Machine-tab Measure now automatically calculates a reusable workpiece plan
from the probed top surface, saved gauge offset and chosen gap. Daily Workpiece
focus shows the gap and Z. Changing gap explicitly rebinds the same datum with
no movement; polling does not change it. No Setup preview/selection or return-
laser transfer is needed to prepare an ordinary job. Successful jobs, Frame,
XY jogging and Home / park retain the datum only after verified clearance and
unchanged controller/reference authority. A new measurement replaces it.

Preflight and START require its bound plan once focus is required. Missing or
invalid focus after STOP, failure, changed calibration or lost reference blocks
positive output. A calibrated process starts blocked until fresh measurement;
workpiece height is not restored across Pi/controller restarts. Gauge teaching,
project schemas and firmware are unchanged. Software does not establish the
physical surface is unchanged, flat or unobstructed.

This shared MachineService/Pi change affects execution from both desktop and
browser pipelines. The desktop requires pi-workpiece-focus-v1 on a focus-capable
Pi; older companions cannot silently accept automatic measurement or powered
jobs. The new hash-checked companion supports the exact prior installed focus
or saved-Z source baselines, preserves configuration/calibration, backs up source
and refuses unknown changes. No service or firmware changes have been applied.
Read-only SSH reached 192.168.5.18 but key authentication was rejected; live Pi
hashes and installation remain unverified.

Focused Windows fake-controller, remote-protocol and offscreen-widget checks
passed; exact frozen-source CI/build verification is recorded above.
No interactive GUI, real camera, controller/laser or
physical focus accuracy test has been performed. Root console/startup/F103
working-tree edits remain separate in the main checkout.

## Main-view probe build verified and selected (2026-09-12)

Exact application revision 1c504d4b7c92e408798e6712b14ff28e85b9c482 passed
Compatibility CI 34730211605: Windows Python 3.12 desktop, 6,068 passed /
26 skipped; Windows Python 3.10 core, 4,874 passed / 96 skipped; focused POSIX,
617 passed; repository Ruff passed. Local focused and offscreen visual checks
are recorded below. Only this verification record changed after that revision.

Windows 0.7.118 is frozen from that exact source. All 162 collected application
source modules and embedded compiled modules match the clean revision; the
executable, installer and native-library bundle guard passed. The permanent
E3 DEV TEST pointer selects Probe selection in main view at
.codex-worktrees/main-view-probe/dist/E3/E3.exe with matching adjacent metadata.
The permanent launcher, shortcut and production E3 were not replaced.

The pre-existing tracked changes were backed up byte-for-byte and their
three-way merge was verified before
integration. No new Pi/firmware update is required by this desktop change.
No interactive GUI, real camera, controller/laser or physical probe-placement
test was performed. Evidence: .codex-worktrees/main-view-probe/build/probe/
(CI logs, focused results, wide/compact synthetic Qt renders, exact-source
bundle verification, prior pointer and pre-existing-edit preservation records).

## Probe selection in the main workspace (2026-09-12)

The daily Machine → Z axis · Ender controls no longer contain a second live
camera pane. Position probe selects a spot in the calibrated main view on the
left, shows a crosshair and coordinate preview, then becomes Move probe here
for the separate guarded motion request. Machine Setup tab 7 keeps its raw
camera preview for the modal calibration workflow.

Corrected-frame metadata binds the displayed area, camera source/settings,
lens/bed map, machine or honeycomb coordinate frame and conservative capture
age. Selection inverts the displayed projection through the existing bed/lens
mapping and calls the unchanged AppContext focus mapper. Missing, reviewed,
stale, hidden or changed image evidence cannot authorize positioning. A queued
move rechecks display provenance and loses its target on image replacement or
control suspension even after its marker was cleared for dispatch. Matching
fresh frames preserve the selected point. Ordinary canvas editing is suppressed
only during explicit probe selection; pan and zoom preserve the selected point.

This changes the desktop pipeline only. MachineService bounds, offsets,
clearance, sessions, arming and STOP guards, saved-Z behavior, project schema,
Pi services and firmware are unchanged. No installed calibration was accessed.
The main checkout's unrelated console/startup/F103 changes remain separate.

All 360 focused Windows offscreen widget, mapping and controller acceptance/rejection
tests pass, including the real viewport → daily panel → guarded fake-controller
move and queued-target invalidation. Camera/job/template regression checks pass
156 tests; 93 adapter/drafting/handle/raster/Trace checks pass. Repository Ruff,
compileall and whitespace checks pass. Wide and compact offscreen Qt renders
with synthetic image/status show the crosshair and wrapped controls without a
duplicate pane. Exact-revision Windows CI and frozen-build verification follow
in the verification entry. Local Python is 3.14.4. No interactive GUI, real
camera, controller, laser or physical placement test has been performed.

## Machine-tab reference controls and Setup-only focus positioning (2026-09-12)

The daily Reference and measure controls, Ender recovery/status, saved-Z
status/Forget saved Z and live bed view now sit inside Machine → Z axis · Ender.
The compact layout stacks actions and wraps confirmations to fit the inspector,
including restored-Z and interrupted-probe recovery states. Machine Setup tab 7
owns Preview and position alongside the existing probe XY-offset editor,
7 mm gauge teaching and reference/measurement helpers. The standalone Surface /
laser focus button and dialog are removed, as is the focus workspace's XY jog row.

The two requested preview/position checkboxes are removed. The explicit Move to
focus and Use measured focus for next job buttons confirm the physical conditions
printed beside them. Headroom/path, manual-Z stow/path, recovery and gauge-fit
confirmations remain. Preview freshness, controller/session checks, bounds,
clearance, STOP and all backend motion/arming safeguards are unchanged.

This layout builds on authoritative saved-Z code c638b36 and main's
verification record e3706dc. No machine, firmware, persistence or project code
changed; retained Home / park XY and Forget saved Z behavior remain intact.
The main checkout's unrelated console/startup/F103 edits remain untouched.
Hidden or suspended daily controls release camera ownership and reject stale
reads/queued actions; Setup owns observation while open. Already dispatched
reference operations retain their normal guarded completion. Shutdown stops
observers before the controller, and cannot restart them on dialog cleanup.

Verification: 317 focused Windows offscreen widget/controller tests pass,
including saved-Z, STOP/session rejection, modal/visibility lifecycle and compact
width checks. Repository Ruff, compileall and diff whitespace checks pass.
Daily and Setup layouts were visually inspected from offscreen Qt renders using
simulated status and an unavailable camera. The local four-worker run finished
with 5,970 passes and 29 platform skips; its three failures were the then-unfixed
compact recovery width and two version assertions caused by committing during
the run. All three pass on the frozen revision (23 focused follow-up checks).
Local Python is 3.14.4; the supported-version CI below is the complete clean gate.

Exact application revision 70530bdc98f2792562325eef90e9876a041b9e52 passed
Compatibility CI 34728615260: Windows Python 3.12 desktop, 5,976 passed /
26 skipped; Windows Python 3.10 core, 4,874 passed / 94 skipped; focused POSIX,
617 passed; repository Ruff passed. Fast Development CI 34728612595 also passed
all jobs, including the same 5,976-test Windows desktop suite. Only this
verification record changed after the tested application revision.

Windows 0.7.116 is frozen from exact source 70530bd. All 161 collected application
source modules and their embedded compiled modules match that clean revision.
The executable, installer and native-library bundle guard passed. The permanent
E3 DEV TEST pointer selects Machine layout with saved Z at
.codex-worktrees/machine-layout/dist/E3/E3.exe, with matching adjacent metadata.
The permanent launcher, shortcut and production E3 were not replaced.

No interactive GUI, real camera, physical controller/laser or saved-Z power-cycle
test was run. Existing saved-Z firmware/Pi installation requirements remain;
this desktop layout adds no further companion or firmware changes. Evidence:
.codex-worktrees/machine-layout/build/layout/ (test and CI logs, offscreen renders,
source/build verification, previous launcher pointer and pre-existing-edit backups).

## Saved Z integrated and packaged for testing (2026-09-12)

The clean-shutdown Z feature and consolidated daily/setup controls are merged
into main at c638b3683faf83b10bb8483dd53fa8a4726b25c8. The two completed
retention/focus-controls branches have been retired; their frozen build
worktrees remain. The subsequent machine-layout task starts from this revision
and owns its later UI changes. Unrelated console/startup/F103 edits remain
outside this integration; the tracked patch was verified against its backup.

Exact-revision Compatibility CI 34727432413 passed all jobs: Windows Python
3.12 desktop, 5,940 passed / 26 skipped; Windows Python 3.10 core, 4,874 passed /
92 skipped; focused POSIX recovery, 617 passed; repository Ruff passed. Fast
Development CI 34727432607 hit its ten-minute Windows job limit after 5,785
passes and 26 skips; it is incomplete, not a passing full suite. Its other jobs
passed. The complete Compatibility run is the required integration gate.
The predecessor's three firmware workflows passed and final firmware sources
are unchanged. Integrated UI checks passed 238 tests; local Ruff/compileall
passed. Earlier focused verification is recorded below.

Windows 0.7.114 is frozen from exact application revision c638b36. All 161
application source modules and their embedded compiled modules match the clean
checkout. The executable, installer and native-library bundle guard passed.
One restricted-environment build was rejected after collecting four unrelated
Poppler ICU/OpenSSL DLLs; the unchanged production build script passed when
repeated in the normal Windows environment, with its guard intact.

The permanent E3 DEV TEST pointer selects Saved Z after clean shutdown,
version 0.7.114, branch main, revision c638b36, targeting
.codex-worktrees/z-retention-integrated/dist/E3/E3.exe. The permanent launcher,
shortcut and normal E3 application were not replaced. Evidence is under
dist/z-retention-0.7.114/ and build/z-retention-ci-summary.json.

Matching companion packages under the integrated checkout's dist directory:
e3-pi-laser-focus-87b47670.zip and e3-mainboard-f401-usb-954e39ad.zip.
All 51 focused packaging checks passed; all 15 Pi payload files, 75 archived
E3 firmware files and 29 native source pins were verified. The exact-main
staged upgrade imports successfully and preserves synthetic configuration and
calibration bytes. Package evidence: dist/z-retention-package-verification.json
inside that clean checkout.

Daily focus and embedded Machine Setup were visually inspected from offscreen
Qt renders at normal and compact sizes; saved-Z status, Forget saved Z and
Home / park XY remain readable without clipped retention text. Evidence:
.codex-worktrees/z-retention-integrated/build/retention-ui/.
No interactive GUI, real camera, retained-Z controller/laser test, Pi companion
installation or firmware installation was performed. Physical power-cycle
acceptance remains pending. The matching updates are required before this
feature works on hardware; exact-firmware teaching may require one new gauge
teaching. See docs/Z_RETENTION.md for operation and rejection conditions.

## Integrated clean-shutdown Z retention candidate (2026-09-12)

Implemented a Pi-owned, one-use checkpoint for an idle, disarmed, referenced
Ender at or above its selected clearance. Normal controller disconnect or
graceful Pi shutdown verifies fresh primary laser-off/idle and secondary
firmware, known Z, stow, bounds and stable position before saving. It never
lifts or probes during shutdown. Active jobs, STOP, failures, uncertain state,
changed configuration and lowered/recovery state cannot create a checkpoint.
Desktop detach from an accepted Pi job retains its existing behavior.

The saved inode is durably invalidated before controller admission, and a
process claim spans restore verification. Crashes cannot reuse a consumed
record; stale processes cannot reclaim and publish an older snapshot. Firmware
capability E3_Z_RESTORE_V1 / M124 adopts only reset/unhomed Z or verifies an
already-known identical native coordinate under the same strict guards. The
host restores motor hold with M84 S0 / M17 Z and checks final readbacks. There
is no axis travel, G92 fallback, laser output or automatic job restart.

This candidate incorporates the consolidated daily focus controls and Machine
Setup calibration layout from c68b61d. A fresh restored reference changes the
combined button to Home / park XY, with guarded parking and no automatic
re-probe. Without an accepted restore, the usual Home / park + reference or
recovery reference action remains. The integrated daily/setup/telemetry UI
checks pass 238 offscreen tests.

The accepted border datum survives fresh primary XY Home. Workpiece surfaces,
previews and job selections remain ephemeral. The new Forget saved Z action
discards datum authority without deleting gauge calibration or issuing hardware
commands. Physical manual movement, unpowered drift and changed mounting or
border setup cannot be detected; the operator must forget and reference again.
Exact firmware-bound teaching remains unchanged and may need one explicit new
teaching after the firmware update. See docs/Z_RETENTION.md.

Final focused Windows acceptance: 339 focus/job/storage/remote-Z/installer tests
passed. Broader controller/remote/Pi checks passed 542 tests; shutdown/remote
checks passed 200; final Home/binding/connection-cleanup audits passed 203.
Offscreen focus UI checks passed 141. The full local four-worker run completed
5,895 passing tests and 29 platform skips; its three regressions identified
over-invalidation after a rejected focus bound or a Z-limit edit. Both retained
known-coordinate paths were corrected and all three now pass in the 339-test
run. Repository Ruff and compileall pass. Production Cortex-M4 restore
acceptance/rejection and all five probe harnesses pass, including known XYZ
flags from native safe homing. Compact build and compiled output/recovery/
profile/planner audits pass (6,812 bytes RAM, 86,008 bytes flash). Eight installer
tests verify exact-main predecessor hashes, absent-only new files and byte-
preserved configuration/calibration. Exact candidate Windows CI/build evidence
is pending below. Local Python is 3.14.4; CI covers supported 3.10/3.12.
No retained-Z firmware, Pi companion or Windows build has been installed or
physically tested. Existing installed configuration and gauge teaching were
not accessed or changed. Pre-existing console/startup/F103 edits are preserved.

## Consolidated surface-focus controls and Machine Setup calibration (2026-09-12)

The desktop daily Surface / laser focus window now combines Home / park XY
and Reference border into Home / park + reference. One serialized desktop
worker verifies parking, current controller readiness, unchanged primary/Ender
sessions and focus parameters before referencing. Failures and STOP do not
continue or retry. Recovery retains a reference-only action with fresh headroom
confirmation, without another Home. Windows refreshes the remote status after
parking so the Pi's changed state revision cannot leave a stale cache blocking
the authorized second stage.

Position probe and Move probe here are one two-stage button: select a camera
point, inspect the target, then press the relabelled button to move. The camera
click remains preview-only and dispatch still remaps/rechecks freshness and
bounds. The requested XY-path and flat-patch checkboxes are removed; physical
instructions and the remaining path, gauge-fit/removal and job-flat confirmations
remain. MachineService motion, clearance, arming, STOP and job guards are unchanged.

Machine Setup tab 7 now embeds the reference/measurement/camera workspace and
owns the complete probe/laser XY-offset editor and 7 mm gauge teaching section.
The daily window contains neither calibration editor nor teaching controls.
Both use the same AppContext/controller and existing saved calibration. Setup
and focus workers exclude one another; all exits stop observers and camera
view ownership. No Pi files, firmware, machine configuration or saved teaching
were changed. This affects the desktop pipeline, not browser generation.

Verification: 628 focused Windows tests passed; the remote correction then
passed 114 controls/remote and 192 desktop/setup checks. Telemetry coverage now
includes both daily and calibration panels (44 tests passed). Full local Windows
Python 3.14 verification passed 5,818 tests with 29 platform/privilege skips using
four workers. Ruff and compileall passed. Fast Development CI 34726398706 at
55d3984 passed all jobs: Windows Python 3.12, 5,822 passed / 25 skipped; POSIX,
503 passed; dependency/bytecode and Ruff passed. The first CI attempt exposed
three obsolete test assumptions about teaching buttons in the daily panel;
only tests and this record changed after the frozen application revision.

The daily and embedded calibration layouts were visually inspected from offscreen
Qt renders. The combined Home/reference sequence also passed the authenticated
loopback RemoteMachineService/PiMachineServer/PiJobService/MachineService path with
simulated primary and Ender controllers; both status stages remained observational.
No interactive GUI, real camera, controller, laser or new physical accuracy test
was performed. Prior operator verification below applies to its named build.

Windows 0.7.110 is packaged at exact application revision
7402dec677ec866088dabcebd71dea12e248dd23. All 160 bundled source and compiled
application modules match that clean source. The installer and native-library
bundle guard passed. The permanent E3 DEV TEST pointer now selects Consolidated
Z controls at .codex-worktrees/focus-controls/dist/E3/E3.exe, matching adjacent
build metadata. The launcher/shortcut and production E3 were not replaced.
Evidence: .codex-worktrees/focus-controls/build/focus-controls/ (build verification,
CI summary/logs, full local test log, offscreen renders and previous pointer).

The feature remains on codex/marlin-material-focus-controls for operator testing.
Unrelated console/startup/F103 work and concurrent Z-retention/firmware edits in
the main checkout are preserved; they are not included in this frozen build.
Compatibility CI and coordinated integration remain required before merging this
feature with that ongoing work and retiring its branch.

## Operator-confirmed focus workflow and branch integration (2026-09-12)

The operator reports that the installed build completed all requested behavior:
measured focus for the next job, clearance approach before focus/job execution,
automatic lift before Home/park, and retention of the selected height through
successful parking. This is operator-reported physical sequence verification,
not an independently measured accuracy or failure-injection qualification.
Test context: Windows E3 DEV TEST 0.7.93 at 12dbb3d; Pi correction 59c31d7;
split GRBL XY / Ender Z, surface-height V2 minus-10 firmware 439b602b from
d325105; saved maximum Z40, clearance Z30 and the existing 7 mm gauge calibration
6e36c56e-bcc2-47b0-bce4-b863c600163f (Z2.600, contact -2.095, offset +4.695).
The installed calibration/configuration were preserved. No further machine
commands, firmware installation or laser output were issued for integration.

Fast Development CI 34721997495 passed all jobs, including the full Windows
Python 3.12 desktop suite. This supersedes the pending CI and physical-sequence
statements in the historical entries below. Compatibility CI 34722714419 passed
Windows Python 3.10 core, Python 3.12 desktop, Ruff and POSIX controller checks
at integration candidate 45e06de. The clean local four-worker suite passed
5,771 tests with 29 platform skips; Ruff and compileall also passed. Only this
verification record changed after the tested candidate. Main includes all three
development branches; their redundant branch refs can be removed.
The aux-firmware-bootstrap (eb6f1d4) and material-height-calibration (d69d916)
branch tips are already ancestors of marlin-material-height; integrating its
tip includes all three without replaying older implementations. Pre-existing
uncommitted console/startup/F103 work remains separate and preserved.

## Preserve selected job focus through successful XY parking (2026-09-12)

Operator report: the complete focus workflow was followed, but START rejected
the next-job selection. Pi journal shows successful Home/park at 15:57:06 and
stale-selection rejection at 15:57:20. Home invalidated the live focus object,
discarding the job plan as well as probing authority. Reproduced with both
lowered and clearance starting positions; both regressions failed before fix.

An explicitly selected flat job height now survives only a successful confirmed
clearance lift and XY Home/park under the same primary/Ender sessions. Fresh
firmware, known-Z, clearance and stowed-probe checks precede/follow parking.
The plan retains its UUID and measured height and binds its approach origin to
verified parked XY. It does not restore a probe surface/reference/preview at
the new location. STOP, failures or changed sessions/calibration/maximum discard
the plan and revoke coordinate readiness. Ordinary jogging still invalidates it.

338 focused Windows controller/job/remote tests pass; two additional rejected
Home/park tests pass. Ruff and compileall pass. The real loopback RPC test now
includes selecting focus, parking, uploading and START. Controllers are simulated;
no physical motion or cutting was performed for this correction. The exact
59c31d7 correction passed 228 isolated Linux/Pi tests and was installed with
predecessor-hash checks and backups. Both installed files reverified current;
service PID85283 is active with NRestarts=0. Installation followed a verified
operator disconnect with no running job and arming off. Saved calibration hash
3923a856b1fe4fd315f5d2ebf1648e6b25e2c0479d24aa07368e0d2b72014ac6 is unchanged.
Windows 0.7.93 is unchanged. Reconnect, reference and measure/select once after
the ended session; the 7 mm teaching remains saved. CI run 34721997495 passed
POSIX, dependency/bytecode and Ruff jobs; the full Windows suite is still running.
Evidence: dist/focus-park-retention/ and build/focus-park-*.log.

## Measured job focus and automatic clearance (2026-09-12)

The next feature adds explicit Use measured focus for next job. The operator
confirms one flat job surface, gauge removal and clear Z/XY travel. A one-use
Pi selection binds the measurement, calibration, gap, clearance, maximum and
both controller sessions. Its UUID is part of the immutable E3FOCUS job bytes;
the directive never reaches GRBL. Changed measurement/session/configuration,
replay or absent binding is rejected. The selection is not persisted.

The Pi owns clearance lift, laser-off XY approach, verified focus descent before
M3/M4, toolpath execution, acknowledged M5/drain and final verified clearance
lift before the existing Home/park. Starting while lowered lifts before arming.
Ordinary Home/park also attempts the retained clearance lift first. Unknown Z,
failed readback/lift, STOP or recovery state prevents XY continuation. No failed
job automatically lifts, homes, or retries. Final lift also runs when automatic
post-job parking is disabled. Jobs without a selected binding keep their prior
behavior; they do not automatically focus. This is one flat surface per job,
not layer refocusing, automatic material detection or raised-camera correction.

Windows focused acceptance: 288 passed (job-focus, remote focus, offscreen focus,
G-code/scan). Broader machine/remote checks: 285 passed; two old fake job contexts
needed the added focus_plan=None field and both focused STOP checks then passed.
Earlier unchanged focus coverage also passed. Ruff and compileall passed.
The Pi-owned loopback upload test completed and lifted after client detach.
All controller tests use simulated peers; no new physical motion/cut was run.
Windows 0.7.93 is packaged and selected through E3 DEV TEST at exact revision
12dbb3d247271627139d648252d3660c9dde5f2a. The window opened as PID20032; all 160
frozen modules match the clean source checkout. The four-file Pi update passed
its predecessor-hash check, installed with backups and reverified already-current;
service PID75639 is active with NRestarts=0. Firmware/configuration were unchanged.
216 Linux tests passed in an isolated Pi environment using simulated controllers.
Fast Development CI run 34720376278 passed all jobs, including the full Windows
Python 3.12 desktop suite. Physical focus/cut/lift qualification is still pending
operator testing; restart requires a fresh reference and surface measurement,
not re-teaching. Evidence and build hashes: dist/job-focus-0.7.93/. The saved
7 mm calibration hash remains 3923a856b1fe4fd315f5d2ebf1648e6b25e2c0479d24aa07368e0d2b72014ac6.

## Focus preview completion cache fix (2026-09-12)

The operator taught and saved a 7 mm fit: calibration
6e36c56e-bcc2-47b0-bce4-b863c600163f, taught Z2.600, probe contact -2.095,
offset +4.695. It is compatible with installed d325105 firmware. Preserve it.
The Pi successfully previewed the same surface at Z2.600, but the Windows
client retained the monitor's earlier z_probe.active=true snapshot after the
preview reply. Once the coordinator's own-operation flag cleared, its next
poll treated that stale activity as a new operation and discarded local
preview authority. A real remote-client/offscreen Qt reproduction captured
this exact sequence without axis motion or calibration changes.

RemoteMachineService now obtains and publishes one real cached-status RPC
after a successful Preview, before returning its result to the desktop. It
checks STOP and the same Pi boot/controller session after that read. Failed
reads or changed authority reject the result; no local busy flag is forged.
Other focus actions, firmware and Pi software are unchanged. The same live
read-only reproduction now retains Z2.600 through polls and enables the separate
Move to focus button. No focus move or gauge-fit reproduction was performed.

264 focused remote/focus/offscreen desktop tests pass; the five new regression
cases failed before the fix and pass after it. Ruff and compileall pass.
Evidence is under dist/focus-preview-after-teaching/: status-before.json,
live-ui-reproduction.json and live-ui-fixed.json. Windows 0.7.92 is packaged,
verified and selected through the permanent E3 DEV TEST launcher. Its window
was observed open at revision 1c3dd03426e33ca2beca41d2d9684ee55328db13.
All 159 frozen modules match the clean source checkout; installer verification
also passed. Build hashes are in dist/focus-preview-cache-0.7.92/build-verification.json.
Fast Development CI run 34718481347 passed Ruff, dependency/bytecode and POSIX
transport/recovery checks; the full Windows job was cancelled, so full Windows
CI verification remains incomplete. This feature is not qualified for merge.
The saved teaching is retained; Pi software and firmware were not changed.

## V2 -10 mm installed; requested paper retry passed (2026-09-12)

After the recorded paper first-descent NO_TRIGGER at -2, the operator explicitly
requested changing the limit to -10 and then one retry. The V2 surface envelope
now has an explicit -10 mm lower bound; bare G39/V1 and ordinary native probing
retain -2. Actual V2 descent uses that envelope rather than the global native
floor. The Pi accepts the supported advertised -2/-10 geometries, checks contacts
against the active firmware minimum, and the desktop displays that value.
Unconnected status does not invent a minimum. Ordinary Z jog/focus floor0,
configured maximum40, firmware ceiling80, retract/headroom checks, STOP and
no-automatic-retry behavior are unchanged. Missing diagnostic samples print nan
explicitly instead of misleading zeroes.
Verification: 417 focused host/RPC/offscreen desktop/legacy tests and five Pi
installer tests pass; all five Cortex-M4 native variants pass with actual probe
functions and fake hardware. These cover V2 contact at -10, rejection below it,
missing triggers, V1/native -2 preservation and nonfinite diagnostic formatting.
Ruff, compileall and exact compact source-pin checks pass. The F401 image builds
with 6,812 bytes RAM. Compiled output-kill, recovery/profile and planner-ceiling
audits pass with fake MMIO. Another 50 focused firmware preparation/package tests
pass, and all three profiles apply to clean vendor baselines with exact pins.

After explicit payload/destination approval and fresh operator confirmation of
reset stability, physical pin/XY/reference/paper-path clearance and disabled
laser, firmware 439b602b and Pi companion e57adbb5 were installed from d325105.
The retained updater verified application SHA256
19268cfe991ade5335bb9e2083b0a7754eae69a27d67c5775f42222e66f4ec33.
M115 reports Marlin 2.0.8.24F4 (Sep 12 2026 14:14:00), V2 MIN:-10/MAX:65,
probe offset0/retract5/ceiling80. M503 and saved configuration hashes are
unchanged. One Pi source file was updated with a backup, and all thirteen
installed hashes verified. Pi service PID55081 stayed active with NRestarts0.

Through normal MachineService actions, one XY Home/park succeeded at X15/Y195;
one border reference returned contact -0.002 and verified final Z30. The probe
then returned to the same paper target X97.060784/Y131.798920 (carriage
X93.759/Y93.191). The requested single G39 C30 H15 retry succeeded with
E3MH:2 Z:-2.072 and ok. Surface elevation relative to that border reference is
-2.070 mm. The accepted contact is 0.072 mm below the old lower endpoint.
Final readbacks verify known Z30, reference valid, no clearance restriction,
primary READY_MOTION and disarmed. No extra retry was issued. This records a
successful cycle on the connected machine; repeated accuracy and gauge-taught
laser positioning are not yet physically verified. No gauge calibration exists.
The normal camera is available with a fresh 1920x1080 frame and saved controls.

Evidence: dist/probe-minus10-0.7.91/installation-result.json,
1789244408800673300-xy-home.json, 1789244424707152100-border-reference.json,
1789244501887474900-paper-position.json, 1789244524055062600-paper-measurement.json,
physical-test-service.log and camera-verification.json. Exact-source Fast CI
34716579649 passed: Windows Python3.12 5734 passed/25 skipped, POSIX 503 passed,
and Ruff/dependency/bytecode checks passed. All three firmware workflows passed.

The frozen 0.7.91 bundle is built at d3251054b25ca2de08a6dd3ac27bfad76a9e8063;
all 159 source and embedded compiled modules match the clean checkout. EXE
SHA256 is 62b9010b051e8cbd7467eeb620f2849505ffeec6968a7b00b07a410529c2ab95.
The permanent E3 DEV TEST pointer now selects Surface probing to -10 mm in
`.codex-worktrees/probe-minus10-ready/dist/E3/E3.exe`, matching adjacent build
metadata. The permanent launcher opened PID19200 at that exact EXE; its Windows
title is E3 DEV TEST - Surface probing to -10 mm - v0.7.91 - Untitled. This is a
startup check, alongside the offscreen focus tests; interactive gauge teaching
was not automated. The installer completed and its SHA256 is
8f3e6421c722f523a527b4d3f126bce096efa93b01b2cc67288739f2e11e6e81.
Evidence: build-verification.json, handoff.json and ci-summary.json.

## Native probe diagnostic: paper first descent reaches -2 without trigger (2026-09-12)

The prior model's firmware edits were fully reverted; its accidental harness
indentation was corrected before this work. The installed paper-probing failure
remains unclassified. Inspecting the actual native path found that the void
probe_specific_action discarded BLTouch deploy/stow failures and set_deployed
then reported success. A new production-function harness reproduced descent
entry after a rejected deployment in the old V2 code. The corrected bool return
propagates that failure before descent. This is a proved code defect, not yet
proof of the cause of the observed paper failure.

Failed material cycles now record first-failure stage, cause and synchronized
position where available. E3PD:1 is emitted after native cleanup and before the
unchanged G39 terminal error; the Pi carries received evidence into focus errors.
Native alarms can terminate the exchange before E3PD arrives. Cleanup can be a
logical no-op after failed deployment, so CLEANUP_FAILED:0 does not prove physical
stow. Speeds, contact envelope, offset, high-speed mode and retry policy are
unchanged. Existing stop/disconnect and explicit XY recovery remain required.

Verification: all five Cortex-M4 native harness variants pass, including actual
deployment wrappers and endstop-reading descent in high/low-speed modes with
fake hardware. 153 focused Windows controller/RPC/prepare/package tests and five
installer tests pass; four diagnostic/failure-recovery tests passed again after
the diagnostic field-name correction. Ruff and compileall pass. The final
F401 image builds with 6,808 bytes RAM; compiled output-kill, recovery/profile
and planner-ceiling audits pass with fake MMIO. All three firmware CI workflows
passed at 5acf68d. Fast CI's first Windows attempt exceeded its ten-minute limit
at 99% (5,703 passed / 25 skipped, no failures). Attempt 2 passed at the exact
5acf68d source: 5,713 passed / 25 skipped in 504.32 seconds; all Fast CI jobs pass.
The fifteen-minute timeout proposal could not be pushed because the existing
GitHub login lacks workflow scope. Its patch is preserved under
`build/ci-timeout-proposal/`; the single unpublished proposal commit was removed
after the successful rerun so it does not block later application pushes.

After fresh operator confirmation of secure Z with motors unpowered, clear pin
startup path and physically disabled laser, firmware 87daf307 and Pi companion
45b728b5 were installed at source 5acf68d. The retained updater verified and
committed application SHA256 c45317ac360cbf41bbb2a2bedc643adb27578afedbd27ff0a23bd110932c538a.
Fresh M115 reports Sep 12 2026 13:20:16 with V2/recovery/live-Z/Z80 capabilities.
M503 is unchanged; M123 reports both fans off and Z unknown. One Pi source file
was updated with a backup; all thirteen installed hashes and saved configuration
hashes match. Service PID50112 is active with NRestarts0.

At 13:39:16 the kernel logged a USB hub disable/disconnect affecting the camera,
Ender and other devices. The hub re-enumerated; the cause is unestablished. An
explicit normal MachineService Ender reconnect then succeeded. Authenticated
focus status is available with no Ender fault, fresh unreferenced Z0, maximum40,
saved XY offset +3.302/+38.608 and no taught calibration. Primary is connected,
disarmed and initially READY_HOME_REQUIRED. The normal camera service was restored
and a fresh 1920x1080 frame verified. After a separate fresh operator confirmation
of physical pin retraction, full XY Home/search/park clearance and disabled laser,
one normal MachineService Home/park completed at X15/Y195. The primary reports
READY_MOTION; Ender generation6 and unknown Z0 stayed unchanged. No Ender Z travel
was requested. Read-only pin inspection before Home acknowledged OFF and returned
consistent M119 known-axis flags. The primary's explicit-GRBL identity query still
returns only ok; its precise firmware revision is unknown. Reset Z0 before the
reference was not physical height or clearance.

After a further operator confirmation of solid border, retracted pin, clear
initial lift/descent/final clearance and disabled laser, one existing focus
Reference border action succeeded. Native G28 Z R0 homing completed, then
G39 C20.000 H5.000 returned E3MH:2 Z:0.001 without a failure diagnostic. Final
M114/M123 readbacks confirm known Z30, reference_ready true, no clearance latch,
unchanged Ender generation6 and primary X15/Y195. This verifies the installed
native border cycle and software readbacks on the connected machine. The user
has not yet supplied separate observations of individual pin/touch behavior;
the original paper failure was still unclassified at that point.

The operator subsequently positioned the probe using E3 DEV TEST at paper target
X97.060784/Y131.798920 (carriage X93.759/Y93.191), confirmed readiness and gauge
removal, and one Measure surface attempt ran. G39 C30.000 H15.000 again failed:
`E3PD:1 STAGE:FAST REASON:NO_TRIGGER Z:-2.000 FAST:0.000 SLOW:0.000 CLEANUP_FAILED:0`.
This record is emitted after the first native descent has read the stopped
stepper position: it reached the lower endpoint without the probe trigger bit.
The slow touch did not run. The operator observed the pin extend, probe the
paper once and then rise roughly 15 mm. That observation is consistent with
contact followed by the cleanup lift; it does not establish an accepted trigger.
The service deliberately stopped/disconnected and retained the clearance latch;
there was no service restart or kernel USB event during this test. No retry or
recovery was issued. Why contact did not produce an accepted trigger by the
lower endpoint remains unresolved. The earlier reported support -1.5 mm gives
only nominal 0.5 mm allowance; its uncertainty/local height was not measured.
These observations alone did not establish a reason to widen the minimum or
infer paper deflection. The later explicit operator request above sets -10.

The zero FAST/SLOW values above are a newly identified reporting defect, not
accepted contact heights: both stored values are NAN on this first-touch failure,
and this Marlin serial float printer renders NAN as 0.000. An offline explicit
nonfinite-formatting correction is in progress; installed firmware is unchanged.
No valid paper measurement or gauge teaching has been established.

Evidence is under `dist/probe-failure-5acf68d/`: installation-result.json,
timestamped pi-live-verification.json records and camera-verification.json.
The XY Home record is `1789242952677654500-xy-home.json` in that directory.
The border test record is `1789243120200241400-border-reference.json`.
Paper evidence: `1789243358205107900-paper-measurement.json` and
`paper-measurement-service.log`, including the untruncated diagnostic line.
The existing E3 DEV TEST 0.7.90 client remains selected; no Windows executable
was rebuilt. Paper measurement, gauge focus and the original failure cause remain
unverified; the successful border cycle does not establish their correctness.

## XY recovery installed and E3 DEV TEST selected (2026-09-12)

After fresh user confirmation that Z was secure, the probe pin path clear and
the laser unable to emit, companion 4a610d7f was installed with five backups.
All 13 installed payload hashes and preserved saved configuration were verified.
Pi service PID42165 is active, NRestarts0; authenticated read-only RPC confirms
pi-laser-focus-xy-recovery-v1, controllers disconnected and disarmed. No axis
motion, reference or probe retry was requested. Firmware was not changed.

The permanent E3 DEV TEST pointer now selects Guarded XY recovery after probing,
0.7.90 / d6901d9b12033b3b1697d019fa9e4036d6669fb6 at
`.codex-worktrees/focus-xy-recovery-ready/dist/E3/E3.exe`; its EXE hash and adjacent
metadata matched before atomic selection. Reopen E3 DEV TEST to use this build.
The prior staged-only handoffs are superseded. Recovery state is process-local:
after this restart the special button appears only for a subsequent retained
clearance/Home-required state. Physical probe-failure cause remains unknown.
Evidence: `dist/focus-xy-recovery-0.7.90/pi-installation.json` and
`pi-live-verification.json` in that directory. Physical motion remains untested.

## XY recovery companion uploaded (2026-09-12)

After explicit user approval, companion 4a610d7f was uploaded to the Pi home
directory and its archive hash verified. The actual installer dry-run passed
(five updates, eight current). Service PID17897 remains active, NRestarts0.
No installation, restart or hardware command occurred. Installation and
E3 DEV TEST selection await current physical-condition confirmation. Evidence:
`dist/focus-xy-recovery-0.7.90/pi-staging-readonly.json`.

## XY recovery 0.7.90 built; installation pending (2026-09-12)

Frozen Windows 0.7.90 is verified at d6901d9b12033b3b1697d019fa9e4036d6669fb6 in
`.codex-worktrees/focus-xy-recovery-ready/dist/E3/E3.exe`. All 159 source and
embedded compiled modules match the clean checkout; the native bundle guard
passed. Exact-source Fast Development CI 34711710572 passed: Windows Python
3.12 5710 passed / 25 skipped; POSIX 500 passed; Ruff and dependency/
bytecode checks passed. A further 301 Home/recovery tests passed locally after
the one-line ordinary-Home call compatibility correction. The earlier 050498c
CI had two Home test-hook failures, and its bundle is superseded.

Matching Pi companion 4a610d7f is verified locally against the exact source and
installed 34f11e95 baseline. Offline Linux installer checks passed. Automatic
approval review blocked its predecessor's upload pending explicit payload/
destination authorization; neither package was uploaded or installed. Pi
service/firmware/configuration and physical hardware were not changed. The
permanent E3 DEV TEST pointer remains on 0.7.89 / 31e40fb; it was not switched to
a desktop whose companion is absent. Current-incident recovery remains pending
the operator-confirmed plan described below, including the process-restart
limitation. The PROBE_FAILED cause and physical recovery remain unverified.
Handoff and exact identities: `dist/focus-xy-recovery-0.7.90/START_HERE.md`.

## Probe-failure XY recovery repair (2026-09-12)

Paper probing failed at G39 C30.000 H15.000 with E3MH:2 PROBE_FAILED.
The firmware rejected the command; the host deliberately stopped/disconnected.
The retained Pi process had no service restart or kernel USB disconnect/reset.
The operator did not observe whether either probe touch occurred. There is no
reported hole in the paper; deployment, contact and stow causes remain unknown.
No speculative change was made to the native -2 mm probing minimum.

The fake-backed failure reproduced a deadlock: retained Z-clearance restriction
blocked XY Home, while reference/clearance required XY Home. The new explicit
Recover XY at current height action is limited to retained-clearance recovery
with separate GRBL XY and Ender Z controllers. It requires freshly checked
Ender state and a new physical-stow/full-homing-path confirmation. Ender reads
remain queries only; the existing guarded primary Home/park is reused. STOP,
monitor connection and both controller generations are checked through final
readback. No restriction is temporarily cleared. A retained pending-reference
state blocks clearance/manual Z shortcuts until a separate successful border
reference. The matching Pi advertises pi-laser-focus-xy-recovery-v1; its client
uses a 360-second RPC timeout for the bounded 350-second recovery operation.

The clearance restriction and pending-reference state survive STOP and
controller reconnects within the same Pi service process. They are not persisted
across a Pi service restart. Restarting must not be used to clear this incident's
restriction or interpreted as physical clearance. The current incident still
requires an operator-confirmed recovery and installation plan; the new action
does not reconstruct an earlier process's physical state.

Verification: 454 focused controller/native/focus tests and 272 recovery,
desktop/remote/installer tests passed on Windows. Repository Ruff and compileall
passed. Two full 1400x900 offscreen dialogs were visually checked. Offline Linux
installer checks passed backups, preserved settings, idempotence and rejection
before writes; read-only SSH matched all 13 installed Pi source hashes. CI and
matched frozen artifact identities are recorded at handoff. Development has used
fake controllers and offscreen widgets only. No new physical recovery/reference/probe test has been performed;
the firmware error's physical cause remains unresolved. The incorrect earlier
gauge calibration remains revoked, with no guessed replacement. The active
development branch is not yet qualified for integration into main.

## Incorrect gauge teaching revoked (2026-09-12)

The operator clarified the physical teaching setup: the probe measured the
top of the 7 mm step, then the laser face touched that same top and was raised
about 0.3 mm before Save as 7 mm gap. This is approximately 0.3 mm above the
measured surface, not 7 mm. Calibration c296de5e-b66d-43f4-937c-7ab06874cb11
(taught Z2.8, contact Z5.234, offset -2.434) therefore commands focus roughly
6.7 mm too low. Earlier software checks verified arithmetic and persistence,
not the physical spacing premise; the retained-calibration handoff below is
superseded. Do not reuse its Z2.800 preview as a valid 7 mm physical gap.

Backed up that exact calibration and cleared it using the existing authenticated
MachineService focus `forget` action. A following status confirms calibration
and preview are null, compatibility false, and Z remains known at 30 mm.
The 40 mm maximum and probe XY offset +3.302/+38.608 are unchanged. No movement,
homing, probe deployment, recovery, firmware update or service restart was
requested. Forget's Ender transcript contains only M115, M123 and M114.
Records are local under `dist/focus-calibration-correction/` and not committed.

Reteach by probing the exposed flat workpiece without the spacer, returning
the laser to the measured spot, and then using the 7 mm spacer on that surface
to set the physical gap. Remove it before each jog and reinsert only while
stationary to check a gentle fit. The measured 7.01 mm step contributes 0.01 mm
relative to the nominal 7 mm selection. An approximate 0.3 mm backoff does not
justify silently installing an exact numerical correction. Correct teaching
and physical gap verification remain operator work. Existing desktop 0.7.89
and Pi software support this sequence; no new executable was built here.

## Focus preview availability correction (2026-09-12)

The operator reports Preview followed by a disabled Move to focus after saving
the 7 mm gauge fit. Read-only Pi status confirms the taught Z2.8 setting,
compatible offset -2.434 mm and valid calculated Z2.8 preview. Normal full-dialog
replay succeeds. A separate reproduced failure occurs when camera freshness
drops during Preview: the shared parameter generation discards the Z result,
despite the calculation depending on the already measured surface. The exact
operator UI state was not captured, so this cause is reproduced but not proven
to explain that particular click.

Desktop camera-selection invalidation is now separate from focus-parameter
invalidation. Camera loss still blocks/cancels camera positioning; it does not
discard a measured-surface Z preview. Changed gap/clearance, STOP, session and
readback rules remain. Move to focus explains its missing prerequisite directly
above the button. No Pi restart, firmware change or saved-calibration mutation
is part of this correction; the remote diagnostic did not command motion.

Verified source 31e40fb5059fa84ebf82a751cc99e3d1007a4b39: 414 focused local
tests passed, including full-dialog negative-offset Preview/Move simulation,
camera-loss handling and rejection after edits/STOP/session changes. Ruff and
compileall passed. An offscreen replay using the actual saved values retains
Target Z2.800 through Preview and status refresh; an unchecked gauge-removal
confirmation displays its reason, and checking it enables the explicit Move.
Blocked and ready dark-theme widgets were visually inspected offscreen.

Exact-source Fast Development CI 34708325725 passed: Windows Python 3.12
5599 passed / 25 skipped, POSIX serial/recovery 500 passed, Ruff and dependency/
bytecode checks passed. Frozen Windows 0.7.89 has all 159 E3 source modules
verified in its 318 compiled/source entries. The permanent E3 DEV TEST pointer
selects **Focus preview and move readiness**, exact source revision above,
at `.codex-worktrees/focus-preview-ready/dist/E3/E3.exe`. The running app was
not closed; reopening E3 DEV TEST loads the fix. Evidence and the operator
handoff are under `dist/focus-preview-ready-0.7.89/` (not committed).

This correction has automated/offscreen Windows verification and read-only
confirmation of the persistent taught setting. It has no new physical movement,
live-camera interaction or optical-focus accuracy test. The operator's saved
7 mm fit is retained; an application reconnect can require a fresh border
reference and surface measurement, but does not require reteaching the offset.

## Z workflow repair installed and real motion verified (2026-09-12)

This supersedes the staged-only handoff below. Matching Pi companion 34f11e95
from source ba1ecc3ef93d45cdcb1866961254cf31db74f39a is installed, all 13 payload
hashes verified, service active. Five previous files were backed up; saved
machine configuration, 40 mm Z maximum, probeXY offset and cooling settings were
unchanged. The existing Sep 12 07:10:11 surface-V2/recovery firmware was retained.
No firmware flash or physical unplugging was required. E3 DEV TEST selects
**Z motion and focus workflow**, the same verified 0.7.88/2a240827 frozen EXE.

Real, laser-off MachineService validation passed on the GRBL XY controller and
Ender F401: Home/park X15/Y195, native border reference returning to Z30,
positioning the retained target X80.222/Y213.031 with probe carriage
X76.920/Y174.423, surface measurement, laser return to X80.222/Y213.031,
5 mm / 2 mm / 0.1 mm jogs in both directions, and Return to clearance. Every move had
acknowledged controller readback; the connection/session stayed healthy and
disarmed. Surface elevation reported 5.328 mm. Final state: Z30, reference and
measurement retained, no clearance restriction, maximum 40 mm, FAN1 255/FAN2 0.
Controller readback and camera observation do not establish encoder accuracy,
physical pin clearance or optical focus. Real gauge-fit teaching remains the
operator step; no invented offset was saved. Low-Z re-reference and negative
offset focus have automated coverage, not a new physical low-Z test here.

Measured total RPC/check/motion times: 5 mm 4.25-4.32 s, 2 mm 3.62-3.66 s,
0.1 mm 3.29-3.32 s. Existing firmware's two stowed-pin M119 checks account for
about 2.4 s; the repair keeps those checks. There is no additional fixed 5 s
post-jog delay. The optional live numeric stream remains unavailable on this
unchanged firmware; idle/final Z readback is working.

Exact ba1ecc3 Fast Development CI 34706511763 passed: Windows Python 3.12
5574 passed / 25 skipped; POSIX 500 passed; Ruff/dependencies/bytecode passed.
Focused local coverage:209 focus/telemetry tests plus 1 STOP regression and
133 desktop/remote/full-workflow tests. Offline Linux installer checks passed
backups, idempotence, settings preservation and pre-write tamper rejection.
Records and the ready-to-use handoff are under `dist/z-motion-ready-0.7.88/`;
captures/logs/configuration are local artifacts and are not committed.

## Z workflow repair and matched deployment (2026-09-12)

The operator reports regressions while only seeking teaching jogs larger than
1 mm. Read-only verification found frozen desktop0.7.88/2a24082 running against
installed Pi780412c3. The desktop accepts the saved honeycomb region while that
older Pi still rejects Y213.031 against its rectangle. Selecting the desktop
before installing the companion was an incomplete handoff. Existing surface-V2
recovery firmware supports the entire positioning/2/5mm teaching workflow;
the live-Z firmware update is optional and is not required for this repair.

A separate reference bug left freshly known Z0/Z6 below the native routine's
required Z20 start. Reference now normalizes a known, in-bounds Z to20 only at
the service-admitted confirmed border, with stowed-pin/readback/STOP guards and
headroom for the native5mm lift. Unknown/reset rules and Z0/max limits remain.
Portable full-sequence tests cover the recorded honeycomb point, measurement,
laser return, repeated2/5mm jogs, negative taught offset,7/5/3mm focus and return
to clearance on firmware without live-Z capability. Deployment and real checks
are recorded separately once completed; no calibration accuracy is inferred.

## Live Z 0.7.88 build selected; matching updates staged (2026-09-12)

E3 DEV TEST selects Live Z and honeycomb probe positioning, version 0.7.88,
frozen at 2a240827b73283ff17ca994f1c4381c1b6cf84e1. The required Windows
build script produced the bundle and passed the native-library guard. All 159
bundled source modules and adjacent build-info match the clean isolated source.
The permanent pointer was atomically updated to:
`.codex-worktrees/live-z-focus/dist/E3/E3.exe`.
Executable SHA256:
2ecfb8dda5460df13d14a74036c2702f935afc580a33406907ddc49584ef3673.

Matching Pi companion 7638fecd and firmware package e9730135 are staged in the
Pi account's home directory. All package hashes and the actual installer dry
run passed; no service restart, firmware flash, hardware command or installed
source change has occurred. Application SHA256:
0c0729b672a22dc8311bc671070179da027aa37f9d69c70cb27204a3c72facab.
The installer passed offline Linux checks for backups, idempotence and
pre-write rejection of unknown source or tampered payload/manifest. Installation
awaits current operator confirmation of secure Z and a clear probe pin path.
The live service remains active; saved configuration is untouched.

Compact F401 CI34703820188 and mainboard SD CI34703820219 passed for exact
2a240827. Fast Development CI34703820164 passed: Windows Python3.12/four workers
5556 passed,25 skipped in477.57 seconds; POSIX serial/recovery 500 passed in
74.83 seconds. Repository Ruff and dependency/bytecode checks also passed.
The separate Inno installer also completed successfully; the frozen EXE is verified.
Physical live reporting and new probe positioning remain unverified. See
`dist/live-z-focus-0.7.88/START_HERE.md` and its verification records. The active
development branch is not yet ready for merge/release qualification.

## Live Z telemetry and full-honeycomb focus positioning (2026-09-12)

The retained operator click maps source (476.13,770.42) at 1920x1080 to
X80.222/Y213.031. This exceeds the legacy Y210 machine rectangle but lies
inside the separately configured fixed honeycomb output polygon. Saved
August13 notes explicitly distinguish those areas; the operator again confirms
that the laser reaches every honeycomb corner. The focus workflow incorrectly
used only the smaller rectangle. This explains the actual current rejection;
the precise difference from the earlier unrecorded click remains unverified.

Laser-off focus now uses the union of the existing machine rectangle and an
explicit configured fixed honeycomb polygon, if present. It never derives
travel permission from camera detection, support dimensions, or a bounding
box. Selected point, probe carriage, laser-return carriage and complete
rounded transfer segments must be contained. Changed bounds invalidate camera
selection and guarded in-flight writes. Ordinary jobs, Home/park, calibration
provenance and saved configuration are unchanged. Focused tests cover the
recorded point through probe/measure/return/teach and rejection paths.

New compact F401 firmware reports actual executed step-counter Z at up to 5 Hz
during enabled operations; homing coordinates are explicitly unreferenced.
The sole Pi serial reader demultiplexes reports into a nonblocking immutable
cache. Remote polling accelerates only during Z actions; desktop display-only
updates age samples and never authorize motion or replace final readback.
Unsupported firmware has no extra serial commands; motion shows live unavailable.
This requires matching firmware, Pi companion and desktop builds. Automated
verification and artifact identities are recorded at handoff. No hardware was
operated or installed during development; live movement accuracy remains
physically unverified.

Correction to the earlier 0.7.86 handoff: its installer completed. CI
34701494835 finished with 5455 passed,25 skipped and one controller-session
1000-cycle soak failure. That run predates all live-Z changes; do not claim
its full suite passed. Current work remains on the active development branch,
not ready for integration until current verification and hardware handoff.

Current verification: 596 combined focused Windows tests passed; 226 focused
Linux/WSL Python3.10 host tests passed; 44 firmware package/source tests passed.
Actual linked F401 audits and Cortex-M4 publisher emulation passed, including
idle silence, homing flags, TX congestion and executed-versus-target position.
Offscreen 1400x900 views show live/homing numeric labels without clipping.
A separate pre-existing CI soak waiter raced the production worker's legitimate
handle retirement; its test helper now accepts completed recovery while keeping
exact state/generation assertions. All 146 controller-session tests pass.
Ruff/compileall pass. Read-only SSH verifies all 12 installed Pi source hashes
and the saved fixed polygon; no live service or controller state was changed.

## Rejected-click diagnostic build selected (2026-09-12)

E3 DEV TEST now selects Camera probe selection diagnostics 0.7.86, frozen at
4a72618cb946f8300ee614719b144aace5de307a. The required Windows build script
produced the executable and passed its native-library guard; all 157 bundled
source modules and adjacent build-info match the isolated checkout. The
permanent pointer was atomically updated. Target:
`.codex-worktrees/focus-click-diagnostics/dist/E3/E3.exe`.
Executable SHA256: 6b32fb40b16f2200bc4bdef959b2b30474d27442407982f7737fe3b81ce7ea72.

217 focused Windows tests passed, plus Ruff/compileall. Offscreen visual review
at 1500x1050 shows the complete error, red marker and disabled Move button.
No new physical positioning or gauge accuracy is claimed. The actual cause of
the same-spot rejection remains open pending an actual retained selection.
Pi service, firmware, configuration and running desktop were not modified or
restarted. The new app must be opened through the existing permanent launcher.

At this handoff, separate Inno installer compression and full Windows desktop
CI 34701494835 are still running; the CI Ruff, dependency and POSIX/recovery
jobs passed. Do not describe the full CI or installer as complete until checked.
The required build process session is 52962; log: build/focus-click-diagnostics-build.log.
See dist/focus-click-diagnostics-0.7.86/START_HERE.md and verification.json.

## Focus camera rejection diagnostics (2026-09-12)

The operator reports rejection at a previously accepted physical gauge spot.
The running 0.7.84 build and Pi/desktop XY bounds (10..210 mm on both axes)
were checked. Mapping code is unchanged from d20a379; the saved calibration
files have not been rewritten, and current camera metadata is direct MJPEG
1920x1080 with matching source dimensions. A static-feature comparison of the
earlier accepted screenshot and current screenshot found 916 inlier matches
with near-zero median displacement. These checks do not recover the actual
rejected click: the old UI deletes its marker immediately, and a hand-drawn
screenshot mark is not an exact record of that click. The cause of the
reported inconsistency remains unverified; no physical reach claim follows.

This update keeps rejected camera selections visibly red, removes their
movement target, and reports the actual mapped XY, limits exceeded and source
pixel. It does not expand limits, alter the calibration, or command hardware.
Focused acceptance/rejection and offscreen widget checks are recorded at handoff.

The previous 50b0845 full Windows CI completed with 5,437 passed, 25 skipped
and one obsolete test expecting a 2 mm jog to be rejected. The remote test now
rejects 5.01 mm and verifies forwarding of both signs of 2 and 5 mm; all 58
remote tests pass. No production travel bound changed in this update.

## Focus teaching build selected and Pi installed (2026-09-12)

E3 DEV TEST now selects Focus teaching travel and approach, version 0.7.84,
revision 50b084565fe72a9d91260be736f77bdb2e7b0461. The required Windows build
script produced the executable and passed its native-library check. All 157
bundled source modules match the isolated checkout. Adjacent build-info and the
permanent pointer match. The selected EXE is
`.codex-worktrees/focus-teaching-dev/dist/E3/E3.exe`; the separate Inno installer
archive also completed successfully. Executable SHA256:
b219fbac28b9784cccd04d861e108a23177f41af046990abf857b01b999c1c93.

Windows focused tests: 231 passed; Linux/WSL Python3.10 simulated-backend tests:
162 passed; Ruff/compileall passed. Offscreen rendering confirms Z-minus is
available at Z6/contact5.124 with the new minimum. Exact-revision Fast CI
34700134366 is running; dependency, POSIX/recovery and Ruff jobs passed. The
previous preview-fix CI 34698833804 completed green. No full-CI success is claimed
for this revision yet. The operator explicitly approved the source push.

The operator authorized ending teaching and installing after tests. Pi kit
780412c3 was installed after exact-source preflight and service stop. One file,
machine/laser_focus.py, changed; eleven were already current. All twelve final
hashes match, existing configuration/max-Z/XY-offset/cooling hashes are unchanged,
and the service restarted active. Offline installer checks covered idempotence
and unknown-source rejection before any write. No firmware was changed.
A read-only post-install RPC reports DISCONNECTED, as expected after restart;
new connection, Home/park and reference are operator steps. No travel/probing/
laser firing was commanded for this update. New jog latency, actual gauge fit
and taught focus accuracy remain physically unverified. See
`dist/focus-teaching-0.7.84/START_HERE.md` and verification.json for handoff details.

## Focus teaching travel and responsiveness correction (2026-09-12)

The operator reported slow individual teaching jogs and a disabled down button
at Z6 with surface elevation +5.124. The old lower bound incorrectly treated
the probe-contact carriage coordinate as the laser-face collision plane.
Teaching, preview and focus now use the existing absolute Z0 to configured
maximum travel interval; negative taught mounting offsets remain persisted in
the existing schema. All measurement/session/XY, stowed-probe, path, completion,
readback, clearance, stop and maximum guards remain. No negative-Z bypass exists.

Approach steps of 1/2/5 mm use F300, while 0.1/0.5 mm fine fitting uses F60.
The UI exposes 2/5 mm only when the Pi advertises support, displays its teaching
range, and schedules idle readback from request completion to avoid immediate
post-jog polling. Commands remain single moves with no auto-repeat or batching.
Secondary focus transcript entries include exchange durations for diagnosing
remaining latency. Local Windows backend/offscreen UI tests: 231 passed; focused
Ruff and compileall passed. Linux tests, frozen build and Pi installation are
recorded in the handoff. No new physical movement or gauge accuracy is claimed.
The operator authorized ending the teaching session to install after tests.

## Operator confirms camera-selected probe placement (2026-09-12)

After the 0.7.80 handoff, the operator reported: "it successfully positioned
the probe over the spot i chose". The permanent E3 DEV TEST pointer was checked
again and still selects d20a379 (Camera probe preview scaling). This records
one qualitatively successful physical camera-to-probe placement, not a measured
XY error or whole-bed accuracy result. No point coordinates or movement
transcript were supplied with this observation.

The session uses the separate primary GRBL XY/laser controller and the Ender
F401RC/256 KiB Z/probe controller. Previously verified installed support is
a1710770 with recovery application fe9b0208 / package 0c719c71, Marlin
2.0.8.24F4 (Sep 12 2026 07:10:11). Last verified settings are Z maximum 40 mm,
probe offset X+3.302/Y+38.608 and selected clearance 30 mm; these were not reread
from hardware during this confirmation. Surface contact, gauge teaching,
quantitative accuracy and raised-surface qualification remain separate steps.
The assistant issued no hardware commands during this follow-up.

## Focus camera preview scaling correction (2026-09-12)

The operator's Position probe rejection was reproduced by the actual Pi camera
header: transcoded 1280x720 preview from a 1920x1080 source. The equal-dimension
guard rejected that valid full-frame resize before any machine operation.
Desktop mapping now restores continuous source-image coordinates before lens
correction and bed mapping. Original calibration dimensions, stale-frame and
source-setting checks remain required; unsupported modes, inconsistent metadata
and nonuniform scaling are rejected. Stream geometry is bound to the selection
signature; ordinary widget resizing and display DPI do not change the target.

Real camera metadata was read without machine commands. All 194 focused Windows tests pass, including 42 new preview cases, plus Ruff
and compileall. Fast Development CI is running after the test-only teardown synchronization; the full suite is not yet verified green. CI application sources
match frozen d20a379. The first full run passed 5,420 tests with 25 skipped and
failed one existing auto-home teardown race. Its test now waits for detached
handler completion. The separate production shutdown/terminal-update overlap
remains open; no service behavior was changed for the camera fix. The
required frozen build is version 0.7.80; all 157 source modules match the clean
checkout, and the permanent E3 DEV TEST pointer is validated against adjacent
build-info. See docs/FOCUS_PREVIEW_SCALING.md and dist/focus-preview-0.7.80 for
identity, hashes and test evidence. Physical camera-to-probe placement remains
for operator testing. This
is a desktop-only change; installed Pi software, firmware and calibration stay
in place. Raised-surface parallax correction remains separate.

## Ender firmware installed and idle recovery verified (2026-09-12)

The operator power-cycled the Ender with USB connected. A fresh synchronized
M115 then identified MARLIN_F401. With the Pi service stopped, the audited
0c719c71 package uploaded successfully through the retained 0.3.0 updater:
fresh updater identity/HOLD preceded erase; all application blocks were
verified and committed, then an explicit BOOT was acknowledged. Fresh startup
and M115 identify Marlin 2.0.8.24F4 (Sep 12 2026 07:10:11), F401 0x423/256 KiB,
E3_RECOVERY_V1, SURFACE_HEIGHT_V2 and Z_LIMIT_80_V1 with expected geometry.
Application SHA256 is
fe9b02087d37c2019cfc54b16141f1f755e730f87837d535a51566898d6a5b6f.

The operator confirmed secure Z with motors unpowered and a clear probe pin
path before one controlled idle halt/reconnect test. The authenticated
job.stop emergency action was issued once. Restarting only the Pi service
then produced the explicit firmware HALTED diagnosis during ordinary M115
startup; it did not automatically recover. After a normal, unhomed primary
connection, explicit focus recover returned fresh normal Ender identity and
readback in 9.966 seconds with no further power cycle. The result was
available=true, Ender ready=true/fault=null, z_known=false, reference=false,
and no saved surface/preview. No homing, Z/XY travel or laser-fire command
was issued. M112 removes holding torque and boot may cycle the CR Touch pin.

Final real-board readback confirms active/persistent max40, firmware ceiling80,
FAN1=255 under CPU cooling, FAN2=0, and probe offset [3.302,38.608]. All four
configuration hashes remain unchanged; the Pi service is active. This verifies
one idle HALTED-to-guarded-recovery cycle. The token/reset wire exchange was
enforced by the audited reader but is not separately exposed in the RPC
transcript. Physical pin travel, stopping under motion, gauge accuracy and
raised-surface calibration are not newly qualified. Fresh Home/park and border
reference remain required. The selected Windows build is unchanged at 0.7.76.
See docs/ENDER_RECOVERY_HANDOFF.md; older preparation notes below are history.

## Ender recovery direct Pi deployment (2026-09-12)

E3 DEV TEST now selects Ender connection recovery, version 0.7.76, frozen
revision 51de9f4a18874c0ba1b9c11c1d87c1362335d90d. The required Windows build
completed, all 157 bundled source modules match the isolated checkout, and
the validated permanent pointer matches adjacent build-info. The EXE SHA256
is 30db7942dd28d94423976fd49eece79bb85c5d3009bbcc576cc7d5219af39566.
The final UI received an offscreen fixture render; interactive frozen GUI,
camera alignment and physical recovery are not newly verified.

Direct SSH verified the actual Pi baselines and installed the preflighted
a1710770 companion with the service inactive. Six files were updated with
backups, six were current, and all twelve were rechecked after installation.
Machine configuration, saved max40, probe offset and cooling configuration
hashes are unchanged. Live focus status now exposes the actual Ender fault
while retaining max40 and offset [3.302,38.608], with no invented Z/reference.

The normal primary connection completed in 2.51 seconds without homing or
axis travel. One guarded Ender reconnect completed in 47.26 seconds with
no Ender bytes; the API stayed responsive and settings remained available.
The updated idle service stopped normally in 0.559 seconds and was restarted.
The startup readiness wait remains bounded when the Ender is unresponsive.

The audited firmware package 0c719c71 is copied to the Pi and hash-verified,
but not flashed. The operator confirmed 24 V power remains on. The earlier
installed firmware cannot read recovery commands inside its kill loop; its
current silence is consistent with, but does not prove, that state. No USB
power switch, processor reset, probe actuation, movement or laser test was
performed. A real processor reset and subsequent physical qualification
remain outstanding. See docs/ENDER_RECOVERY_HANDOFF.md for exact artifacts,
test categories and CI evidence. The development branch remains active.

## Ender connection recovery implementation (2026-09-12)

The received Pi transcript establishes the earlier focus XY G4 barrier failed
after three seconds, followed by STOP and an Ender M115 readiness timeout. The
service also timed out during shutdown. The operator's software reset of the
CH340 succeeded but did not restore Ender readiness. A direct read-only Pi API
check confirmed primary READY_MOTION while the secondary remained unavailable.
M112 delivery was not captured; the old firmware's nonresponsive kill loop is
a possible explanation, not a physically established diagnosis.

Surface / laser focus exposes the actual Ender fault and configured maximum,
offset and calibration separately from live Z. Explicit Reconnect Ender uses
the shared owner, current session, idle/disarmed state and acknowledged primary
M5. It commands no XY/Z movement, homing, surface measurement or job replay.
A firmware reset may initialize and move the CR Touch pin; its path must be
clear. It invalidates ephemeral references and previews while retaining saved
settings and clearance guards.
The new pi-laser-focus-recovery-v1 capability distinguishes an unavailable
diagnostic result from a fresh hardware position. Temporary primary transitions
and Home no longer permanently suppress a read-only focus refresh.

XY-only motion and read-only/fan failures no longer accidentally invoke the
Ender Z/probe emergency halt. Actual uncertain Z/probe motion and explicit
emergency STOP retain that path. Shutdown avoids reopening a failed secondary
for another 45-second startup and cancels its bounded reads. Focus status reads
do not advertise an active probe operation and invalidate their own responses.

Compact F401 recovery firmware provides an output-off, polled halt protocol:
a fresh M115 challenge permits one explicit E3RECOVER reset. It never resumes
a prior operation. The currently installed 9518b83f image cannot acquire this
handler while already halted; a real processor reset is needed before upload
if that is its state. No physical unplug, reset, flash or motion was performed.

Focused simulated serial/RPC acceptance, rejection, STOP and cancellation tests,
offscreen Qt tests and compiled firmware audits support this implementation.
Exact final counts, CI, binary identity and package verification belong to the
feature handoff. Physical recovery remains unverified; the development branch
stays active for qualification. See docs/ENDER_RECOVERY.md for the boundary.

## Verified probe-movement fix handoff (2026-09-12)

E3 DEV TEST selects Probe positioning completion, version 0.7.74, exact
revision bfca9b115cbc98e5ef7ec871d90baa92fc281aa1, at
`.codex-worktrees/focus-motion-dev/dist/E3/E3.exe`. The required Windows build
script produced the frozen executable and passed the native-library guard.
All 157 packaged source modules match the isolated checkout. EXE SHA256:
475dfa0c38fb14ef776502093e8f2b846bb7e851b539c4978aeaf4023cc492a7.
The validated permanent pointer and adjacent build-info match this revision.

Exact-revision Fast Development CI 34692050373 passed: Windows Python 3.12
5,267 passed/25 skipped, POSIX transport/recovery 493 passed, plus Ruff and
dependency/bytecode validation. Separately, Ubuntu 22.04.5/WSL2 Python 3.10.12
passed all 131 focus backend tests with simulated transports. Local Windows
runs passed 388 machine/focus/remote regression cases and 163 UI/mapping/app/
installer/launcher cases; final timing checks also passed after review. An
offscreen render verified the reordered controls. No interactive frozen GUI,
real camera alignment, physical movement or gauge accuracy was newly verified.
https://github.com/lukelave-boop/E3/actions/runs/34692050373

The Pi update is `dist/e3-pi-laser-focus-5dcf559d`, manifest SHA256
5dcf559d32e4d84f8976ab3700ae152d6743a39bfccdca981a9abfd6ba46228f.
Its service payload matches the frozen source. An offline reconstruction of
the actual installed 170fa49a kit verified one changed file (service.py), ten
unchanged files, idempotence, unknown-source rejection before replacement, and
configuration/max40/cooling/offset/calibration preservation. Only the Linux
service-inactive check was stubbed in that installer exercise. Five focused
installer tests also passed. The 834da9e1 intermediate kit is superseded.

The Windows update alone does not fix Pi motion: the companion must be applied
and the Pi service restarted. Existing Ender firmware remains installed. The
copy/install and subsequent operator checks are in
`dist/focus-motion-0.7.74/START_HERE.md`, with source/build/test records alongside.
The specific incident's Pi log has not been received. Physical placement and
gauge-focus qualification remain active on this feature branch. Unrelated
Console/USB work and the normal E3 launcher were not included or changed.

## Probe positioning completion and prerequisite order (2026-09-12)

The operator reported that 0.7.72 began a slow camera-selected XY move, then
stopped with RECOVERING/MOTION BLOCKED while the Pi and camera remained
reachable. The code used F300 (5 mm/s) and the ordinary serial ACK timeout for
the planner-completion barrier. A simulated delayed barrier reproduces that
defect. The incident's Pi failure transcript is still needed to establish its
exact failed command; successful physical positioning is not yet recorded.

Focus XY now uses the configured travel speed, capped at 1,200 mm/min and the
machine travel/work ceilings. The completion timeout is derived from distance
and feed, with a bounded operation budget that also reserves the command ACK
and final coordinate checks. Unfinishable requests are rejected before motion.
The guarded serial wait checks STOP, primary/Ender generations, network loss
and the operation deadline between bounded reads. Ordinary command timeouts
remain short. Failure cannot retain a probe target or trusted XY position.

The desktop places XY-path and gauge confirmations above their dependent
actions, and presents recovery instructions instead of another positioning
step while recovering. Automated delayed-completion, timeout, configured-feed,
budget-rejection and cancellation tests cover the backend; offscreen Qt tests
cover the order and recovering state. Windows and focused POSIX CI and the
exact frozen build are recorded in the subsequent handoff. No hardware move,
live-camera placement, or gauge calibration was performed by this change.

The companion installer targets the installed 170fa49a bundle. A Pi software
update is required; the 9518b83f Ender firmware, active Z maximum and saved
offset/cooling/calibration settings are retained. The feature branch remains
active for operator qualification; unrelated Console and USB work is excluded.

## Verified camera work-area fix handoff (2026-09-12)

E3 DEV TEST selects Camera probe work-area correction, version 0.7.72,
exact revision dfb0179a4ab9ffc2906f2463da7b61d67f1a4bb7, at
`.codex-worktrees/focus-camera-area-dev/dist/E3/E3.exe`. The Windows executable
was produced by packaging/build_windows.ps1 and passed its native-library
guard. All 157 packaged source modules match the isolated checkout. The EXE
hash and adjacent build-info match the atomically updated permanent pointer.
The normal launcher is unchanged.

Fast Development CI 34690667883 passed for that exact revision: Windows
Python 3.12 5,251 passed/25 skipped; POSIX transport/recovery 493 passed;
Ruff and dependency/compile validation passed. Local focused validation was
240 passing mapping, offscreen Qt and simulated movement tests. An offscreen
render verified the informational original-grid note and target preview.
https://github.com/lukelave-boop/E3/actions/runs/34690667883

The handoff and hash record are in dist/focus-camera-area-0.7.72. No Pi or
firmware update is required for this correction. Current max40 and saved
probe offset are preserved. No interactive frozen GUI, live-camera alignment,
physical movement or gauge accuracy was newly verified; operator qualification
remains active on this branch.

## Camera probe work-area correction (2026-09-12)

The operator's 0.7.69 live-camera screenshot rejected a solid gauge spot as
outside the measured camera-calibration area. Read-only inspection found the
picker used the original inset grid (25 points, machine X/Y40..180) as a hard
boundary despite later full-bed refinement and a larger residual mesh. An
approximate screenshot click maps within the configured X/Y10..210 area;
this is a diagnostic estimate, not physical placement verification.

The picker now uses the active registered/meshed mapping and configured work
area. The original sample hull is an informational preview annotation only.
Invalid calibration, freshness, session and all physical target/probe-carriage/
laser-return bounds remain enforced. No Pi or firmware change is required.
Verification: 240 focused Windows mapping, offscreen Qt and simulated motion
acceptance/rejection tests passed; affected Ruff, compileall and diff checks
passed. Frozen build and full CI are recorded with the next handoff. Actual click positioning,
gauge teaching and raised-surface accuracy remain unverified.

## Verified camera probe feature handoff (2026-09-11)

E3 DEV TEST selects Camera-selected probe positioning, version 0.7.69,
exact code revision 850d176429659eb8b550f4d5213fc5c6b2f38f1d, from
`.codex-worktrees/focus-camera-probe-dev/dist/E3/E3.exe`. The required Windows
build script and native-library guard passed. All 157 unique packaged E3
source modules matched the isolated checkout; the EXE and adjacent build-info
match the permanent pointer. The normal launcher was not changed.

Fast Development CI 34662785230 passed on that exact code revision: Windows
Python 3.12 full suite 5,237 passed/25 skipped; POSIX transport/session recovery
493 passed; Ruff, dependency and compile checks passed. CI:
https://github.com/lukelave-boop/E3/actions/runs/34662785230

The handoff is `dist/focus-camera-probe-0.7.69/START_HERE.md`; artifact hashes and build
metadata are in adjacent `verification.json`. The Pi companion is
`e3-pi-laser-focus-170fa49a`, for upgrading 7602e2df; mainboard firmware stays
9518b83f. Offscreen widget/render tests were performed, not interactive frozen
GUI, live camera or hardware alignment tests. The first operator test selects a solid
camera target and checks the probe placement at clearance before probing.
Active max40 and saved X+3.302/Y+38.608 are preserved.
Physical gauge calibration, transfer acceptance and job integration remain
active work on this branch.

## Active: Console reply display and laser-head fan diagnosis (2026-09-11)

Operator entered $I/$$ in the correct Console field; screenshot showed blank
output. Source review found that explicit RPC replies were shown only in a
seven-second status notice, while Pi status deliberately omitted the raw log.
Desktop Console now retains bounded, selectable manual replies and ordinary
rejection errors across refreshes. Backend command gates, session/STOP callback
suppression, Pi log privacy and both G-code pipelines remain unchanged.

Verification: 70 Windows offscreen Qt/controller tests passed, including six
new Console regressions. Affected Ruff, compileall and diff checks passed.
No interactive frozen GUI verification or new frozen build was performed.
The selected 0.7.67 EXE predates this source fix; active focus work is preserved.

Assistant retrieved read-only $I/$$/$G through the existing authenticated Pi
MachineService after checking connected, idle, disarmed status before each
query and binding its current session. Pi reported 0.7.54/53386651, generation1,
READY_MOTION. $I returned only ok; $$ included $1=255, $30=1000, $31=0, $32=1
and no $152; $G reported M5/M9/S0. Exact primary firmware identity remains
unknown. These verify communication/commanded state, not optical output or fan
behavior. No setting, controller connection, motion, laser output, stop or
service change was requested. Continuous laser-head fan cause and native
cooldown remain unverified. See docs/CONSOLE_DIAGNOSTICS.md.

## Active: camera-selected probe positioning (2026-09-11)

The Surface / laser focus window now has Position probe, a live-image crosshair,
calibrated target preview, and a separate Move probe here action. Raw pixels
are corrected through the loaded lens model and active bed mapping. The typed
Pi operation positions the probe at verified clearance, accounting for saved
probe and configured laser-center offsets, and retains the same measured point
for the laser return. It does not automatically probe or lower Z. Bed-plane
selection does not correct raised surfaces. Frame/calibration/source/bounds,
Z/reference, session, STOP and confirmation checks reject invalid selection.

Operator installed the previous 7602e2df Pi companion; the supplied screenshot
shows live1920x1080 camera, saved X+3.302/Y+38.608, Z30 and active max40.
That is UI/live-feed evidence, not physical offset-transfer accuracy. The new
click-positioning code has focused simulated transport/mapping and offscreen
Qt acceptance/rejection tests. Frozen build, full CI and handoff verification
will be recorded separately. Physical click placement and gauge acceptance
remain unverified; this branch remains active for operator qualification.

## Verified live focus feature handoff (2026-09-11)

E3 DEV TEST selects Live focus view and probe alignment, version 0.7.67,
exact code revision 9bc42b1a305bd54d4ba2a8f6311070843d9634d5, from
`.codex-worktrees/focus-live-offset-dev/dist/E3/E3.exe`. The required Windows
build script and native-library guard passed. All 157 unique packaged E3
source modules matched the isolated checkout; the EXE and adjacent build-info
match the permanent pointer. The normal launcher was not changed.

Fast Development CI 34660818669 passed on that exact code revision: Windows
Python 3.12 full suite 5,125 passed/25 skipped; POSIX transport/session recovery
493 passed; Ruff, dependency and compile checks passed. CI:
https://github.com/lukelave-boop/E3/actions/runs/34660818669

The handoff is `dist/focus-live-0.7.67/START_HERE.md`; artifact hashes and build
metadata are in adjacent `verification.json`. The Pi companion is
`e3-pi-laser-focus-7602e2df`, installed after a43df3a1; mainboard firmware stays
9518b83f. Offscreen widget/render tests were performed, not interactive frozen
GUI, live camera or hardware alignment tests. The first operator XY check uses
saved X+3.302/Y+38.608 at selected clearance before probing. Active max40 stays.
Physical gauge calibration, transfer acceptance and job integration remain
active work on this branch.

## Active: live focus view and measured XY transfer (2026-09-11)

The focus window now includes an observational live camera pane,
frame age/stale/offline indication, step guidance, and explicit probe/laser
transfers at verified clearance. Probe XY values are unknown until saved;
operator supplied +3.302 mm right and +38.608 mm back relative to laser center.
Those CAD dimensions and directions are supplied evidence, not a physical XY
transfer test. A matching Pi companion is required; no new firmware flash is
needed. Camera pixels grant no motion coordinates or raised-surface correction.

Operator evidence since the preceding handoff: the 9518b83f application was
uploaded and committed over USB after an explicit M997/HOLD/identity handoff,
then booted. M115 reported Sep 10 19:10:34, surface-height V2, Z80 and emergency
parser capabilities, MCU423/256KiB. The desktop showed active max40 and confirmed
firmware ceiling80. Operator then ran Home/park and Reference border; screenshot
showed Z30.000 with max40. Gauge teaching and the new offset transfers remain
physically unverified. Earlier USB-pending notes below are historical.

Verification: 298 combined focused desktop/camera/focus/RPC/Z/service tests passed
on Windows; repository Ruff and compileall passed. The window was rendered and
visually reviewed offscreen with a labelled simulated bed image. No live camera,
interactive frozen build or hardware transfer test has been performed. The new
Pi kit is e3-pi-laser-focus-7602e2df. Its installer was tested against a local
reconstruction of the installed a43df3a1 files: 4 updated, 7 current, all hashes
matched, reapplication idempotent, config/max40/cooling/calibration preserved.
Only the Linux service-inactive check was stubbed for that offline installation.

## Compact USB maintenance startup recovery (2026-09-11)

Follow-up operator capture localized the timeout to M997 with a partial `E`;
subsequent inspect captured startup text and identified old Marlin again.
The STM32 Marlin wrapper lacks flushTX, making a truncated entry acknowledgement
a likely explanation; updater entry itself is not physically established.
Host now permits a bounded HOLD/fresh-identity check after a nonempty expected
entry-message prefix. Wrong/missing HOLD or identity still prevents BEGIN.
Updated focused host coverage: 115 passed, Ruff and compileall passed. Physical
handoff/update validation remains pending; no firmware binary changed.

Operator installed the a43df3a1 Pi focus companion with the hardware service
stopped. The initial 9518b83f application upload timed out. The subsequent
35-second/resynchronized capture returned the old Sep 10 10:08:40 compact
Marlin identity, plus 64 bytes of partial startup text. This confirms the old
application responds; it does not establish the failed upload stage or reset cause.
The revised compact host observes startup for 35 seconds on one connection,
synchronizes, requires a fresh identity, and reports each update stage and
partial timeout bytes. No firmware binary or flash layout changed.
Focused Windows host tests: 103 passed; affected Ruff passed. Physical upload
with this revised host remains pending. Last operator status retained a 40 mm
host Z maximum; focus and V2 probing are not yet physically qualified.

## Verified focus feature handoff (2026-09-10)

E3 DEV TEST now selects Gauge focus and raised surfaces, version 0.7.65,
exact code revision e69550b79ccd3e7a24e559dc2fe6185272143b19, from
`.codex-worktrees/laser-focus-dev/dist/E3/E3.exe`. The frozen executable and
adjacent build-info match; all 312 packaged E3 modules matched that checkout.
The required Windows build script and native-library guard passed. The normal
launcher was not changed. Offscreen UI rendering/tests were performed; the
frozen application was not interactively connected to hardware.

Fast Development CI 34550282514 passed on that exact revision: Windows Python
3.12 full suite 5,082 passed/25 skipped; POSIX transport/session recovery 493
passed; Ruff, dependency and compile checks passed. CI:
https://github.com/lukelave-boop/E3/actions/runs/34550282514

The actual a43df3a1 Pi installer was also applied to a local reconstruction of
the operator-installed a1c79819 baseline: all 11 target hashes matched,
configuration/Z-limit/cooling files were preserved, and reapplication was
idempotent. Only the service-state check was stubbed; no Pi was accessed.
The staged handoff is `dist/laser-focus-0.7.65/START_HERE.md`; artifact hashes
and exact build metadata are in its adjacent `verification.json`. Application
USB update, new native V2 probing, teaching and physical gauge acceptance are
still operator work. No hardware qualification or automatic job focus is
claimed. This development branch remains active for that qualification and
subsequent job integration.

## Active: gauge-taught laser focus and raised-surface setup (2026-09-10)

A new explicit laser-off focus workflow teaches the operator's 7 mm gauge
setting from a measured surface and acknowledged Ender Z. The 5 and 3 mm
selections lower the target by 2 and 4 mm. Surface elevation is not called
material thickness. A machine-bound, validated calibration sidecar survives
restart; border references, measured surfaces and movement previews do not.
New G39 C/H V2 probing retains native fast/slow handling and constrains contact
by selected clearance, actual probe geometry and the firmware Z80 ceiling.
The old parameterless G39 V1 path remains available.

The desktop provides native reference/measure, small teaching jogs, save,
preview, move and return-to-clearance from Machine and Machine Setup. Ordinary
XY/Home/arming/job starts are blocked while the focus path requires clearance.
This is calibration and position validation, not automatic job focus, per-layer
focus, or camera height correction. Actual gauge fit, accuracy within the
operator's 0.6 mm tolerance, raised-surface behavior and recovery require new
physical validation. Earlier operator fan/probe/Z observations remain evidence
for their exact older builds only. No hardware, service or firmware upload was
operated by the assistant. The Pi companion is e3-pi-laser-focus-a43df3a1 and the compact F401 V2
firmware candidate is e3-mainboard-f401-usb-9518b83f. See docs/LASER_FOCUS.md.

Verification: 114 combined new focus/backend/RPC/installer/AppContext/Qt
tests passed; 138 desktop focus/Z/setup tests passed. Existing backend
regression groups passed (271 service/RPC and 383 probe/session/job/desktop
tests), as did the 128-test installation/cooling/Z group. These groups
overlap. Repository Ruff and compileall passed. The offscreen dialog was
rendered and visually checked; no interactive or physical controller test
was run. Firmware: 111 focused tests, compiled ARM probing in three
configurations, planner/output/M997 audits, and three pristine source
profile reproductions passed. The Windows frozen build and CI results are
recorded in the subsequent handoff; this branch remains experimental until
operator validation and job-integration work are complete.


## Operator result: desktop Z jog test completed (2026-09-10)

After successful border referencing, the operator replied "ok done" to the
E3 DEV TEST 0.7.61 sequence: Refresh at Z20, select 0.1 mm, confirm the stowed
probe and clear path, Z+ once expecting Z20.100, then Z- once expecting Z20.000.
Record this as operator-confirmed completion of the requested desktop jog test.
No additional screenshot, numeric readback transcript or independently measured
travel was supplied, so it does not establish physical travel accuracy. The
Pi companion is a1c79819; the preceding controller report was compact F401
Marlin 2.0.8.24F4 (Sep 10 2026 10:08:40), Pi 0.7.54 revision 9f932a75.
Configured maximum was displayed as Z80; maximum-save/persistence verification
is next. The firmware Z80 capability remains unconfirmed.

## Operator result: Z reference after Pi companion installation (2026-09-10)

Operator reference-border returned ok:true, READY_MOTION, boot ID
b974afe1-c880-4b9f-86b1-75f0c8b5242b, Pi version 0.7.54 revision 9f932a75,
primary generation 1 and secondary generation 2. The acknowledged transcript
shows the initial 5 mm lift, G28 Z R0 ending at Z0 with Z known, followed by
G1 Z20 F300 / M400 and final M114 Z20.00. Border reference is stored at
primary carriage XY 15,195, border Z0, with the additional material border
check still pending. This confirms the CLI cycle's reported success on the
updated Pi; the new desktop numerical readback and jog buttons remain untested.
M115 still reports the Sep 10 10:08:40 compact F401 application without the
E3_Z_LIMIT_80_V1 capability. The configurable Pi Z80 guard is distinct from
firmware-ceiling verification. No hardware commands were sent by the assistant.

## Operator result: Pi Z-control companion applied (2026-09-10)

The operator reported install_z_controls.py --apply from
e3-pi-z-controls-a1c79819 on the Pi project returning applied:true. Seven
runtime files were updated with backups where applicable; pi_job_service.py
was already current. This confirms the companion's real Pi installation path.
The pasted shell command invokes systemctl start after successful installation;
service_started:false describes the installer itself, not the later systemctl
result. Running service health, E3 DEV TEST Z readback, configurable-limit
persistence and physical UI jogging still require observation. No hardware
command was sent by the assistant.

The operator then connected E3 DEV TEST and supplied a Machine-tab screenshot:
PI REACHABLE / READY HOME REQUIRED, Ender Z unknown / Z homing required,
Active maximum 80 mm, and Firmware ceiling not confirmed (host limit applies).
This observes the new desktop panel receiving the Pi maximum and gating jogs
while MCU Z is unknown. It does not verify numerical Z readback, jogging,
maximum persistence across restart, or the firmware Z80 capability.

## Operator result: stock F401 boot restored (2026-09-10)

After the F103 dcd8e193 trial, the operator reported the same frozen screen.
Pi diagnostic at 2026-09-10 01:37:02 UTC opened CH340 /dev/ttyUSB0 at 115200,
location 1-1.2, but captured zero bytes during both 35-second listening and
the M115 response window. This physically exercised the Pi diagnostic's silent
path; it did not establish whether either custom installer had been accepted.

The operator then used the stock F401 recovery folder from package 6991d999.
Screenshots showed STM32F4_UPDATE/stock_2_0_8_26_9a81f756.bin on the card.
The operator now reports the Creality animation completes and the normal stock
screen opens. Photo 20260910_031911.jpg shows Ender-3 S1 Pro, firmware
2.0.8.26F4, screen V1.0.2, reported H/W CR-FDM-v24S1_301. This records successful
operator SD recovery and stock boot on the working machine. The displayed H/W
string is not a direct MCU marking or flash-capacity measurement. Earlier
pending-recovery statements below are historical. No hardware action was
performed by the assistant, and no new installer was selected.

The operator then stopped e3-hardware-node.service and ran the Pi identity
diagnostic at 2026-09-10 09:27:25 UTC. CH340 /dev/ttyUSB0 (1A86:7523, location
1-1.2), 115200 8N1, returned 832 bytes to M115, including Marlin 2.0.8.26F4
(Jan 9 2023 12:40:40), Ender-3 S1 Pro and final ok. Reported role was marlin;
EMERGENCY_PARSER was 0. The preceding 35-second passive window was silent.
This physically verifies one stock USB identity exchange and the diagnostic's
positive Pi path. It does not verify long-running USB stability, connected
cold-start timing, E3 service integration, motion, fans or probing. Stock SD
recovery, normal display boot and Pi UART communication now form a working
baseline. Investigate the custom F401 image's installation, target capacity
and startup/handoff next; neither RC capacity nor a specific code fault has
been established. The latest operator action left the service stopped.

## Active: working F401 startup diagnosis (2026-09-09)

The installed board's full part marking remains unavailable. Historical F4
firmware establishes neither RET6 nor 512 KiB. Offline checks confirm installer
6991d999 ends at 0x0804465C, 18012 bytes beyond a 256 KiB F401's flash end.
The retained updater rejects non-0x433/non-512 KiB hardware with a one-time
MCU_MISMATCH message, then ignores input. This is a possible explanation for
late serial silence, not a physically established cause. The archived stock
F401 image fits below 0x08040000; its hash and the selected custom image's hash
were rechecked unchanged. No replacement firmware was built or selected.

`scripts/diagnose_ender_startup.py` provides a standalone Pi maintenance capture
with explicit hardware flag, inactive-service check, CH340 selection, exclusive
open, preserved startup bytes and bounded M115/conditional INFO only. It cannot
recover messages sent before opening or infer chip identity from silence.
See docs/ENDER_STARTUP_DIAGNOSIS.md for the operator procedure and stock recovery
decision. Normal controller authority remains MachineService. No motion,
firmware writes, services or USB devices were operated by the assistant.

Verification: 67 focused Windows Python tests passed across the new helper,
existing USB identity helper and secondary startup; affected Ruff and compileall
passed. Linux/Pi execution and physical diagnosis/recovery remain pending.
Existing F103 candidate, F401 packages and unrelated working changes are preserved.

## Active: separate F103RET6 USB-update candidate (2026-09-09)

The operator requested a second installer assuming an F103 board and explicitly
required USB updates in its first version. `firmware/ender_aux_f103/` now builds
a separate Cortex-M3 retained updater plus the same native fan/probe/Z/G39
profile. The updater starts at 0x08007000, protects the factory loader and its
own 36 KiB region, programs only application halfwords/pages, and retains the
commit-last recovery protocol. Application metadata is at 0x08010000 and
vectors at 0x08010200. M997 provides an explicit idle-only application-to-updater
handoff; the F103 host requires its exact capability before requesting it.
F401 images/clients remain separate. Pi readiness accepts the exact F103 updater
identity as a transient state, never as an acknowledged ready application.

Local Windows verification: application and updater compiled; 202 focused Python
tests passed, executable Cortex-M3 core/recovery tests passed, 27 production
flash/GPIO MMIO cases passed, 15 actual M997-body fake-I/O cases passed, all three
native G39/probe harness configurations passed, and ELF startup/vector/flash
layout plus compiled fan-kill audits passed. Ruff and compileall passed on the
affected code. No Pi/Linux runtime test, F103 hardware operation, physical
flash/recovery, electrical output validation, or F103-specific CI run occurred.
This working-tree candidate is not integrated/released or physically qualified.

Candidate: `dist/e3-mainboard-f103-usb-dcd8e193.zip`, SD image 189296 bytes,
SHA256 dcd8e1933113abaa3a4a628f17bb70c7492f1089280b82cbdc1c4322b6ba9b96.
Includes USB application/client, exact patched sources, ELFs and companion patch.
The prior F401 installer/package is unchanged.

Important diagnosis correction: existing records below and docs/MATERIAL_HEIGHT.md
identify the working Ender's successful stock firmware as **2.0.8.26F4**.
Unless that board was subsequently replaced, this supports F401 and undermines
the suggested F103 explanation. The operator cannot currently inspect its chip.
Do not recommend trying the F103 candidate as chip identification on that board.
Current operator evidence: correct F401 installer filename on SD, expected CH340
by-id mapping to ttyUSB0 at 115200, Pi source updated to 5f52e40 with package
0.7.54, and readiness timed out after 45 seconds with no response lines. Screen
stops during its startup animation; probe self-tests then stays red. Firmware
installation success and the cause of that F401 startup failure remain unknown.
The assistant performed no hardware, Pi service, serial or webcam operation.

## Active: connected-startup correction, updater 0.2.0 (2026-09-09)

The operator authorized fixing normal connected power-up. Updater 0.2.0 keeps
its five-second automatic boot deadline despite ordinary traffic, INFO/M115,
partial/oversized lines and UART errors. Only exact HOLD or a validated BEGIN
holds maintenance; invalid/incomplete images still remain in recovery. Flash
ownership, commit-last validation and physical output initialization are unchanged.
Replacing updater 0.1.0 requires the new combined SD installer, not a USB
application upload. Earlier accepted artifacts remain intact.

## Active: natural numeric editing across desktop controls (2026-09-10)

The operator reported blocked deletion/replacement and decimal entry across
E3, including the new Z maximum field. Shared numeric controls now permit
incomplete drafts and defer valueChanged until commit. All desktop numeric
spinboxes and the stock-margin dialog use this behavior; explicit measurement
units and canonical speed semantics remain. Unrounded final values must pass
existing bounds before precision rounding. Invalid drafts restore the prior
value without publishing a clamped replacement. Z maximum live polling preserves
pending text and Apply validates the draft; a new controller session discards
old edits. Browser scalar submission rejects empty/non-finite input.

Verification: 168 focused Windows offscreen Qt/unit/browser checks and 10
full-window action/queue checks passed, including actual keyboard, focus and
mouse events. An additional 243 desktop migration checks passed. Repository Ruff and compileall passed. Local Python is 3.14.4.
Full Windows Python 3.12 CI passed and the frozen feature EXE is selected. No live GUI, camera, serial or motion tests were run
for this change. No Pi or firmware update is required. See docs/NUMERIC_INPUT.md.

Operator context: the preceding e3-pi-z-controls-a1c79819 companion applied
successfully on the Pi, border referencing returned Z20 and the operator
reported completion of the initial small Z-jog check. Firmware capability
E3_Z_LIMIT_80_V1 remains unconfirmed on the installed compact build. The numeric
editing defect prevented the maximum-setting UI test from completing.

Toolbar mirroring, aspect lock, stock layout and template nudges commit the
focused number before acting. Save/Generate and layer changes also commit
project numeric edits and flush only the deferred layer data queue before
capturing a document snapshot; tree rebuilds remain outside native item signals.

Fast CI for 11db1bc5b980ebac6294ddca73f63c3e0dd49687 passed: Windows
Python 3.12 full desktop suite 4964 passed/25 skipped, focused POSIX suite
493 passed, Ruff, dependency and bytecode validation passed. The additional
local layer-panel/Z/job-preparation regression group passed 155 checks.
CI: https://github.com/lukelave-boop/E3/actions/runs/34547013092

Frozen E3 DEV TEST 0.7.63 was produced with packaging/build_windows.ps1
and E3_BUILD_VERSION=0.7.63 from .codex-worktrees/numeric-entry-dev at that
exact revision. Build metadata matches; all 154 packaged E3 Python modules
were traced to the isolated checkout and the bundled-library guard passed.
EXE SHA-256: 2dea29b1d66a3540e01cfc76df1ea91545b7f53b89b7d4c17297c5e264b6f6e2.
The permanent current-feature.json was selected with the validated helper and
read back successfully. A mock-status Z panel was rendered offscreen and
visually inspected with a pending40 draft and active80 maximum. This is not
operator or hardware verification. The ordinary E3 launcher is unchanged.

## Active: desktop Ender Z controls and saved maximum (2026-09-10)

The Machine tab now provides independent Ender Z-/Z+ controls, steps 0.1/1/5 mm,
and an adjacent controller-reported Z height. Explicit asynchronous readbacks
run while connected and idle; stale/unknown positions do not authorize motion.
STOP, controller session changes and foreground operations invalidate or suppress
old requests. A visible stowed-probe/path-clear checkbox gates one-click jogging.
No automatic homing or raw primary-controller Z commands were added.

The active maximum is shown beside an editable 20..80 mm setting. The Pi owns
fresh read/compute/jog under the existing shared controller lock, validates
absolute and relative targets, and saves its ceiling atomically in a schema-1
configuration-adjacent sidecar bound to the Ender port. It refuses invalid saved
limits instead of silently restoring Z80. The configured ceiling also bounds
normal service probing clearance and initial native lifts; G39's fixed range
is unchanged. Remote desktop requires pi-mainboard-z-v1, and reports whether
firmware advertises E3_Z_LIMIT_80_V1. The separate 934ef4b3 firmware kit
provides the fixed Z80 ceiling; connection status reports whether it is present.

Verification: 210 focused Windows/offscreen desktop checks passed, including
real worker/timer responsiveness, Machine Setup serialization, STOP and session
cancellation; 102 backend/RPC/node/installer checks passed, including disk-stall
STOP handling and persistent limits; 74 app/firmware-package/installer checks
passed. Repository Ruff and compileall passed. The Pi companion
`e3-pi-z-controls-a1c79819` applied successfully to a disposable reconstruction
of the operator's known Pi source, which then imported successfully. A rendered
400 px Machine panel was visually inspected with mock status. Local Python is
3.14.4; Windows Python 3.12 full-suite and focused POSIX checks run in Fast CI.

Fast CI for 4b209f0164f0d6522dbd4e321897c83e358ef7b6 passed: Windows
Python 3.12 full desktop suite 4861 passed/25 skipped; focused POSIX suite 493
passed; Ruff, dependency and bytecode checks passed. Mainboard SD and compact
F401 firmware workflows also passed for that revision.

Frozen Windows feature 0.7.61 was produced with packaging/build_windows.ps1
from isolated checkout .codex-worktrees/z-controls-dev at that exact revision.
The bundled-library guard passed; build metadata was stamped with the documented
E3_BUILD_VERSION override after the sanitized build PATH lacked Git. The direct
feature EXE is dist/E3/E3.exe within that checkout; SHA-256
fe29fdb0a979628a27f459bf330ac051158b40723a7d53f8ae3001751ea5805f.
The permanent E3 DEV TEST current-feature.json was updated with the validated
packaging helper and read back successfully. This handoff selects the isolated
EXE. No ordinary installer was retained or installed.

No live GUI, camera, serial, motion, real Pi installation or firmware upload
was performed. The Pi companion and new desktop workflow require operator
verification. The normal launcher was not modified. See docs/MAINBOARD_Z_CONTROLS.md.

## Operator-selected Z80 ceiling candidate (2026-09-10)

At the last verified Z20 clearance, the operator measured about 75 mm additional
upward travel to collision and requested a ceiling 60 mm above that position.
The selected absolute border-frame limit is therefore Z80, about 15 mm below
the reported collision point. No powered end-of-travel test was performed.

The compact F401 profile now sets Z_MAX_POS=80 for its S1 selections and calls
native kill before Planner::buffer_segment queues a nonfinite or above-80
machine-space Z target. This planner check is independent of M211. Ordinary
homed soft-endstop handling can clamp G0/G1 to Z80; the existing E3 manual
controls reject targets above 80 before transport. Valid border homing remains
necessary: a coordinate bound cannot determine unknown physical position.
M115 adds Cap:E3_Z_LIMIT_80_V1:1; packaging requires it. Installed 08beaf0d does
not contain this guard. G39 remains -2..10.5 mm with a Z20 start; 30 mm probing
has not been enabled by this change.

Prepared kit: dist/e3-mainboard-f401-usb-934ef4b3.zip; application.e3fw is an
application-only USB update for the existing 0401C013 retained updater. Combined
SD image is 147404 bytes, SHA256
934ef4b3133a4e149468773e50a847cbd33ef1cfd4731365a476669241aecde0.
The source archive and manifest capture the exact working firmware sources.
No firmware was uploaded, no serial port opened and no Pi files were changed.
The already working Pi startup/probe/cooling patches should be retained; use
the kit's later application-only update instructions, not Pi-support reinstall.

Verification: local pinned Windows firmware build passed (6740 bytes static
RAM); patch preparation and hashes passed on a fresh pinned local clone.
Compiled planner passed 18 cases including 80 acceptance, just-over-80/95/270
and nonfinite rejection with ordinary soft endstops disabled; rejected targets
queued no block and invoked a mocked kill boundary. Separately, compiled kill
cleared both fan GPIO/PWM states. Compiled M115/HAL passed, including the new
capability, and native G39/probe tests passed all three probing configurations.
Focused Windows host/preparation/package/probe-fix tests passed (77 before the
added package capability case; all 25 package tests passed afterward). Ruff
and compileall passed for touched Python. These are simulated I/O/software
checks, not physical limit or motion qualification. Installation, new-identity
readback and ordinary in-range operator motion verification remain pending.

## Operator result: 5 mm step repeatability (2026-09-10)

Three successive operator measurements of the same 5.000 mm step at primary
XY (75,143) reported 4.641, 4.641, and 4.643 mm thickness: a 0.002 mm reported
range. Errors were -0.359, -0.359, and -0.357 mm, within the operator's accepted
+/-0.6 mm criterion. This records short-run repeatability at one location,
not 0.002 mm absolute accuracy. Both new transcripts ended with completed
M400 and M114 Z20.00 (8000 steps), ok=true, READY_MOTION. No calibration or
motion/probe limits were changed. The earlier 3.000 -> 2.670 mm and
7.010 -> 6.586 mm step readings also met the accepted criterion. These are
surfaces on one stepped artifact. The 30 mm reference remains untested and
requires appropriate firmware probing bounds and clearance before use.

Configuration: compact F401 package 08beaf0d, Marlin 2.0.8.24F4 built
Sep 10 2026 10:08:40, MCU:423 FLASH_KIB:256; Pi 0.7.54 revision efaba88c,
boot b9cfcc45-83dc-45cc-ba3d-afb224d52037, primary session generation 8.
Border contact -0.001 mm at primary XY (15,195), support height -1.5 mm,
clearance Z20. Latest G39 contacts were 3.140 and 3.142 mm. Operator request
IDs: b1003191-d9da-4ebc-9d37-9e900a7d11c6 and
a361096b-eb49-4729-9c9c-57c731d1e9e9. Only Z, probe and fans belong to the
Ender; physical XY and laser belong to the separate primary controller.

## Operator result: stepped height checks within accepted tolerance (2026-09-10)

The operator accepts +/-0.6 mm for material-height qualification. This is an
acceptance criterion, not a change to motion bounds or firmware probe safeguards.
One caliper-measured stepped artifact produced these physical results:

| Reference thickness (mm) | Reported thickness (mm) | Error (mm) |
| --- | --- | --- |
| 3.000 | 2.670 | -0.330 |
| 5.000 | 4.641 | -0.359 |
| 7.010 | 6.586 | -0.424 |

All three individual readings meet that criterion. No steps/mm or offset change
was applied. These readings do not establish repeatability or full-range accuracy.
The 30 mm reference remains untested; the current Z20 clearance and bounded G39
measurement routine must be addressed before attempting that height.

Recorded configuration: installed compact F401 package 08beaf0d, Marlin
2.0.8.24F4 (Sep 10 2026 10:08:40), MCU:423 FLASH_KIB:256; Pi 0.7.54 revision
efaba88c, boot b9cfcc45-83dc-45cc-ba3d-afb224d52037, primary session generation 8.
Border contact was -0.001 mm at primary XY (15,195), with configured support
height -1.5 mm and final clearance Z20. The latest 5 mm step at primary XY
(75,143) returned G39 contact Z3.140, calculated surface height 3.141 mm,
and thickness 4.641 mm. Its transcript confirms M400 completion and final
M114 Z20.00 (8000 steps), with READY_MOTION. Request ID:
1a12b7a5-72b1-4a70-be73-36c0061a6beb. Ender XY coordinates are not the physical
primary-controller XY position; only Z, probe, and fans are connected to Ender.

## Active: Pi automatic FAN1 CPU cooling (2026-09-10)

Added opt-in E3_CPU_COOLING=1: full FAN1 at 45 C, off at 40 C, five-second
polling and missing-sensor full-cooling demand. MachineService retains the
shared Ender owner, exact capability and readback checks, no independent port,
no motion/laser/FAN2 command. It supports primary jobs, defers during probing,
and latches paused after STOP/error until explicit controller reinitialization.
Manual FAN1 ON is rejected while automatic; manual OFF pauses it. A Pi-only
source-checked/backed-up kit is dist/e3-pi-cooling-79cbe077. Existing probe
endpoint/startup patches are not replaced. See docs/PI_CPU_COOLING.md for
installation, thermal behavior and next Z scale/offset/position checks.

125 focused Windows tests passed; affected Ruff and compileall passed. Exact
previous Pi LF node/service sources were patched and backed up in a temporary
local project. Linux sensor/service tests use mocked inputs; automatic thermal
switching has not yet been physically tested. Existing manual FAN1/FAN2 and
probe/Z operator results do not qualify automatic cooling. The earlier service
shutdown timeout remains unresolved. No assistant hardware action occurred.

## Operator result: three material measurements at one position (2026-09-10)

The roughly 7 mm piece returned thicknesses 6.984, 6.983 and 6.984 mm at
primary XY [35,175], using border contact -0.001 mm at [15,195] and configured
support offset -1.5 mm. Mean 6.9837 mm; reported full range 0.001 mm. Repeat
G39 contacts were 5.482 and 5.483 mm; both returned ok:true, READY_MOTION and
final M114 Z20/8000 steps. Same boot ba2d5e2c-4e2e-46bf-ad88-c0b75a4b85a3,
session generation 1, Pi 0.7.54 revision 578fb7f2 with endpoint fix 393a2d2c,
compact firmware 08beaf0d / Marlin 2.0.8.24F4 Sep 10 2026 10:08:40,
MCU:423 FLASH_KIB:256. Repeat request IDs 7cd3e331-f90d-49f3-99e8-e7a51d3d463b
and 633bcb9b-7161-4fa3-80a2-3a2044ccb779. The first cycle's fast/slow touches
and clearance were explicitly observed by the operator; repeat transcripts
confirm controller completion. This is three reported results at one position
in one session, not micron-level physical accuracy or broad repeatability
qualification. No calibrated piece thickness or support offset measurement
was supplied. Firmware reports contact to 0.001 mm; extra floating-point digits
in JSON are not additional measurement precision. Earlier single-sample
statements below are historical. Automatic cooling, USB update qualification,
reference-flow cleanup and the shutdown timeout remain outstanding.

## Operator result: approximately 7 mm material measured successfully (2026-09-10)

Installed compact F401 kit 08beaf0d (Marlin 2.0.8.24F4 Sep 10 2026 10:08:40,
MCU:423 FLASH_KIB:256) with Pi endpoint fix 393a2d2c, service 0.7.54 revision
578fb7f2, boot ba2d5e2c-4e2e-46bf-ad88-c0b75a4b85a3/session generation 1.
Reference-border at primary XY [15,195] succeeded; subsequent G39 border check
returned -0.001 mm and final Z20. After primary jog to [35,175], operator
measure-height returned ok:true and READY_MOTION, G39 E3MH:1 Z:5.483.
Relative to the measured border, surface height was 5.484 mm. Applying the
configured border-to-honeycomb offset of 1.5 mm gave thickness 6.984 mm.
Request ID a5a97b0a-8a97-441a-919a-7956935ddeda. Transcript confirms known Z,
expected probe input, post-probe Z10 and completed final Z20 lift. Operator
physically confirmed both fast/slow touches and return to clearance.

This physically verifies one successful custom material cycle on the roughly
7 mm piece previously rejected by stock firmware. Nominal difference from
7 mm is 0.016 mm; the piece's true thickness and support offset were not
independently calibrated by this result. sample_count=1, spread=null: no
repeatability claim or general measurement accuracy claim is established.
Prior operator tests also verified both fans (FAN1 Pi cooler, FAN2 air assist),
probe pin deploy/stow, native homing and manual Z21/back-to-Z20. Automatic
CPU cooling, installed-board USB uploads, broader range/accuracy and the
shutdown timeout remain unqualified. The separate border-check command is
still required by the current reference workflow; combining it with
reference-border is a recorded workflow improvement, not implemented here.
Earlier pending seven-millimetre test statements below are historical.

## Operator result: manual Z21 and return to Z20 passed (2026-09-10)

Following successful compact native homing and final Z20 clearance, the
operator ran typed mainboard_control z 21 --confirm and z 20 --confirm through
Pi host 192.168.5.18. They confirmed the requested up/down movements and
successful commands. Current setup: compact firmware 08beaf0d (Marlin
2.0.8.24F4 Sep 10 2026 10:08:40, MCU:423 FLASH_KIB:256), Pi 0.7.54 revision
578fb7f2 with z_probe endpoint patch 393a2d2c. This physically qualifies this
small manual Z move pair, not independently calibrated travel accuracy.
FAN1 Pi cooler, FAN2 air assist, pin deploy/stow and one full native Z cycle
also have operator observations. Material reference/measurement is next;
automatic cooling, physical USB uploads and shutdown-timeout repair remain
unverified. Native-cycle and manual Z do not establish a material reference.
Older pending manual-Z statements below are historical.

## Operator result: corrected native Z cycle physically passed (2026-09-10)

Installed compact firmware 08beaf0d, Marlin 2.0.8.24F4 (Sep 10 2026 10:08:40),
reports MCU:423 FLASH_KIB:256. Operator installed Pi z_probe.py patch LF SHA
393a2d2c5e791754fed2a14fd706548df4b57bb96cc7fc46ba71d31101c96ece with
original backup z_probe.py.e3-backup-dvwzyq_7.py. After board power cycle,
service restart and primary Home/Park, native-cycle returned ok:true and
READY_MOTION. Service 0.7.54 revision 578fb7f2, boot ID
ba2d5e2c-4e2e-46bf-ad88-c0b75a4b85a3, controller session generation 1.
Transcript: initial relative Z5 lift read back Z5/2000 steps; G28 Z R0
finished Z0 with known Z true and z_min TRIGGERED; final G1 Z20 F300,
M400 and M114 finished Z20/8000 steps. Operator confirmed the physical
sequence behaved as expected. This verifies one complete native homing and
final clearance sequence on the installed mechanics with the corrected host.
The previous failure was the stock Z5 endpoint assumption; compact V1 uses Z0.

Previously observed: FAN1 Pi cooler and FAN2 air-assist each switched on/off,
and probe pin deployed/stowed. Primary controller owns XY and laser; Ender
has no XY stepper connections. Manual Z21/back-to-Z20, material reference/
measurement accuracy, automatic CPU-temperature cooling and installed-board
USB uploads remain pending. reference_ready:false is expected for this
native-cycle test; it does not establish a material-measurement reference.
Service shutdown earlier timed out and was killed by systemd; the endpoint
patch does not establish that shutdown behavior is fixed. Older pending
physical-cycle statements below describe earlier stages.

## Compact Z homing endpoint fix and operator results (2026-09-10)

Installed compact kit 08beaf0d identifies MCU:423 FLASH_KIB:256 and custom
mainboard/material/USB-update capabilities. Pi service 0.7.54 revision 8c43e335
successfully connects. Operator physically verified FAN1 = Pi cooler and
FAN2 = air assist, each at 100 percent/off, and probe pin deploy/stow. The
separate primary controller owns XY/laser; no XY steppers connect to Ender.

Operator native_test at 04:57:57 local returned initial lift Z5, acknowledged
G28 Z R0 ending at Z0, then M119 z_min TRIGGERED and known Z true. The Pi
expected Z5 and stopped/disconnected before sending its final Z20 lift. This
matches compact Configuration.h Z_AFTER_HOMING=0. It is not a failed contact
in this transcript. Operator observed fast/slow touches and ending near the
surface; neither clearance nor measurement accuracy was accepted.

The Pi now selects endpoint Z0 only for exact E3_COMPACT_F401_V1:1; absent
compact capability retains legacy Z5. Unknown/duplicate compact contracts
reject before movement. Known-axis, probe-input, endpoint tolerance, final
lift verification and stop paths remain required. Error details now include
actual Z/input and whether final lift was withheld. No firmware bytes changed.
The Pi-only kit dist/e3-compact-probe-fix-393a2d2c uses the existing tested
installer engine with pinned old/new z_probe.py hashes, service-inactive gate,
atomic replacement, original backup and line-ending preservation. Unknown
local edits reject. scripts/package_compact_probe_fix.py reproduces the kit.
Verification: 172 focused Windows tests passed, one symlink privilege skip;
affected Ruff and compileall passed. The exact prior operator source was
patched and backed up in a temporary local project. Pi installation and
Physical retry with this patch remains pending; no Pi hardware was operated
by the assistant. Previous pending identity/fan/pin statements are historical.

## Operator result: compact firmware fans and probe pin verified (2026-09-10)

Installed candidate 08beaf0d identifies as custom Marlin 2.0.8.24F4
(Sep 10 2026 10:08:40), MCU:423 FLASH_KIB:256. Normal Pi MachineService
0.7.54 revision 8c43e335 status succeeded. The operator physically verified
FAN1 (Pi cooler) and FAN2 (air assist) each starting at 100 percent and stopping
at zero through typed mainboard controls. Probe inspect succeeded in the same
service session, reporting z_min TRIGGERED and unknown axis references.
The operator then confirmed physical pin extension and retraction following
typed probe_diagnostic deploy/stow with clearance confirmation. This qualifies
pin actuation only, not contact sensing or stopping Z motion. Z remains
unhomed; configuration readback, Z mechanics, native probing/material accuracy,
automatic temperature-based cooling and installed-board USB uploads remain
pending. Earlier pending boot/service/output observations below are historical.

## Operator physical result: both fan outputs verified (2026-09-10)

The installed compact F401 candidate 08beaf0d reports Marlin 2.0.8.24F4
(Sep 10 2026 10:08:40), MCU:423 FLASH_KIB:256 and custom mainboard,
material-height, compact/USB-updater and emergency-parser capabilities.
Normal Pi MachineService status succeeded at version 0.7.54 revision 8c43e335,
reporting FAN1:0 FAN2:0 Z_KNOWN:0. Through typed mainboard_control commands
at host 192.168.5.18, the operator separately requested fan1 100 --confirm,
fan1 0, fan2 100 --confirm and fan2 0. They physically confirmed FAN1 starts
and stops the Pi cooler fan, and FAN2 starts and stops the air-assist fan.
These attached-load mappings and individual full-on/off operations are now
physically verified. Intermediate PWM, simultaneous independence, automatic
CPU-temperature control, probe/Z mechanics and installed-board USB application
uploads remain pending. Earlier identity/service/fan pending statements below
are historical. No hardware operation was performed by the assistant.

## Operator physical result: FAN1 is the Pi cooler (2026-09-10)

With installed compact F401 candidate 08beaf0d (Marlin 2.0.8.24F4,
Sep 10 2026 10:08:40; MCU:423 FLASH_KIB:256), the Pi MachineService
0.7.54 revision 8c43e335 successfully returned custom M115 identity and
M123 FAN1:0 FAN2:0 Z_KNOWN:0. The operator then ran typed mainboard_control
fan1 100 --confirm and fan1 0 through host 192.168.5.18. They physically
observed the Pi cooler fan start and stop. FAN1's attached load and full-on/off
operation are now verified for this setup. Intermediate PWM, temperature-based
control, FAN2, probe/Z mechanics and installed-board USB uploads remain
unverified. Earlier pending identity/service statements below are historical.

## Operator result: compact firmware connected through E3 (2026-09-10)

The operator's installed-board diagnostic at 10:40:27 UTC returned custom
Marlin 2.0.8.24F4 (Sep 10 2026 10:08:40), compact/mainboard/material-height/
USB-updater capabilities and emergency parser, with MCU:423 FLASH_KIB:256.
This establishes the old 512 KiB-only installer was incompatible with this
reported device. The successful --resync capture does not prove the cause of
the preceding empty-command reply.

After service restart and E3 connection, the operator's Windows typed mainboard
status request succeeded through the Pi MachineService: ok:true,
READY_HOME_REQUIRED, service version 0.7.54 revision 8c43e335, boot ID
961fd9d7-1f9c-4bd9-b26e-34d4d9072ba0, session generation 1. Firmware identity
matched the compact 08beaf0d candidate. M123 twice returned
E3MB:1 FAN1:0 FAN2:0 Z_KNOWN:0 with ok; M114 returned Z:0.00 with ok.
This physically verifies one normal service connection and typed status
exchange. Fan values are commanded PWM, not physical feedback; reported Z
is not a homed reference. Actual fan/probe/Z behavior, repeatable cold start,
and USB application upload remain pending. Service integration is no longer
pending for this observed session. Earlier state entries below are historical.

## Operator result: compact firmware identity verified (2026-09-10)

At 10:40:27 UTC, the operator ran the standalone diagnostic with --resync,
e3-hardware-node.service stopped, and CH340 /dev/ttyUSB0 at 115200 on the
installed Ender. M115 returned 952 bytes, a complete custom identity and ok:
Marlin 2.0.8.24F4 (Sep 10 2026 10:08:40), E3_MAINBOARD_V1,
E3_MATERIAL_HEIGHT_V1, E3_USB_UPDATER_F401_V1, E3_COMPACT_F401_V1 and
EMERGENCY_PARSER all enabled. E3HW reports MCU:423 (hex ID) FLASH_KIB:256.
The operator-selected package is 08beaf0d. Report: /tmp/e3-startup-dr2n31xx.json.
This physically verifies custom application boot and one Pi USB identity
exchange. The reported capacity establishes incompatibility with the earlier
512 KiB-only installer guard/layout; it does not establish every earlier
failure's cause. Previous unknown-capacity and unconfirmed-identity entries
below describe earlier stages.

The passive and line_sync phases both returned zero bytes. Success with
--resync does not establish why the previous empty-command reply occurred,
nor whether line resynchronization was necessary. No firmware bytes changed.
Normal E3 connection, cold-start repeatability, actual USB application upload,
and attached fan/probe/Z behavior remain unverified on this installed board.
The updater capability advertises support, not a completed upload test.
Next operator check is service restart, E3 connection and typed mainboard
status without homing or motion. The service was left stopped by this capture.

## Operator result: compact candidate answers but identity fails (2026-09-10)

For kit 08beaf0d, the operator copied the complete package to the Pi and applied
the support installer. It reported a successful change from readiness source
SHA dd2ba0f981681e6be1479e061746418922b417ef06712c82fef24e4c230890a9
to b052d29029c2d393014cd252ac70de56b01178ee8249a1f9002b5a0ddcfec0d2,
with an original-file backup. The hardware service was stopped.

At 10:32:15 UTC, the diagnostic opened CH340 /dev/ttyUSB0, 115200 8N1,
location 1-1.2. The 35-second passive window was silent. Its M115 query received
28 bytes: `echo:Unknown command: ""` followed by `ok`. Role remained
unidentified_bytes. This records a responsive Marlin-style command path,
not successful custom identity, MCU capacity, or attached-hardware acceptance.
The diagnostic source sends literal M115 plus LF. Investigation now covers the
compiled receive/queue/parser path; no replacement image or hardware action
has been performed in response to this result. Keep normal operation pending
identity acceptance. Earlier stock recovery remains the known baseline.

Offline follow-up executes the exact CI ELF's serial-line ingestion (with fake
HardwareSerial read/available), queue, parser and dispatch: M115 plus LF and
LF-prefixed M115 both return custom capabilities; NUL-prefixed M115 returns the
same 28-byte empty-command reply. UART ISR/physical receive bytes are not tested
by this reproduction, so a NUL on the real link remains only a hypothesis.
Standalone diagnostic --resync adds one LF and a separately preserved reply
phase before M115. Its 27 focused Windows tests, affected Ruff and compileall
pass. No firmware/kit bytes were modified; operator follow-up is pending.

## Active: compact F401 installer with initial USB updates (2026-09-10)

The restored working machine now boots stock 2.0.8.26F4 and responds to Pi M115
at 115200 (operator report 09:27:25 UTC below). The installed chip capacity is
still unknown. A separate compact candidate corrects two demonstrated old-build
limitations: the previous 214,620-byte installer crossed the 256 KiB boundary,
and its 512 KiB-only guard could become silently unresponsive on a mismatch;
the original host also lacked native Marlin-to-updater entry. These findings
are not proof of which limitation caused the installed machine's failure.

The new [compact kit](firmware/marlin_mainboard_compact/README.md) is
`dist/e3-mainboard-f401-usb-08beaf0d.zip`; its SD image is 147,188 bytes,
SHA256 `08beaf0d9ae2758dc6382f3de77ad5ecfdef49d6622b48bd44b27c08e0c53d2e`.
The 81,140-byte application uses 6,740 bytes of static RAM. It accepts only the
F401 ID/capacity pairs 0x423/256 KiB and 0x433/512 KiB, uses 64 KiB RAM and a
fixed 256 KiB flash layout, and leaves the first 64 KiB factory loader outside
all installer/update writes. Updater 0.3.0 occupies sector 4; application/header
occupy sector 5 at 0x08020000, vectors at 0x08020200, ending 0x08033EF4. Native
M115 reports actual MCU ID and flash size. Mismatch diagnostics remain queryable.

This headless profile retains FAN1/FAN2, native CR Touch/Z/G39, emergency parsing
and idle-only M997 USB maintenance entry. It removes stock touchscreen/menu,
SD job reading/resume, heaters, extrusion, filament handling and arcs. A splash
screen is therefore not evidence of failed startup; USB capabilities establish
application identity. EXTRUDERS=0 planner/readback assumptions were corrected.
EEPROM schema E31 rejects stock settings and loads defaults without automatic
settings writes. Physical direction, current settings, probe behavior and offsets
require attached-mechanism qualification before use.

The first SD installation includes the USB updater. The target-specific host
validates image/identity, enters M997 explicitly, holds and rechecks the updater,
then verifies and commits without automatic boot. Ordinary serial traffic does
not prevent its five-second auto-boot. The Pi companion installer accepts only
known startup-reader hashes, backs up and atomically changes that one module
while the service is inactive. No runtime configuration or dependency changes.
The kit includes exact firmware source, ELFs, manifest and operator-proven stock
recovery. Existing F401 BENCH/full-size and F103 artifacts remain separate.

Offline verification includes compiled updater recovery, 58 platform cases for
both silicon pairs/flash bounds, 457 compiled mismatch-diagnostic checks, three
native G39 configurations, compiled output-off/M115 checks, 64 M997 admission
cases and two actual Cortex-M4 stack-mode handoffs. Nine actual-ELF planner
cases exercise XYZ/E-ignored/cleaning/acceleration paths with simulated edges
and memory canaries; the physical stepper ISR is not exercised. Focused Windows
Python tests: 251 passed, one symlink-privilege skip. Repository Ruff and
compileall passed. A fresh source clone
reproduces the pinned patched files. Eleven real-Git preparation cases cover
LF/CRLF patch transport and source preservation; the CI-style Windows checkout
now prepares the same reviewed source. The dedicated CI workflow adds Windows
firmware rebuilding and Linux startup/support tests.

The selected operator kit is the exact artifact from passing Windows/Pi
[compact firmware CI](https://github.com/lukelave-boop/E3/actions/runs/34464261129),
source revision d1fdd23735965a3d4d53675ce8e7dcb4ddcdbf50: Windows clean build,
compiled native audits and 463 host/package tests passed; Linux startup/support
122 tests passed. Downloaded archive entries, source hashes, application image,
SD placement and stock recovery checksums were independently verified. The
locally built 505a4551 kit remains a development artifact; use 08beaf0d for the
operator test. No code was merged into main while physical acceptance is pending.

[Fast Development CI](https://github.com/lukelave-boop/E3/actions/runs/34464261305)
also passed at d1fdd23: Windows Python 3.12 desktop suite 4,677 passed / 25
platform skips; POSIX serial/session recovery 373 passed; Ruff and dependency/
bytecode checks passed. These are automated tests, not interactive GUI, camera,
controller or laser validation. The earlier clean-Windows patch and optional
ELF-import CI failures were corrected and covered by focused regression tests.

Implemented and tested offline, not physically accepted: this exact installer,
normal cold start with USB/webcam attached, USB application updates on the working
board, real fan/Z/probe behavior and measurement accuracy. Historical spare
BENCH recovery does not qualify this native application. No assistant hardware
operation was performed; the operator's Pi service remains stopped after the
stock diagnostic. Prior entries below record earlier stages.

The Pi's existing Creality owner now performs a bounded read-only M115 readiness
handshake before its acknowledged fan-OFF exchange: up to 15 queries within
45 seconds, plus existing settle/synchronization bounds. Marlin identity and
OK are required; stale input is synchronized before OFF. Unknown firmware,
persistent updater, silence and transport faults fail closed. No runtime command,
reset, BOOT, HOLD, flash, probe or motion is replayed by this handshake. This is
startup readiness, not repair of a missing/faulted USB link or automatic job
resumption. The prior zero-response fault remains causally unconfirmed.

Local Windows verification: 479 focused Python tests pass, repository Ruff and
compileall pass, compiled Cortex-M4 core startup/recovery tests pass, production
flash-wrapper tests pass 27 cases, and bench application MMIO tests pass 23.
Native probing tests pass all three configurations; the mainboard build and
startup/kill audits pass. The application.e3fw is byte-identical to the previous
7f45686b package; only the updater changes in the combined firmware image.

Prepared SD package: dist/e3-mainboard-v1-6991d999, installer
SD_CARD/STM32F4_UPDATE/e3main_6991d999.bin, 214620 bytes, SHA-256
6991d999ed14fb82d43087bdca78b08a58d2b5f013b111c108fe8b0fb8e2f2f4.
Updater padded-region SHA-256:
5229f49d7477c62979ea51b0b3c6d8b38e23d7f14dd2ab1192620c0836278254.
STARTUP.md defines operator connected-power-up and recovery acceptance;
SOURCE_REVISION.txt pins the companion Pi source. No hardware, serial, service,
webcam or Pi operation was performed. Physical acceptance remains pending.

CI passed on implementation 5f52e403487ad286ff8de06df8840b7847fa5a38:
- Mainboard SD Firmware: https://github.com/lukelave-boop/E3/actions/runs/34351697836
  rebuilt/audited firmware, passed 277 Windows host/package tests and 51 Linux
  startup/owner tests, plus compiled updater/platform/native probing checks.
- Fast Development CI: https://github.com/lukelave-boop/E3/actions/runs/34351697711
  passed the full Windows Python 3.12 desktop suite (4491 passed, 25 skipped),
  POSIX serial/recovery tests, dependency/bytecode validation and repository Ruff.

The final local package's SOURCE_REVISION.txt and HOST_SOURCE build information
both pin 5f52e40; all packaged file hashes match its manifest. CI generated
05408fd0e4c30f8de2932fba7a4aa00a7c61c0a20f019c7915231a06acfc67a8
(214516 bytes): its Marlin embeds different absolute compiler paths and build
date/time strings. The updater checksum is identical. The downloaded CI ELF
also passed startup/layout/kill audits locally. The selected operator package
remains 6991d999 to retain the previous application's exact bytes. This is an
experimental physical-test handoff, not a main merge or production qualification.
Existing uncommitted USB-capture investigation notes are preserved separately.

## Active: SD-installable FAN1/FAN2, probe and Z mainboard firmware

The user requested a complete mainboard SD file ready for physical validation.
`firmware/marlin_mainboard/` now supplies it on `codex/marlin-material-height`,
preserving the earlier material patch, auxiliary updater, BENCH builds and all
recovery artifacts. No working-machine, Pi, webcam or service operation was
performed. No new Windows EXE was built or selected.

Final-product startup requirement, explicitly confirmed by the operator on
2026-09-09: Ender USB and the webcam must remain connected during ordinary
power-up. Manual unplugging, timed reconnection and hardware-service restarts
are diagnostic workarounds, not acceptable product operation. The retained
0.1.0 updater currently cancels automatic application boot on any received byte
during its five-second window, including ordinary host traffic. This is a
confirmed integration weakness, not yet the proven cause of this board's
zero-response fault. Production integration must separate deliberate update
entry from normal traffic and establish/recover controller readiness without
operator cable timing, while preserving recovery, output-off behavior, shared
serial ownership and the webcam. The proposed 30-second isolated boot is only
a diagnostic margin for updater plus native Marlin initialization.

The operator clarified that the Ender will never be physically connected to
Windows, including for this investigation. The prepared Windows USB identity
diagnostic is not the selected next step and has not been run. All controller
diagnostics remain Pi-local; Windows may be the network client. The next test
uses the existing Pi usbmon metadata helper, started before the operator's
service restart, to capture the failing startup M106 S0 exchange. The Ender and
webcam stay connected to the Pi. See docs/ENDER_USB_CAPTURE.md for the concrete
two-terminal procedure. The helper does not open serial or command hardware;
the operator separately initiates the service restart, which briefly restarts
the camera service. No additional firmware or Pi runtime change is required
for that test, and no hardware-service action was performed by the assistant.

The operator completed the Pi-local capture on 2026-09-09, 12:20:20-12:22:20
UTC, and copied /tmp/e3-ender-usb-8dk_yahg into local ignored dist/. Analysis
of all 80 metadata records found four successful eight-byte bulk OUT transfers
and zero successful bulk IN bytes. All eight received bytes were four two-byte
control responses from the CH340. The twelve negative completions were -2
(ENOENT/cancelled requests): eight bulk IN and four interrupt IN, grouped about
1.013-1.014 seconds after each successful OUT transfer, consistent with the
deployed one-second ACK timeout and port-close cleanup. There were no -32
endpoint-stall completions in this capture. Dropped monitor events were zero;
two headers remained queued at the end. The adapter was active with USB power
control "on". Successful USB OUT completion does not prove MCU UART receipt,
correct firmware execution or USB receive-path correctness. The trace does
not reproduce the earlier endpoint-stall signature. Payloads were not captured,
so the eight-byte writes are consistent with, not independent proof of, M106 S0.
Per-transfer derived counts are saved in the ignored capture's analysis.json.
Concurrent updater/readiness implementation in the shared checkout is preserved;
this analysis makes no controller, firmware, USB or service changes.

Final package: `dist/e3-mainboard-v1-7f45686b`; install
`SD_CARD/STM32F4_UPDATE/e3main_7f45686b.bin` (214620 bytes), SHA-256
`7f45686bb003b6ecd83e628461b331b87c69aa382cfea4d1faa13f15704ac950`.
This is a complete initial SD installer at 0x08010000 for the identified
STM32F401RET6 / CR4NS200141C13 family: exact accepted updater 0.1.0 plus
Marlin at 0x08020200. It does not contain factory-loader bytes. The package
includes the official F401 2.0.8.26 stock rollback image, whose SHA is
`9a81f7564d62b2b131dcc96f0bf47725e3ee78c3b68b198bb54680f431e02710`,
corresponding firmware source, INSTALL.md and VALIDATE.md.

Real firmware support: independent FAN1/PC0 via M106 P1, FAN2/PA0 via M106 P0
(unindexed M106 stays FAN2), native probe deployment/stow, native Z homing and
movement, and the inherited bounded fast/slow G39 material cycle. FAN1's
automatic hotend ownership is disabled. M123 reports commanded fan PWM and Z
trust; M115 advertises exact E3_MAINBOARD_V1 and E3_MATERIAL_HEIGHT_V1 capabilities.
Emergency parsing is enabled. Native kill explicitly clears both PWM settings
and both fan pins; compiled Cortex-M4 execution with fake MMIO verified this.

Operator mainboard installation attempt, 2026-09-07: the user reported powering
the Ender with the supplied SD card, waiting three minutes, removing the card
and powering on again. The subsequent operator-run Inspect returned Pi build
0.7.31/a89995ba, boot e9248610-3d37-426f-baa3-07eb1b8daa96, controller session
generation 2, READY_HOME_REQUIRED and controller.rejected: "Secondary Creality
controller session failed: Serial connection closed unexpectedly". No firmware
identity was returned, so installation on the working board remains unconfirmed.
A stale connection after the power/USB cycle is a possible explanation; the
reply does not establish when the connection closed or its cause. At that point
the Pi still needed the packaged companion software update and a new
operator-established controller session. A read-only SSH log retrieval
could not authenticate; no controller commands or service operations were sent.

After the operator update/restart, mainboard status reported Pi 0.7.51/a454470b,
boot 43b74882-d6e3-4aeb-8888-9d87f15d03ba, primary session generation 1 and
READY_HOME_REQUIRED, but rejected because the shared Creality connection was
not initialized. An assistant read of cached machine.status (no controller
commands) retrieved the actual secondary fault: M106 S0 timed out, receiving
zero lines, on /dev/serial/by-id/usb-1a86_USB_Serial-if00-port0 at 115200 baud.
The secondary is configured but not ready; primary connection success does not
establish secondary readiness. The firmware identity remains unconfirmed.
Operator service/kernel logs are the next diagnostic evidence; no homing,
reflash or assistant hardware-service operation was initiated.

The operator's subsequent journal capture shows CH340 1a86:7523 on USB 1-1.2,
using dwc2, disconnected/re-enumerated at 16:22, 16:24 and 16:27-16:29. The
last attachment was ttyUSB0 at 16:29:54; no later kernel disconnect appears
through the capture at 16:36:27. Two -32 receive errors occurred immediately
before the 16:22 disconnect; they do not establish the cause or prove a new
spontaneous USB failure during these operator power/USB operations. The service
tail contains only machine.status polling from PID 69679, so it omits the
startup failure. USB enumeration alone does not confirm Marlin execution or
working serial transfers. The existing by-id configuration avoids dependence
on the observed ttyUSB0/ttyUSB1 renumbering. No webcam or dwc2 change is proposed.

On 2026-09-09 the operator reported a complete power-off and power-on of the
system. A read of cached machine.status returned a new Pi service boot ID,
34a7db96-66a7-42c2-a807-c071e6221cdf, still 0.7.51/a454470b. The primary was
disconnected; the configured secondary remained not ready with the same M106 S0
timeout and zero response lines at 115200 baud. Thus the failure recurred in a
new service boot, rather than being only the prior service's retained error.
Working-board firmware identity is still unconfirmed. The next proposed
operator test boots the Ender with USB unplugged, allows 30 seconds for startup,
then reconnects USB and restarts the Pi service before connecting in E3 and
requesting mainboard status. Startup-order involvement remains unproven. No
controller command, service restart, firmware change or webcam operation was
performed by the assistant during this check.

The operator completed that controlled startup and service restart. On Pi boot
01f08aa7-0c57-491c-85f6-2d1fcf33aa2e, mainboard status again rejected the
uninitialized secondary. An assistant cached-status read confirmed the same
M106 S0 timeout with zero received lines. The proposed boot-order workaround
did not restore communication in this test; its failure does not identify the
firmware currently running on the working board.

`scripts/inspect_ender_usb.py` and `docs/ENDER_USB_IDENTITY.md` now provide an
operator-run direct Windows identity diagnostic. It selects only one newly
attached CH340 (excluding existing adapters/spare), captures 35 seconds of
startup reception, sends M115 once and INFO only after ERR UNSUPPORTED. It
does not send reset/update/boot, motion, probe, fan or heater commands or touch
Pi/webcam services. It is a maintenance diagnostic, not a normal control path.
Sixteen Windows fake-serial tests, focused Ruff and compileall pass; no real
working-board execution has been performed by the assistant. The existing
firmware packages and Pi runtime are unchanged. Direct Windows identity is the
next operator evidence before any firmware correction or further probing.

The companion machine.mainboard RPC and mainboard_control CLI route independent
fan percentages and bounded manual Z through MachineService and the existing
shared Pi owner. Z requires trusted Z, a stowed-probe confirmation, 20–80 mm
target and <=5 mm per command. Manual Z invalidates material references. The
service retains idle/disarmed/hardware/motion/session/STOP guards and RPC replay
protection. Both fans participate in lifecycle cleanup, including idle manual
control without an enabled job Air Assist mapping. The application manual-command
allowlist and existing desktop measurement suspension are unchanged. The native
reference/measure and pin CLI operations remain available; new fan/Z controls
require this companion software revision on the Pi. No Pi update was initiated.

Spare physical evidence, 2026-09-07: positively identified BENCH 0.2.0 on
COM6/CH340 (1A86:7523, location 1-1), then uploaded the exact final application
from the SD package through the retained updater. It verified/committed and
booted with both capabilities and EMERGENCY_PARSER:1. FAN1/FAN2 command readbacks
passed independent 0/64/128/192/255 combinations. M280 deploy/stow reported servo
angles 10/90. A native 1 mm Z command reported 400 steps, then returned to Z0
and zero steps. Unhomed G39 rejected with PRECONDITION; M123 arguments rejected.
M997 returned to the updater, HOLD succeeded, and reboot returned to the same
Marlin image with unhomed rejection intact. Native automatic boot after M997
also passed after a 30-second startup interval, without HOLD or BOOT. An
earlier query at seven seconds timed out during native initialization; source
includes a ten-second display progress animation. Installation now specifies
60 seconds for the first SD boot and 30 seconds before reconnecting USB. **The spare now runs this final
mainboard firmware**, superseding the earlier BENCH-restored state below. Fans
were left commanded OFF, servo stowed, Z0. This verifies firmware command paths
on a real bare MCU; it does not measure connector voltage, attached-fan behavior,
probe movement, mechanical Z distance or contact accuracy. Full-machine SD
installation and those attached-load checks are the next operator physical
validation, using the included procedure. The webcam remains part of the system.

Verification: 200 focused existing/new host tests passed; five packaging tests
passed after correcting their synthetic vector fixture. A final 44-test new
control/RPC/package group passed, including idle STOP/disarm cleanup. All three
native probing configurations, real startup/VTOR audit, real kill GPIO audit,
repository Ruff and compileall passed. The independent final checks passed for
implementation a347eb1:
- Mainboard SD Firmware: https://github.com/lukelave-boop/E3/actions/runs/34162116137
  rebuilt the pinned firmware/updater, passed native probing/startup/fan-kill
  audits, assembled the complete SD/stock recovery package and passed 139 host tests.
- Fast Development CI: https://github.com/lukelave-boop/E3/actions/runs/34162116198
  passed 4452 Windows Python 3.12 tests (25 skipped), plus Ruff, dependencies,
  bytecode and POSIX controller-session coverage.
- Compatibility CI: https://github.com/lukelave-boop/E3/actions/runs/34162117861
  passed both Windows Python 3.10 core and Python 3.12 desktop jobs, Ruff and
  POSIX controller-session coverage.

The later installation-timing/source-metadata edits do not change the tested
SD binary or host runtime. A fresh pinned checkout reproduced the exact patched
source hashes. Final bundle checks verified every file checksum, its SD/ZIP byte
identity, official stock recovery and matching companion source; archive installs
also carry explicit build identity. The package is ready for operator SD transfer
and physical validation. Attached-load qualification remains the operator's next
step; all software/build/spare validation in this task is complete.

## Active: bounded native Marlin material-height prototype

Implemented on `codex/marlin-material-height`, starting from `eb6f1d4`, which
already includes material-height development through `d69d916`. Existing
auxiliary firmware, both recovery packages, worktrees and temporary files are
preserved. Main remains separate; this is an experimental branch, not a
production-ready machine integration. No new Windows EXE was built or selected.

`firmware/marlin_material/` pins Creality `s1_pro_plus` source at
`7fffa9270ff8fb5ee208a5b04f832e20bab19c60`. The published source identifies as
2.0.8.24F4; it is not asserted to match the working board's 2.0.8.26F4 binary.
The patch adds G39 and `Cap:E3_MATERIAL_HEIGHT_V1:1`, plus the read-only M119
axis-trust fields E3 expects. Both material touches use a separate -2 to +10.5 mm
contact interval in the native border frame. +10.5 mm corresponds to a 12 mm
sheet for this rig's recorded -1.5 mm support offset. Native fast touch, 5 mm
retract, slow touch and stow are retained; ordinary probing keeps its original
sample selection and checks. Missing contact and out-of-range touches fail.
G39 rejects before deployment unless native Z20, trusted Z, absolute millimetres,
leveling off, no Z workspace shift and sufficient complete-cycle headroom are
established. No parameter can widen the interval. It does not move XY or reset
the border datum. G39 omits G30's fixed return-to-bed-clearance move.

The host uses G39 for the border check and material only on the exact V1
capability; it rechecks the complete M115 identity each time. Stock firmware
keeps its existing G30 CLI path. Unknown/duplicate capabilities and malformed
results reject, with no fallback/retry. MachineService retains its existing
hardware/motion/confirmation/session/STOP gates and invalidates failed references.
Legacy desktop buttons remain blocked and camera-height compensation is still
not applied to tracing or jobs. The webcam and both production pipelines are
unchanged.

The firmware profile uses the identified RET6's 512 KiB flash and a conservative
64 KiB RAM region. It links at 0x08020200 after the existing updater metadata;
it never includes loader/updater bytes. A CMSIS SystemInit wrapper restores
interrupts after the updater's masked handoff. The unrelated laser feature and
automatic EEPROM initialization are disabled. ELF allocation/reset-flow checks,
Cortex-M4 execution of the actual startup wrapper with fake RCC/SCB registers,
and existing image validation pass. The final payload is 148080 bytes;
RAM allocation reported by the build is 10092 bytes. The package is
`dist/marlin-material-v1-7cdbc0e9`, application.e3fw SHA-256
`7cdbc0e9f7ae1ff862654e36766338ed09cc34bd0b88f00ec4df8c9c14fbd379`.
Its exact binary is retained independently of later documentation commits.

### Spare-board physical verification, 2026-09-07

The user explicitly superseded the earlier assistant-no-hardware restriction
for the plugged-in spare only and requested autonomous validation. The Pi,
working machine, webcam and their services were not operated or changed.
Windows enumerated one CH340 on COM6 (VID:PID 1A86:7523, location 1-1); the
existing client positively identified BENCH 0.2.0 before any upload. The board
is the previously identified CR4NS200141C13 / STM32F401RET6 bare spare. USB and
COM6/115200 8N1 were used; its supply voltage was not independently measured.

The assistant uploaded the final 7cdbc0e9 application through the retained
0.1.0 updater, received its verified-and-committed response, requested boot,
and obtained Marlin 2.0.8.24F4 with exactly `Cap:E3_MATERIAL_HEIGHT_V1:1`.
M119 reported all three axis-trust flags false. M114 reported
X -9.00, Y -6.00, Z 0.00, counts -720/-480/0. G39 returned
`Error:E3MH:1 PRECONDITION` and `ok`; the subsequent M114 was identical.
No G28, axis move, pin deployment, or positive-output command was sent.
The matching compiled branch rejects before deployment; unchanged coordinates
are not an electrical measurement of output pins. Firmware startup may perform
its native initialization; no attached probe/motor behavior was observed.

M115 identity was checked again before explicit M997. That reset successfully
returned to the retained updater, where HOLD was acknowledged. The exact
accepted BENCH 0.2.0 `f96d3a21` image was then uploaded, verified/committed,
booted and identified as BENCH. **The spare is back on BENCH 0.2.0.** Both the
0.1.0 and 0.2.0 recovery packages remain intact. This verifies normal Marlin
startup, bidirectional communications, unhomed G39 rejection and this maintenance
return/restore cycle. It does not verify cold boot, stock-loader byte identity,
power interruption, physical touch accuracy, fan voltage, or motor/probe motion.
Local raw transcripts remain under ignored `build/`, not in Git.

### Software verification

The real patched G39, material wrapper and run_z_probe functions pass compiled
Cortex-M4 execution with fake I/O for TOTAL_PROBING=2, TOTAL_PROBING=3, and the
published three-sample/one-extra configuration. Tests cover both touches,
missing contact, exact range edges, offset conversion, headroom, stow failure,
and unchanged ordinary probing. The actual final startup wrapper passes its
masked-interrupt/VTOR audit. All 187 focused Windows host/core/service/RPC/CLI
and secondary-owner tests passed; repository Ruff, compileall and diff checks
passed. A fresh isolated checkout reproduced every patched-source SHA-256.
The disconnect regression now waits for service cleanup after serial close and
covers both G30 and G39; the prior immediate assertion raced that cleanup.
Implementation commit 163f362 passed dedicated Windows Python 3.12 Marlin CI:
https://github.com/lukelave-boop/E3/actions/runs/34158944410 . It rebuilt the
pinned firmware, passed all three compiled probing configurations and startup/
package audits, and passed 95 focused host tests plus lint and compileall.
Fast Development CI also passed:
https://github.com/lukelave-boop/E3/actions/runs/34158944465 . The complete
Windows Python 3.12 desktop suite reported 4407 passed and 25 skipped; repository
Ruff and dependency/bytecode checks passed. These are automated checks, not an
interactive GUI, real camera, physical motor or physical contact qualification.

### Consolidated working-machine evidence from the two planning tasks

The last operator-reported Pi runtime was 0.7.31/fingerprint a89995ba. The operator
measured an approximately 2.1 mm piece as 1.94 mm, observing a completed fast/slow
cycle and return to Z20. This single 0.16 mm discrepancy does not qualify accuracy.
A 7 mm piece (5.5 mm above the border) received one touch and no contact-height
report; the clearance-derived early-trigger check in published Marlin is the
supported explanation, not proof of the installed binary's exact threshold.
These later observations supersede earlier blanket measurement-pending notes.

The operator's USB capture `ender-usb-ti0haryk.tar.gz` recorded stopped receive
requests before the failed Inspect: five stalls and one cleanup cancellation,
with no reported capture drops. Cable replacement did not cure it and autosuspend
was already disabled. The operator selected `[pi3] dtoverlay=dwc2,dr_mode=host`;
topology confirmed dwc2. Four checks over about seven minutes passed with the
webcam working, followed by another successful check after the requested longer
idle test (actual duration not explicitly confirmed). This is improved observed
stability, not a permanent cure or proof the webcam caused the original stalls.
The recorded Pi rollback is `/boot/firmware/config.txt.before-e3-dwc2`; it was
not accessed or changed in this task. The capture helper has therefore been
physically exercised, superseding earlier capture-pending notes below.

## Active: bare-board FAN1/FAN2, Z probe and Z axis bench application

The operator requested these four functions and has only the spare board, power,
USB, a meter and some switches. Repeated printer-harness swaps are not practical.
Application 0.2.0 therefore provides independent virtual fan percentages, virtual
probe deploy/stow/contact and bounded asynchronous virtual Z moves/searches, with
all physical output paths disabled. It separately samples real PC14 as an input
with weak pull-up; optional SWITCH source means a bench dry switch active LOW,
not a verified CR Touch polarity or connector pinout. The default SIM source
needs no wiring or external component. Firmware and host reports explicitly
identify BENCH mode and disabled physical outputs.

The updater stays at 0.1.0. New application uploads use the existing USB path and
image format. The accepted 0.1.0 image/package remains the recovery artifact.
A separate typed console handles status, inputs, fans, deployment, virtual
trigger, position, bounded move/probe, stop and reset; it accepts only the exact
BENCH identity and never becomes a production MachineService controller path.
No wiring changes, hardware commands or GUI operation are performed by the
assistant. The application and operator console are implemented and packaged.
The operator has now verified USB installation and the initial BENCH console
identity/status exchange, FAN1/FAN2 simulation, a virtual Z round trip and
simulated probe contact and missing-contact behavior on the spare. The bare
board PC14 input reports HIGH. Real input transitions and electrical output
levels remain pending. Earlier 0.1.0 acceptance
does not qualify the new application's behavior.

Local Windows verification: 227 Python tests passed (115 image/update host and
112 bench-console cases); focused Ruff, compileall and diff checks passed.
Fourteen compiled ARM core groups passed (seven retained updater groups plus
seven bench state/parser/timing groups). The existing production flash-wrapper
checks passed 27 cases; the new compiled production application with fake
UART/time/MMIO passed 23 cases, monitoring inactive GPIO requests, PC14 input
fields, raw reads and absence of flash writes. A contact first sampled at or
after the probe search deadline reports NO_TRIGGER, covered by boundary tests.
No GUI, electrical timing, physical component or real serial test was performed
as part of these automated checks.

The 0.2.0 image has a 4712-byte payload, CRC32 9A49FE26, application.e3fw SHA-256
0834abf9cdb664f59c3e012626009d5dce92f420dab2801d94d434e117379cd7.
The package is `dist/ender-aux-0.2.0-f96d3a21` (source SHA-256
f96d3a216692939f486f223ed460fc5f50ceb8bfd226e7c7212e36e135476a1b).
The updater padded to its 64 KiB region is byte-identical to the accepted
0.1.0 package (SHA-256 6af48a8c8cbb59f55641fa1bc5efc5404bc6717b3e2a2b1b1a538ee9e2a8f8d0).
Only the application.e3fw needs operator USB upload. BENCH_GUIDE.md contains
console commands and tests that need no added wiring or parts. This development
branch remains experimental and is not ready for production machine integration.

Dedicated Windows Python 3.12 firmware CI passed for source commit 8da170f:
https://github.com/lukelave-boop/E3/actions/runs/34137652240 . The run rebuilt
the package and passed the ARM core, both production-MMIO suites, all 227
Python client tests, lint and compileall. Every local packaged file matches
its manifest; the manifest records source revision 8da170f.

Operator 0.2.0 startup result, 2026-09-07: the identified CR4NS200141C13 /
STM32F401RET6 spare remained on the reported 24 V/USB-C CH340 bench setup,
Windows COM6 at 115200 8N1. Uploading the f96d3a21 package application identified
above returned `Application verified and committed. Updater remains active; use boot when ready.`
The operator then launched `bench.py --port COM6 --hardware-enabled` and reported
the initial prompt and state: outputs DISABLED, FAN1 0%, FAN2 0%, probe stowed,
simulated trigger 0, virtual Z 10.000 mm/target 10.000 mm, idle, result none.
The console accepts this state only after the exact BENCH 0.2.0 firmware identity.
This verifies upload, application execution and initial bidirectional console
communication on this spare. A boot-command acknowledgment was not supplied;
application execution is established by the accepted identity/status exchange.
At that initial startup, no control commands or PC14 transitions were reported. The outputs-disabled status is a firmware report, not a measurement
of connector voltages. No hardware was operated by the assistant.

Operator FAN1/FAN2 simulation result, 2026-09-07: on the same spare, BENCH
0.2.0 f96d3a21 application and COM6/115200 8N1 configuration above, the supplied
console transcript shows `fan1 50` -> 50%/0%, `fan2 75` -> 50%/75%, `fan1 0`
-> 0%/75%, and `stop` -> 0%/0% with result stopped. Throughout, the virtual Z
coordinate stayed at 10.000 mm, probe stowed, trigger 0 (SIM), motion idle and
outputs DISABLED. This verifies independent virtual fan state and virtual STOP
through the real board/USB console. It does not verify fan connector voltage,
PWM, current capability or attached fan behavior. No hardware was operated by
the assistant.

Operator virtual Z result, 2026-09-07: on the same spare, BENCH 0.2.0
f96d3a21 application and COM6/115200 8N1 configuration above, `move 2 1`
advanced the reported virtual position from 10.000 to 12.000 mm and completed
with idle/result done. `move -2 1` returned it to 10.000 mm, also idle/result
done. Both initial responses showed movement in progress. Fans remained 0%/0%,
probe stowed, simulated trigger 0 and outputs DISABLED. This verifies the
virtual round trip through the real board/USB console; no motor movement,
step pulses, electrical output levels or physical timing calibration were
verified. No hardware was operated by the assistant.

Operator simulated probe-contact result, 2026-09-07: on the same spare,
BENCH 0.2.0 f96d3a21 application and COM6/115200 8N1 configuration above,
`trigger off`, `deploy`, and `probe 5 0.2` started a virtual downward search
from 10.000 mm toward 5.000 mm. The subsequent `trigger on` returned virtual
Z/target 8.352 mm, idle, result contact, probe deployed and simulated trigger 1.
Fans remained 0%/0% and outputs DISABLED. This verifies stopping the simulated
search on a simulated contact through the real board/USB console. It does not
verify a physical probe input, probe actuation or motor stopping behavior.
No hardware was operated by the assistant.

Operator simulated missing-contact result, 2026-09-07: on the same spare,
BENCH 0.2.0 f96d3a21 application and COM6/115200 8N1 configuration above,
the operator set virtual Z to 10.000 mm, cleared the simulated trigger and
ran `probe 1 1` with the virtual probe deployed. The initial response showed
9.995 mm toward 9.000 mm with the search active; subsequent `status` showed
Z/target 9.000 mm, idle, result no_trigger. The probe remained deployed,
trigger 0 (SIM), fans 0%/0% and outputs DISABLED. This verifies the bounded
simulated search ending without contact through the real board/USB console;
it does not establish physical probe-failure handling or motor travel limits.
No hardware was operated by the assistant.

Operator probe-input baseline and post-search STOP result, 2026-09-07:
on the same spare, BENCH 0.2.0 f96d3a21 application and COM6/115200 8N1
configuration above, `stop` after the missing-contact search returned fans
0%/0%, probe stowed, simulated trigger 0, virtual Z/target 9.000 mm, idle,
result stopped and outputs DISABLED. `inputs` then returned
`Physical probe input PC14: 1`, with the same virtual state. This records a
real MCU input read reported through the operator console, consistent with
the configured weak pull-up on an unconnected input. It does not establish
connector pin mapping, measured voltage, a HIGH/LOW transition or CR Touch
behavior. No hardware was operated by the assistant.

## Verified spare STM32F401RET6 firmware bootstrap (0.1.0)

The operator supplied CR4NS200141C13 / STM32F401RET6 identification and owns SD access. Prior CH340 COM4 ROM-bootloader attempts at 115200 and 9600 opened the serial port but received no acknowledgment. No firmware was written in those attempts. The operator requested an upload-ready project preserving the original loader.

`firmware/ender_aux/` provides a standalone second stage at the published 64 KiB S1-family application offset, an inert application after a separate metadata area, and an explicit operator-run USB maintenance client. The C updater restricts erase/program to sectors 5-7, checks image metadata/vectors/CRC and commits validity last. No updater self-write, option-byte change, motor movement, probe pulse, laser output or air-assist ON is implemented. It is not a Marlin replacement ready for machine operation. The stock loader remains outside this code. The operator has now demonstrated SD installation and application startup on the spare; its exact SD erase behavior, loader-byte preservation and physical output behavior remain unverified.

Windows verification: Arm GNU 14.2.Rel1 compiled both images; 91 Python host tests and 27 compiled production-platform cases passed. Eight ARM-executed core test groups passed, including malformed commands, commit interruption, partial-upload recovery and application command rejection. Production disassembly confirms flash-busy routines/callees/literals execute from SRAM and no unresolved relocations remain. The build uses 0x20010000 for the initial stack to reach the MCU capacity check without requiring more than 64 KiB SRAM. Actual target remains RET6/512 KiB; the loader/application leave the unused SRAM available within the declared 96 KiB region. Dedicated Windows Python 3.12 firmware CI passed for source commit 2612d99: https://github.com/lukelave-boop/E3/actions/runs/34132731559 . It rebuilt the SD package and passed the host, compiled ARM core and production-platform tests plus lint/compileall. Local repository Ruff, compileall and diff checks also passed. This was the isolated firmware tier, not full desktop compatibility CI. No GUI, camera, serial controller, power or hardware operation has been performed by the assistant. Operator evidence below verifies one SD installation/application identity exchange and one complete same-image USB application upload, boot and identity cycle. A subsequent operator cold-start test also returned APP. The controlled incomplete-transfer recovery test below also passed. Output-state checks, UART timing margins, power loss during active flash operations, application-crash recovery and stock SD recovery remain physically unverified. The working machine and MachineService are unchanged. This experimental branch is not ready for production integration.

Operator physical result, 2026-09-07: on the identified spare CR4NS200141C13 /
STM32F401RET6, after the SD installation procedure, the operator ran
`host.py inspect --port COM6 --hardware-enabled` in Windows PowerShell and
reported `APP`. The selected package was `ender-aux-0.1.0-177e5965`, firmware
0.1.0 (source commit 2612d99; package revision 95f1d96), SD image
`e3aux_45271532.bin` (SHA-256
`452715322a2e6e347c8fa1b2cfbca57ad7a2e91b880785eeabcf0a1b66d3da1e`).
The reported bench setup uses 24 V and USB-C/CH340, with the maintenance client
configured for 115200 8N1 on COM6. The client prints APP only after accepting
`E3AUX1 APP 0.1.0 BOARD=0401E013`; this establishes application execution and
bidirectional USB-serial identity communication on this spare. It is operator-
reported evidence, not an assistant-run hardware test or a full flash readback.

Follow-up operator physical result, 2026-09-07: on the same spare, COM6,
115200 8N1 and reported 24 V/USB bench setup, the operator uploaded the same
package's `application.e3fw` (2380-byte payload, CRC32 `9E177C8B`, file SHA-256
`2a20429522ee398bdfa24b2565ad337e24afdf43eb3fcb725261ab66de27028f`).
The three separate commands and reported results were:

- `upload application.e3fw --port COM6 --hardware-enabled` returned
  `Application verified and committed. Updater remains active; use boot when ready.`
- `boot --port COM6 --hardware-enabled` returned
  `Boot requested; confirm the application with inspect.`
- `inspect --port COM6 --hardware-enabled` returned `APP`.

This records one successful application-to-updater transition, acknowledged USB
application erase/program with firmware CRC/commit verification, explicit boot,
and post-update application identity exchange. It verifies this normal update
cycle on this spare with this image; it does not establish interruption/crash
recovery, stock-loader byte preservation, or physical output states. No hardware operation was performed by the assistant.

Cold-start operator result, 2026-09-07: following the instructed SD-free shutdown
of both 24 V and USB and normal restart, with a ten-second delay before inspection,
the operator reported "ok power cycled. it returns APP". This verifies one
normal cold startup of the uploaded application without a host boot command,
on the same spare/configuration above. The later incomplete-transfer recovery
result is recorded below.

Added operator-only `interrupt-upload` to the Python host: validate the complete
recovery image before opening COM, identify/hold the updater, erase the application,
write exactly the first 64 payload bytes and wait for their acknowledgment, then
close without END or BOOT. It intentionally leaves the application uncommitted.
This exercises a transfer abandoned between completed flash writes; it does not
inject power loss during erase/program or commit. No MCU source/binary changes
are required. The existing accepted `177e5965` application's image remains the
recovery file. Host verification: 113 fake-serial/image tests pass, including
22 new recovery-test cases. Focused Ruff, compileall and diff checks pass. The
known application file still passes offline validation with CRC32 9E177C8B.
Dedicated Windows Python 3.12 firmware CI also passed for c78377f:
https://github.com/lukelave-boop/E3/actions/runs/34135682703 . It rebuilt the
package and passed ARM core/production-platform cases, all 113 host tests,
lint and compileall.

Incomplete-transfer recovery operator result, 2026-09-07: on the same
CR4NS200141C13 / STM32F401RET6 spare, firmware 0.1.0, Windows COM6 at 115200 8N1,
24 V and USB-C/CH340 bench setup, using the source host from c78377f/824dd67
and the existing `ender-aux-0.1.0-177e5965/application.e3fw` identified above:

- `interrupt-upload` returned `Application deliberately left incomplete after 64 bytes. No commit or boot was sent.`
- Following the instructed power cycle of both 24 V and USB with SD removed,
  and ten seconds without serial commands, the operator reported `UPDATER`.
- A full `upload` of the same application returned
  `Application verified and committed. Updater remains active; use boot when ready.`
- Following another instructed power cycle and ten-second startup wait, the
  operator ran `inspect` and reported `APP`. The restored image started through
  normal startup; no host BOOT command was used for this final recovery check.

This verifies one recovery from an abandoned, partially transferred application
across a cold restart, followed by full USB restoration and automatic application
startup. The deliberate stop occurred after completed/acknowledged flash writes.
It does not verify power loss while flash is busy, a torn commit, an application
crash, arbitrary corrupted/wrong-board image rejection on hardware, or recovery
from damaged updater/stock-loader bytes. No controller commands or physical
operations were performed by the assistant. The spare remains communications-
only; input reporting, probe actuation, Z motion and air-assist control are future
firmware work. This evidence does not qualify the working machine board.

This file records implementation and verification evidence. It is not an
operator procedure. Follow the canonical
[Permanent Camera Setup Runbook](laser_aligner/operator_docs/PERMANENT_CAMERA_SETUP.md)
for the current five-step calibration sequence and sixth read-only audit tab.

Snapshot: **2026-09-07**

## Active: Ender USB idle-failure diagnosis

The operator replaced the Ender USB cable; a successful Inspect was followed
roughly ten minutes later by another zero-response timeout. The reported Ender
USB device power/control is already on. Supplied kernel logs contain CH340
receive URBs stopped with -32. That identifies a receive-path failure, but the
underlying trigger remains unknown; webcam causation is not established.

Added a standalone, operator-run [USB metadata capture](docs/ENDER_USB_CAPTURE.md).
It requests no payload bytes, filters to the Ender adapter, has time/size bounds,
and reports capture loss. The webcam stays connected. It does not open serial,
change the application, recover connections, or send hardware commands.
Windows synthetic tests, focused Ruff and compileall pass; actual Pi usbmon
capture is implemented but physically unverified. No hardware was operated by
the assistant. Material-height validation remains pending below.

## Active: existing-controller Z offset measurement

### Probe failure evidence logging

Operator 0.7.30 evidence: reference-border and the subsequent G30 border check
completed; contact was -0.00 mm and final clearance was Z 20.00. The operator
confirmed expected physical behavior. A subsequent contact on paper directly
over honeycomb was rejected for a missing/unparseable contact report. The
operator observed deployment, one touch and a return to starting height. This
does not establish paper thickness or the cause of rejection.

The Pi journal previously retained only the parser error; detailed probe replies
were in a local memory log deliberately omitted from remote status. Asking the
operator to fetch that log through machine.status was incorrect. Probe failures
now write their existing transcript to the journal, preserving remote status
filtering and all motion/rejection behavior. Earlier missing replies cannot be
recovered through that status endpoint. No hardware was operated by the assistant.
Verification: the focused missing-contact RPC test passed and asserts the G30
reply appears in captured logging. Ruff, compileall and diff checks passed.

### Native border reference and single-contact height test

Operator acceptance on 2026-09-06: Pi 0.7.29/fingerprint `cc4c1cfe`, Marlin
2.0.8.26F4 (Jan 9 2023), completed request `ab50464a`: initial Z 0.03 to 5.03,
one G28 Z R0, known Z 5.00 after M420 S0, final Z 20.00. The operator described
the physical sequence as close enough to intended. This verifies that homing
test on this rig, not the new G30 measurement combination.

New source CLI reference-border/measure-height operations require their own
--confirm-height-test flag. Reference uses that native cycle and stores a
session-bound provisional border datum. First measurement must remain at the
border: one G30 X110 Y110 E1 must report contact within 0.5 mm of zero, with
homed/retracted state and verified final Z 20. The actual contact replaces the
provisional zero. The operator can then jog over material and request one G30
per reading without rehoming or resetting coordinates. Thickness subtracts the
border contact and signed honeycomb offset (-1.5 mm here). One sample has no
repeatability estimate. Contact acceptance is -2 through +15 mm in the border
homing frame; this does not alter firmware travel limits or prove clearance.

G30 owns deployment, internal touches and stow. Its internal sequence is not
claimed identical to G28. There are no raw servo commands or automatic repeats.
Legacy desktop Reference/Measure remain blocked until operator testing of this
new combination. No hardware, service, camera or GUI operation was performed by
the assistant. Session/home/STOP invalidation remains in force.

Windows verification for the new height path: **193 focused tests passed**
across native height/cycle, CLI, Z core/service/RPC and secondary ownership.
Tests use fake controllers and loopback RPCs; no GUI or physical test was run.
Repository Ruff, compileall and diff checks passed. The new test file is included
in the Linux/Pi compatibility job; full compatibility CI is a separate check.

### Single native fast/slow test requested by the operator

The complete operator terminal history established the first failure's cause.
On Pi 0.7.27/fingerprint `4dfe696e` (20 mm initial-lift implementation), one
native test completed: initial Z 0.03 to 20.03, one `G28 Z R0`, known Z at 5.00
after M420 S0, and final Z 20.00. The succeeding 0.7.28 attempt rejected that
position because it required reset Z zero. Its exception handler unnecessarily
issued STOP/secondary interruption before any Z move. A later attempt therefore
reported the shared controller disconnected. The old-process M106 timeout was
not the first cause of these new-process failures.

The fix admits reset/unhomed Z near zero or homed Z 20 clearance. Native pre-check
rejections preserve healthy connections; uncertain serial exchanges still close
the secondary without M112. Motion-active state begins before the first lift
attempt, preserving stop behavior after that point. Warning logs now include
the original error and whether motion had started. This is source/fake-test work
only; no hardware was operated by the assistant. The successful 20 mm-version
transcript does not physically verify the 5 mm-version or this follow-up.

Follow-up Windows verification: **157 focused tests passed** across native
probing, diagnostic CLI, Z core/service/RPC and the secondary controller owner.
Repository Ruff, compileall and diff checks passed. These used fake controllers;
the revised pre-check and connection handling remain physically unverified.

Follow-up: the operator requested a 5 mm initial lift. The host now verifies
that smaller relative lift before the same single native homing cycle; final
absolute Z 20 clearance remains unchanged. The Ender's own deployment clearance
is firmware-controlled and may add a lift. Primary XY Home / park does not prove
the probe's Z clearance. **51 focused native-cycle/CLI tests passed**, including
rejection of an uncompleted initial lift and suppression of final motion after
failure. Ruff and compileall passed. No physical action was performed by the
assistant; the revised sequence remains pending operator testing.

The operator asked to simplify the test to one native fast approach, backoff,
and slow approach. The new CLI `native-cycle --confirm-native-cycle` submits
the separate `native_test` operation through MachineService/Pi admission. It
requires the primary Home / park border pose, an Ender at reset or homed Z 20
clearance, a visibly retracted steady pin, disconnected secondary XY, laser unable
to emit and space for a 5 mm initial lift and final Z 20 clearance. Pin-only confirmation cannot
authorize this operation. No hardware commands or service restarts were performed
by the assistant; operator installation and physical testing remain pending.

The sequence verifies an initial relative 5 mm lift, runs exactly one
`G28 Z R0`, requires the Creality known-Z report and the historically observed
retracted logical Z 5 mm state, then verifies final absolute Z 20 clearance.
Firmware owns both approaches and pin handling. No manual M280, G30, retry or
extra homing cycle is sent. This changes Z origin and produces a test result
only, with no accepted border reference or material height. Reference/Measure
remain held. Published Creality G30 includes firmware-configured extra samples,
so reducing the number of G30 calls cannot promise exactly two internal touches.
Published source is not proof of the installed binary's behavior.

Windows verification: **235 focused tests passed** across the native cycle/CLI,
existing Z core/service/RPC, pin core/service/RPC and secondary owner. Coverage
includes initial lift rejection before homing, one native command, unexpected
home state, failed final retract, stale/unauthorized requests, cached request
replay and cancellation without another lift or retry. Repository Ruff,
compileall and diff checks passed. Tests use fake controllers/loopback sockets;
there was no GUI, camera or physical Z test. The new native tests are included
in Linux/Pi CI for the next run. This development branch is not release-ready.

The preceding pin diagnostic [CI run 34055605872](https://github.com/lukelave-boop/E3/actions/runs/34055605872)
passed Windows 3.10 and lint, but failed Linux's continuous-serial-chatter test
(`test_posix_serial_synchronization_rejects_continuous_chatter`, expected error
not raised) and the already recorded Windows 3.12 auto-home/STOP shutdown race.
No pin diagnostic test failed in that run. Those unrelated integration failures
remain unresolved; they are not counted as successful full CI.

Further operator pin observation: after another successful Deploy, gently
holding the pin upward did not retract it and caused red flashing. The operator
restarted the Ender before an input report could be collected, then reported a
retracted pin and steady light. Contact detection remains unverified; the manual
touch test did not establish a valid contact or identify a firmware fault.

### Operator-run pin diagnostics for the correction

Operator evidence on 2026-09-06: the Pi checkout/update reported `8430bc9` and
an active service. Inspect, Deploy and Stow then returned success on the same
primary/secondary sessions, reporting E3 0.7.26/fingerprint `701305a6` and
Marlin 2.0.8.26F4 (Jan 9 2023) on Ender-3 S1 Pro. The operator observed the
pin extend and remain down with purple changing to blue; M119 changed from
`z_min: TRIGGERED` to `z_min: open`. On Stow the operator observed retraction
and purple returning; M119 returned to `z_min: TRIGGERED`. M114 was unchanged
at X -10, Y -9, Z 0.03 throughout. These are one-cycle observations of pin
actuation and correlated input state, not contact detection, clearance, or
repeated G30 acceptance. The replies also explicitly report
`Cap:EMERGENCY_PARSER:0`; asynchronous emergency-parser support must not be
assumed for this firmware. No controller commands were sent by the assistant.

The operator has confirmed at least 10 mm of space below the retracted pin and
laser emission prevented for a pin-only check. They explicitly retain control
of every physical action: the assistant must not actuate axes, pin or laser,
connect hardware, or restart hardware services. This update is code and synthetic
verification only; installation and diagnostic invocation are operator actions.

Separate Inspect, Deploy and Stow actions now use the existing Creality owner.
They require an already connected primary and initialized secondary, disarmed
idle admission, acknowledged M5/M106 S0, and current primary/secondary sessions.
Deploy/Stow additionally require exact motion authority and explicit clearance
confirmation. Each sends one M280, settles for 0.8 seconds, and collects M119
and M114 after M115 identity. Inspect omits M280. No axis command, reconnect,
automatic retry/stow or M112 is added. Unknown physical pin state remains
explicit in the output; input/position reports cannot authorize a descent.
All actions invalidate prior height references/results. Full Reference/Measure
remain held while deployment and clearance are corrected.

The CLI is `python -m laser_aligner.probe_diagnostic`, using the authenticated
Pi action `machine.probe_pin`. Session compare-and-swap and replay caching
prevent stale or repeated requests from repeating actuation. An uncertain
reply closes the owner; bounded transcripts remain in success/failure responses
and logs. Initial operator-triggered deployment and stow are recorded above;
contact response and repeat probing remain unverified. The pin procedure is in
[MATERIAL_HEIGHT.md](docs/MATERIAL_HEIGHT.md#operator-run-pin-diagnostics).

Windows source verification: **254 focused tests passed** across the pin core,
CLI, MachineService/RPC integration, existing Z probe/secondary owner, and Pi
machine server. These use fake controllers and loopback sockets only. Repository
Ruff, compileall and diff checks passed. No GUI, camera, controller, pin or Z
physical test was performed by the assistant. The three pin test files are also
included in the Linux/Pi CI job; its result has not yet been recorded here.
Operator installation is confirmed above. The previously recorded Windows auto-home/STOP shutdown failure remains
an integration blocker, independent of these passing focused tests.

### Probe workflow withdrawn after observed undeployed descent

On 2026-09-06 the operator clarified that the earlier accepted reference did
not first raise before deploying the pin. During a subsequent sequence the
operator observed descent without the pin being dropped and cut Ender power.
The screenshot reports `G30 X110 Y110: Serial connection closed unexpectedly`.
Read-only Pi status confirms source 0.7.24/fingerprint `6a2d5fe6` (shorter-sequence
commit `379fc99`), no active job or accepted reference, disconnected primary and
faulted 115200-baud Creality owner. The pin behavior is operator-observed; the
disconnect is consistent with the power cut and does not identify its cause.
Earlier accepted results must not be read as physical safety acceptance.

Both Reference border and Measure Z offset are now suspended at MachineService
admission before any controller access. Status reports the feature unavailable,
a reason, and no usable reference. There is no configuration/RPC bypass. The
old Windows client receives the suspension error from the updated Pi. Synthetic
sequence tests explicitly bypass this constant only in fake-controller fixtures
to retain regression coverage; they are not evidence of safe pin deployment.
Deployment of the suspension update to the Pi remains pending.
Verification: **98 focused tests passed** across probe core, MachineService,
secondary owner and authenticated Pi RPC. New tests restore the production
suspension and prove both actions reject without primary or secondary writes,
including when a synthetic reference already exists. Repository Ruff,
compileall and diff checks passed. This verifies the admission block only;
the pin/deployment failure remains unresolved.

Review confirms the existing preflight deploys before establishing clearance,
and G30 repeats rely on firmware-managed deployment. M114 position and an open
M119 input are not established proof of a physically deployed pin on this rig.
Do not retry the current procedure. Further work needs the interrupted Pi
journal, a reviewed initial-lift strategy from unknown Z, and evidence for pin
deployment/release before guarded descent. No firmware change or speculative
replacement motion sequence is made in this withdrawal.

### Successful border reference and reduced travel follow-up

On 2026-09-06, after a complete Creality power/USB reset and Pi service restart,
read-only status confirmed the existing 115200-baud secondary owner ready with
acknowledged fan OFF and no fault. The operator then completed Reference border:
the Windows 0.7.21 panel displayed an accepted border and final Z 20.000 mm,
with support offset -1.500 mm. Pi source version 0.7.23, fingerprint `1b2d248c`
(diagnostic commit `a7a2494`), confirmed `reference_ready: true`. The same
Creality/CR Touch and unchanged firmware were used (historically identified as
Marlin 2.0.8.26F4; no new raw identity transcript supplied). This is operator
evidence of one successful border sequence, not known-thickness accuracy or
verification of the full material range. The operator observed repeated fast/
slow touches and excessive full-height lifts.

The follow-up retains three G30 reports but removes the full host lift between
them and the redundant full lift immediately after border G28. Firmware G30
still stows/returns; M114 must place Z at least 1 mm above the reported contact
and no higher than clearance +0.05 mm before another contact. These are software
checks, not newly verified physical clearances. One final full lift uses the
existing M400/M114 completion checks. Invalid contacts/readbacks stop the
sequence; no unsafe-height fallback or automatic retry is added. G28 and G30's
internal fast/slow touches remain firmware-controlled, so this does not claim
exactly one fast touch followed by three slow touches. The command sequence is
Pi-owned and works with the already-selected Windows 0.7.21 build.

Local Windows verification: **94 focused tests passed** across probe core,
MachineService, secondary owner and authenticated Pi RPC, including one final
full lift per operation and rejection of bad/missing intermediate clearance or
failed final retract. Physical verification of this shorter sequence and
known-thickness measurements remain pending.
Repository Ruff, compileall and diff checks passed. The preceding diagnostic
[Compatibility run 34052862195](https://github.com/lukelave-boop/E3/actions/runs/34052862195)
passed Linux/Pi and lint but failed the Windows 3.12 auto-home/STOP shutdown
test (`stopped` to `interrupted` terminal transition). A focused local rerun
reproduced that failure (one passed, one failed). That primary job-lifecycle
test does not use the secondary probe; no lifecycle code is changed by this
reduced-travel patch. The failure remains an integration blocker and is not
counted as passing probe verification.

### First operator attempt: timeout before visible movement

On 2026-09-06 the operator attempted Reference border with Windows 0.7.21 and
Pi checkout `64a10f6`. The dialog reported a secondary Creality acknowledgement
timeout; the operator reports neither probe-pin nor Z movement. Read-only Pi
status confirmed no accepted reference, no active job, a disconnected primary
and a faulted secondary. The failed command and partial secondary replies were
not exposed by that build, so the cause is not established. The displayed
support offset was still 0 mm; the reported -1.5 mm must be entered for a later
thickness result, but it cannot explain an acknowledgement timeout.

The diagnostic follow-up names the failed secondary command in the existing
error response, distinguishes silence from partial replies on timeout, logs a
bounded response tail, and retains the failed command in the probe transcript.
It does not change command order, motion, timeouts, acknowledgement acceptance,
STOP or automatic retry behavior. The change runs on the Pi and is compatible
with the selected Windows 0.7.21 client. Local Windows verification: **90 focused
tests passed**, including silent/partial M115 timeout diagnostics and existing
probe, secondary-owner, machine-service and authenticated Pi RPC tests; affected
Ruff and compileall passed. Later Pi deployment and operator observations are
recorded above. This was a diagnostic improvement, not a verified fix for the timeout.

### Implementation and earlier software verification

The same `codex/material-height-calibration` branch now implements **Machine
Setup > 7 · Material height**. This uses the existing Creality/Marlin controller
and CR Touch, sharing `CrealityControllerOwner` with secondary Air Assist. No
firmware, G38, G92, M851 or EEPROM changes are made. The operator references the
solid border at the existing Home / park pose, uses the ordinary primary Jog
path to position over material, and measures three contact heights. E3 subtracts
the three-contact border mean and the entered signed support offset to report
surface height and thickness above the honeycomb. Each set must agree within
0.10 mm; each retract requires completed motion and position readback. Missing
G30 contact data is a failure, never a measurement inferred from ACK or M114.

The explicit virtual-centre `G30 X110 Y110` addresses a possible cause of the
archived silent result: Creality's published G30 can return without probing when
its fictional XY is unreachable. This is an inference from public source, not
confirmation of the installed binary or of why that test failed. The published
probe code also has an early-trigger height check, so the full 12 mm range is
not yet verified. Start physical acceptance on the border and a thin known gauge.

Complete probe operations hold MachineService and Pi admission against competing
motion/START. They require hardware authority, `allow_motion`, a disarmed idle
primary, trusted XY, and explicit surface/clearance confirmation. The entered
20–80 mm Z clearance range is not a newly verified physical limit. Secondary
`M84 S0` keeps Z energized between reference and operator positioning without
saving EEPROM. References bind both controller generations and STOP; primary
Home, STOP, reconnect or changed clearance/support inputs require a fresh
reference. Detected monitoring-socket closure cancels the operation; silent
network loss is bounded by a 110-second deadline. Primary STOP precedes bounded,
generation-targeted secondary M112/close cleanup, which bypasses the ACK lock.
No automatic motion follows an uncertain operation. Motor hold and software
interruption are not safety-rated or physically verified here.

New fake-controller, service, authenticated loopback RPC and offscreen-widget
tests cover actual contact subtraction, no-contact/ACK-only rejection, parsing,
repeatability, retract, finite bounds, stale sessions, admission, request replay,
STOP, disarm, disconnect and closed monitoring connections. The broader focused
Windows run passed **395 tests**, covering the full machine-service module,
secondary owner/Air Assist, probe core/service/RPC and Machine Setup widgets.
Another **187-test** desktop/Pi/remote-client regression run passed (overlapping
coverage, not an additional unique-test total). Repository Ruff and compileall
passed. The probe panel was rendered offscreen and visually reviewed with the
production dark theme and Segoe UI; the capture remains outside Git. This
implementation has not moved physical hardware. It does
not install measured heights into camera transforms, projects, tracing or jobs.
The operator updated the Pi checkout to `64a10f6`, compiled the package and
restarted `e3-hardware-node.service`; systemd reported `active`. A subsequent
authenticated read-only capability request advertised `pi-creality-z-probe-v1`
and the new probe schema. No physical probe operation was issued.

[Compatibility run 34050906127](https://github.com/lukelave-boop/E3/actions/runs/34050906127)
passed Windows Python 3.10 core, Windows Python 3.12 desktop, Linux/Pi and Ruff
for `64a10f61adf75869bceffb2cea79e11c67fee6d2`. The exact revision was frozen as
Windows **0.7.21** using `packaging/build_windows.ps1`; the native-library guard
and installer build passed. Initial packaging attempts correctly rejected
foreign ICU/OpenSSL DLLs injected into child-process PATH by the execution
sandbox. The successful build used an isolated cache and clean environment
outside that sandbox, without bypassing the guard.

The exact EXE passed isolated offscreen and visible Windows startup checks
(15 seconds each, empty stderr, no startup-error log). Computer Use opened
Tools > Machine Setup > 7 · Material height and visually checked the frozen
panel with its motion controls disabled, then closed the isolated application.
This was an interactive offline UI check, not hardware verification. The
permanent **E3 DEV TEST** pointer was selected atomically with the validated
helper for **Probe material Z offset**, version **0.7.21**, revision **64a10f6**,
target `.codex-worktrees/creality-probe-build/dist/E3/E3.exe`. Physical border and
known-thickness acceptance remain pending; the branch remains active for that
verification and subsequent camera-height integration.
See [docs/MATERIAL_HEIGHT.md](docs/MATERIAL_HEIGHT.md) for the operator procedure.

## Earlier material-height calibration study evidence

Branch `codex/material-height-calibration` adds a profile-scoped two-height
calibration study. Original undistorted point observations at two measured
parallel planes fit one physical camera pose with fixed lens intrinsics; a
third middle height is held out of fitting. Signed heights use the fixed black
honeycomb border at Home / park as the proposed datum. Endpoint maps, source
identities and optical/machine provenance persist atomically under schema 1.
The UI saves maps and previews a height-specific image within the measured
interval. It does not activate the model in tracing, support teaching, projects,
job generation or execution; the camera study itself sends no controller commands.

The operator reports that Home / park naturally locates the probe over the
border and measured the honeycomb top **1.5 mm below the border** (2026-09-06).
Thus the reported signed support offset is **-1.5 mm**; paper directly on it is
at `-1.5 + paper_thickness_mm`, and the same paper on a 12 mm spacer is at
`10.5 + paper_thickness_mm`. Measurement method, uncertainty, reference-point
coordinates and probe repeatability are not recorded; this is an operator
measurement, not validation of an automated sequence. It is not installed as a
global machine configuration default. The operator also reports no firmware change since
the archived Z work (`bffecea`, tag `archive/s1pro-z-homing-safety-2026-09-05`).
That work homes onto a known surface; its recorded G30 acknowledges without
motion and G28 resets logical Z, so it is not an unknown-thickness measurement.
The preceding study therefore did not claim automatic measurement capability.
The operator-positioned implementation above now preserves the border reference
and requires contact reporting without re-zeroing, through the current shared
owner. Physical verification and explicit support/material-plane runtime
integration remain unfinished. The complete
design and operator study workflow are in [docs/MATERIAL_HEIGHT.md](docs/MATERIAL_HEIGHT.md).

Local Windows Python 3.14 verification passes **156 focused tests**, including
43 new geometry/persistence/AppContext/offscreen-widget checks. Tests predict
unseen intermediate heights and bed positions from a synthetic tilted camera,
reject stale/inconsistent/out-of-range inputs, retain independent check failure,
and prove study operations do not query hardware or alter the active bed map.
Existing base mapping, calibration provenance/profiles and Machine Setup tests
also pass. Repository Ruff, compileall and diff checks pass. The 920x700 study
dialog was rendered offscreen and visually reviewed with the production dark
theme and Segoe UI font; the image stays outside Git. No interactive GUI or
physical camera, probe, controller or laser validation is claimed.

Initial [Compatibility run 34046684566](https://github.com/lukelave-boop/E3/actions/runs/34046684566)
passed Windows Python 3.10 core, Linux/Pi and Ruff. Windows Python 3.12 passed
3,887 tests with 25 skips and failed one existing speed-display equality test:
its two generated programs crossed a wall-clock second and differed only in
the `Generated` timestamp. The test now holds the toolpath module's clock
reference fixed, retaining the complete byte comparison and leaving application
code unchanged. All 28 speed-display tests pass locally after the correction.
[Compatibility rerun 34047154094](https://github.com/lukelave-boop/E3/actions/runs/34047154094)
passed all four jobs on `b517047`: Windows Python 3.10 core, Windows Python 3.12
desktop, Linux/Pi and Ruff. The application/configuration/packaging tree is
identical to frozen source `15599de`; only the test and verification notes differ.

The required Windows packaging script completed frozen **0.7.18** from exact
source `15599de05bdb98f51b1e86201e00ecb3cbf6aedc` in the isolated
`material-height-study-build` checkout. Its EXE passed a 15.22-second isolated
offscreen startup check with motion disabled, a nonexistent controller endpoint,
no stderr and no startup-error file. The collected height modules were checked
against the isolated checkout paths. The native bundle guard and installer
compile passed. No physical device was used. The permanent E3 DEV TEST pointer
was selected atomically through `packaging/set_dev_test_feature.py` and matches
the adjacent version/revision metadata at
`.codex-worktrees/material-height-study-build/dist/E3/E3.exe`. The normal E3
launcher and prior frozen bundles are preserved. The later test correction and
verification notes have no application, configuration or packaging diff against
the exact frozen source. This remains a development study pending physical
evidence and the remaining production/probe implementation, not a completed
automatic-thickness feature or a main-branch integration.

## Physical stall evidence: 2026-09-06 08:11

Operator-provided Pi service, automatic ACK evidence, and kernel excerpts record
job `a607d6c6` accepted at 08:10:53.988, then primary GRBL silence around
08:11:15.808. Generation 1 on `/dev/ttyACM0` timed out on transaction 6238,
`G1 X73.932 Y67.164 F3000`, at 08:13:15.819 with 781/3008 lines completed.
The 25-byte host write completed. The reader/receiver had recent polling
checkpoints, no new raw reads for 120 seconds, no partial frame, matching
published/consumed line counts, and no pending receiver reply. This establishes
missing input at the observed raw serial boundary; it does not establish device
receipt of the move or prove which USB/driver/controller component failed.

The kernel reported a CH340 `ttyUSB0` bulk-read completion error `-32` at
08:12:56.274, about 100 seconds after primary silence began. This is the
secondary connection in the recorded rig, not the primary ACM endpoint. USB
host `dwc_otg_hcd_urb_dequeue` warnings followed at 08:13:15.850, after primary
quarantine at .841 and during recovery. Their cancellation-path timing is
consistent with cleanup exposing outstanding transfers; it does not locate
the cause of the original stall. Fresh generation 2 answered handshake commands
at 08:13:18 and recovery required Home, without resuming the failed job.

USB/driver/device communication is the leading investigation path. There is
no affirmative evidence here of a reply trapped in E3's queues, a currently
blocked reader, a controller alarm, or undervoltage at the silence onset. Kernel
warnings alone do not establish a bad cable, inadequate power, or firmware bug.
The operator subsequently identified a Raspberry Pi 3 Model B Plus Rev 1.4,
kernel `6.18.34+rpt-rpi-v8`, and deployed source
`7ceeaeab2f9a1c7cc210f83e287eb23399d52ea7`. Its primary CDC ACM controller,
secondary CH340, webcam, and Ethernet share the `dwc_otg` USB host. The primary
and secondary boards have separate supplies; their motor/fan loads must not be
attributed to Pi USB power. The controller/Pi execution sources have no diff
against the current integration revision. Exact controller firmware, measured
power delivery, and stall-time USB transfers remain unknown. Source-level
interpretation is not physical verification of a particular cause. Next
discriminating evidence is USB transfer submission and
completion around the first lost reply. No machine behavior or recovery policy
has been changed for this investigation; raw operator logs remain outside Git.

### Subsequent power and stall observations

The earlier hardware snapshot reported `get_throttled=0x0` and 49.4 C. The
operator later substituted a wall USB supply rated 3 A and reported another
stall, then tried another cable. A subsequent `0x50000` sample records historical
undervoltage and throttling with the current-condition bits clear; it does not
timestamp either condition or tie it to a particular stall.

A later kernel excerpt has boot messages around 09:24:14, a USB device reset
at 09:24:38.974, and another secondary `ttyUSB0` read error `-32` at
09:27:29.615. Fresh undervoltage detections at 09:28:06.535 and 09:29:15.083
each clear about six seconds later. Thus voltage detection events occurred
during this boot, but the first shown event follows the secondary USB error
by about 37 seconds. The subsequently supplied full service log identifies a
different initiating failure for job `94282592`, accepted at 09:27:08.989:
at 09:28:33.004 the secondary Creality acknowledged-response timeout fails the
job. The primary had still acknowledged a `G1` at sequence 3024 and two `M5`
commands at sequences 3025/3026 at 09:28:31. This is not the earlier primary
120-second ACK silence. The tail is compatible with a late program OFF or
post-stream secondary OFF failure, but the stored program and AUX transcript
are needed to identify the exact boundary. Failure invalidates primary trust,
skips successful Home/park, and recovers to Home required. Later job `b83ef520`
was accepted at 09:29:22.219; this excerpt has no terminal result for it.
This boot also identifies USB device 6 as the C920, so the 09:24:38 reset
belongs to the camera near startup, not the subsequent job failure.

The generated desktop program can end a path with `M5`, append another footer
`M5`, then issue `E3AIRASSIST OFF` before its final standalone `M5`. Thus the
acknowledged pair does not prove the whole immutable program completed. The
stored job metadata (completed line count) and program tail are the next
read-only evidence needed. AUX/TX/RX entries are bounded in-memory logs and
DEBUG journal messages; the normal INFO node log does not durably preserve
their full transcript. Failed program retention is bounded, so preserve the
matching job artifacts before further jobs can evict them.

The replacement-cable/cold-boot sequence and whether this run was laser-off
remain unconfirmed. The operator reports a
short cable and a 3 A supply; these ratings do not measure the voltage delivered
at the Pi or identify the source of the warnings. Power delivery is a separate
observed concern, not an established explanation of every primary stall.
No further reproduction or powered validation is recorded as successful.

The operator then powered the Pi from an old PC supply's 5 V rail through the
5 V/GND header, explicitly without an inline fuse, and reported another stop.
At capture time 09:51:26 the Pi returned `0x50005` (current undervoltage and
throttling plus their historical flags), with temperature 45.1 C. Its kernel
excerpt reports undervoltage at 09:43:04.790 and no normalization in the supplied
window. Bypassing the connector has not established stable voltage at the board.
The operator measured about 4.85 V at the PC supply without the Pi load; no
loaded Pi-side voltage measurement has been supplied. A protected/fused feed
and measured voltage under idle/camera load are needed before further job tests.

For this latest run the CH340 read error at 09:50:14.498 precedes a pre-start
secondary OFF timeout at 09:50:25.118. The existing fresh-session retry then
acknowledges OFF at 09:50:27.293, and job `9cb08d0c` starts at 09:50:27.475.
The collected service log ends there, approximately 59 seconds before capture;
it contains no initiating job failure or terminal record for the reported stop.
Do not classify that pre-start recovered failure as the later job failure or
assume this is another primary ACK timeout. The previous primary-silence and
secondary-OFF failures remain distinct observations pending causal evidence.

The operator next used a 5 V / 2.5 A DIN supply adjusted to a measured 5.08 V
and ran the same job. `get_throttled` returned `0x0` at both 10:13:06 and
10:13:19; the operator explicitly identifies one sample as during laser work
and the other as after the laser job. These are clean current and historical
power/throttling flags for that run, contrasting with the preceding `0x50005`
sample. The voltage measurement location, fused-feed implementation, and final
Home/park result have not been explicitly confirmed. This is evidence of an
improved reported power condition during one run, not proof that either prior
communication failure has been eliminated or caused solely by undervoltage.

## CI checkout correction

Retention commit `30f9543ddf3c2f57cab968361503913108800975` accidentally included
eight local linked worktrees as mode-160000 Git entries without `.gitmodules`.
[Compatibility run 34033923759](https://github.com/lukelave-boop/E3/actions/runs/34033923759)
failed all four jobs during checkout credential cleanup with `No url found for
submodule path`; no tests or Ruff checks ran. This was a repository-checkout
failure, not evidence of four independent application regressions.

The correction removes precisely those eight index entries and ignores new
content under `/.codex-worktrees/` and `/worktrees/`. Existing tracked ordinary
files under those paths and all local worktree folders are preserved. The
selected E3 DEV TEST executable remains present at its original frozen revision.
A clean local clone reproduced the original error; applying the index-only
correction made the same recursive submodule command succeed. All eight local
worktrees were checked for preservation and ignore coverage; no Git entries
with mode 160000 remain in the corrected index. Correction
`45f533b09fdd8d8990b44d0ec2becd481c96c79a` passed
[Compatibility run 34034721004](https://github.com/lukelave-boop/E3/actions/runs/34034721004):
Windows Python 3.10 core, Windows Python 3.12 desktop, Linux/Pi serial/recovery,
and Ruff all succeeded. Local Ruff, compileall and diff checks also passed.
Application, controller and publisher code is unchanged. The follow-up commit
records only this completed verification; it does not change the tested code.
The accompanying [publication run 34034721012](https://github.com/lukelave-boop/E3/actions/runs/34034721012)
also completed successfully.

Publication currently runs independently of Compatibility CI, so its successful
package-integrity checks do not establish that the compatibility suite passed.
CI-gated publication remains a separate workflow improvement.

## Active: development release retention

The rolling development publisher now protects the current Windows/Linux pair
and two recent complete pairs. Other recognized packages receive a dated asset
label and are eligible for deletion only after at least seven days retired,
on a later successful publication. Re-promoting an older build clears its
retirement labels before switching the live manifest. Cleanup rechecks manifest
and asset identity, preserves unknown assets and recovery backups, and warns
without rolling back a working update if cleanup fails.

A read-only plan against the current GitHub release inspected 49 uploaded
assets: 42 would begin grace, zero would be deleted, and the current `38ee99bb40cc`
pair, prior `1afe4fb3fe8b`/`831b352cb0d7` pairs, and live manifest were protected.
That investigation changed no remote assets. The subsequent
[publication run 34033923698](https://github.com/lukelave-boop/E3/actions/runs/34033923698)
successfully published `30f9543` and started seven-day grace for 44 older package
assets. No expired-package deletions occurred; the first eventual deletion cycle
remains unverified. Compatibility testing was blocked by the checkout defect
described above.
There are no desktop, updater download-format, or machine-runtime changes.

Verification: 70 focused publisher/updater/release tests passed on local Windows
Python 3.14; two existing symlink-security tests skipped because this account
cannot create Windows symbolic links. The publisher's 49 tests cover first
retirement, the exact seven-day boundary, recent/current protection, mandatory
grace reset before promotion, interrupted cleanup, metadata changes, malformed
metadata and paginated assets. Repository Ruff, publisher compileall and
`git diff --check` passed. These are API-fake tests plus a read-only live metadata
plan, not a live deletion test; the first publication/retirement run is now
recorded above. Full compatibility subsequently passed on the checkout correction
as recorded in the CI section.

## Main consolidation

At the operator's request, `main` now integrates the completed auto-Home/layer,
upload/status, desktop readability, and serial-diagnostics work. Feature tip
`1e61b6c0b0bc8719382d6fc23ae52a1cb749434d` already contains diagnostics tip
`151a504bb3a70d096974206308bad911b249d941`; main advances without replacing newer
code or resolving conflicts. The root checkout uses `main` again.

Pre-integration [compatibility run 34030594529](https://github.com/lukelave-boop/E3/actions/runs/34030594529)
passed all four jobs on that feature tip: Windows Python 3.10 core, Windows
Python 3.12 desktop, Linux/Pi serial and recovery, and Ruff. The consolidation
adds only these verification notes to the tested tree; no runtime code changes.

Completed development refs are removed after publishing the integrated main
tip. Detached worktrees, the existing 0.7.10 E3 DEV TEST target, local scratch
files, stashes, and the `archive/s1pro-z-homing-safety-2026-09-05` tag are retained.
This is branch consolidation, not filesystem cleanup. The previously recorded
Pi shutdown race and intermittent physical streaming stall remain known gaps;
consolidation and passing automated checks do not claim to resolve either.

## Active: desktop columns, percentage speeds, and Preview layout

The operator requested manually resizable columns throughout the desktop,
percentage speed presentation, and a readable initial Preview layout. All twelve
desktop column views now share Interactive headers, readable initial widths,
and native divider dragging/double-click fitting, including the last column.
Manual widths survive data refreshes for the lifetime of the view.

Job/layer/material/marking speed uses the running maximum work feed as 100%; Jog
uses the running maximum travel feed. Exact mm/min and the reference remain in
tooltips. Engineering limits stay physical values. Opening, refreshing, and
changing the display reference preserve exact saved feeds and do not silently
clamp over-limit data. Existing project/material schemas, G-code feed values,
machine safety checks, and primary/secondary serial behavior are unchanged.

Preview starts near an equal canvas/details split, puts operation names and
speed/power first, and uses compact tables for small jobs. Longer tables and
narrow windows scroll. Preflight titles/messages precede technical codes, and
the canvas/details divider remains draggable.

Offscreen mouse tests cover every column in all twelve views, divider
double-click, and width retention after refresh. Percentage tests use real
keystrokes for fractions and invalid input, preserve exact legacy feeds, and
check unchanged G-code on display-only round trips. The final Preview/speed
checks passed 51 tests, header-related checks passed 96, and the updated dock
harness passed all ten layout checks. Repository Ruff and compileall passed.
Rendered Preview was reviewed at 1320x820 and 900x680; a viewport-containment
test keeps the warning summary initially visible at 700x520 with six operations.

The initial local Windows Python 3.14 run passed 3,776 tests with 28 skips and
found ten outdated dock-harness fixtures (corrected above) plus one Pi auto-Home
shutdown race under four-worker execution. The final full run on frozen source
`5a6122b76bcf47109d9efc0ea8628edf4eb757ca` passed **3,800 tests, 28 skips**.

The separate shutdown race was reproduced deterministically: `_update_terminal`
persists `stopped` before clearing `_active_job_id`, while concurrent shutdown
tries to classify that still-active ID as `interrupted`. The job store correctly
rejects replacing a terminal outcome. The Pi code is unchanged by this desktop
revision; this needs a separate lifecycle correction and does not explain the
intermittent physical streaming stall. The final full-run pass does not resolve
this scheduling-dependent finding.

The operator reports that the 0.7.10 feature build looks good and has explicitly
approved pushing the desktop changes and verification notes to the public
development branch. This is general operator feedback, not an additional
controller or laser test record. Supported-version compatibility CI passed on
the published feature tip as recorded above.
The required Windows packaging script completed for **0.7.10**, source
`5a6122b76bcf47109d9efc0ea8628edf4eb757ca`, in the isolated
`readable-desktop-build` checkout. The native bundle guard passed and the frozen
app stayed alive for an isolated 15.2-second offscreen startup check with no
startup error or stderr output. The permanent E3 DEV TEST pointer was selected
atomically through `packaging/set_dev_test_feature.py` and matches that EXE's
adjacent version/revision metadata. Installed production E3 was not changed.
The operator feedback above is recorded separately from automated verification;
no additional real camera, controller, or laser verification is claimed.

## Active: upload/start status and progress

The operator reports START taking more than ten seconds and desktop screenshots
switching from upload/start to STATUS UNAVAILABLE / STATE UNKNOWN. The Pi
diagnostic update was deployed per operator confirmation; no new timeout
evidence or measured upload/start breakdown has been collected yet.

Code and loopback tests identify a shared-lock defect: coherent machine status
queried the durable job store while chunk fsync or finalize validation held its
transaction lock. The store now publishes a bounded committed observation under
a separate short lock after successful durable writes; machine/job status reads
that observation without disk I/O. Execution admission, byte integrity, START,
STOP, and recovery retain their durable checks. Machine-status response metadata
now comes from the exact sampled body instead of sampling controller state again.

Windows maintains a local submission phase separate from Pi job ownership and
machine authority. It displays acknowledged upload percentage, then verification
and starting without invented percentages. A recent-contact freshness gap says
CHECKING STATUS in amber; an explicit failed machine poll, lost contact, or
controller fault still takes precedence. Snapshot freshness, motion gating,
STOP availability, and accepted-job independence remain unchanged. Advancing
controller metadata requests an immediate monitor refresh. Timing records split
upload, verification, and START in the desktop log without program/token payloads.

With a test store lock held for 350 ms, the prior loopback status path waited
369 ms; the corrected path replied in 2.24 ms while the lock remained held.
Tests holding actual chunk fsync or finalize validation also keep machine and
job queries responsive while exposing only the previous committed record.
These are Windows loopback measurements, not Pi or physical controller timing.
The Pi-focused Linux checks passed 109 tests; final combined verification follows.

Secondary Air Assist classification previously serialized/hashed its mapping
twice even for ordinary G1 lines, repeated across independent safety analyses.
It now recognizes non-directive lines before that calculation; exact directive
and malformed/foreign-mapping rejection are preserved. An alternating five-run
Windows benchmark of a 9,006-line program produced equal ValidatedProgram values
and median preflight times 1.134 s before / 0.474 s after under concurrent load.
This measures local preflight CPU savings, not end-to-end physical Pi START.
The classifier/dialect/secondary integration checks passed 90 tests.

This existing feature branch now includes the verified serial diagnostics and
connection-retry correction alongside automatic Home and layer assignment, so
the next matched desktop/Pi handoff preserves those changes. Physical validation
remains pending for this revision.

Combined Windows Python 3.14 machine/Pi/desktop checks passed 602 tests with
two explicit POSIX skips. The final compact-panel/classifier checks passed 23
tests; repository Ruff and compileall passed. Desktop verification includes
offscreen widget interaction and reviewed rendered strips/progress bars.
No real camera, controller, laser, or interactive operator test was performed.

Compatibility run
[34027973127](https://github.com/lukelave-boop/E3/actions/runs/34027973127)
passed at 7ceeaeab2f9a1c7cc210f83e287eb23399d52ea7: Windows 3.10 core 3160 passed /
73 skipped; Windows 3.12 desktop 3767 passed / 25 skipped; Linux serial/session
411 passed; Ruff passed. The exact frozen Windows build is 0.7.8 at that revision,
produced with packaging/build_windows.ps1 in the isolated upload-start-build
checkout. Bundle validation and a 15-second isolated offscreen launch passed
with no startup errors, camera autostart disabled and hardware authority absent.
The permanent E3 DEV TEST pointer selects this exact build. The matched Pi
update is pinned to the same revision and includes a rollback tag; it was
syntax-checked but has not been executed by the agent. The normal installed E3
application remains unchanged. This development branch awaits operator testing.

## Active: automatic Home and object layer assignment

`codex/auto-home-object-layers` follows the operator's reported successful 0.7.0
Pi update and regular Windows application update. This report does not establish
new firmware/configuration measurements or validate the new behavior physically.

MachineService now owns conditional Home/park as part of one immutable prepared
job start, binding STOP, authorization, and session generations across the
sequence. Pi durable job ownership and duplicate-START handling remain in place.
Desktop explicit HOME_REQUIRED permits Start but still rejects direct arming.
Layer assignment is consistently selected-object scoped in Cuts rows, bottom
tiles, and the Cuts dropdown; each Objects-row dropdown targets only that row.
Selection refresh follows actual layer IDs, shared settings remain shared, and
assignment uses existing undo/persistence and generated-job invalidation.
Final interaction review added a regression for Output/Show checkbox focus:
these shared layer edits do not reassign shapes, and later explicit dropdown
assignment still works. The frozen candidate is rebuilt with this correction.
The affected desktop/trace regressions pass **41 tests** after this correction
and updating the trace-selection harness for active-layer presentation. Candidate
CI 33985655932 passed Windows 3.10, Ruff, and Linux; Windows 3.12 reported only
eight missing-active-layer-field failures in that old test harness (3705 passed).
The final candidate receives a fresh full compatibility run.

Source verification: Windows Python 3.14 affected regressions **601 passed**;
WSL/Linux Python 3.10 focused Pi/session/serial checks **202 passed** (one benign
pytest cache-permission warning). Repository Ruff and compileall pass. Desktop
coverage is offscreen widget interaction plus reviewed offscreen panel renders;
the exact frozen build and supported-version CI outcomes belong to the feature
handoff. Tests preserve the fail-closed legacy-status gate and cover per-object
assignment, undo/redo, persistence, distinct generated feeds, full automatic
Home, repeated jobs, and failed/cancelled starts. Pi socket tests pass for
connection loss during conditional Home and STOP cancelling the pending start.
No physical controller, camera, laser, or interactive operator test has been
performed for this feature yet. Required validation: Start from HOME_REQUIRED,
repeat from held READY_MOTION, STOP during automatic Home, failed Home, and
independent layer assignment through each dropdown/row/tile followed by Preview.

## Active primary serial timeout evidence

Production Windows/Pi 0.7.0 (`1afe4fb3`) intermittently stopped while streaming
ordinary F3000 G1 segments. Operator journals identify failed jobs e9153390,
5ed473c0, and 18db9cc9, with successful jobs between failures. The last case
correlates a Linux write accepting all 24 bytes at 13:34:03.840 with no further
read syscall in the remaining approximately 20 seconds of the capture, then
an acknowledgement timeout at 13:36:03.845. Recovery created a fresh generation
and required Home. The controller endpoint was ttyACM1 / Espressif Device by-id;
firmware identity was not recovered. These are physical failure observations,
not evidence that firmware, USB, temperature, or E3 is the root cause. The
capture omitted select/readiness waits and cannot rule out a blocked reader.

The `codex/serial-timeout-evidence` revision adds observational checkpoints to
POSIX reader/writer/queue delivery and primary receive dispatch. Before ACK
timeout unwinding, it logs one bounded JSON evidence record per session with
the exact command/sequence/generation, job progress, checkpoint ages/counters,
partial-byte evidence, and targeted thread code locations (no frame locals).
Snapshotting does not acquire serial/ingress operational locks or consume input;
busy diagnostic/ownership gates are reported without waiting. Cleanup cannot
replace the first record. No controller commands, timeouts, retries, arming,
reference, or stepper policies change. This is diagnostic instrumentation, not
a stall fix or watchdog; it only runs when the existing ACK timeout is reached.

Focused local verification: Windows Python 3.14, 189 passed / 2 POSIX skips;
WSL Linux Python 3.10, 54 passed (pytest cache permission warning only). Includes
missing-ACK job failure/abort, first-evidence retention, broken snapshot provider,
held ownership lock, blocked reader, partial reply and real PTY CR/CR/LF delivery.
Ruff and compileall pass. Additional Windows integration checks passed 112 tests
with two POSIX skips. Compatibility run 33988310114 passed Windows 3.10, Linux,
and lint; Windows 3.12 passed 3699 tests but failed the existing 1000-session
soak's successful three-frame query using a 20 ms deadline. A temporary probe
with 15 ms receiver scheduling delays exceeds that budget with both the baseline
and instrumented receivers; both succeed with a one-second deadline. Only that
soak success assertion now allows one second. Its explicit 1 ms missing-ACK
injection and every production deadline remain unchanged. Final reverification
is recorded below; deployment/physical validation remain pending.

The second compatibility run (33991051612) passed Linux (392 tests), Windows
3.10 (3111 passed / 72 skipped), and lint. Windows 3.12 passed 3699 tests but
exposed a separate existing connection-retry defect: recording only object ids
allowed an earlier failed transport to be collected and its id recycled for a
fresh third candidate. The retry guard could then stop after two opens. A
deterministic weak-reference/collection test reproduces loss of that identity.
The bounded retry loop now retains candidates and compares object identity;
reusing the actual same transport remains rejected. This affects connection
attempts, not an established job's ACK wait, and is not a mid-job stall fix.
The corrected Windows Python 3.14 machine/session/diagnostic checks passed
380 tests with two POSIX skips; focused WSL Linux Python 3.10 checks passed
67 tests (pytest cache permission warning only). Ruff and compileall passed.
Final compatibility run
[33991802258](https://github.com/lukelave-boop/E3/actions/runs/33991802258)
passed for b4c026d: Windows 3.10 core 3113 passed / 72 skipped; Windows 3.12
desktop 3702 passed / 25 skipped; Linux serial/session 392 passed; Ruff passed.
These are automated software checks, including offscreen desktop tests, not
physical controller, laser, or camera validation. The prepared Pi handoff pins
b4c026d3a1f835fc556f161c2553293331537763; no Windows rebuild is required.
The intermittent physical stall remains unresolved, and this development
branch is awaiting Pi deployment and operator evidence before integration.

The subsequent 13:50:07-13:50:12 raw trace shows the ttyACM1 reader repeatedly
returning empty 100 ms readiness waits. The reader was polling during that
window; whether the capture preceded recovery has not yet been confirmed.
It does not establish the controller/USB root cause.

The diagnostics are now included in this auto-Home/object-layer development
branch; production 0.7.0 does not include those features.

## 0.7.0 consolidation

The operator confirmed the final post-timing-fix STOP -> Home/park -> next-job
sequence on 2026-09-05 and requested consolidation into main as 0.7.0. Together
with the reported speed recovery, this closes that specific operator retest.
The Pi source was c016e1978a3e3a5f16b1356e9036b26acfe24008; Windows was frozen
0.6.202/a152b50. The previously recorded GRBL setup/settings identify this
evidence; firmware was not queried again, and no measured speed ratio was given.

Compatibility run 33980957659 finished with one identical failure on Windows
3.10, Windows 3.12 desktop, and Linux: primary Marlin's post-job M84 was missing.
History identifies 5165777's GRBL hold change as the accidental removal. The
correction restores acknowledged release only for the primary non-GRBL dialect
after successful Home/park. GRBL retains $1=255 and READY_MOTION; the secondary
Air Assist controller is not a target of this release command. A rejected M84
must fail the job, clear reference/arming, and retain the initiating diagnostic.
Both transcript outcomes pass locally. This Marlin correction is software
verified, not physically tested on a primary Marlin controller.

The 0.7 series uses immutable tag v0.7.0 as its commit-count baseline. The unique
S1 Pro Z-homing branch is excluded with operator approval and preserved at
`archive/s1pro-z-homing-safety-2026-09-05` (bffecea). The paused root serial EAGAIN
experiment and physical notes are excluded and preserved in the named local
stash `pre-0.7.0 paused serial EAGAIN experiment and physical notes`, with
matching file backups under ignored build/consolidation-0.7.0. Local Linux
release checks passed 356 tests.
Local Windows 3.14 full xdist run: 3692 passed, 26 skipped, one updater shutdown
timing failure (successful exit at 3.84 s exceeded a 3 s assertion); its full
11-test module passed on rerun. Ruff and compileall passed. These local results
do not replace the required Windows 3.10/3.12 compatibility checks.

Candidate CI 33981766662 exposed a runbook version-label mismatch after the
minor bump. The packaged runbook now identifies the 0.7 series. Old ignored
build-info.json in the local worktree had masked this under the runtime
metadata fallback; it was moved aside before rechecking the release version.
The seven version/runbook checks pass with the actual 0.7.0 runtime version.
The release compatibility record is
[run 33982196816](https://github.com/lukelave-boop/E3/actions/runs/33982196816).
Integration requires green Windows 3.10 core, Windows 3.12 desktop, Linux
controller-session, and lint jobs. This final documentation record changes no
production or test code after that candidate. Frozen build identity and its
isolated offscreen launch result are reported in the release handoff; neither
that check nor offscreen widget tests constitute a real camera/controller test.
Historical entries below retain their original context and are superseded by
this consolidation record where they describe earlier integration blockers.

Remaining audit work: automatic Home followed by the exact prepared job on
START, secondary lifecycle hardening, independent cooling-fan capability, and
broader failure-sequence physical validation. These are not part of 0.7.0.

## Active Pi status authority and repeat Home revision

Operator follow-up after deploying Pi `c016e1978a3e3a5f16b1356e9036b26acfe24008`:
reported that the correction solves the speed issue. The deployment screenshot
shows successful imports and active/running service PID 87415, with rollback
reference pi-before-receive-timing-20260905T172729Z. Windows remains 0.6.202.
No measured 1500/3000 cutting times or explicit post-update STOP/Home retest
result was provided, so this is reported symptom resolution rather than full
physical acceptance. The previously reported GRBL controller/settings and
verified source hashes identify the setup; firmware was not re-queried.
Compatibility run 33980957659 remains an integration blocker: lint passed,
Windows 3.10 and Linux failed, and Windows 3.12 was still running at this check.
Before another feature, close the remaining validation gaps and resolve CI;
the next planned feature remains exact prepared-job automatic Home on START.

New speed investigation after the successful 0.6.202 notification retest:
operator reports that changing the previewed feed from 1500 to 3000 did not
visibly change physical speed. Exact comparison geometry and cutting-versus-total
duration have not yet been confirmed. Production code/configuration is unchanged.
Local generation of a 30 mm ellipse emits 72 G1 segments with the requested
F1500 versus F3000. MachineService rejects excessive feeds instead of silently
clamping them. The streaming path waits for each ACK and a 10 ms quiet boundary.

Authenticated read-only Pi machine.status returned READY_MOTION, a successful
82-line powered job, and the configured Espressif Device by-id endpoint. Its
retained transcript shows approximately 15 short F1500 moves between 11:07:23
and 11:07:26, followed by Home/park. Post-job controller settings report
$110=$111=10000, $120=$121=500, and $1=255. The Pi advertises version 0.6.200
but revision `723b7eb7`, not the previously assumed deployment SHA; verify the
actual Pi checkout/source before attributing all local findings to deployment.
The operator subsequently supplied HEAD `3f3c25bc0b0d3cf4b90c2a3688e4eb5efbdab5de`
and exact SHA-256 hashes of service.py, serial_posix.py, and controller_receiver.py;
all three match that commit. Only the two local Pi config files are untracked.
The code identity is therefore verified despite stale advertised build metadata.

Code-derived timing flaw: PosixSerial._reader_loop holds _receive_lock across
a 100 ms select, while read_line(timeout=0) first acquires that same lock.
ControllerReceiver uses these supposedly nonblocking reads under _ingress at
admission and quiet-boundary checks. A local Linux WSL pseudoterminal probe of
the unchanged production transport measured 91.44 ms average zero-timeout reads;
the combined receiver probe exceeded its 25-second diagnostic deadline, with
the consumer waiting for _ingress and the receive owner waiting for the raw
reader's _receive_lock. A Windows queue-only fake did not model this raw-reader
lock and averaged 34.04 ms per ACK/quiet/end cycle. This demonstrates a missed
transport deadline/lock-contention defect, not proof that every observed speed
limit has that cause. No physical motion or controller command was initiated
by these probes; hardware rate/override changes and safety-check removal are
not proposed. Investigative script is ignored under build/investigate_speed.py.

Implemented Pi-side timing correction: raw readiness waiting moves outside
the queue/framing gate, and readiness is rechecked under the synchronization
gate before consuming bytes. The primary receiver registers pending consumer
work so the polling thread cannot repeatedly reacquire ingress ahead of it.
No ACK quiet interval, response ownership, STOP, Home, feed, arming, or controller
setting was changed. The same WSL probe now measures 0.04 ms zero-timeout reads
and 22.73 ms ACK cycles (44.0 lines/s). After the serial-only correction it still
measured 828.87 ms cycles, demonstrating why both cooperating layers matter.
These are local PTY timings with immediate fake ACKs, not physical Pi speeds.
See [serial receive timing](docs/SERIAL_RECEIVE_TIMING.md) for the cause, design,
regression risks, and operator validation. Windows receiver/session/remote and
shutdown checks pass 223 tests; a separate initial run passed 30 and explicitly
skipped 18 POSIX cases. Final Linux tests and deployment handoff follow below.
Keep the frozen Windows 0.6.202 bundle; this correction executes on the Pi.
The first broad Linux run passed 177 tests and failed three assertions in two
handshake fault fixtures: their 10 ms total command budget could fail at the
mandatory 10 ms quiet interval before reaching the intended fault. Those two
fixtures now allow 100 ms without changing production timing or expected fault
classification; all six affected cases pass on Windows. The relevant PTY
MachineService fixture now persists acknowledged $1 writes and asserts actual
job completion. Linux rerun results follow at handoff.
The rerun exposed the same insufficient budget in a third recovery fixture;
that test now also reaches its intended missing-$#-ACK failure before recovery.
Final Linux Python 3.10.12 POSIX/receiver/primary-event/controller-session run:
180 passed in 35.79 s, including the actual PTY transport tests. All seven
affected handshake/recovery fixture cases pass on Windows after those test-only
changes. Repository Ruff, compileall, and diff whitespace checks pass. The
existing full compatibility failures remain unresolved until the new CI run
completes; this is a Pi feature-test correction, not a main/release integration.
Physical 1500/3000 speed comparison and STOP/Home/repeat-job acceptance remain
pending. No Pi deployment or hardware motion was performed by the agent.
Pi candidate source is `c016e1978a3e3a5f16b1356e9036b26acfe24008` on
`codex/status-authority-home`; full compatibility run `33980957659` was
dispatched for that source. Guarded operator commands and the speed/STOP retest
are in ignored `build/PI_SPEED_UPDATE.md`; the extracted script passed Bash
syntax checking without execution. Windows remains the exact previously
selected frozen 0.6.202 build. The Pi configuration and paused root EAGAIN
experiment were not modified or included.

Operator acceptance follow-up for Windows 0.6.202 / `a152b50` on 2026-09-05:
reported Connect, Generate, Start, interrupt with STOP, then Generate and Start
again working without the previous error dialog. This records physical
operator-observed success for that sequence, not complete system acceptance.
The report does not specify the intervening Home sequence, so it does not
verify automatic Home on START or motion admission without Home. The hardware
is the previously reported GRBL setup; exact firmware/configuration and deployed
Pi revision were not independently re-read during this retest.

The preceding 0.6.202 PI NOT RESPONDING screen coincided with SSH reachable and
both service ports refusing connections. Operator-provided systemd output at
11:05:19 MDT showed MainPID=0, inactive/dead, Result=success, ExecMainStatus=0,
and NRestarts=0. After instructions to start the service, the operator attributed
the stopped service to their own action and reported the successful sequence
above. This connection incident is not evidence of a 0.6.202 client regression.
The full compatibility failures below still block integration/release. No
production code or frozen build changed for this acceptance record.

Operator follow-up on the 0.6.200 handoff: initially reported no problems, then
reported the requested consecutive small powered-job sequence worked. After
interrupting with STOP, homing, and requesting another job, the desktop showed
"Controller job failed: Job stopped" together with STATUS UNAVAILABLE / STATE
UNKNOWN. The operator clarified that the new job continued after the popup,
even before dismissing it. The originating Pi job UUID is not established.
Controller/firmware/configuration identity remains
the prior reported setup, not independently re-read for this observation.

Read-only follow-up investigation reproduced that DesktopController.poll_status
emits this generic failure for a stale `state=stopped` job, and can emit it twice
for the same UUID if finished_at changes. This is a demonstrated notification
classification/deduplication weakness, not proof of the physical incident's
cause. Code also marked every pending START as a lost response before sending
the request, and could reuse a previous terminal record when forming the new
starting record. Job reads lacked an independent lifecycle publication guard.

The Windows follow-up separates pending START from actual response loss,
creates fresh upload/start records, rejects job observations superseded by a
new lifecycle, and keeps raw controller diagnostics outside durable Pi job
identity. Desktop terminal errors require fresh terminal Pi records, identify
the job name/UUID, and deduplicate by UUID. Expected STOP is quiet; distinct
cleanup failures and actual failed/interrupted jobs remain visible. No Pi,
controller, Home, arming, STOP, or serial implementation changes are included.
Windows Python 3.14.4 focused remote-client, offscreen desktop job/reconnect,
shutdown, and Pi-owned protocol end-to-end tests pass: 179 tests. Final cache
freshness refinements pass all 81 remote-client/notification/shutdown tests.
Repository Ruff and compileall pass. These use fake controllers and loopback
protocols, not physical hardware; frozen build verification and operator
acceptance remain pending. Existing supported compatibility failures below
remain unresolved, so this branch is not ready to merge or release.

Follow-up frozen source: `a152b50b5c693720c4ab6892554885f2e4d43de5`, version
0.6.202, built separately under `.codex-worktrees/job-lifecycle-build` so the
running 0.6.200 bundle remains intact. The isolated offscreen frozen EXE stayed
alive for 15.29 seconds with no startup error or stderr. PyInstaller's module
manifest resolves both changed modules to this exact build worktree. Changed
Python files also parse with Python 3.10 grammar. No interactive GUI or new
physical validation was performed by the agent.

Follow-up compatibility run `33979147338`: Ruff passed. Linux passed 350 tests
and failed three: the two previously recorded $1/M84 fixtures, plus
`test_invalid_realtime_handshake_never_publishes_candidate[timeout]`, which
expected the status-timeout diagnostic but failed earlier at the quiet terminal
boundary. That controller/transport path is unchanged by this Windows follow-up;
the extra failure is not declared benign or resolved. Windows 3.10 passed 3,091
tests with 68 skips and 11 failures; Windows 3.12 passed 3,675 with 21 skips and
16 failures. Neither changed test module failed. Full-suite failures remain in
controller/serial transcripts, asynchronous motion/completion/STOP, Pi-server
integration, and secondary timeout recovery tests. They overlap prior baseline
failures but vary by run; no claim is made that every failure is harmless.
[Exact compatibility run](https://github.com/lukelave-boop/E3/actions/runs/33979147338)
remains red and blocks integration/release.

The required Windows packaging script completed successfully, including native
bundle validation and installer creation. The permanent E3 DEV TEST pointer now
selects exact 0.6.202 / `a152b50` at
`C:\Users\lukel\Documents\E3\.codex-worktrees\job-lifecycle-build\dist\E3\E3.exe`,
feature **STOP recovery and job status**. No currently running app was closed.
This follow-up is Windows-client-only; retain the previously deployed 0.6.200
Pi source. Operator retest: save/close the idle old app, reopen E3 DEV TEST,
then repeat a small job, STOP, Home/park, and a new job. Expected STOP must not
display a delayed failure for the new job; normal pending Start must not itself
mark machine status unavailable. Actual status failures remain possible and
are not hidden. Matching Pi logs are still required to attribute the reported
physical incident conclusively.

Branch `codex/status-authority-home` is isolated from `55741cc` in a separate
worktree. It includes independent machine/job observation freshness, coherent
job-record reuse, three-second machine-snapshot expiry, five-second authenticated
node-contact reporting, rejection of superseded observations and retired Pi boot
responses, bounded RPC failure diagnostics, and idle/disarmed explicit repeat
Home/park. Repeat Home invalidates reference before I/O and requires the full
held-stepper Home/park validation before READY_MOTION. STOP and controller
quarantine remain fail-closed. [Pi status authority](docs/REMOTE_STATUS_AUTHORITY.md)
records the contracts and physical validation procedure.

Prior-build operator evidence: Pi `55741cc` plus Windows 0.6.196 successfully
connected to the original Espressif Device by-id path (ttyACM1), homed/parked,
held READY_MOTION, completed successive powered circles, and stopped powered
motion/output immediately with Home required. A subsequent Home failed waiting
for `$$`; Pi status replies and service uptime continued, with contemporaneous
USB/undervoltage evidence. After removing the unrelated Espressif JTAG device,
Home succeeded but desktop PI OFFLINE flashes persisted, including with live
overlay off. These observations verify the reported prior-build sequences only;
they do not establish the cause of every timeout or acceptance of this revision.
The earlier experimental serial EAGAIN edit remains outside this worktree and
is not included. Automatic Home on START, secondary redesign, and independent
laser fan control remain separate work.

Verification: the full local run passed 3,666 tests with 24 platform skips and
five failures. Four were old queued/disabled-Home expectations updated to the
explicit idle-only contract. The final affected controller, MachineService,
remote/Pi server, and offscreen desktop run passes 552 tests. A subsequent
diagnostics-view addition passes all 33 projection/runtime-strip tests.
Repository Ruff and compileall pass. The remaining full-suite failure is the
previously recorded Marlin powered-completion transcript expecting M84; it is
unchanged here. Local runtime is Windows Python 3.14.4, not supported Windows
3.10/3.12 CI. Final build and supported CI evidence follow below; this revision's
physical acceptance remains pending. No production hardware was contacted during
this implementation. The branch is not ready to merge with compatibility red.

Final publication review additionally preserves coherent Pi job ownership in the
same machine-cache publication and retains prior durable ownership while legacy
job details refresh. The intermediate cache must never make a Pi-owned job look
locally owned or idle. Remote, Pi execution, and shutdown regression tests pass
115 cases, including two new intermediate-publication tests. Ruff/compileall
pass. The preliminary e66b1e0 Windows 0.6.199 package passed its isolated
15.18-second offscreen launch check; it is superseded by this ownership
correction and is not the operator handoff. Final frozen 0.6.200 uses exact
source 3f3c25bc0b0d3cf4b90c2a3688e4eb5efbdab5de.

Compatibility run 33975743576 tested e66b1e0: Ruff passed; Windows 3.10 reported
3,088 passed / 68 skipped / 6 failed; Windows 3.12 reported 3,664 passed / 21
skipped / 10 failed. Linux reported 343 passed / 2 failed (the older fixed-$1=250
pseudoterminal fixture and Marlin M84 expectation). Windows failures include
short fake-controller deadlines/event waits and incomplete-job assertions;
baseline run 33976246701 on deployed 55741cc is being compared before those
are classified. No green compatibility or production-readiness claim is made.

Baseline comparison completed: run 33976246701 on unchanged deployed 55741cc
reported Windows 3.10: 3,071 passed / 68 skipped / 10 failed; Windows 3.12:
3,651 passed / 21 skipped / 10 failed; Linux: 333 passed / 2 failed. The two
Linux failures are identical to e66b1e0. Windows reproduces overlapping
controller deadline/event-wait, secondary completion, and receipt/park timing
failures, with some differing failed tests across runs. This establishes an
unhealthy pre-existing CI baseline, not proof that every differing failure is
benign. Final source 3f3c25b (0.6.200) completed CI run 33976703955: Ruff passed;
Windows 3.10: 3,084 passed / 68 skipped / 12 failed; Windows 3.12: 3,667 passed /
21 skipped / 9 failed; Linux: 345 passed / 2 failed. New monitoring, repeat-Home,
and ownership tests passed. The Linux failures are the same two fixture issues;
Windows retains varying short-deadline/event/unfinished-job failures including
overlap with the unchanged baseline. Compatibility remains red, not waived.

Final build: `packaging/build_windows.ps1` completed successfully for 0.6.200 /
3f3c25b. Analysis records confirm the changed packaged modules come from this
isolated worktree. The exact frozen executable passed a 15.20-second offscreen
launch-only smoke with no early exit or startup-error report. Camera autostart
and motion were disabled, the controller endpoint was unselected, and app/data
paths were temporary. This is not an interactive GUI, camera, Pi, motion, or
laser test. Changed Python files parse with Python 3.10 grammar.

The permanent E3 DEV TEST pointer was atomically selected using
`packaging/set_dev_test_feature.py`. It selects this worktree's
`dist/E3/E3.exe`, version 0.6.200, revision 3f3c25b, feature
"Pi status authority and repeat Home". Adjacent build-info metadata matches.
The old running E3 process and the normal launcher were not replaced. The Pi
has not been updated by this implementation; operator commands and the first
idle/repeat-Home test are in `build/PI_UPDATE_AND_TEST.md` (local handoff artifact).
The script's Bash/Python syntax was checked without executing it on hardware.

## Active audit step 1: primary GRBL session authority

Branch: `codex/primary-session-authority`, based on local 0.6.196 revision
`5ebd15bf8675579ee150a99af27dc1cb7be37c66`. This source implementation adds
continuous primary receive ownership after the full private handshake. Idle
alarms, restart/framing events, and transport failures revoke exact-session
trust; queued unowned replies cannot acknowledge new commands. Admission and
write share one receive boundary. Arming, Home reference publication, and job
terminal publication respect already observed faults. STOP and quarantine use
bounded GRBL realtime abort before M5/close; normal successful jobs retain the
existing motion barriers and verified $1=255 hold. The original failure survives
cleanup and E3's own reset reply. Marlin ordinary/emergency policy is retained.

[Primary session authority](docs/PRIMARY_SESSION_AUTHORITY.md) records the scope,
GRBL untagged-ACK limitation, and physical acceptance sequence. Auto-Home/Start,
desktop/Pi snapshot design, secondary lifecycle, and independent fan control are
later audit steps. No Pi deployment or frozen feature build was made for this
step; the permanent DEV TEST pointer still selects the previous feature.

Verification: the full Windows suite completed with **3,656 passed, 24 skipped,
2 failed**. A Home/STOP cancellation-message regression was corrected afterward.
The final focused controller, receiver, machine, and GRBL transcript run passes
**397 tests**, including all 27 new receiver/event races and the 1,000-lifecycle
soak with no new surviving threads. That focused run excludes the sole unresolved,
pre-existing Marlin powered-completion transcript failure: it expects M84, which
the current implementation omits. Five stale GRBL transcript expectations were
updated to the existing held-reference contract. The final full run's other Pi,
remote, camera, desktop, and shutdown tests passed; the full suite was not repeated
after the focused cancellation correction and cleanup-test timing corrections.
Repository Ruff and compileall pass, and changed production sources parse with
Python 3.10 grammar. Runtime testing uses Windows Python 3.14.4, not the supported
Windows 3.10/3.12 CI tiers. Physical primary/Pi/laser/camera acceptance and the
Linux serial-specific checks remain unperformed. No hardware behavior is claimed
verified by these fake-controller tests or offscreen desktop tests.

## Active bounded persistent-secondary pre-start OFF recovery

Pre-start secondary OFF permits exactly one fresh-session recovery after a
persistent-session synchronization, write, acknowledgement, or framing failure.
The existing owner closes the uncertain session, reopens, settles, synchronizes,
and requires a new acknowledged `M106 S0` before primary streaming. Failure of
that sole retry preserves both bounded diagnostics and rejects Start. Air Assist
ON is never automatically replayed. Startup/restart, STOP, mapping validation,
and primary GRBL readiness/stepper-hold behavior are unchanged.

User-reported 0.6.195 physical evidence: first powered circle START accepted at
05:46:27 and completed at 05:46:37, retaining READY_MOTION. Second Start failed
on secondary OFF acknowledgement timeout without primary execution; the desktop
reported the preserved error and Pi recorded FAILED. Cleanup restored $1=250
and READY_HOME_REQUIRED. This verifies those observed prior-build behaviors.
The new recovery remains physically unverified.

Focused Windows secondary/controller integration, Pi server, and desktop shutdown
checks pass 100 tests. Repository Ruff, compileall, and diff checks pass. No full
pytest or hardware access. Frozen build/smoke verification is pending.

## Active Pi secondary pre-start OFF and Start-error correction

Pi Start now synchronizes idle secondary RX before a fresh acknowledged
`M106 S0` and uses the existing bounded framing-rejection reopen policy.
Startup/restart OFF and exact typed mappings remain unchanged. Failed Start
preserves bounded secondary diagnostics; cleanup STOP no longer manufactures an
operator STOP. Desktop rejection returns promptly and reports the error once,
including when controller cleanup invalidates its session. Physical retesting
remains required; the original physical exception was not retained, so idle RX
contamination or a framing rejection cannot be confirmed from that log alone.

User-supplied physical evidence at 51657773 records restart OFF, Home with
acknowledged `$1=255`, and READY_MOTION, followed by pre-start secondary OFF
failure and cleanup restoring `$1=250` / HOME_REQUIRED. No primary Start
transaction was recorded. This validates those observed prior-build transitions,
not this correction or successful powered execution. Motion code is unchanged.

Focused Windows Pi/remote/desktop checks pass 98 tests; secondary/integration/
desktop checks pass 48 tests (overlapping desktop selection). The focused MachineService/session/Pi/secondary/desktop selection passed
480 tests with 16 expected Windows POSIX skips before the final added cases.
Repository Ruff, compileall, and diff whitespace checks pass. Full pytest is
intentionally skipped. No physical hardware, camera, or Pi was contacted. Frozen 0.6.195 at dd2a0020acf010570144c7f91c8ce7a95ed19ab9 passed
the isolated offscreen 15.29-second launch-only smoke without early exit or
startup-error reports. Camera autostart and motion were disabled, the controller
endpoint was unselected, and user data paths were temporary. This was not an
interactive GUI or physical test. The permanent E3 DEV TEST pointer selects
that exact bundle. Operator verification remains pending.

## Active GRBL motion-readiness stepper-hold correction

`READY_MOTION` now requires a Home-established coordinate reference for the exact
controller generation and a controller-verified continuous GRBL stepper hold
(`$1=255`). Normal successful jobs keep that held reference, including after the
configured powered-job Home / park completion, so another job may start without
Home while the same trusted held session remains valid. Intentional motor release,
STOP, fault, quarantine, reconnect, restart, or uncertain controller communication
invalidates the reference and requires Home. No `$SLP` or `$MD` command is used.
This correction has automated verification only and remains physically unverified.

## Prior GRBL post-job motor-release correction

Physical validation established that a powered job and its automatic Home / park
completed successfully, after which this controller rejected `$MD` with `error:2`,
accepted `$SLP`, reported `[MSG:Sleeping]`, and stopped answering fresh `$I`
handshakes. GRBL cleanup now restores the configured validated finite `$1` value
and relies on normal GRBL step-idle release behavior. It does not send `$MD` or
use controller sleep merely to release motors, so unsupported nonessential
release extensions cannot turn a completed powered job and successful Home / park
into a generic controller-job failure. M5, Home / park, coordinate invalidation,
STOP, session quarantine/reconnect behavior, Air Assist, and ESP-IDF diagnostic
handling are unchanged. The correction remains physically unverified.
Focused Windows verification passes **409 tests** across MachineService, GRBL
dialect, and controller-session coverage. Repository Ruff, `compileall -q
laser_aligner`, and `git diff --check` pass. The complete repository pytest suite
was intentionally not run for this narrow correction. No Pi, controller, laser,
motion hardware, Air Assist hardware, camera, or serial endpoint was accessed.

## Active ESP-IDF diagnostic / GRBL serial multiplexing correction

Physical validation established that the primary ESP32 controller can emit a
well-formed ESP-IDF `E (...) tag: message` diagnostic, including ANSI color
framing, on the same serial stream while `$H` is active. The pre-correction
parser treated the observed `gpio_isr_handler_remove(480)` diagnostic as a
malformed GRBL homing frame, correctly quarantined the ambiguous session, and
successfully recovered on a fresh generation to `READY_HOME_REQUIRED` twice.
That recovery behavior is retained; this is physical evidence of the controller
output and prior compatibility defect, not physical validation of this correction.

GRBL receive handling now conservatively classifies bounded ESP-IDF
`E`/`W`/`I`/`D`/`V` log frames as `firmware_diagnostic`. Optional ANSI CSI
framing is removed only for classification and operator diagnostics. Recognized
frames remain in the bounded, generation- and transaction-labelled transcript,
but are neither payload nor acknowledgement, supply no homing-state evidence,
and cannot satisfy or extend a transaction deadline. Arbitrary `E` text,
`error:x`, `ALARM:x`, malformed frames, and realtime Home/Idle states retain
their authoritative behavior. Home still requires its existing terminal `ok`
or verified active-to-Idle fallback before coordinate, mode, optional park,
planner, and final-position validation can publish `READY_MOTION`.

Focused Windows controller-dialect, session, machine, transcript, and Pi-server
verification passes **467 tests**. The complete Windows four-worker suite passes
**3,608 tests with 24 expected platform or privilege skips**. No Pi, network service, serial endpoint,
controller, motion, arming, laser, Air Assist, camera, or other physical hardware
was accessed for the correction. The corrected build remains physically unverified.

## Active explicit-GRBL identity-payload compatibility correction

Physical diagnostics from the configured Pi/controller combination established that
six fresh serial generations completed `$I` with a clean `ok` in 0.012530–0.013399
seconds but returned no optional `[VER:]`, `[OPT:]`, or other identity payload. The
pre-correction handshake rejected each generation as an identity mismatch even though
the Pi configuration explicitly selected `machine.protocol = grbl`. This is physical
evidence of the controller's `$I` behavior and the prior compatibility defect; it is
not physical validation of the corrected build.

For an explicitly configured GRBL session, a clean acknowledgement-only `$I` now
records that identity payload is unavailable and proceeds to the existing complete
GRBL capability verification. It does not treat the acknowledgement as proof of GRBL.
Publication as `READY_HOME_REQUIRED` still requires acknowledged `M5`, a valid `$$`
response and required `$1` validation/repair, valid `$G` and `$#` reports, and a valid
realtime `?` status frame. Auto/unspecified protocol still requires positive identity,
contradictory positive identity still fails closed, and malformed or incompatible
later capability responses now report `controller.handshake_incompatible` rather than
an identity/configuration error.

Focused Windows controller-session verification passes **124 tests**, including
acknowledgement-only and normal `$I` success, malformed `$$`/`$G`/`$#`/`?` rejection,
auto-detection refusal, contradictory identity, stale-generation, STOP, reconnect, and
transaction-ownership cases. The wider controller-dialect, Pi-server, and remote-service
selection passes **264 tests**. The complete Windows four-worker suite passes **3,603
tests with 24 expected platform or privilege skips**. Repository Ruff, `compileall -q
laser_aligner` with an external bytecode cache, and `git diff --check` pass. No Pi,
serial endpoint, controller, motion, arming, laser, Air Assist, camera, or other physical
hardware was accessed for the correction.

## Active Windows frozen-startup hardening

The Windows build now sanitizes its PyInstaller environment before dependency
analysis and rejects the known conflicting root-level ICU/OpenSSL libraries in
the completed bundle. This prevents tools on the invoking process `PATH` from contributing
incompatible native libraries. The GRBL-hardening build at revision `a30f2e5`
failed before Qt startup because PyInstaller collected ICU 78 from the bundled
Codex/Poppler runtime; Qt 6 then loaded that `icuuc.dll` instead of the compatible
Windows system library and `PySide6.QtCore` raised `ImportError: DLL load failed
while importing QtCore: The specified procedure could not be found.`

Frozen startup import failures now preserve the original exception and write a
bounded diagnostic report to the per-user `logs/startup-error.log`, then show a
native Windows error dialog that directs the operator to rebuild or reinstall
the package. Source checkouts retain the existing PySide6 installation guidance.
Focused startup, build-guard, source, and recovery verification passes 26 tests.
The complete serial Windows suite passes **3,595 tests with 24 expected platform
or privilege skips** and has one unrelated failure in the unchanged desktop-menu
test: its `QMenu` wrapper is already deleted under the local PySide6 6.11.1
runtime, both in the full suite and when run alone. Repository source-directory
Ruff, `compileall -q laser_aligner` with an external bytecode cache, PowerShell
syntax parsing, and `git diff --check` pass.
No Pi, network service, serial device, controller, motion, arming, laser output,
or physical hardware was accessed while diagnosing or testing this correction.

## Active primary Raspberry-Pi-to-GRBL session hardening

The primary controller path now uses one explicit, generation-bound controller
session state machine across the Windows desktop, Pi RPC boundary, Pi-owned
`MachineService`, and POSIX serial transport. A connection is published only
after receive synchronization, controller identity, fail-off, settings/modal
checks, and realtime-state validation. Recovery always creates a fresh transport,
can publish only **Home required**, never homes or resumes automatically, and
keeps stale workers and cleanup bound to their original transport and generation.

STOP revokes job and arming authority before bounded exact-session fail-off and
close. Home, arm, Start, diagnostics, UI actions, and Pi mutations use explicit
state plus session/boot/client compare-and-swap metadata. The desktop has one
authoritative projection for labels, action enablement, and remediation. The Pi
job journal records terminal failures without retrying or resuming accepted work.
The POSIX owner now uses process locking, `TIOCEXCL` when available, strict UTF-8
framing, synchronized reopen, and descriptor-stable reads/writes.

The 60-case fault matrix is indexed in `docs/GRBL_SESSION_FAULT_MATRIX.md` and
includes deterministic races for reconnect while an old job worker unwinds,
stale cleanup attempting to close a replacement, and stale work attempting to
write it. Focused Windows verification passes **220 MachineService tests**,
**117 controller-session tests**, **156 Pi/RPC tests**, **28 desktop state and
reconnect tests**, and **22 strict transcript tests**. The complete Windows
four-worker suite passes **3,587 tests with 24 expected platform or privilege
skips**. Repository Ruff, `compileall -q laser_aligner` (with an external bytecode
cache), and `git diff --check` pass.

Windows cannot execute the 16 POSIX pseudoterminal cases. Ubuntu 24.04 Python
3.12 Fast Development CI run `33827402790` passes all **305 focused POSIX serial
and controller-session recovery tests** after correcting RX-lock starvation; its
Ruff and dependency/bytecode jobs also pass. No Pi, network service, real serial
device, controller, motion, arming, laser output, or physical STOP/recovery cycle
was accessed. Physical verification remains explicitly pending under
`docs/GRBL_SESSION_RECOVERY_VALIDATION.md`; software controls are not safety-rated.

## Active Pi secondary Air Assist serial framing correction

The Pi-local POSIX serial transport now owns an explicit pre-command receive
synchronization operation. After the secondary controller's startup settle
delay, it discards queued complete lines, any unterminated receive fragment,
and unread kernel RX bytes with `TCIFLUSH` before sending the unchanged exact
`M106 S0` initialization handshake. Receive framing, draining,
synchronization, close, and reopen share receive/lifecycle locking so data from
an old descriptor cannot acknowledge a command in a new logical session.
Output data is not flushed.

An `Unknown command` rejection during the initialization handshake closes the
untrusted session and permits exactly one reopen, settle, synchronize, and
`M106 S0` retry. A second rejection remains fail closed. Durable recovery still
uses the exact binding accepted with the prior job and is cleared only after an
acknowledged OFF; disabling the current profile affects only future jobs.

Focused Windows verification passes **84 secondary-controller, Air Assist,
Pi-owned lifecycle, recovery-store, and remote-node tests**. Targeted Ruff,
`compileall -q laser_aligner`, and `git diff --check` pass. The complete Windows
four-worker suite passes **3,418 tests with 19 expected platform or privilege
skips**. The new POSIX
pseudoterminal regression covers complete CR/LF/CRLF startup lines, invalid
UTF-8 and the exact unterminated `\x13\xfaBAD` fragment, plus bytes pending in
kernel RX, but remains unexecuted on Windows because POSIX pseudoterminals and
`termios` are unavailable; the available local WSL Python lacks pytest. No Pi,
network service, real serial port, controller, fan, motion, arming, or laser was
accessed. No new physical verification is claimed.

## Final feature integration cleanup

The authoritative independent Trace hole-area implementation, Camera Trace
Outer silhouette mode, and raster-native primitive recovery are consolidated on
`integration/final-feature-cleanup` from `origin/main` revision
`e0b0223d62d845c3297c3702bce75bf116f8658e`. Conflict reconciliation preserves
cooperative cancellation, independent inclusive object/hole limits, protected
background semantics, Full-detail and exterior-only topology, primitive
recovery diagnostics/fallback, native fitting, and the newer guided calibration,
Pi execution-policy, shutdown, Air Assist, STOP, profile, updater, and DEV TEST
behavior already on main.

Focused combined verification passes **319 Trace/raster/native/primitive tests**,
**210 calibration, setup, remediation, honeycomb, and profile tests**, and **147
Pi policy/execution, Air Assist, shutdown, STOP, updater, and identity tests**.
The complete Windows four-worker suite passes **3,416 tests** with **15 expected
platform or privilege skips**. Repository Ruff, `compileall -q laser_aligner`,
and `git diff --check` pass.

`feature/s1pro-z-homing-safety` remains intentionally deferred. Its isolated
implementation and focused tests are complete, but the branch predates Pi-owned
secondary Air Assist and creates a separate persistent serial owner for the same
Creality controller. Current architecture requires Z and Air Assist to share the
single `CrealityControllerOwner`; merging the branch unchanged would create
competing command paths. The branch is retained until that shared-owner design
and its focused concurrency, STOP, failure, and recovery tests are implemented.
No new physical hardware verification is claimed by this integration.

## Active Python 3.10 post-merge compatibility correction

Post-merge Windows CI run `33586179523` failed only because the test subprocess
for invalid E3 DEV TEST pointer installation exceeded its 30-second ceiling on
the Python 3.10 runner. The preceding PR-head Python 3.10 job passed, the PR-head
and merge revisions have the identical Git tree, and the exact affected test
passes locally under Python 3.10.20 in under one second. The test retains its
exact fail-closed rejection and no-write assertions while allowing 120 seconds
for cold Windows PowerShell/Python startup and endpoint scanning on a loaded CI
host. Production launcher behavior and all machine, calibration, shutdown,
Air Assist, STOP, and safety authority are unchanged.

The exact affected Python 3.10 test passes in **0.88 seconds**. The complete
CI-equivalent Python 3.10 base/non-desktop suite passes **2,716 tests with 62
expected skips** in **143.16 seconds**, and the complete Python 3.12 desktop
suite passes **3,270 tests with 15 expected platform or privilege skips** in
**194.76 seconds**. Repository Ruff, `compileall -q laser_aligner`, and
`git diff --check` pass.

## Active guided calibration and actionable preflight remediation

Machine Setup now places a compact state-driven **Goal / Do this now / Done
when** guide at the top of all six numbered tabs. Bed Mapping presents one
unified **Honeycomb frame** workflow: **1. Home, park & capture ruler overlay**
followed by **2. Detect & save honeycomb frame**. The ruler overlay and saved
frame report independent MISSING/CURRENT/STALE state. The second action stays
disabled until the active bed map owns a current ruler capture, successful
capture visibly identifies the next action, and the full-width controls retain
their complete text at the minimum dialog width through tested 100%, 125%,
150%, and 200% font-scale equivalents. **Clear ruler preview** changes only the
transient displayed capture. Explicit saved-frame removal and the
diagnostic-only three-hint fallback live under **Advanced / troubleshooting**.

Automatic four-edge review now offers **Save honeycomb frame**, **Try again**,
and **Cancel**. Only Save calls the existing persistence path; retry and cancel
clear the candidate without making it current. A saved automatic frame becomes
CURRENT immediately and remains CURRENT after restart when its bed map,
configured span, teaching-image bytes/metadata, and support-frame bindings are
unchanged. Invalid saved-reference files and stale teaching bindings now expose
stable reason codes and their exact technical reason without decoding image
pixels or changing execution authority.

Qt-neutral `PreflightFinding` values carry immutable ordered resolution steps
and stable navigation target/label strings. Calibration and coordinate blockers
select camera, lens, base-map, physical-span, saved-frame, work-area, guarded-
polygon, or profile-binding recovery from structured reason codes rather than
display prose. The desktop shows a numbered **How to fix** section, retains the
technical reason, dismisses the blocked report, and maps navigation through a
fixed allowlist to the relevant Setup tab or Machine Manager field. Navigation
performs no Home/park, capture, motion, calibration write, arming, or laser
action. Navigation-only Machine Setup opens also suppress automatic pending
lens-evidence indexing until the operator explicitly chooses an evidence
action. Saving calibration evidence invalidates stale prepared jobs and
preflight reports through the existing `calibrationChanged` path.

The guided-calibration build at revision `097b8fdd654233e096dfe99aae3fe94105f16373`
was physically/UI validated by the operator before synchronization. The clearer
numbered Bed Mapping flow, ruler overlay, automatic detect/save flow, explicit
**Save honeycomb frame** dialog, immediate CURRENT state, persistence of CURRENT
after restart, and minimum-dialog button layout were accepted. That campaign did
not require repetition when the already validated feature was merged forward.

After merging authoritative main revision
`d409ead3938435ad380ada87a79821f1181eb3b7`, focused calibration, persistence,
preflight, navigation, Pi-policy diagnostic, and desktop startup/shutdown
verification passes **404 tests** in **191.07 seconds**. The complete Windows
four-worker repository suite passes **3,270 tests** with **15 expected platform
or privilege skips** in **241.61 seconds**. Repository Ruff,
`compileall -q laser_aligner`, and `git diff --check` pass. The synchronization
adds no new physical behavior claim beyond the operator evidence above and the
separately recorded later Pi-policy physical verification. Calibration
mathematics, acceptance thresholds, detection mathematics, guarded output
limits, machine authority, motion behavior, STOP, shutdown, and laser/Air Assist
authority remain unchanged; the software guidance is not safety-rated.
## Permanent Windows feature-test launcher

The pointer-driven **E3 DEV TEST** launcher is implemented and installed at
`C:\Users\lukel\Documents\E3 Dev Test\E3 DEV TEST.exe`, with its validated
pointer beside it and a dedicated `C:\Users\lukel\Desktop\E3 DEV TEST.lnk`.
The launcher and shortcut use the explicit `E3.DevTest` AppUserModelID and a
separate orange DEV icon. The normal E3 executable, implicit process identity,
icon, and Desktop shortcut remain unchanged. The normal shortcut SHA-256 stayed
`657FC4B36FC34BF0562E793A448637BD2B37949D8187C3B473040535F325E839`
before and after installation.

The permanent launcher is a one-file Windows GUI-subsystem executable (PE
subsystem 2), is 9,553,388 bytes, and has SHA-256
`1828B10B2A96E9A032428E650C463D9AB9104BBF4739ED3F05BF3CAF7677232B`.
It strictly accepts exactly the five documented pointer fields, binds version
and revision to adjacent packaged Windows build metadata, starts only the
selected absolute EXE through a sanitized external-process boundary, and never
falls back to production. Pointer installation and later selection use the same
validator and atomic writer. The Windows updater boundary strips every
`E3_DEV_TEST*` variable so a production restart cannot inherit DEV identity.

The initial selected feature is **Outer silhouette**, version `0.6.161`, branch
`feature/trace-outer-silhouette`, exact frozen revision
`45f428ac547f039988afbb3da2a0dd0f0e2d707a`, at
`C:\Users\lukel\Documents\E3\.codex-worktrees\trace-outer-silhouette\dist\E3\E3.exe`.
That EXE is 8,730,791 bytes with SHA-256
`514B7D6A9EA03362066FAB24ABE638183790BC27DAE503142BADA5BF4C8959A5`;
its adjacent schema-1 metadata records the same version and revision. The final
bundle was rebuilt with the Codex Poppler directory removed inside the Python
build process and contains zero `icu*.dll` files.

Focused Windows automation passes **61 tests** across launcher validation,
identity, desktop sources/icons, and update launching. Repository Ruff on every
touched Python file, `compileall -q laser_aligner packaging`, and
`git diff --check` pass. Interactive Windows process checks established all of
the following:

- the permanent launcher starts the configured frozen EXE, which remains live
  with title `E3 DEV TEST — Outer silhouette — v0.6.161 — Untitled`;
- a normal launch of that same bundle remains live beside it with title
  `E3 Positioning System 0.6.161 · build 45f428ac — Untitled` and is not closed
  or replaced;
- neither launch creates a new `conhost.exe` process;
- the live 32-pixel window icons differ in 980 of 1,024 pixels, with 266 orange
  DEV pixels versus 4 in the normal icon;
- the DEV environment reaches the pre-Qt AppUserModelID assignment and a live
  Qt window, while the matching shortcut property is exactly `E3.DevTest`;
- a copied launcher with no pointer shows the native
  `E3 DEV TEST — Launch failed` dialog beginning
  `No valid current feature build is configured` and names the missing fixed
  pointer path; and
- changing only a temporary `current-feature.json` selected two different
  frozen GUI probe paths in sequence while the launcher SHA-256 remained
  unchanged.

Taskbar pinning was deliberately not automated. The permanent executable and
matching shortcut are ready for the operator to pin, but an actual persistent
pin/relaunch cycle remains a user action. The live smoke used an isolated local
profile with camera autostart disabled and every saved machine's
`allow_motion` forced false. No Pi, camera, controller, motion, arming, laser
output, job streaming, or physical hardware behavior was exercised or verified;
the Pi was unavailable, and no connection was attempted. These identity and
launcher controls are not safety-rated.
## Active Camera Trace Full detail / Outer silhouette selection

Camera Trace now exposes **Trace detail** immediately above **Purpose**, with
**Full detail** as the backward-compatible default and **Outer silhouette** as
an explicit operator choice. Full detail retains the synchronized hierarchy
behavior: an exterior plus holes, islands, and deeper descendants form one
indivisible review candidate. Outer silhouette emits only the true external
closed boundary of each disconnected retained foreground root. It does not use
a convex hull, bounding box, morphological closing, gap inference, or component
merging, so an exterior-connected notch or U-shaped opening remains part of the
output boundary and disconnected roots remain separate candidates.

The source-neutral `RasterContourOutput.OUTER_ONLY` route is strengthened into
a genuine exterior-only pipeline. Preview, exact, and native-forest extraction
use bounded `RETR_EXTERNAL` work when Outer silhouette is requested, rather than
building a `RETR_TREE` and discarding children afterward. Ignored internal
contours therefore do not consume contour, raw-point, fitted-segment, fitting,
or topology budgets and cannot veto a valid exterior. The exterior itself still
passes the unchanged closedness, finite-coordinate, work-area, source-edge,
fitting-tolerance, ambiguity, and native-complexity checks. Full detail continues
to use its existing `RETR_TREE` hierarchy and limits.

The exact cleaned binary **Mask** remains immutable evidence after eligibility,
thresholding, foreground-component cleanup, and independent hole-area cleanup.
Trace detail changes only which Mask boundaries become vector geometry. Surviving
enclosed holes may therefore remain visible in Mask while Outer silhouette's
candidate overlay and native result contain one exterior subpath. The hole Min/
Max settings are retained and never overwritten. Object Min/Max area and Min
width/height retain their numeric values; Full detail's post-fit area remains its
legacy even-odd candidate area, while Outer silhouette's post-fit area describes
the emitted exterior silhouette.

Manual and bounded-Auto **By contrast** support both detail modes through the
shared raster vectorizer. Top-level Auto propagates Outer silhouette through its
dark-raster, light-raster, and Color attempts. Explicit/Auto Color uses external
root extraction in Outer mode and deliberately skips washer recognition because
that classifier enumerates child contours; thresholding and color matching are
unchanged. Grid keeps its specialized Full-detail behavior: the Trace-detail
control is disabled while Grid is active, its effective option is Full, and the
operator's saved selection is restored when Grid is disabled.

Trace detail is a QSettings preference, not a project-schema field. Missing or
invalid stored preferences resolve to Full detail. Only objects created from an
Outer silhouette result receive `trace_detail = outer_silhouette` provenance;
legacy Full/Grid object metadata remains byte-for-byte compatible. Extraction,
root processing, native fitting, result publication, and Create retain cooperative
cancellation, including rejection of late cancelled Outer results. Diagnostics
are bounded and record the detail mode, external/output root counts, area basis,
whether child contours were enumerated, and the exterior/root-filter/work-area/
complexity failure stage without inventing ignored-child failures.

Windows automated verification passes **397 non-overlapping focused Trace,
silhouette, hierarchy, Mask, preference, overlay, Create, and cancellation tests**
(264 UI/Trace tests in **231.22 seconds** plus 133 core raster tests in **23.36
seconds**). The bounded desktop-shutdown regression passes **514 tests** with
**2 expected Windows skips** in **61.60 seconds**. The complete four-worker
repository suite passes **3,253 tests** with **15 expected platform/privilege
skips** in **148.36 seconds**. These are deterministic Qt-free/offscreen tests,
not physical camera, controller, motion, or laser validation.

Windows development packaging completed from verified implementation commit
`dcef18e31ab099d6c4b402eea70b58d64b284394` as version `0.6.161` using
Python 3.14.4, OpenCV 4.14.0, PySide6 6.11.2, PyInstaller 6.22.2, and Inno
Setup 6.7.3. The frozen `build-info.json` records that exact revision. The
private machine-seeded `E3-Trace-Outer-Silhouette-Setup.exe` installer is
250,696,523 bytes with SHA-256
`B0DE921A1E16A4EC9298BD1AD3EFD37E5DA220F7A68AC904559437DC8AAB9A50`.
Four unrelated Codex-runtime Poppler DLLs discovered through the build host were
identified by their recorded source paths, removed from the generated bundle,
and excluded by recompiling the installer; the final bundle contains no
`icu*.dll`, `libcrypto-3-x64.dll`, or `libssl-3-x64.dll`. A hidden launch with
isolated temporary user state remained alive for the full 12-second smoke window
without early failure, after which the test process and temporary state were
removed. This is a frozen launch-only smoke, not an interactive GUI, physical
camera, controller, or Close-timing test.

Physical validation remains pending. The first fresh reflective-wrench A/B run
should use **By contrast**, **Auto threshold** (the recent physical scene chose
approximately 195), **Minimum area 50 mm²**, **Maximum area 8,000 mm²**,
**Minimum hole area 500 mm²**, **Maximum hole area No maximum**, and **Outer
silhouette**, then compare Full detail on the same fresh capture. Expected Outer
behavior is the same cleaned Mask evidence, one separately numbered wrench
candidate following the external profile, no enclosed-reflection subpaths, and
a usable exterior native vector. Software controls are not safety-rated.
## Active independent Camera Trace hole-area filters

Non-grid Camera Trace Contrast and Auto's dark/light raster attempts now separate
foreground-object review from enclosed-hole cleanup. The Trace Object filters are
ordered **Minimum area**, **Maximum area**, **Minimum hole area**, **Maximum hole
area**, **Minimum width**, and **Minimum height**, all area values use mm², and the
hole tooltips describe enclosed holes rather than object size. Hole controls are
available for non-grid Auto/Contrast and inactive for Grid and explicit Color.

Minimum object area first removes source-resolution connected foreground
components, including nested foreground islands. Maximum object area later
rejects complete post-vector root candidates above its inclusive limit.
Independently, enclosed background components below the minimum hole area or
above the optional maximum hole area are filled; holes exactly on either bound
or between them are preserved. `None` represents no maximum. The external
border-connected background is never filled. Background connected to hard-
ineligible pixels is equally protected and excluded from filterable-hole counts.
Cleanup changes the exact production Mask before detail-selected contour
extraction and native fitting. Full detail uses the established 4× `RETR_TREE`
hierarchy, so preserved holes retain normal descendants and deliberately filled
holes may absorb nested foreground islands into the parent. Outer silhouette
uses only external contours from that same cleaned Mask. Maximum hole area never
acts as a root/object filter.

`geometry.foreground.clean_foreground_components` remains backward compatible
while accepting independent minimum and maximum hole areas. Its detailed companion
returns bounded counts for raw, preserved, below-minimum-filled, and above-maximum-
filled holes. `RasterVectorizationOptions`, mask previews, quick/exact pixel and
asset results, metadata, Camera Trace results, and Auto raster-attempt diagnostics
carry the effective physical range and aggregate counts without retaining a
per-hole list. Existing source-neutral callers that omit the new limits still use
minimum feature area as minimum hole area and no maximum, preserving imported-
raster defaults.

Legacy Trace options and QSettings with no hole fields migrate once: minimum hole
area copies the saved minimum object area and maximum hole area becomes **No
maximum**. Persisted values are explicit thereafter, so later object-area edits do
not recouple them. Validation rejects non-finite, negative, inverted, or out-of-
widget-bound ranges rather than swapping or clamping them.

Windows Python 3.12.13 verification on the synchronized integration worktree
passes **349 focused Trace tests** in **67.07 seconds** and **512 bounded-shutdown
tests** with **2 expected Windows skips** in **51.95 seconds**. The complete
four-worker repository suite passes **3,225 tests** with **15 expected
platform/privilege skips** in **193.41 seconds**. Repository Ruff,
`python -m compileall -q laser_aligner`, and `git diff --check` pass; the diff
check reports only Git's existing LF-to-CRLF notices. Focused regressions prove
that cancellation during source-mask hole cleanup or later native fitting
publishes no accepted Trace result, and that both the controller and main-window
guards prevent a late cancelled result from publishing or creating project
geometry. This is deterministic Qt-free/offscreen automated verification, not an
interactive camera test.

Windows development packaging completed from synchronized implementation commit
`0f237489ac73823c08cbe3c5ae92b49ed8201dc9` as version `0.6.159`. The frozen
bundle's `build-info.json` records that exact development revision, the generated
`E3-Trace-Hole-Area-Setup.exe` installer is 215,121,993 bytes with SHA-256
`F7159E441CDD40E64C041604F0DCEEA7016788DA4A4CEFBBF9316B5DD2F85B2B`, and the
bundle contains no `icu*.dll` files. A hidden launch with isolated temporary user
state remained alive for the full 12-second smoke window without early failure.
Hidden mode exposed no main-window handle, so the process was stopped after this
launch-only smoke; this is not an interactive GUI or frozen Close-timing test.

This feature does not change primitive recovery, Straighten, camera
normalization, exposed-bed suppression, the Auto threshold-selection algorithm,
Grid/Color detection, project schema, planning, motion, Air Assist, Pi execution,
homing, arming, or laser-output authority. The synthetic mask and offscreen tests
do not constitute physical validation; the reflective wrench still requires a
fresh recorded camera run. The recommended first settings are **Minimum area 50
mm²**, **Maximum area 8,000 mm²**, **Minimum hole area 500 mm²**, and **Maximum
hole area No maximum**.
Exercise a finite maximum-hole value once before returning it to **No maximum**.

## Active bounded desktop shutdown correction

Accepted desktop Close now starts one monotonic four-second shutdown deadline.
The window arms a process-exit watchdog at the moment Close is accepted, before
state persistence or runtime teardown, so a non-cooperative Qt worker cannot keep
the E3 process alive past the deadline. This watchdog is an exit-only fallback;
the normal path cancels work, drains the desktop pool for at most one second,
stops the runtime under the same absolute deadline, and exits through Qt in the
ordinary way. `QThreadPool.waitForDone(-1)` is no longer used.

`RemoteCameraService` tracks every connecting or active request socket under a
lock. Address resolution runs through a daemon helper while the request worker
polls the shutdown generation, so even blocked platform DNS cannot retain a Qt
worker. Desktop shutdown latches cancellation and closes tracked sockets, waking
blocked fresh-frame, precision-burst, control/snapshot, send, and receive work.
The ordinary operation-grade camera timeouts are unchanged. Retained and labeled
`FunctionTask` wrappers remain alive until their runnables return, but their
success, failure, image, result, and busy-state publication is suppressed once
shutdown begins. Camera Trace, native fitting, raster conversion, and toolpath
generation receive cooperative cancellation checks through their CPU-heavy
loops.

Remote machine shutdown is separate from ordinary Disconnect. Only freshly
observed idle state permits one best-effort `machine.disconnect` attempt; an
empty or stale observer cache detaches without assuming the Pi is idle. Address
resolution, connect, authentication, capability check, and RPC share a maximum
0.75-second shutdown allowance; failure logs and detaches without retrying under
the normal 130-second operation timeout. An accepted or
ownership-uncertain Pi job detaches immediately and sends no RPC, STOP, `M5`,
reset, hold, Air Assist OFF, or controller Disconnect. The recent idle
Disconnect generation correction and all ordinary operation timeouts remain
unchanged.

Automated focused coverage reproduces blocked 36-second fresh-frame,
precision-burst, and control/snapshot calls; blocked address resolution and
socket creation/connect/send/receive races; an unreachable idle Pi, stale Pi
observer state, and slow-drip machine protocol; the combined blocked-camera plus unreachable-Pi
case under one shared deadline; stuck Qt-pool work in a subprocess; an updater
launch preceding blocked close preparation; late desktop callbacks; CPU
cancellation; stale/late Pi monitor races; and accepted/uncertain Pi-job
non-destructive detach. The final Windows Python suite passes **3,170 tests**
with **15 expected platform skips** in four-worker execution; repository Ruff,
`compileall -q laser_aligner`, and `git diff --check` pass.

Windows development packaging completed from shutdown implementation commit
`9687373aedee893c01d3cc6f9fb4efb15fa276a9` as version `0.6.156`. The final
windowed bundle and private machine-seeded development installer were rebuilt
with the unrelated Codex Poppler directory removed from the build process
`PATH`; the bundle contains no foreign `icu*.dll` files and launches
successfully. On 2026-08-31, accepted main-window `WM_CLOSE` to actual process
termination was measured on that frozen build with the configured hardware
profile as follows:

- ordinary disconnected state, with the camera and machine services offline:
  **279.9 ms**;
- 50 ms after invoking the exact **Refresh camera** control against the
  unreachable camera: **222.0 ms**;
- 50 ms after opening Trace and invoking its exact **Detect objects** control:
  **230.4 ms**;
- 50 ms after invoking **Connect machine** against the unreachable Pi service:
  **226.5 ms**; and
- combined camera Refresh plus unreachable-Pi Connect: **316.0 ms**.

Every performed frozen-build case was below 5 seconds and below the normal
two-second target. The Pi host answered ICMP in 7-8 ms and exposed its expected
Raspberry Pi MAC address, but TCP ports 8765 and 8766 remained closed throughout
the acceptance window. A live-camera-enabled close and an idle Pi-reachable
Disconnect therefore remain physically pending. The Trace control path was
started, but no live-image native-fit workload could be established while the
camera service was unavailable; its CPU cancellation evidence remains
automated. No physical controller motion, arming, laser output, accepted Pi job,
or Air Assist action was performed, and the software shutdown controls are not
safety-rated.

## Active physical Pi execution-policy mismatch correction

The physical **Home and start job** failure reported on 2026-09-01 is isolated
to execution-policy schema drift. The selected Windows feature build is
**Guided calibration remediation**, version `0.6.162`, revision
`097b8fdd654233e096dfe99aae3fe94105f16373`, whose base includes the current
25-field execution profile. Its saved active machine normalizes Air Assist to a
trailing `None`. An authenticated, controller-inert Pi-owned job probe using
only `G21`, `G90`, and `M5` was finalized but never started: the Pi rejected the
current 25-field digest
`ec4dbd1d5e30068ae126ea74034b93398e58b2d64d25e7f211d92a24d14f141f`
and accepted the corresponding legacy 24-field digest
`91b593c46e5b09814cd168b9fb661e4769f885265237d33043959b3406846c4f`.
Both temporary job records were deleted.

Because the Pi independently re-preflights the exact uploaded bytes before
FINALIZE, that acceptance proves all original normalized policy fields match:
backend and protocol; process and motion gates; homing behavior; work-area
bounds; laser margin, offsets, and power ceiling; feed ceilings; arming timeout;
photo position; configured guarded polygon; and the probe's absent job polygon.
The exact difference is structural: Windows has field 25
`air_assist.mapping = None`, while the running Pi has no field 25. Authenticated
capabilities and status independently show the pre-Air-Assist node surface. The
failure occurs before controller connection, Home, motion, arming, laser output,
or Air Assist output.

Authenticated shell audit then verified the exact installed unit as
`e3-hardware-node.service`, with `WorkingDirectory` and imported source under
`/home/greenhouse-climate/Projects/laser-camera-aligner`, production Python at
`.venv/bin/python`, and config
`/home/greenhouse-climate/Projects/laser-camera-aligner/config/pi-hardware.json`.
The pre-update checkout was tracked-clean `main` at
`ac9e123b1a4038e00a1ed19a380354b5aa0aab89`; its only untracked files were that
config and its existing `.bak`. The service process had started after that
commit and imported directly from the same checkout. The raw and typed Pi
configuration had no Air Assist field, and its exact 24-field runtime profile
matched the inert probe result. The bridge credential was checked only for
valid presence/length and was not printed.

The active Windows saved machine was also stale relative to the documented rig
intent: it had Air Assist disabled, while the intended matched mapping is
`secondary_marlin_fan` at 115200 baud on Pi-local endpoint
`/dev/serial/by-id/usb-1a86_USB_Serial-if00-port0`, with the primary controller
remaining GRBL. That configuration difference did not cause the reported
24-versus-25-field rejection.

With authenticated `job.active = null`, the Pi config was copied byte-for-byte
to `/var/backups/e3/pi-hardware.json.20260902T021345Z`, the complete 34 MB Pi
data directory was archived as
`/var/backups/e3/data.20260902T021345Z.tar.gz`, and recovery branch
`pi-preupdate-20260902T021345Z` was created. The data archive is 33 MB with
SHA-256
`50dac0919750fe60514b26fa84465798e64e65ee83bb09d2752aaa62086825ed`.
The service was stopped, the clean checkout was fast-forwarded to authoritative
`origin/main` revision `8ce92ee57454afe36dac8a27ce0485ede215eeae`, and no
dependency manifest changed. `pip check` and `compileall -q laser_aligner`
passed; the production venv intentionally has no pytest, so no development
packages were installed merely to run Pi-local automation.

While stopped, the Pi config received only the intended four-field Air Assist
mapping. Both serial-by-id endpoints resolved (`ttyACM0` primary, `ttyUSB0`
secondary). E3 DEV TEST Machine Manager then saved the identical mapping through
the supported Windows saved-machine path, and the exact v0.6.162 build was
relaunched after that save. Windows and Pi now independently normalize the same
secondary profile, including `M106 S255`, `M106 S0`, and mapping digest
`e5f4015545f71910e71441b0e702fd685bf6a6142398dc3069813ffd98a4292f`.
Their no-job-polygon execution-policy digests both equal
`990313a9ca97ac580a8a4f171b26c01b7685a5ea4be8a157984c9c9cd936c424`;
with the authoritative configured polygon also used as job authority, both
equal `743d88d293df873eb98dc281f063070baf2d6200dce56bf2903d15e821417387`.

The current correction branch adds optional authenticated diagnostics under the
new `pi-execution-policy-diagnostics-v1` capability. A supporting client sends
the bounded canonical diagnostic preimage only for FINALIZE and START. The Pi
recomputes and requires its SHA-256 to equal the already-authoritative submitted
policy digest before comparing it with its independently computed local profile.
Mismatch logs contain only fixed server-owned field labels such as
`machine.work_area.x_max` and `air_assist.mapping`; no field values, G-code,
credentials, authorization phrases, endpoints, or client-provided labels are
logged. Malformed, oversized, unbound, or drifted diagnostics fail closed before
controller writes. Older clients remain accepted by a new node, and new clients
omit the optional field when an older node does not advertise the capability.

Focused automated verification passes **120 tests** across the remote client,
Pi server/service, Pi-owned end-to-end execution, durable job store, and remote
node. The complete four-worker Windows suite passes **3,217 tests with 15
expected platform skips**. Repository Ruff passes with `--no-cache` (the normal
cached run encountered pre-existing inaccessible worktree cache directories),
`compileall -q laser_aligner` and `git diff --check` pass, and independent safety
review found no fail-open path or actionable correctness issue. These are
simulated and controller-inert checks.

The updated Pi service restarted successfully at revision `8ce92ee...` with PID
83934 and a new boot ID; camera and authenticated machine services became
available, no job was active, the primary controller remained disconnected, and
the laser remained unarmed. Startup opened the configured secondary controller
only for the required OFF initialization, but the Marlin response contained
startup garbage prefixed to the echoed `M106 S0`, which was rejected as an
unknown command. The node therefore logged
`Secondary Marlin fan startup OFF was not acknowledged`, remained
`secondary_air_assist.ready = false`, and kept Air Assist job START degraded.
This is the next distinct fail-closed blocker. No retry, controller Connect,
Home, motion, arming, laser output, Air Assist ON transition, job FINALIZE, or
physical START was attempted after it appeared.

The current honeycomb/calibration evidence was hashed before investigation and
has not been edited. In particular, `bed_calibration.json`, the automatic
four-edge-fit `honeycomb_support.json` (191 mm span), both detection images, and
both visual-reference files retain their pre-investigation contents. Honeycomb
state is not an execution-policy input and is not the cause of this failure.

## Active Pi-owned secondary-controller Air Assist correction

Work on `feature/air-assist-output` retains the existing binary
`OperationLayer.air_assist` project setting, Cuts / Layers checkbox, persistence,
Undo/Redo, and Material Recipe authority. Imported LightBurn operations still
begin output-disabled. The project schema is unchanged, and all built-in machine
profiles remain Air Assist-disabled.

`MachineSettings.air_assist` is a constrained saved-machine mapping with
`mode`, `fan_index`, `port`, and `baudrate` fields. In addition to the existing
`disabled`, same-primary-controller `grbl_coolant`, and `marlin_fan` modes, this
branch adds `secondary_marlin_fan`. That E3 mapping keeps the primary laser and
motion controller explicitly GRBL while the Pi owns a separate persistent
Creality/Marlin serial connection. Its verified endpoint is
`/dev/serial/by-id/usb-1a86_USB_Serial-if00-port0` at 115200 baud, with
`fan_index = 0`. Windows stores that Pi-local endpoint as opaque configuration
and never opens it. The currently persisted Windows primary endpoint remains
the GRBL `e3bridge://192.168.5.18:8765` endpoint at 115200 baud; the exact
Pi-local primary-controller serial path has not been confirmed and must not be
inferred from the secondary path.

The secondary mapping is deliberately exact: ON is `M106 S255` and intended OFF
is `M106 S0`. It never adds a `P` parameter and never uses `M107`. Physical
bring-up has verified that exact ON command starts FAN2 on the identified
Creality/Marlin controller. Physical confirmation that `M106 S0` stops FAN2 is
still pending, as are full startup, transition, completion, STOP, restart, and
failure lifecycle checks. These software controls are not safety-rated.

Generated secondary-assist jobs encode the strict non-comment line
`E3AIRASSIST <mapping-sha256> ON|OFF` for each transition in the immutable
canonical program bytes. The SHA-256 binds the exact secondary mapping; changing
either that mapping or the schedule changes the finalized program digest. The Pi
validates those instructions and intercepts them before the primary stream, so
the GRBL controller never receives `E3AIRASSIST` or Marlin fan commands.
Malformed, forged, mismatched, or unsupported instructions fail closed. These
programs are E3-specific, are not portable controller G-code, and must not be
submitted through a non-E3 executor.

The layer planner enables assist immediately before the first powered Line,
Fill, or Raster output that requests it, holds it across paths, rapid travels,
passes, and adjacent requesting layers, and disables it before later powered
non-requesting work. Output-disabled, empty, and zero-power layers never enable
it. Preview and Start Here consume the same immutable instructions and preserve
the mapping digest and schedule.

After START ownership is accepted, the Pi owns both execution paths. One
persistent `CrealityControllerOwner` serializes secondary commands and validates
their acknowledgements and timeouts. The Pi-local reader latches passive USB
hangup/read failure, and execution checks that latch between primary program
lines so a lost secondary session fails before further work is streamed.
Secondary command failure fails the job;
the primary GRBL `M5`/STOP path remains authoritative. STOP acts on the primary
first, then runs bounded independent secondary-OFF cleanup so a secondary ACK or
timeout cannot delay primary STOP. Detaching the Windows client causes no fan
transition. Pi restart marks an in-progress job interrupted, never resumes it,
and attempts an acknowledged secondary OFF. This owner must later be shared with
the S1 Z-homing/CR Touch work rather than creating a second concurrent owner;
that separate branch is not merged or modified by this work.

Deterministic Air Assist/Pi/Windows focused verification passed **351 tests with
7 expected Windows POSIX skips**; an additional targeted run for serial-open
START rejection, changed/disabled-config restart recovery, and unresolved-
recovery START blocking passed **3 tests**. The complete Windows repository run
passed **3,118 tests with 15 expected platform skips** in **233.86 seconds**.
Repository Ruff passed with `--no-cache` after the ordinary cached invocation
encountered the worktree's known cache-directory ACL restriction. `compileall -q
laser_aligner` passed with `PYTHONPYCACHEPREFIX` directed to a temporary cache,
and `git diff --check` passed with only Git's existing LF-to-CRLF notices. These
are automated/simulated checks only. The only new physical evidence is the exact
FAN2 ON result above; intended OFF and end-to-end lifecycle behavior remain
pending physical verification.

## Active raster-native geometric primitive recovery

The shared source-neutral native contour fitter now runs a conservative
primitive-recovery pass after its ordinary constrained line/cubic fit and
adjacent merging, but before native-frame and authoritative compound-topology
acceptance. Imported rasters, Camera Trace Contrast and Auto raster strategies,
and the existing physical-contour adapter used by applicable Color/Grid native
paths all enter that one stage. It does not rotate, deskew, blur, widen, or
otherwise preprocess pixels, and it does not change camera normalization,
eligibility, threshold selection, 4x reconstruction, smoothing, or corner
classification.

Candidate lines use deterministic robust orthogonal total least squares and keep
the observed arbitrary angle. Candidate circles use a normalized algebraic
initialization, bounded robust geometric refinement, and endpoint-constrained
open-arc refinement. Acceptance checks every ordered point, maximum and
arc-length-weighted RMS residual, signed bias, support length and sample count,
endpoint movement, independent-half/subsample stability, monotonic order,
angular sweep and sample gap, radius, and source-normal pixel pitch. The
primitive maximum, RMS, endpoint, and canonical-representation budgets are the
stricter of fixed source-pixel fractions and the existing native-fit tolerance;
a large user tolerance therefore cannot erase resolved curvature. Strong
grayscale/alpha threshold crossings can support primitive validation even where
the existing source-edge output remains locked at a hard corner or persistent
straight run.

Each exact source-index partition tries a line, then a conceptual circular arc,
then retains its original fitted line/cubic objects. A primitive may not expand
its own partition or increase the complete contour's segment count. Hard-corner
partitions are preserved; nearby model intersections are accepted only inside
both endpoint allowances, nearly parallel line intersections are rejected, and
smooth joins require at most three degrees of tangent disagreement. Ambiguous
smooth partitions have one bounded, source-backed repartition/refit attempt.
There is no OCR, font/glyph/logo/template inference and no parallel-edge,
constant-width, rectangle, or symmetry regularization.

Accepted conceptual arcs are encoded as mathematically derived canonical cubic
Bézier spans of at most 90 degrees, subdivided further until exact radial-extrema
error satisfies the representation budget, with a 64-span ceiling. Persisted
geometry remains `NativePathGeometry` version 1 with only `PathLineSegment` and
`PathCubicSegment`; preview, G0/G1 planning, guarded G-code, and post-Create
Straighten require no primitive-specific path. If the complete recovered result
fails frame, authoritative native topology, or rasterized hierarchy validation,
the source-identical contour set is refitted once with recovery disabled.
Complexity failures remain fatal. The non-persistent `recover_primitives=False`
argument exists only for development comparisons and fallback; there is no new
Trace-panel setting.

Work is bounded by the existing one-million raw-point limit, 64 hard-corner
partitions, 256 hypotheses per contour, six robust iterations, 4,096 nearby
samples per smooth-boundary search direction, 64 canonical spans per conceptual
arc, and the unchanged authoritative topology comparison limit. Compact result
and Camera diagnostics report baseline/final segment counts, accepted and
rejected primitive counts, recovered lengths, canonical/freeform cubic counts,
worst final raw/evidence maximum and RMS residuals, endpoint movement,
source-pixel scale, and a separate opt-in primitive-recovery timing stage; no
point arrays or primitive
semantics are persisted.

Focused primitive, downstream, curve-fidelity, and Camera routing verification
passes **83 tests** in **37.11 seconds**. The broader shared raster/native,
Camera normalization/eligibility, Object Trace, and diagnostic gate passes
**275 tests** in **154.28 seconds** with four workers. The complete Windows
four-worker suite passes **2,980 tests** with **14 expected platform/privilege
skips** in **253.53 seconds**. Repository Ruff,
`python -m compileall -q laser_aligner`, and `git diff --check` pass.

One uncontended Windows benchmark used an AMD Ryzen 7 8840HS, Python 3.14.4,
NumPy 2.5.2, and OpenCV 4.14.0. Each case prepared one immutable source and exact
4x mask, warmed both modes, then took the median of three alternating
recovery-disabled/enabled runs in one process. Preparation was outside the wall
median; stage values are independently measured inclusive medians and therefore
are not additive. Times below are milliseconds; `D/E` means disabled/enabled.

| Deterministic case | Segments | Primitive D/E | Topology D/E | Native fit D/E | Wall D/E |
| --- | ---: | ---: | ---: | ---: | ---: |
| Small Coleman E | 72 -> 54 | 0.027 / 7.276 | 3.686 / 2.967 | 16.626 / 23.593 | 28.324 / 34.572 |
| Coleman stencil + underline | 244 -> 164 | 0.776 / 103.996 | 33.064 / 31.242 | 1,374.106 / 1,637.644 | 1,654.530 / 1,957.330 |
| Large annular C | 84 -> 47 | 0.088 / 500.434 | 31.004 / 24.537 | 25,794.285 / 27,384.259 | 26,087.073 / 27,658.021 |
| 100-component label | 3,600 -> 1,200 | 3.845 / 1,331.226 | 173.132 / 55.042 | 2,225.415 / 3,671.450 | 4,213.493 / 5,640.069 |
| Medium Camera native fit | 81 -> 49 | 0.239 / 161.652 | 14.373 / 24.346 | 1,900.397 / 2,074.705 | 2,061.962 / 2,310.248 |
| 2x Camera native fit | 392 -> 378 | 0.357 / 206.029 | 25.739 / 51.629 | 3,155.771 / 3,301.498 | 3,410.254 / 3,625.588 |
| Maximum-area 2,048-square import | 134 -> 134 | 0.134 / 31.674 | 44.062 / 40.731 | 31,562.450 / 32,248.796 | 32,011.144 / 32,750.669 |

The representative Camera wall overhead was **12.0%** at medium resolution and
**6.3%** at 2x. The large C and exact maximum-area case were already dominated
by baseline fitting; recovery added **6.0%** and **2.3%** respectively. The
100-component fixture is the largest relative recovery cost at **33.9%** while
removing 2,400 segments; it remains deterministic at 12 hypotheses per contour.
These are synthetic/software measurements, not real-camera or physical-geometry
evidence. A saved physical Coleman capture still needs an operator comparison of
recovery enabled/disabled, broad-C and underline/stem fidelity, small PATENTS
detail, post-Create Straighten composition, final Preview, and guarded output.

## Active post-Create Camera Trace orientation review / Straighten

Straighten is now a normal project edit over selected, finished Camera Trace
artwork. Detect/review has returned to choosing which temporary outlines should
become project objects; it has no Straighten control, Reset control, temporary
rotation state, or rotated candidate overlay. Successful Cut creation selects the
new combined object or the complete separate-object batch and opens the normal
Shape inspector. The optional offer and muted no-offer diagnostic live there.

Eligibility is persistent, non-authoritative SceneObject metadata added only to
successful non-grid native Cut creation. `trace_orientation_eligible`,
`trace_output_mode`, `trace_artwork_id`, member index/count, and creation mode
extend the existing `trace_source` provenance. Stock boundaries, grid-normalized
results, rounded/simplified/exact non-native output, failed native fits, unrelated
project objects, and mixed eligible/ineligible selections do not enter the
estimator. The metadata uses the existing `.e3laser` metadata map and therefore
survives ordinary save/load without a schema change; it grants no planning,
G-code, motion, arming, controller, or laser authority.

`vision/trace_orientation.py` remains Qt-free, image-free, and bounded. Its public
adapter record is `TraceOrientationGeometry(object_id, artwork_id, geometry)`,
where `geometry` is already in current project/world coordinates. The desktop
adapter transforms each selected native path with its current width, height,
mirrors, rotation, and center translation. It neither reads nor reconstructs
pixels, masks, detection dictionaries, contours, or fitting diagnostics.

Each disconnected native subpath is analyzed as a component. Physical-length
lines, demonstrably near-linear cubics, anisotropic component axes, and meaningful
component-center alignment contribute capped evidence to one robust modulo-90
artwork consensus. All components of one combined object belong to one artwork;
all objects from one separate Create batch share the same artwork ID. Curved and
tiny local fragments can contribute little evidence but cannot independently veto
their own artwork. The conservative disagreement veto instead compares reliable
orientations from distinct selected artwork IDs, so two separately created labels
at incompatible angles remain conflicting. Total analysis remains capped at
20,000 native segments and 8,192 subpaths.

The existing confidence and angle gates remain conservative: under 0.4 degrees is
trivial, ordinary offers stop at 10 degrees, 10–15 degrees needs exceptional
confidence, and larger corrections are suppressed. Successful UI copy states the
detected direction and the opposite correction direction. Eligible no-offer
selections show a muted already-straight, insufficient-evidence,
conflicting-evidence, or out-of-range explanation; ineligible selections show no
Camera Trace-specific control.

The estimator pivot is the exact center of the union of selected world-native
bounds. Clicking **Straighten** recomputes from current geometry, rotates every
selected object center about that one pivot, adds the same correction to every
object rotation, and commits one standalone `UpdateTransformsCommand`. Create and
Straighten are separate history entries. Undo restores the command's exact saved
pre-Straighten transforms; Redo reapplies its exact saved corrected transforms.
Local native geometry is never rewritten, so line/cubic types, subpaths, holes,
islands, fill rule, topology, and relative spacing remain intact. Selection
changes, ordinary transforms, and Undo/Redo recompute only from current project
geometry, without camera, normalization, threshold, raster reconstruction, or
native-fitting work.

Focused post-Create estimator, panel, selection, creation, history, provenance,
and persistence verification passes **87 tests** in **1.67 seconds**. Broader
Camera Trace eligibility, raster threshold, native fitting/topology, grid,
source-control, and template regressions pass **169 tests** in **107.17 seconds**.
The complete Windows four-worker suite passes **2,917 tests** with **14 expected
platform/privilege skips** in **143.46 seconds**. Repository Ruff,
`python -m compileall -q laser_aligner`, and `git diff --check` pass. On this
Windows host, 200 warm end-to-end selection estimates (SceneObject adaptation
plus estimator) measured **0.9437 ms median / 0.9603 ms p95 / 1.0538 ms max**
for one combined four-component label, **10.9183 / 11.1325 / 12.0645 ms** for
one combined 92-subpath stencil, and **1.0141 / 1.0314 / 1.0814 ms** for one
four-object batch. These are synthetic software timings, not real-camera
performance evidence.

The implementation was prompted by newer operator-reported Coleman stencil
evidence: manual threshold 128 produced a dramatically cleaner production Mask
but later failed bounded native-topology validation, manual threshold about 150
produced usable geometry, and Auto selected 170 from the image and produced a good
trace. Controller, firmware, machine configuration, capture identity, and measured
placement results were not recorded in that report, so it does not satisfy the
repository's formal physical-acceptance record. Post-Create Straighten still needs
a recorded physical test of combined and separate creation selection, offer and
correction direction, shared-pivot placement, Undo/Redo, saved/reloaded provenance,
final Preview, and guarded generated output.

## Active Pi-owned desktop Disconnect generation correction

A physical Pi-owned desktop run reproduced **Disconnect** failing with
`Operation was cancelled by software STOP` before the controller-disconnect RPC
was sent. The exact cause was the interaction between request-time cancellation
and Disconnect's intentional revocation. `DesktopController._run()` captured and
thread-bound generation N; `RemoteMachineService.disconnect()` advanced the
STOP epoch to N+1 so queued and in-flight pre-START work would become stale;
`_machine_status_action()` then read the still-bound N and rejected Disconnect's
own cleanup before network transport.

Idle Disconnect now captures N+1 while performing that same revocation and
binds only its `machine.disconnect` cleanup RPC to N+1. Ordinary connect,
Home/park, jog, manual-command, upload/FINALIZE/START, and all other operation
paths retain their request-time generation. A later STOP or detach advances the
epoch again and still rejects the cleanup at its existing pre/post-RPC checks;
STOP remains an independent priority RPC. If upload/START preparation already
owns the operation lock, Disconnect retains the prior local detach behavior: it
cancels the stale preparation without sending controller Disconnect or STOP. An
accepted or ownership-uncertain Pi job likewise remains non-destructively
detached and continues under Pi authority.

The related lifecycle paths do not have the same inversion. Remote
`replace_connection()` is one Pi-side atomic ordinary action and does not advance
the Windows facade's generation. Direct `detach()` advances the generation but
has no cleanup RPC to self-cancel. Desktop shutdown calls detach first to revoke
workers; accepted/uncertain Pi execution stays detach-only, while later idle
`AppContext.stop()` uses the distinct short-budget remote shutdown path outside
the stale desktop worker scope.

A deterministic offscreen desktop regression exercises the exact
`DesktopController._run() → operation_scope() →
RemoteMachineService.disconnect()` path and observes one and only one
`machine.disconnect` RPC with no UI error. Remote-service regressions separately
cover blocked CHUNK and FINALIZE cancellation, accepted-job detach without an
RPC, idle disconnect, idle runtime shutdown, accepted-job runtime shutdown, and
a STOP overtaking an in-flight Disconnect RPC. The focused desktop, remote
facade, and Pi server batch passes **48 tests**. The complete combined-branch
Windows four-worker suite passes **2,851 tests** with **14 expected
platform/privilege skips**; repository Ruff, `python -m compileall -q
laser_aligner`, and `git diff --check` pass. The corrected Disconnect path has
automated Windows verification only; it has not yet been re-run against the
physical Pi/controller.

## Active Pi-owned parked-camera hold ordering correction

Physical reproduction on `main` commit `66a704653ddabee7f352b4c5eaa779d2bc3688ce`
showed Camera Trace enter Working while the controller was HOME REQUIRED, remain
motionless for about two minutes, then Home/park and complete normally. The
delay matched the Pi server's 120-second stepper-hold lease.

The exact cause was a cross-session ordinary-operation deadlock. Windows
`RemoteMachineService.temporary_stepper_hold()` establishes one long-lived
authenticated `E3MACHINE/2` session. The Pi server enters
`PiJobService.temporary_stepper_hold()`, which deliberately owns
`_ordinary_lock` across the complete yielded lease. `AppContext` then sent Home /
park through a second ordinary RPC while the first session still owned that
lock. Windows could not release the hold until Home / park returned, and Home /
park could not return until the hold released. Only the server's finite lease
timeout broke the cycle.

All six `AppContext` hold call sites have been audited and now keep the hold
capture-only. Object Trace and fresh base-bed mapping always complete Home /
park before hold acquisition. Dense calibration, accuracy validation, and fine
registration do so when `home_first=True`; their intentional no-home recaptures
acquire the hold directly and send no machine motion inside it. Coordinate audit
completes Home / park and its before-capture position sample before the hold,
captures the raw burst while held, releases, then takes its after-capture sample.
No ordinary machine RPC is nested in a remote hold. Raw-frame capture remains
inside the hold; sharpness scoring, lens correction, rectification, detection,
and analysis remain outside it. A failed Home / park never acquires a hold, and
a capture exception still exits the same-channel release path.

The Pi lock, same-channel hold/release authentication, finite 120-second lease,
idle requirement, Pi-owned job exclusion, controller authority checks, and STOP
bypass were not weakened or retimed. A direct server regression proves an
ordinary Home / park request remains serialized until another session releases
its hold. A second regression proves STOP still returns immediately during a
hold; the canceled held session reports failure rather than claiming a normal
release.

One deterministic full-stack loopback capture runs
`AppContext → RemoteMachineService → E3MACHINE/2 → PiMachineServer →
PiJobService → MachineService`. It proves prepare completion precedes hold
acquisition, the GRBL hold is active during the camera burst, and normal release
restores the finite idle delay. On the local simulated controller/camera sample,
prepare-photo took **0.0171 s**, hold acquisition **0.0138 s**, the stubbed raw
burst **0.000055 s**, the complete precision-capture scope **0.0316 s**, and the
already-connected end-to-end Trace capture **0.0321 s**. These are deterministic
software-loopback timings, not a physical camera-performance measurement. The
previous approximately 120-second value is the physical failure observation;
the corrected sequence has not yet been re-run on the Pi/controller/camera.

Focused Windows verification passes **149 tests** across RemoteMachineService,
PiMachineServer/PiJobService locking and STOP behavior, local MachineService
hold/Home behavior, Camera Trace precision capture, base mapping, coordinate
audit, fine registration, dense/accuracy workflows, and desktop Trace capture.
The complete Windows four-worker suite passes **2,848 tests** with **14 expected
platform/privilege skips**. Repository Ruff, `python -m compileall -q
laser_aligner`, and `git diff --check` pass. No timeout constant changed, and no
new physical motion, laser, camera, or accuracy verification is claimed.

The ordinary corrected live overlay was separately reported unavailable during
the physical reproduction, so the operator used Raw Live Monitor. That overlay
issue was not investigated or changed here and remains a separate follow-up.

## Active development-update publication continuity

The `Publish E3 development update` workflow no longer deletes and recreates
the live `e3-development` prerelease. Windows and Linux builds still complete
independently before publication, but the publish job now gives their outputs
immutable revision-specific names (`E3-Setup-<12-sha>.exe` and
`E3-<12-sha>-x86_64.AppImage`). A Qt-free Python publisher validates the
generated schema-1 manifest against the exact local files, uploads both
packages, and verifies GitHub's uploaded state, byte size, and server-reported
SHA-256 before it uploads the staged manifest.

The stable updater endpoint remains
`releases/download/e3-development/update-manifest.json`. GitHub provides no
in-place content replacement for a release asset: CLI clobber deletes before it
uploads, while the asset API can only rename metadata. The final switch is
therefore a recoverable near-atomic pair of renames from the old stable manifest
to an ID-specific backup and from the already-uploaded staged manifest to the
stable name. Cancellation signals are deferred across that critical pair, and
an always-run workflow recovery command restores the old verified manifest if
normal concurrency cancellation interrupts the publisher. Failures before the
switch retain the old manifest and packages; failures after it retain the
complete new packages and manifest. The old manifest backup alone is cleaned
up afterward on a best-effort basis. Prior binary assets are not removed, so a
client holding the prior manifest can still download and verify its referenced
package. Release tag, title, body, target, and prerelease metadata change only
after the new manifest is authoritative.

Desktop manifest retrieval now retries only transient HTTP 404, 408, 429, and
5xx responses with bounded 0.5, 1, and 2 second delays. Malformed URL and JSON
failures remain immediate; package downloads are not retried by this path, and
existing channel, revision, exact-size, SHA-256, and installer verification is
unchanged. Focused updater/workflow/publisher verification currently passes
**24 tests**; broader deployment, versioning, desktop handoff, and Windows
launcher regression verification passes **49 tests** with four xdist workers.
The complete Windows suite passes **2,656 tests** with **14 expected platform
skips** and four workers. Repository Ruff, Python compilation of `laser_aligner`
and `packaging`, workflow YAML parsing, and `git diff --check` pass. These are
local mocked-network and deterministic publisher tests; the actual Windows
installer and Linux AppImage for this change have not yet been built or
published, and no controller, motion, arming, laser-output, or physical test
was performed or is claimed.

## Active Camera Trace material eligibility, Auto orchestration, and raster parity

Ordinary non-grid Camera Trace now removes machine/background responsibility
from the raster vectorizer. The production order is corrected frame, hard
physical Trace ROI, trusted empty-honeycomb comparison, material eligibility,
eligibility-scoped illumination normalization, dark/light threshold, eligibility
gate, and the unchanged shared raster-vector geometry pipeline. The full frame
and its established pixel-center transform are retained.

In machine coordinates the hard ROI is the existing guarded output polygon, or
its existing guarded rectangle when no polygon is configured. In current
honeycomb-local coordinates it is the intersection of that guarded geometry
with the recorded support rectangle in the already established local frame.
This narrows vision evidence only. It does not expand support, output authority,
planning, G-code, motion, arming, STOP, or machine execution. A foreground root
clipped by that hard ROI is rejected before review and Auto scoring.

The controller supplies an empty-bed image only through the existing accepted
background path, after schema/kind, encoded-image SHA-256, complete bed-map
digest, support-frame digest, coordinate-frame, rectification, and final-image
dimensions validate. The comparison model is bounded to 800 pixels and at most
2 pixels/mm. It uses correlated locally detrended luminance, normalized patch
error, and compatible texture to propose structural bed evidence, but structure
alone no longer excludes pixels. Strong reference-like seeds with uncompensated
Lab luminance/chroma deltas no larger than 32/24 levels drive deterministic
Tukey-weighted compensation. Luminance uses a bounded 0.72–1.28 reference gain,
±48 offset, and ±32 whole-frame X/Y gradients; chroma uses ±24 offsets and ±16
gradients. The compensated point residual must meet 34/22/38
luminance/chroma/combined limits and its 1.5 mm patch mean must meet 26/18/30,
except that a strict 12/8/14 point match preserves true bed immediately beside a
changed boundary.

The 3 mm-radius exposed-evidence closing remains for real honeycomb continuity,
but now runs at bounded model resolution only from strong structural-plus-
appearance seeds. It may add only appearance-consistent pixels with loose
structural support. A single false seed cannot expand and closing cannot bridge
through clearly changed material. Broad brightness, white-balance-related drift,
gradient, mild blur, noise, and local reflections are covered by deterministic
fixtures. Changed or uncertain pixels remain eligible; the stock is eligibility,
not foreground.
Honeycomb-local Auto fails closed when no valid reference is available. Manual
Contrast and explicit Color may use clearly diagnosed hard-ROI-only fallback
when no reference exists; a supplied mismatched reference is rejected.

Camera Trace now has one detection-and-review workflow. The former seeded
**Cutout / silhouette** mode, prepared-frame state, Add-click lifecycle, quick
blue outline, and second asynchronous verification state have been removed.
Auto, By color, and By contrast produce the candidates. With **Use grid** off,
Auto is now an orchestrator over production tracing paths rather than another
independent detector: it prepares the corrected frame once, estimates one
  material eligibility, estimates one camera-raster background, derives
  symmetric dark- and light-feature rasters,
selects one bounded source-resolution Auto threshold for each immutable result,
conditionally tries
  Color only when eligible material contains bounded non-background chroma, and
  chooses a credible verified result or fails closed. With **Use grid** on, Auto
  deliberately retains the specialized
repeated-object detector, lattice fitting, cell normalization, missing-cell
inference, and damaged/open-cell review. A stored legacy
`cutout` preference is migrated once to `contrast`; the old value cannot leave
the color picker disabled. Desktop tests redirect organization/application
`QSettings` into a unique per-worker INI file, so parallel runs neither inherit
nor mutate the operator's real preferences.

Temporary candidates are real selectable canvas items over the frozen corrected
camera frame. Click selects one, Ctrl-click toggles, empty-space click clears,
and a rubber band selects multiple direct candidates. Inferred grid positions
remain explicit and are not silently promoted by a rubber band. The inspector
checkboxes and canvas use the same detection-ID set. Smaller overlapping
candidates receive deterministic hit priority; selection survives zoom and pan,
and a new detection, Clear, camera/calibration invalidation, or creation removes
the old temporary items. While review is active, normal project objects cannot
be selected or moved; their prior selection and flags are restored afterward.
Preview candidates never enter the project document, planning cache, G-code, or
execution paths.

Starting a new detection immediately removes the preceding temporary candidates
while leaving project objects untouched. Before native fitting, the Trace panel
can switch the frozen camera display among the corrected **Camera**, exact
source-resolution production **Exposed bed** mask, exact source-resolution
**Eligible** mask, normalized grayscale, and exact production **Mask**. Exposed
bed is the same immutable array inverted to form material eligibility, not a UI
approximation. Raster Mask is the immutable 4× binary workspace passed to the
selected contour extractor (`RETR_TREE` for Full detail or external-only
extraction for Outer silhouette), not a reconstructed UI approximation. Its
display uses its actual 4× pixel scale so all four images occupy the same
physical area. Request
IDs and the camera-review signature reject stale preview, completion, and failure
callbacks. If fitting fails after mask preparation, the camera hold and diagnostic
views remain available until Clear or the next detection; a failure before a
deliverable preview returns to live camera state.

Physical build `26c5943` confirmed that Camera, Eligible, and Normalized looked
plausible but exposed a Mask-only presentation failure: the selector and status
changed while the workspace retained the corrected Camera pixmap. Subsequent
runtime tracing and the new automated pixel regression confirmed that the exact
4× QImage was present and byte-distinct in the Mask slot. The failure occurred
when the workspace independently re-rounded the fractional corrected-image area
at 4× pixels/mm: `4 × round(area × base_ppm)` is not always equal to
`round(area × 4 × base_ppm)`, so the exact production dimensions were rejected
before `setPixmap()`. The desktop now declares the integer source-resolution
multiplier explicitly, validates the 4× image against four times the already-
rounded source raster, and retains the actual 4× transform. No preview image is
resized and the immutable production mask is not copied back into or changed by
the display path. Temporary application-log diagnostics record dimensions,
format, byte count, and a padding-neutral pixel SHA-256 for every stored Camera,
Exposed bed, Eligible, Normalized, and Mask image.

Focused offscreen verification passes **93 tests** across the asynchronous
desktop camera/Trace path, real workspace rendering, and Trace panel behavior.
Repository Ruff, `python -m compileall -q laser_aligner`, and
`git diff --check` pass. This is automated display verification only. The fix
has not yet been exercised in a physical build after `26c5943`; no new live
camera, controller, motion, arming, laser-output, cutting, or physical-accuracy
verification is claimed.

Non-grid **By contrast** no longer enters the multi-hypothesis object detector.
The corrected BGR frame is first hard-gated and reference-suppressed, then
converted to eligibility-normalized raster artwork and sent through the same
production pipeline as an imported raster:
source-neutral immutable RGBA preparation, Otsu or manual thresholding with
explicit polarity, physical connected-component and pinhole cleanup, 4× mask
reconstruction, bounded detail-selected contour extraction, physical contour
mapping, source-edge refinement, and the authoritative native line/cubic fitter
plus all topology checks. In Full detail each root foreground contour and all
descendants form one review candidate; Outer silhouette passes only each
external root. Minimum area remains the raster cleanup scale. A conservative
pre-fit root filter can omit a complete indivisible tree only when its threshold
bounds and the fitter's full displacement allowance prove that maximum area or
minimum width/height cannot pass; near-limit, smoothed, and ambiguous trees stay
for the unchanged authoritative post-fit review. The one final raster-local-to-
camera affine accounts for Y direction, pixel centers, work-area origin, exact
pixels/mm, and a possible fractional edge strip; there is no camera-side contour
extraction, second fit, or post-map refit.

The camera-specific normalization model is Qt-free and does not threshold or
repair output geometry. It converts the corrected image to uint8 grayscale,
fills ineligible pixels only in the temporary background-model input, derives
its robust response scale from eligible material, forces excluded response white,
and builds a temporary model bounded to 1 pixel/mm and 512 pixels on its long
axis. It normally computes 35 mm elliptical opening and closing envelopes and
smooths each with a 4 mm Gaussian. The closing supplies the dark-feature
background and the opening supplies the light-feature background; their
midpoint is retained only as signed diagnostic context. A narrowly gated clean/flat-
field path instead uses one constant robust border level only when four-level
histogram bins, a 2 mm border band, whole-model background dominance, and
far-versus-intermediate separation all pass their conservative gates. Continuous,
quantized, and machine-border shadow cases therefore fall back to the rank
envelope.

The one-sided float32 distances are closing-minus-image for dark features and
image-minus-opening for light features. Only the larger distance wins at a
pixel; ties stay blank. This retains exclusive polarity while avoiding the old
midpoint amplitude, which could treat half of a glyph as background and let a
darker surface mark cancel adjacent sound pixels. After a three-level noise
floor, one nearest-rank 99.5th-percentile magnitude clamped to 32–64 levels
supplies the shared response scale `R`. Dark and light uint8 artwork use the reciprocal
transfer `round(255R / (R + X))`: blank/opposite-polarity is 255, response `R`
is 128, and stronger response approaches black without hard clipping. Camera
Auto now generates at most 12 thresholds from that exact normalized raster:
stabilized Otsu, Triangle, Otsu-to-class-median interpolation, and 1/3/8/16/30%
foreground-occupancy quantiles. It scores source-resolution coherence, nearby
mask/component/hole stability, specks, occupancy, eligibility-border dominance,
retained coherent area, and narrow retained foreground before any 4× work or
native fitting. A credible non-Otsu winner must clear a baseline departure margin
that grows when it adds more than two components or worsens border occupancy.
No captured or physically successful threshold byte is a candidate constant.

The Otsu baseline can advance its lowest equally optimal plateau member by at
most two unused levels inside an empty histogram gap when the low class lacks
interpolation headroom. Normal polarity measures the selected foreground span;
inverted light polarity measures above the low background endpoint. Camera Auto
uses only eligible pixels; ineligible pixels are forced background before cleanup
and again by a nearest-neighbor gate at 4×. With no eligibility, ordinary
imported-raster Otsu and manual-threshold semantics remain unchanged.

The shared 4× mask path now constrains bicubic reconstruction to its proper
role: localizing a boundary inside the one-source-pixel transition band. Every
cleaned source pixel whose complete 3×3 neighborhood is foreground or
background is nearest-neighbor locked to that same classification at 4×. This
prevents cubic ringing from inventing a positive-area hole or island where the
source mask contains no boundary, without filling real holes, joining gaps,
changing component cleanup, or replacing subpixel edge localization.

The physical stencil failure `A retained raster contour has fewer than three
distinct points` was traced to the 4× reconstruction itself. Bicubic grayscale
interpolation can overshoot near a retained edge inside the deliberately dilated
one-source-pixel component gate; one nominal-background sample can therefore
cross the threshold and become a one- or two-point, zero-area `RETR_TREE`
contour even after base-resolution component cleanup. Shared source-neutral
contour pruning now removes only nodes with fewer than three distinct trace
points or exactly zero trace-pixel polygon area. Positive-area contours remain
eligible regardless of size. The complete `next`, `previous`, `first_child`,
and `parent` hierarchy is rebuilt in original sibling order. A degenerate node
whose subtree contains legitimate geometry causes its entire root tree to be
rejected rather than reparenting descendants and inventing a new even-odd
topology. Quick Preview, exact imported-raster vectorization, and camera raster
strategies all receive the same repair and diagnostics.

The normalization regression is demonstrated by four long dark glyphs on a
continuous camera gradient with within-glyph tone variation and darker surface
marks. The former midpoint path retained **20.6%** of the known solid cores at
manual threshold 128 and fragmented them into **97** foreground components; the
one-sided winner-gated responses retain **100%**, reject all tested clean
background, and produce the expected **four** components. A separate exact-mask
fixture starts with a solid source rectangle and a selected 2×2 intensity
plateau at level 127 under threshold 128. Unconstrained cubic reconstruction
reached level 145, created 24 background pixels, and produced a positive-area
child hole; the homogeneous-interior guard retains one root and no hole. A
camera-glyph integration fixture preserves four real roots and its one intended
hole, and the exact 1,170 × 444 Coleman source at threshold 122 remains 50
components, 50 roots, and zero descendants in a local read-only diagnostic.

The pixel-vectorization source, exact prepared-mask value, and result are source-
neutral and defensively immutable on bytes backing stores. Imported assets wrap
that contract with their real `RasterAssetIdentity` and exact encoded-byte
verification; live normalized camera pixels use a versioned content-derived key
and do not invent file metadata, paths, or SHA provenance. Non-grid contrast
exposes bounded-Auto/manual threshold and local light/dark response controls, visibly
disables the hue controls, and uses the native raster-vector output without a
border offset. With
**Use grid** enabled, By contrast deliberately retains the specialized
multi-mask object/grid detector, classification, normalization, and gap
  inference. By color remains the explicit operator-controlled color path and
  obeys the hard ROI.

For non-grid Auto, both raster polarities reuse one immutable normalization and
background estimate while each owns its exact immutable
`PixelVectorizationSource`, bounded Auto threshold selection, prepared mask, physical
minimum-feature cleanup, 4× reconstruction, hierarchy, source-edge refinement,
  and native validator. Color is attempted only when eligibility-scoped weighted
  HSV/Lab evidence covers enough material, at least 60% of the chroma weight lies
  in one ±14-hue window, and that window is at least 1.5× the strongest separated
  competitor. Its mask must cover 0.2–35% of eligible material and at most 25%
  of the eligibility boundary. A credible Color result must beat the best
  credible raster result by eight points. Auto ignores saved manual color
  samples and uses hue tolerance 14 and minimum saturation 45 for this bounded
  attempt; explicit **By color** keeps the operator's controls but obeys the hard
  ROI.

Completed strategies are scored deterministically without a positive candidate-
count term. The score is `40V + 20F + 15B + 10A + 10S + 5W - P`: `V` is the
valid independent-root ratio, `F` is useful foreground occupancy, `B` is
non-foreground border quality, `A` is useful retained physical area, `S` is the
fraction of retained roots at least four times the minimum feature area, `W`
is the in-frame candidate fraction, and `P` is a 35-point frame/background
penalty when both foreground and border occupancy reach 75%. A strategy with no
authoritative native candidate or a score below 70 is rejected, and one with at
least 95% foreground plus at least 75% border occupancy is rejected as
background-dominated. Only post-ROI, post-reference, within-output, verified
candidates contribute positive evidence. Stable
ties prefer dark raster, then light raster, then Color. The result message names
the selected strategy, exact Auto threshold or hue/tolerance, valid count, and omitted
invalid/filtered count; bounded per-attempt metrics and failure reasons remain
internal. Serialized Auto results retain `detection_mode=auto` while reporting
the effective selected native/Auto-or-Color options; the original request and
effective options are both preserved in diagnostics. Review-filtered roots count
as unavailable even when they did not reach topology fitting, and an all-pruned
raster attempt retains exact root count, bounds, stage, and failure reason.

A failed strategy does not abort Auto. Native fitting and every existing
frame/extrema, continuous-error, self/adjacent-arc, compound-clearance, even-odd,
and rasterized-hierarchy validator remain authoritative. Auto isolates a
failure only at an independent root-tree boundary: one root plus all holes and
islands is fitted and accepted or rejected as one indivisible unit. It never
separates a compound tree to escape validation. Other verified roots remain
available for review, while the rejected tree and its bounded reason stay in
diagnostics and are not selectable or creatable. The raster path first runs each
ordinary validator against the complete forest; only a non-complexity failure
triggers per-root diagnosis. Survivors are rebased and the unchanged global
validators run again. If all roots pass alone but fail together, the survivor
forest still fails, and every complexity-limit failure remains fatal to the
strategy.

In the Trace panel, non-grid Auto owns polarity, bounded threshold selection, and optional
color selection. Hue/sample and threshold/polarity controls are therefore
inactive, output is fixed to authoritative **Native lines / Béziers**, and border
offset is fixed at zero. Explicit **By color** alone enables hue/sample controls;
explicit non-grid **By contrast** alone enables manual threshold and polarity.
Auto with grid enabled preserves the specialized grid output and normalization
controls. Minimum feature area, review filters, native fit tolerance, output/work
authority, grid toggle, and selection controls remain available where applicable.
The read-only **Chosen threshold** value is `—` before detection, displays the
exact production byte after a successful non-grid Auto raster result, displays
`N/A` when Auto selects Color, updates on a new result, and returns to `—` on
Clear, failure, or settings staleness. Manual mode retains its editable byte and
does not receive the Auto value. The minimum area, width, and height defaults
remain 30 mm², 4 mm, and 3 mm.

Cut geometry offers two explicit commits. **Create separate vectors** creates
one editable object per selected candidate. **Create one combined vector**
creates one logical even-odd compound path containing all selected subpaths;
overlaps are deliberately preserved and are not unioned. Either operation is a
single undoable project edit. Stock-boundary creation remains a separate
single-outline, non-output path.

Focused Qt-free and offscreen regressions cover a reflective periodic honeycomb,
trusted empty-bed reference, machine surround, 20/50/84% stock coverage,
exposure/gradient/white-balance-related drift, blur/noise/highlight, empty bed,
blank stock, dark/light stencil artwork, a dark nearly vertical stencil with
reference-correlated normalized texture, appearance mismatch, closing
amplification and true-bed continuity, holes, narrow gaps, underline, hard-ROI
invariance, false warm Auto Color, real bounded Color, Auto fail-closed,
four-edge coordinate mapping, and exact Camera/Exposed-bed/Eligible/Normalized/4× Mask
switching, including complete stored-QImage and actual workspace-pixmap pixel
identity across a fractional-edge display case. Existing coverage also includes
the low-frequency background
model and its adversarial flat-field gates; dark/light reciprocal responses;
gradient, shadow, machine-border, gap, hole, dense-label, clean-raster, noisy-
solid, and true two-level cases; symmetric Otsu plateau stabilization; immutable
normalization/source/mask results; literal non-grid components; exact 4× mask
publication and reuse; degenerate-leaf pruning and hierarchy repair; independent
compound-tree isolation; conservative pre-fit review filtering; Auto's one-
background dark/light reuse and conditional Color route; native geometry and
imported-normalized-camera parity; request/signature staleness; retained failure
diagnostics; immediate old-candidate retirement; Trace panel controls; capture
and rectification timing; and the standalone raster diagnostic command.

Before integration, the broader eligibility, normalization, object-Trace,
native-raster, and desktop preview selection passed **231 tests** in **78.47
seconds**. After merging the Pi-owned execution mainline, one combined focused
Trace/Pi batch passed **383 tests** in **73.38 seconds**, and the complete local
Windows four-worker suite passed **2,843 tests** with **14 expected platform
skips** in **146.84 seconds**. Repository Ruff,
`python -m compileall -q laser_aligner`, and `git diff --check` pass. These are
deterministic Qt-free, source-level, loopback/simulator, and offscreen-widget
checks; no interactive GUI, live camera, or hardware validation is implied.

For the rank-envelope and homogeneous-interior corrections above, a fresh
Windows focused batch covering camera normalization and trace, eligibility,
shared raster vectorization, object Trace, native fit acceptance and curve
fidelity, desktop trace sources/layout/async integration, and the standalone
camera-raster diagnostic passed **328 tests** in **304.91 seconds**. Repository
Ruff, `python -m compileall -q laser_aligner`, and `git diff --check` also pass.

For the bounded Camera Auto threshold selection and exact chosen-threshold UI,
the final focused Windows four-worker batch passed **313 tests** in **235.31
seconds** across shared raster vectorization, camera normalization and Trace,
eligibility, Auto orchestration, Trace panel state, async desktop integration,
preview sources, and the standalone diagnostic. The complete Windows four-worker
suite passed **2,862 tests** with **14 expected platform/privilege skips** in
**238.22 seconds**. Repository Ruff, `python -m compileall -q laser_aligner`,
and `git diff --check` pass. This is deterministic Qt-free and offscreen-widget
verification only; no interactive GUI, live camera, controller, motion, arming,
laser-output, cutting, or physical-accuracy verification is claimed.

On the 640 × 480 correlated-texture stencil fixture at 2 pixels/mm, ten
post-warmup eligibility samples had median stage times of **25.081 ms** for
structural reference matching, **56.212 ms** for photometric compensation,
**8.871 ms** for the appearance veto, **2.258 ms** for guarded closing, and
**108.828 ms** total eligibility. Observed total eligibility ranged from
101.808–113.935 ms. The comparison remains bounded to 800 pixels, 2 pixels/mm,
and at most 50,000 deterministic photometric-fit samples. These timings are
development-machine samples, not performance guarantees or physical-camera
measurements.

At the time this correction was recorded, the reported Coleman stencil scene had
not been recaptured or replayed through a physical camera. The later 2026-08-30
operator report is recorded in the Straighten section above but lacks the details
required for formal physical acceptance. No controller, motion, arming,
laser-output, cutting, or physical-accuracy test is retroactively claimed for
this earlier correction.

## Active development-release trigger filtering

The `Publish E3 development update` workflow still runs automatically for
application/source, packaging, release-workflow, and runtime-dependency changes
on `main`, and it retains manual `workflow_dispatch`. Its push trigger now uses
an explicit `paths-ignore` list for normal CI workflows, repository templates
and instructions, non-installed documentation, tests, and the development-only
requirements file. GitHub applies `paths-ignore` only when every changed path
matches the list, so a mixed commit containing any unignored product-affecting
path still builds and publishes the Windows installer, Linux AppImage, update
manifest, and `e3-development` prerelease. Job definitions, main-branch guards,
and `cancel-in-progress: true` are unchanged.

Focused update/workflow verification passes **8 tests**. PyYAML independently
parses the workflow and verifies its trigger, concurrency, three-job structure,
and Windows/Linux-to-publish dependency. Ruff on the affected test,
`python -m compileall -q laser_aligner`, and `git diff --check` pass. No E3
application, controller, motion, arming, laser-output, packaging, manifest, or
publishing implementation changed; no package build or physical test was
required or performed.

## Active raster-vectorization source-edge localization

The adaptive local per-span tolerance experiment from commit `4039047` is
fully reverted. The 0.10 mm user-facing native fitting tolerance again supplies
the existing fixed 80% internal budget (0.08 mm at the default) to every span.
The earlier straight-edge recovery, curved-span distribution centering and
bounded Newton refinement, two-stage responsive preview, native line/cubic
persistence, continuous maximum-error proof, frame/extrema validation,
self/adjacent-arc and compound topology checks, hierarchy validation, project
path, and planning behavior remain in place.

Before an authoritative exact fit, each independent threshold contour now
retains its original topology while eligible samples are localized against the
original source raster. The local normal uses 1.25 source pixels of contour
support. The exact composited grayscale and alpha fields are bilinearly sampled
from -1.25 through +1.25 source pixels at 0.125-pixel intervals, using the same
manual/Otsu/alpha threshold, inversion, and alpha-gate semantics as
segmentation. An accepted sample must contain exactly one strong outward
foreground-to-background crossing, sufficient endpoint margin, contrast and
slope, bounded reverse variation, and a displacement no larger than 0.6 source
pixel. Profile work is bounded in 8,192-point chunks. Flat, noisy,
multiple-crossing, out-of-frame, and otherwise unsupported samples stay at the
threshold position.

The original threshold contour remains the classification authority. Detected
hard corners and their adjacent support points, persistent straight runs, and
straight spans promoted between hard anchors are never shifted. Nested parent
and hole contours are conservatively not refined. The source-edge maximum shift
is added to the ordinary smoothing/fitting/preview deviation envelope, and all
existing frame, continuous-error, topology, clearance, and 4× raster-hierarchy
validation still runs. Quick Preview remains the unchanged display-only
threshold outline; source-edge localization runs only in the exact worker.

On the exact 1,170 × 444 Coleman source (SHA-256 beginning `e72143e3`) at
80.0 × 30.358974 mm, manual threshold 122 and no smoothing, the critical P-bowl
span retains 147 samples and one cubic. The restored cubic-to-threshold
maximum/RMS/signed-mean errors are 0.066449/0.033027/-0.005640 mm. The
threshold-to-source displacement is 0.011856 mm maximum, 0.006583 mm RMS, and
0.005994 mm mean outward. This is only 20% of fit RMS, so source localization is
not the dominant total-error term, but it is comparable to the systematic
centering bias. Against the refined source edge, the restored cubic measured
0.068650/0.034286/-0.011571 mm; the refitted cubic measures
0.064342/0.035779/-0.004843 mm. Maximum error falls 6.3% and systematic inward
bias falls 58%. The complete P bowl changes from 15 to 14 segments rather than
adding pixel-scale pieces.

Exact Coleman A/S source-relative maximum and RMS errors improve from
0.073212/0.022554 to 0.059191/0.020840 mm and from 0.072049/0.025475 to
0.065321/0.022589 mm. Their segment totals fall 23→19 and 32→31. The E retains
72 segments and identical 0.013377/0.002304 mm source-relative maximum/RMS
because its straight and corner evidence is protected. The diagnostic image and
full method are recorded in
[`docs/diagnostics/COLEMAN_SUBPIXEL_SOURCE_EDGE.md`](docs/diagnostics/COLEMAN_SUBPIXEL_SOURCE_EDGE.md).
The complete real source changes from 930 to 913 native segments.
The complete real large Coleman `o` crop changes from 48 to 47 segments while
aggregate source-relative maximum/RMS error improves from
0.081235/0.025569 mm to 0.079563/0.022141 mm. A separate supersampled analytic
D-bowl known-geometry control also improves maximum and RMS error without
adding segments.

One prepared-source timing session measured useful Quick Preview at a 0.0358 s
warm median. It remains outside source-edge localization. Two warm exact-fit
runs measured 4.677 s at the restored threshold-only baseline and 5.697 s with
source-edge localization. Focused real Coleman P/A/E/S, analytic known geometry,
one-pixel phase translation, rotated/scaled resolution convergence, ambiguous
profile rejection, chunk equivalence, straight/corner preservation, fitter,
dialog, and desktop vectorization verification passes **118 tests** with four
xdist workers. Broader native-path, project/history, toolpath, planning/golden,
digest/cache, preflight, and desktop native-path verification passes **408
tests**, also with four workers. Repository Ruff,
`python -m compileall -q laser_aligner`, and `git diff --check` pass. This is
automated Qt-free/offscreen authoring analysis only;
no interactive GUI, camera, controller, motion, arming, laser-output, or
physical-accuracy test was performed or is claimed.

## Active raster-vectorization curved-span centering

The exact cubic fitter now checks the spatial distribution of a material
candidate's error before accepting an otherwise tolerance-compliant
chord-length correspondence. The additional gate uses physical arc-length
weights, RMS error, signed normal bias, and the fraction of signed error on one
side. A materially biased candidate receives up to three passes through the
existing bounded Newton reparameterization path. The conservative continuous
maximum-error proof remains authoritative for every accepted line and cubic;
the user-facing 0.10 mm default and 0.08 mm internal fit budget are unchanged.

The diagnosed Coleman `P` bowl is OpenCV outer contour 27 from the exact
1,170 × 444 source at 80.0 × 30.358974 mm, manual threshold 122, no smoothing,
and 0.10 mm fitting tolerance. Source pitch is 0.0683760684 mm horizontally and
0.0683760676 mm vertically. Its 392 samples span source pixels
`(176.125, 327.125)` through `(195.875, 361.875)`. The four hard corners are at
samples 49 `(186.875, 339.125)`, 219 `(193.625, 354.875)`, 367
`(178.625, 327.125)`, and 380 `(176.125, 329.625)`; the protected neighboring
hard anchors are 48-50, 218-220, 366-368, and 379-381. No persistent straight
run is classified on this contour.

At the centering-only baseline, the old and new native sequence was
`LLCCCCLLCLLCLLC`; recursive splits remained
three and verified merges remain zero. The defect was inside the single cubic
from sample 220 to 366, not at an anchor, split, or merge. That span covers 147
threshold-boundary points across the lower transition, outer right arc, and top
transition. Previously it passed on its first chord parameters, so Newton never
ran: conservative max error was 0.076471 mm, nearest-point RMS was 0.035119 mm,
and mean signed normal error was -0.012450 mm (62.6% of samples on the inward
side). One Newton pass now precedes acceptance: conservative max is 0.066740 mm,
nearest-point RMS is 0.033027 mm, signed mean is -0.005640 mm, and same-side
fraction is 55.8%. Maximum error remains at source pixel
`(195.875, 341.625)`, parameter approximately 0.343, showing that the change
corrects correspondence within the long curve rather than moving its anchors.
Across the full contour, conservative max/RMS changed from
0.076471/0.031228 mm to 0.066740/0.027719 mm; independently projected
nearest-point max/RMS changed from 0.076252/0.027764 mm to
0.066449/0.026714 mm.

On the same prepared payload and Python 3.14 interpreter, five measured runs
after warmup changed the exact-fit median from **7.270 seconds** on starting
`main` to **7.668 seconds** with centering, a 5.5% increase. Useful quick
preview remained approximately **0.05 seconds** (0.051-second median after the
change) because it does not execute cubic fitting. Focused Coleman/synthetic
`P`/`D`, translated phase, rotation, shallow-arc, straight-`E`, rounded-`C`/`O`,
and existing fitter verification passes **39 direct tests**. The complete
focused raster/fitter/dialog/desktop selection passes **154 tests**. Broader
native-path, project/history, toolpath, planning, golden, digest/cache, and
desktop native-path verification passes **400 tests**, all with four xdist
workers. Repository Ruff, `python -m compileall -q laser_aligner`, and
`git diff --check` pass. This is automated Qt-free/offscreen verification only;
no interactive GUI or physical hardware test is claimed.

## Active raster-vectorization straight-edge recovery

The exact native fitter now classifies persistent straight source runs before
anchor selection on every contour, including contours that already have hard
corners. This fixes the Coleman stencil `E`, whose single detected hard corner
previously caused `_fitting_anchors()` to return before straight-run discovery;
the older independent 10%-of-perimeter minimum also excluded its 3.46 mm top
edge. Classification is orientation-independent and scale-aware: a candidate
must have material physical/source-pixel/oversampled extent, bounded full-run
orthogonal residual at the stricter of the fit tolerance and source
quantization allowance, and bounded local plus full-run directional change.
Nearby raster-step fragments merge only when the complete combined span passes
the same evidence. A classified span is continuously revalidated and persisted
as a native line. Without that positive evidence, a shallow curve remains a
cubic even when its chord alone is within the 0.08 mm internal fit budget.

The exact 1,170 × 444 Coleman development stencil at 80.0 × 30.358974 mm,
manual threshold 122, no smoothing, and the default 0.10 mm native fitting
tolerance produced a 2,038-sample canonical outer `E` contour. Its bounding box
was `(-18.316239, -1.598291)` to `(-13.068376, 6.076923)` mm, with one hard
corner at sample 335. The source-supported bottom (samples 59-275), top
(1397-1599), and merged left (1684-2021) runs measured 3.692308, 3.460072, and
5.774845 mm, with maximum chord residuals 0, 0.017009, and 0.017094 mm. The
persisted `E` changed from `LLCCCCCCCCCCCCCCCC` to
`LCLLCLCCCCCCLCLCLC`: straight source arms are lines while corner transitions
remain cubic. Its maximum validated fit error changed from 0.075076 to 0.075472
mm and remains below 0.08 mm. Rounded Coleman `C`/`O` regions, analytic rounded
joins, rotated straight edges, quantized/noisy rotated edges, and a shallow
0.05 mm-sag curve are covered explicitly so short curve plateaus are not
promoted to lines.

On the same prepared payload and interpreter, two independent five-run sets
after one warmup each measured a combined exact-fit median of **3.998 seconds**
at starting commit `19aa9bab` and **1.211 seconds** with the repair. Focused
verification passes **107 raster/fitter/dialog/desktop tests**; broader native-path,
project, toolpath, planning, golden, digest/cache, and desktop-workspace
verification passes **366 tests**. Repository-wide Ruff,
`python -m compileall -q laser_aligner`, and
`git diff --check` pass. No quick-preview authority, fitting tolerance, Newton
requirement, continuous proof, frame/extrema check, topology/clearance rule,
hierarchy rule, native persistence, project/history, planning/cache, G-code,
machine, motion, arming, or output-safety contract changed. This is automated
Qt-free/offscreen verification only; no interactive GUI or physical hardware
test is claimed.

## Active raster-vectorization responsiveness recovery

**Trace image to vectors…** now uses two bounded background stages. The first
decodes and displays the exact source, production foreground mask, and a
preview-only approximation of the extracted contour tree. The second ignores
that approximation, reuses only immutable prepared grayscale/mask/raw-contour
data for identical options, and runs the complete authoritative native
line/cubic fitter plus the existing continuous-error, frame/extrema,
self/adjacent-arc topology, compound-clearance, preview-flattening, and 4×
raster-hierarchy checks. The quick geometry has no native subpath or project/
planning conversion and cannot enable **Create vectors**. It is replaced by the
verified result only after exact completion. Quick and exact workers each
coalesce to the newest pending settings; stale results and cancellation cannot
create or replace project geometry.

The portable vectorizer exposes opt-in, non-persistent timing with elapsed time
and call counts for decode/preparation, mask generation, contour extraction,
corner classification, cubic fitting, Newton reparameterization, continuous fit
validation, adjacent merging, authoritative topology, preview flattening, and
raster hierarchy validation. Prepared white-composited grayscale is cached with
the verified source. The exact fitter hoists immutable derivative differences
out of Newton's point loop and avoids scalar `np.clip` overhead while retaining
current-main reduction order. The five-million-step continuous-validation
budget and proof are unchanged: Coleman profiling measured that proof at about
0.10–0.14 seconds, not as the latency bottleneck.

On the 1,170 × 444 Coleman development stencil at 80.0 × 30.358974 mm and
threshold 122, authoritative current `main` took **8.16–8.47 seconds**
unprofiled for the first/final result. The new core path measured **0.020
seconds** to verify/decode, **0.046 seconds** to the useful quick mask/outline
(**0.067 seconds** cumulative), and **5.96 seconds** for the background exact
fit (**6.03 seconds** cumulative). The normal dialog's 160 ms debounce puts the
expected first visual near **0.23 seconds**. The final Coleman native-geometry
JSON and metadata JSON matched starting commit `32bd1ec` byte-for-byte. No
fitting tolerance, corner rule, Newton requirement, continuous proof, topology
rule, hierarchy rule, native persistence, transform, project/history,
planning/cache, or output-safety contract changed.

Focused verification currently passes **144 raster/fitter/dialog/desktop
tests** and **235 native-path, project/history, planning, digest, cache, and
toolpath tests**. This is automated Qt-free and offscreen-widget verification
only; no interactive GUI or physical camera/controller/motion/laser test is
claimed.

## Active desktop Import and status-message layout fixes

The native File menu now exposes one **Import** submenu containing **SVG…**,
**G-code…**, **LightBurn project…**, and **Raster image…**. The existing import
actions remain authoritative, including their callbacks, icons, enablement, and
`Ctrl+I` / `Ctrl+Shift+I` shortcuts; only their File-menu grouping and displayed
labels changed. The old direct File-menu import entries are absent.

The bottom status bar now responds to every `QStatusBar.messageChanged` signal.
While a temporary message is active, it constrains the permanent job-progress
widget to its readable minimum and hides editing details plus runtime and zoom
readouts only as required by the available width. Active preparation/execution
progress remains the highest-priority permanent widget. Clearing or timing out
the message automatically restores the normal responsive labels. Messages that
cannot fully fit beside progress at the narrowest supported width are clipped
before the permanent widgets and retained in the status-bar tooltip rather than
painting over other status text.

This is presentation-only desktop behavior. It changes no import parser or
project transaction, planning, controller, motion, homing, arming, laser output,
camera service, machine authority, or project geometry behavior. Verification
passed **58 focused tests** across the real menu/action construction, responsive
status geometry, control-surface source contract, reusable import review, and
all four desktop import integrations. Repository-wide Ruff,
`python -m compileall -q laser_aligner`, and `git diff --check` passed. This is
automated offscreen-widget coverage only; no interactive GUI or physical
hardware test is claimed.

## Active Objects layer-color swatch recovery

The Objects table again presents each assigned operation layer as a visible
24 px color button beside the layer name. The exact earlier implementation was
recovered from local branch/worktree commit `ebfac234`; the native Bézier branch
had been independently rebased onto merged raster-fit work and never included
that sibling UI commit, leaving the common ancestor's static 12 px icons in
place. Only the layer-color portion was restored; the recovered commit's
unrelated File-menu grouping was not copied.

The button sends its row's assigned layer ID to the existing `LayerPanel` color
chooser. Cancel emits no edit. A valid choice continues through the queued
`layerEdited` signal, `E3MainWindow._layer_edited()`, and `UpdateLayerCommand`,
so one undoable shared-layer change refreshes every Objects swatch, the
Cuts/Layers table and selected color control, the bottom palette, and workspace
vectors. Object selection and layer assignment remain independent, and speed,
power, passes, output state, visibility, scan settings, and power-correction
settings are preserved. Raster IMAGE and native cubic PATH rows use the same
assigned-layer control; raster-vectorization preview-overlay colors remain
separate and unchanged.

Focused Windows/offscreen coverage passed **64 tests** across Objects/Cuts,
layer-edit routing and history, native/raster workspace rendering, and raster-
vectorization UI. The complete Windows Python 3.14 suite passed **2,591 tests**
with **14 expected platform/capability skips**. Repository-wide Ruff,
`python -m compileall -q laser_aligner`, and `git diff --check` passed. This is
automated offscreen-widget verification only; no interactive GUI, camera,
controller, motion, homing, arming, laser-output, or physical test was performed
or is claimed.

## Active remove-simulation-mode milestone

Production simulation has been removed as a runtime and user capability. The
current configuration model and packaged default template accept only the real
serial-family transport boundary; first-run requires an explicitly saved real
machine and exits when canceled. `AppContext` constructs only local or remote
real camera services. Missing controllers and cameras remain offline and expose
their real errors rather than producing fake success or image state.

The former controller peer and transport live under `tests/fakes/` and are
injected only by tests. The product package no longer contains simulator camera
or generated-frame helpers, generated/frozen camera UI, or a camera test-frame
API. Legacy `simulation: false` configuration is normalized away. Before any
desktop runtime, credential, camera, or controller service is constructed,
`simulation: true`, a legacy simulator backend, an active saved simulator, or a
simulator-only registry opens an explicit recovery wizard. Recovery initially
selects nothing: the operator must select a configured physical machine or
create a new safe physical snapshot. Finish atomically replaces configuration,
retires simulator records with an exact one-time backup, and rolls back the
configuration, registry, credential, backup, and completion marker together on
failure. Cancel leaves those files untouched and exits without constructing a
runtime. Inactive simulator entries beside an active physical machine retain
their existing automatic atomic retirement behavior.

Normal recovery from a legacy configuration in the replaceable application
directory writes the repaired configuration into the upgrade-preserved user
state; an explicitly supplied `--config` is repaired in place. Both destinations
are stale-checked before the transaction writes. Both browser and desktop entry
points now construct `CoreRuntime`, whose active
saved-machine snapshot is the controller/work-area/laser and running-identity
authority passed to `AppContext`. The packaged and Python controller-port
defaults use the explicit `SELECT_CONTROLLER_PORT` sentinel. With no saved
registry, that sentinel and the former implicit `/dev/ttyUSB0` default are setup
errors; E3 does not create a plausible machine from either. An explicitly saved
physical `/dev/ttyUSB0` endpoint remains valid. Project, machine-registry, and
material schemas remain unchanged.

Every normal browser and desktop product entry point now grants process hardware
authority unconditionally. The browser parser no longer exposes `--hardware`,
and the normal shell/service entry points require no mode flag. The longstanding
`run-hardware.sh` and `run-desktop-hardware.sh` filenames remain only as exact
aliases to their normal launchers for compatibility; they cannot select a
different runtime. Desktop installation creates one normal application entry.
Hardware capability does not eagerly connect, move, Home, arm, or emit output;
`machine.allow_motion`, coordinate trust, preflight, exact-program authority,
temporary arming, bounds, STOP, and `M5` remain unchanged. Dedicated Pi
controller-owner services retain their separate explicit hardware gate.

Focused simulator-recovery, saved-machine authority, desktop startup, CLI,
camera-boundary, configuration, and first-run verification passed. The final
launch-authority follow-up passed **104 focused CLI/runtime/launcher tests** and
**284 focused machine-safety/runtime tests** across the internal hardware gate,
real disconnected-controller failures, strict GRBL/Marlin transcripts and
dialects, transport selection, and saved-machine authority. The complete
Windows Python 3.14 suite passed **2,352 tests** with **14 expected platform
skips**.
Repository-wide Ruff, `compileall -q laser_aligner`, and `git diff --check` also
passed. No physical controller, camera, motion, arming, or laser-output test was
performed or is claimed; unavailable hardware remains honestly offline while a
valid saved machine retains offline authoring and project editing.

The desktop startup-order follow-up inspects an explicitly supplied legacy
configuration named `default.json` before classifying any configuration as the
packaged first-run template. The actual packaged template still enters ordinary
first-run when no preserved configuration exists, and the configuration written
by first-run is inspected again before bridge credentials or `CoreRuntime` /
`AppContext` construction. Canceling either setup path exits before runtime
construction. Focused simulator-recovery and first-run verification passed **36
tests**. The complete Windows Python 3.14 suite passed **2,358 tests** with **14
expected platform skips**; repository-wide Ruff, `compileall -q laser_aligner`,
and `git diff --check` also passed. No physical hardware test was performed or
is claimed for this startup-only correction.

## Active native cubic Bézier path foundation

Project schema 3 persists PATH/POLYGON geometry as one validated, Qt-free native
representation containing line and cubic segments, open or closed subpaths,
compound paths, and an explicit `evenodd` or `nonzero` fill rule. Coordinates
remain normalized in object-local space while the existing `Transform` remains
the authority for size, both mirrors, rotation, and translation. Schema-1 and
schema-2 `geometry.polylines` load as equivalent native line-only subpaths in
memory; opening an old file does not rewrite it, and the next explicit save
writes only canonical schema-3 native geometry. Existing SVG, G-code, and
LightBurn polyline constructors pass through the same immediate compatibility
conversion and retain no second legacy geometry copy. Schema 3 is intentionally
forward-incompatible with older E3 builds that understand only schema 2; those
builds reject it rather than silently losing native path data.

The workspace builds `QPainterPath` line and cubic elements directly, applies
the persisted fill rule, and does not flatten native curves for display. Native
objects continue through project cloning, add/replace/delete, duplication,
grouping, layer assignment, object-level transforms, save/reopen, recovery, and
undo/redo as native geometry. Individual anchor/handle editing and native SVG
curve preservation remain follow-up work.

The native Objects panel exposes **Trace image to vectors…** only when exactly
one imported IMAGE object is selected. Its window-modal Raster Vectorization
dialog shows the original raster, generated foreground mask, and vector overlay.
Magenta, cyan, yellow, white, and black presets plus 0–100% opacity are
preview-only and repaint locally without rerunning fitting or changing geometry,
metadata, layer power, or output authority. Automatic Otsu, manual 0–255, and
usable-alpha detection are available with inversion, alpha cutoff, physical
minimum-feature area, smoothing, a millimetre fitting tolerance, outer-only or
full hierarchy output, and Replace or Keep/optionally-hide source handling.
Preview work is debounced and coalesced independently for one quick and one
exact worker plus the newest pending settings. The quick mask/outline remains
visible while exact verified fitting continues; only the verified result can
enable creation. Cancel performs no project mutation.

Imported-raster vectorization retains its fitted straight/cubic result instead
of destroying curves at the former `_fit_and_flatten_contour()` seam. The stages
canonicalize the complete closed-contour cycle, classify only corners persistent
across physical scales, add generic straight-run anchors, fit bounded line/cubic
segments with shared tangents at non-corner joins, validate/convert that fit to
one authoritative native subpath, reject exact cubic extrema outside the
image-local frame, and derive bounded preview points from that native geometry
without clipping. Bounded exact cubic self/adjacent-arc checks and adaptive
physical-space clearance prove the authoritative contour forest before the
existing 4× rasterized hierarchy comparison. Source- and 4×-resolution budgets
reject pathological masks before full allocation. Parent/depth/hole state and
quality metrics remain attached to each native subpath; no fitted cubic is
replaced by persisted polyline samples.

The raster fitter now incorporates only the compatible quality ideas from
historical reference commit `4310769`; that commit was neither merged nor used
as a whole-file source. Current-main canonicalization, physical-distance/
tolerance-aware corner classification, three-sample hard-corner anchoring,
generic straight-run anchors, shared non-corner tangents, frame-constrained
handles, exact extrema checking, native self/adjacent-arc topology, compound
clearance, hierarchy validation, native persistence, preview flattening, and
planning/cache identities remain authoritative. Inside those boundaries,
positive tangent-constrained cubic handles are refined by bounded Newton
reparameterization. Every accepted line/cubic receives a conservative
continuous proof against its target polyline using the convex hull of the
corresponding difference cubic, so a candidate that agrees only at stored
samples but forms a between-sample lobe is split. Adjacent like-kind pieces
merge only after a fresh fit proof and the current adjacent-native-arc check
pass. A separate 5,000,000-step fit-validation budget bounds that work.

Contour and metadata diagnostics now record conservative maximum fit error,
sampled mean/RMS fit error, fit-validation sample count, current-classifier hard
corners, recursive splits, verified merges, and the longest smooth fitted span;
the review dialog exposes the most useful values. Historical index/span corner
classification, historical frame/topology substitutes, the implicit
source-pixel trace-cleanup target and retry loop, the historical 0.01 mm default,
and its alternate preview/fit-error boundary were rejected as obsolete or as
unproven against current compound-contour safeguards. The current 0.10 mm
default, explicit user smoothing, current preview contribution to maximum
estimated deviation, and all downstream safeguards remain unchanged.

One compound native path preserves all selected outers and holes in the original
image-local frame with the source Transform and SHA-256. Replace/Keep/hide,
vector insertion, and any safe-layer creation are one undoable command. The
active layer is reused only when it is a visible Line layer at 0% power with
output disabled; otherwise E3 creates a visible `<image name> trace` Line layer
with the same safe defaults. The new vector and layer are selected, a retained
source remains below the vector, and its Transform is preserved. The ordinary
editable layer color remains independent of preview-overlay styling.

`object_polylines()` is the single native-curve-to-planning boundary. It applies
the complete object transform to anchors and controls first, then performs
deterministic recursive de Casteljau flattening in physical project millimetres
at **0.025 mm** tolerance. The normalized-geometry planning stage is version 2;
its dependency identity includes the tolerance and flattening algorithm version
so a stage-1 artifact cannot be reused. Downstream placement, containment,
preview, preflight, and G0/G1 generation continue to consume ordinary
`Polyline` values. Generation applies one aggregate 250,000-point normalization
budget across fresh LINE/FILL/RASTER vectors and normalized-cache hits before
publishing downstream artifacts. Closed compound subpaths must be separated by
more than the sum of their per-subpath curve envelopes plus a scale-aware numeric
margin; all-line subpaths carry no curve envelope. No controller spline or arc
command is introduced.

Before output acceptance, exact derivative-root extrema bound complete cubics in
rectangular work areas. Convex guarded polygons use recursive Bézier subdivision
and the convex-hull property, including the 0.025 mm flattening envelope. Those
checks are applied in project-local, placed machine, and controller-offset
domains in addition to the existing flattened-path checks. Compound fill
planning honors even-odd parity or deliberate nonzero winding; containment cut
ordering remains winding-independent and deepest-first. Cubic bounds are applied
per cubic, so an exact boundary line is not spuriously expanded merely because
another subpath contains a curve.

Native-path production caps are 8 levels of JSON nesting, 8,192 subpaths per
object, 100,000 segments per object, 250,000 segments per project, 250,000
flattened output points, 18 recursive subdivisions, and coordinate magnitude
1,000,000. Shape-history execute/undo/redo validates replacement-aware project
segment totals before mutation, and failed commands preserve both document and
history state. Existing raster caps remain 67,108,864 pixels in the 4× workspace,
4,096 retained connected components, 8,192 contours, 1,000,000 raw
pre-simplification points, 100,000 fitted segments, 5,000,000 bounded continuous
fit-validation steps, and 250,000 transient preview-flattened points. Limit
failures recommend simplifying or cleaning the source artwork.

This remains offline authoring and guarded planning behavior. It does not
connect, Home, move, arm, enable output, generate a job automatically, or start
execution. `machine.allow_motion`, coordinate/reference trust, exact program
authorization, temporary arming, Preview, preflight, START JOB, STOP/immediate
`M5`, controller dialects, and offline editing remain unchanged. Verification is
automated Qt-free and offscreen-widget geometry coverage only. The requested
post-rebase focused integration run passed **457 tests**. The Coleman stencil
diagnostic used the production automatic threshold (**Otsu 122**), 80.0 mm
width, 30.358974 mm height, no inversion, alpha cutoff 1, 0.05 mm² minimum
feature area, no smoothing, 0.10 mm fitting tolerance, and all contours. Its two
target rounded bars each retained a `CLCCLC` six-segment native sequence; their
maximum fit errors were **0.033948 mm** and **0.039448 mm**, their worst
non-corner join-angle discontinuities were **0 degrees**, and their centered
geometric difference was **0.038244 mm**. The complete Windows Python 3.14.4
suite passed **2,588 tests** with **14 expected platform skips**; repository-wide
Ruff, `compileall -q laser_aligner`, `git diff --check`, and
`git diff --check origin/main..HEAD` also passed. No controller, camera, motion,
homing, arming, laser-output, physical tracing-quality, or physical accuracy
verification is performed or claimed.

The historical-fitter consolidation passed **93 focused tests** across raster,
fitter, dialog, and desktop integration plus **311 native-path, topology, frame,
project/history, preflight, planning-stage, digest, cache, and golden tests**.
The complete Windows Python 3.14.4 suite passed **2,599 tests** with **14 expected
platform/capability skips**. Repository-wide Ruff,
`python -m compileall -q laser_aligner`, and `git diff --check` passed. This is
automated Qt-free and offscreen-widget verification only; no interactive GUI,
camera, controller, motion, homing, arming, laser-output, physical tracing-
quality, or physical accuracy test was performed or is claimed.

## Active Windows updater hardening

The packaged Windows updater now crosses an explicit external-process boundary
before launching the verified Inno Setup executable. E3 temporarily restores
standard Win32 DLL resolution, filters only `sys._MEIPASS`-rooted entries from a
copied child `PATH`, creates a detached process with the existing explicit Inno
arguments and installer-directory working directory, and then restores its own
DLL search state. Successful process creation is authoritative: if restoring
the dying parent's DLL state fails after the child exists, E3 logs that parent
cleanup failure and completes the handoff instead of claiming the installer did
not start. After the normal unsaved-project approval, the desktop starts the
same bounded shutdown used by an ordinary Close. Once close preparation is
accepted, the verified installer is spawned before synchronous runtime teardown
rather than waiting indefinitely for worker ownership to drain; late task
publication is already suppressed and the shared four-second process deadline is
active. A
process-creation failure after accepted terminal shutdown shows
a standalone error containing the verified installer path for manual launch,
then exits rather than presenting the stopped desktop as usable.

After rebasing this updater work onto the completed simulation-removal main,
focused updater, installer, offscreen Qt handoff, and real MainWindow drain
coverage passed **29 tests**. Focused no-simulation/runtime-authority,
`MachineService`, and exact controller-transcript regressions passed **61
tests**. The complete Windows Python 3.14 suite passed **2,368 tests** with **14
expected platform skips**; repository-wide Ruff, `compileall -q laser_aligner`,
and `git diff --check` also passed. The original installed PyInstaller
`--windowed --onedir` E3-to-visible-installer scenario has not been repeated and
is not package-verified. No physical controller, camera, motion, arming, or laser
verification was performed or is claimed.

## Active desktop layout v7 refactor

The desktop's default layout now keeps the canvas open to the status bar instead
of reserving a lower G-code/job area. Cuts, Camera, Objects, Shape, Templates,
Trace, Machine, and Material Recipes share one right-hand tabbed sidebar.
Template and Trace generation controls live beside their respective creation
workflows, while the persistent runtime strip owns Connect/Reconnect,
Disconnect, the deliberately disabled Pause control, and software STOP. Job
preparation, execution, and finishing progress is always represented in the
global status bar. At compact widths the status bar preserves progress first,
then exposes runtime, zoom, and edit details only as space allows; omitted
runtime detail remains available in its tooltip. Saved desktop geometry/state
is version 7 so older opaque dock layouts cannot recreate the removed panels.

The corrected workspace Live Overlay now offers nominal 0.5, 1, 2, 4, 5, 10,
and 15 fps selections and defaults to 2 fps. Its controller timer accepts the
nearest integer 15 fps period of 67 ms. Only one corrected-frame task may be in
flight: periodic ticks are dropped while it runs, and repeated explicit refresh
requests coalesce into at most one pending replacement. Slow correction or
network delivery therefore reduces the displayed frame rate instead of stacking
work. This is separate from the raw Live Monitor and camera capture rates.

The active UI work is rebased directly on `origin/main` commit
`e079f37b7b3249ff30b95a99f30fc7199921ea8a`, including PR #36's rule that an
offline camera reports stale bed-map status without opening the Bed Mapping
Required modal. Remote camera status parsing also tolerates the obsolete field
from a legacy physical Pi node only when it is exact boolean `synthetic: false`.
The returned mapping is copied before that field is removed; boolean `true`,
integer `0`, and every other value fail closed. Current fields are passed to
`CameraStatus` unchanged, the source mapping is not mutated, and no simulation
capability is restored.

The layout portion is presentation/action routing only, and the overlay-rate
change is camera scheduling only. The existing Preview, preflight, exact-program
authority, temporary arming, `MachineService`, guarded execution, STOP, and `M5`
boundaries are unchanged. Offscreen production-theme
layout checks covered 1600, 1080, and 900 px windows. A genuine 13 pt font audit
at 900 and 1080 px covered preparation, execution, every finishing state, status
containment, and mapped runtime-toolbar containment; Connect, Disconnect, Pause,
and STOP remained ordered and fully visible. Focused corrected-overlay,
controller scheduling, desktop layout, and async coverage passed **193 tests**.
Focused offline-camera coverage passed **9 tests**; remote-camera/status coverage
passed **65 tests** with **2 expected Linux-only V4L2 skips**; and PR #36 camera
provenance coverage passed **64 tests**. The complete Windows Python 3.14 suite
passed **2,402 tests** with **14 expected platform/privilege skips**.
Repository-wide Ruff, `compileall -q laser_aligner`, and `git diff --check`
passed. No interactive GUI, real camera, physical controller, motion, arming, or
laser-output test was performed or is claimed.

## Active Pi-owned remote job execution

Normal `e3bridge://` machine jobs now use the explicit high-level
`E3MACHINE/2` protocol and never silently fall back to the incompatible legacy
`E3BRIDGE/1` raw serial bridge. Windows `RemoteMachineService` owns exact program
preflight, bounded 64 KiB chunk upload, FINALIZE, operator START authorization,
monitoring, reconnect, and explicit STOP. The combined Pi node owns a persistent
`PiJobStore`, one `PiJobService`, and exactly one local `MachineService`/serial
session. Direct local serial continues through the original desktop
`MachineService` path.

Upload and START are separate. The Pi maps a client-generated canonical UUID to
a server-owned `.part` path, fsyncs bounded chunks, checks the declared
size/SHA-256 and strict UTF-8, runs independent local program validation,
journals the commit, and atomically renames only a verified job to `.gcode`.
FINALIZE binds the exact program digest, guarded output polygon, motion/power
flags, explicit GRBL/Marlin dialect, and current execution-policy digest. START
hashes and preflights the committed bytes again, writes `starting`, then performs
Pi-local connect/Home/park/arm/start. The later durable
`ownership_accepted = true` plus `start_accepted_at` transfers execution
ownership; the subsequent START response only reports that fact. After START is
sent, a lost or failed response is ownership-uncertain and is recovered by
querying that UUID; START is never retried blindly.

After acceptance, loss of Windows, Wi-Fi, TCP, or a monitoring client has no
controller effect and no heartbeat is required. The Pi locally streams one
command and waits for its acknowledgement before persisting progress; normal
powered completion still performs `M5`, planner barrier, Home, park, step-idle
restoration, and motor release. Explicit STOP halts further streaming and
attempts the configured controller stop plus `M5`. Detected controller
error/alarm, serial write/read failure, ACK timeout, corrupt stored data, or
runner/completion failure halts further streaming, attempts a best-effort `M5`,
invalidates controller trust as applicable, and records a terminal result while
the Pi service remains alive. STOP bypasses ordinary command/store serialization.
While active, another START, connect/reconnect/disconnect, Home/park, jog, manual
command, calibration motion, realtime sample, and stepper hold are rejected;
status and STOP remain allowed.

The durable states are receiving, prepared, starting, running, stopping,
complete, failed, stopped, and interrupted. A Pi process restart converts any
persisted active state to interrupted and never restores execution authority or
auto-resumes. This does not guarantee that a sudden process/power failure can
deliver software cleanup to an independently powered controller; physical
E-stop/interlock authority and operator attendance remain mandatory. Retention
is bounded to eight metadata records and the latest two terminal G-code files,
with receiving/prepared/active artifacts protected and stale `.part` files
cleaned after 24 hours. Job size is capped at 64 MiB, frame payload at 128 KiB,
and client paths are never accepted.

Protocol/store/server/desktop tests cover authentication and counted HMAC frames,
incompatible versions, traversal/malformed metadata, atomic crash recovery,
complete/partial/wrong uploads, duplicate FINALIZE/START, accepted-client
disconnect through complete remaining execution, prepared/upload disconnect,
reattach with exact persisted in-flight ACK progress, completed-offline discovery,
ordinary remote desktop shutdown with an empty observer cache, priority STOP
during ACK wait, all specified controller/serial failures, reboot interruption,
active-operation blocking, camera-client independence, local execution
preservation, and one real
`RemoteMachineService → E3MACHINE/2 → PiMachineServer → PiJobService →
MachineService` socket stack. After merging the complete Camera Trace
appearance-veto and exact Exposed-bed/4× Mask display work, the combined focused
Trace/Pi batch passed **383 tests** and the complete Windows Python 3.14
four-worker suite passed **2,843 tests** with **14 expected platform/privilege
skips**. Repository Ruff, bytecode compilation, and diff checking passed. No
interactive desktop, physical Pi, physical controller, motion, laser output,
process-kill recovery, or real network-disconnect test was performed; those
remain required before physical deployment and hardware acceptance.

## Current repository validation and deferred package check

Fast Development CI runs Windows Python 3.12 Ruff, desktop dependency/bytecode
validation, and the complete desktop-enabled suite with four bounded workers for
`fix/**`, `feature/**`, `agent/**`, `cleanup/**`, and `architecture/**` pushes.
Compatibility CI runs serial pytest on Windows Python 3.10 without desktop
extras and Windows Python 3.12 with desktop extras, plus repository Ruff, for
`main` pushes, pull requests targeting `main`, and manual dispatch. Direct
Linux/Pi components retain focused verification when changed; there is no
standing Ubuntu compatibility matrix.

The installed frozen PyInstaller `--windowed --onedir` E3-to-visible-Inno
handoff remains intentionally package-unverified because no disposable
interactive Windows environment was available. No lab installer or certificate
was applied to the development host, and the public update channel was not used
for the deferred exercise. This does not change the automated updater evidence
or any hardware, motion, arming, coordinate, bounds, preflight, STOP, or `M5`
authority.

## Historical verification record

The entries below record earlier milestones and may mention product simulation
that existed at the time. Those statements are historical evidence, not current
operator guidance or current functionality.

The desktop machine-configuration workflow is now generic across the existing
simulator, GRBL, and Marlin profiles without adding a controller dialect or a
second profile model. `MachineProfile` remains reusable motion-platform and
controller defaults, `ToolHeadProfile` remains reusable laser/tool defaults,
and each `MachineInstance` remains the operator's complete validated saved
snapshot. Machine Manager exposes the existing backend, protocol, endpoint,
timing, work-area, feed, Home/release/photo, laser, framing, offset, and guarded-
output values. Serial fields and GRBL-only step-idle settings are conditional.
Creating from profiles is distinct from editing a saved instance; neither
operation connects, Homes, jogs, arms, moves, emits, or executes work.

Machines created or duplicated through Machine Manager begin without another
machine's camera, calibration, or honeycomb-span binding, and profile-created
machines retain the existing safe-off motion/default-power/frame defaults.
Machine Setup names the immutable running machine and its machine/tool profiles,
reports current versus saved optical/calibration binding state, and offers an
explicit persistence-only action to bind the active optical profile to that
saved machine for a future launch. This action does not mutate the current
`CoreRuntime` identity or grant calibration, coordinate, motion, or output
authority. Until a matching bound profile is actually running, foreign
honeycomb support is not used as the current authoring/execution frame.

First-run onboarding now defaults to the software simulator and can instead
create a concrete saved machine from any existing physical machine profile plus
an existing physical tool-head profile. The selected schema-1 registry snapshot
is used on launch, while motion, default/frame power, and low-power framing stay
off and camera/calibration bindings stay empty. The optional network test checks
reachability only; saving performs no controller or camera action and is not
physical verification.

Normal new projects now resolve operation defaults from the immutable **running**
machine/tool profile identity, never the next-launch registry selection or
arbitrary user SQLite recipes. The curated priority is exact machine+tool, then
future explicit tool-only, then future universal records, with no tier mixing.
The existing Ender-3 S1 Pro plus generic 10 W identity retains all 13 historical
operations exactly. Other current combinations receive one visible Line layer
at `min(1000, running max work feed)` with 0% power, one pass, output disabled,
zero corrections, no air-assist assumption, and a visible instruction to
configure or apply a compatible recipe. `default_operation_layers()` and the
project/material/machine registry schemas remain unchanged. Project bounds and
machine-versus-honeycomb coordinate selection still come only from the actual
running work area and currently bound support.

Focused verification for this milestone passed **886 tests** across saved
profiles and runtime resolution, Machine Manager and Machine Setup, first-run,
material recipes, historical and resolved project defaults, coordinate/support
authority, structured preflight, `MachineService`, strict controller
transcripts, dialect/transport selection, deterministic planning goldens,
desktop async lifecycle, toolpath generation, and job planning. Repository-wide
Ruff, `compileall -q laser_aligner`, and `git diff --check` also passed. This was
automated Windows Python 3.13 verification only; no physical machine,
controller, camera, motion, arming, or laser behavior was re-verified or newly
claimed by this configuration/authoring change.

The machine core now has explicit transport and controller-dialect boundaries
without changing controller support or execution authority. The neutral
`MachineTransport` protocol remains limited to open, close, raw/line writes,
line reads, and drain. One construction-only `create_machine_transport()`
factory maps the existing saved `backend`, `port`, and `baudrate` values to a
fresh simulator, local POSIX serial, or authenticated `e3bridge://` network
transport. Bridge URI selection still happens before the local-platform gate,
so the network transport remains available on Windows while unsupported local
POSIX serial continues to fail clearly. Concrete network and POSIX imports stay
lazy, and the former `machine.serial_backend` protocol and factory imports remain
available for compatibility. No `machines.json` or configuration schema changed.

Current GRBL and Marlin command/parsing policy now lives in immutable,
Qt-neutral `ControllerDialect` values and a deterministic registry. Dialects
describe pure semantics: stable IDs, identity recognition and probes, response
classification, query/home/barrier/release/stop command policy, and existing
GRBL status, position, coordinate, and session parsing. They cannot open or
write a transport, acquire service locks, authorize output, or start work.
`protocol = auto` retains the existing startup delay and drain, GRBL-banner
recognition, ordered `$I` then `M115` probes, 1.0/1.5-second probe timeouts,
accepted responses, and fail-closed result; it sends no additional commands.
The simulator transport now delegates the same state and response behavior to a
separate in-process simulated-controller peer, leaving its transport surface as
communication mechanics while preserving its import path and observable test
state.

`MachineService` remains the sole normal safety, authorization, and orchestration
authority. It still decides when probing and writes are allowed and retains the
hardware gate, motion gate, temporary arming, program-digest authority, guarded
stream validation, command/ACK ownership, STOP epochs, cancellation, uncertain-
state/reconnect handling, job lifecycle, and all best-effort `M5` paths. A saved
machine profile continues to describe the physical motion platform and its
transport/controller settings; a tool-head profile continues to describe the
laser/tool configuration. Neither profile, a dialect, nor a transport grants
execution authority, and no stable profile IDs changed.

Focused machine-boundary verification passed 507 tests with the six expected
Windows skips for POSIX pseudoterminal/`termios` cases. That selection covered
MachineService, immutable dialects, strict GRBL/Marlin transcripts, the
simulator peer, transport selection, local/network/bridge behavior, saved
machine profiles and runtime resolution, structured preflight, deterministic
planner goldens, reconnect/runtime-strip behavior, Machine Setup/Manager, and
desktop async job lifecycle. After final parity-audit additions, the complete
MachineService/dialect/factory/transcript subset passed 269 tests. Repository-
wide Ruff, `compileall -q laser_aligner`, and `git diff --check` also passed.

An identical synthetic immediate-ACK loop measured a median 540.32 ns per ACK
before and 578.28 ns after the refactor: about 37.96 ns of policy-dispatch cost
per acknowledged line, with no registry lookup in the stream loop. That
CPU-only difference is negligible beside controller I/O and does not introduce
a generic execution framework. This refactor has automated verification only;
no physical GRBL or Marlin controller behavior was re-verified, and no new
machine/controller compatibility is claimed.

The existing SQLite `MaterialPreset` / `MaterialDatabase` system is now a
machine-aware material-recipe authoring library rather than a parallel preset
model. Recipes include the complete controlled `OperationLayer` settings,
optional stable motion-platform/tool-head profile scope, and an optional
recommended color. Compatibility is Qt-neutral and deterministic: exact
machine/tool, tool-only, universal, or incompatible by exact IDs only. The
desktop prioritizes compatible recipes, keeps incompatible rows visible for
custom CRUD, disables their Apply action, and refreshes against the immutable
running profile identity when the surrounding machine/profile UI changes.

Applying a compatible recipe performs one undoable `UpdateLayerCommand`. It
does no power/speed scaling, creates no geometry, and preserves the operation's
ID, authoring name, visibility, priority, and current output-enabled state; an
optional recommended color is the only authoring identity it may replace.
Recipes are not stored in `.e3laser` projects and grant no output authority.
Structured preflight and exact planning continue to inspect the resulting
ordinary layer values, and hand-edited layers remain supported. No controller,
motion, arming, stop, laser, G-code, JobPlan, project-schema, or execution path
changed.

The material database now uses an explicit in-place schema migration. Existing
row IDs and values are copied transactionally, old rows become universal,
new fields receive deterministic defaults, scope-aware rows with the same
material/name/thickness can coexist, and reopening is idempotent. Default
seeding is insert-only and cannot overwrite newer user data. The 13 existing
operator-supplied E3 10 W new-project operations and their exact-profile
built-in recipes derive from one curated value source while preserving every
historical layer field, order, color, correction, visibility, and output value.

Focused verification for this authoring/database increment passed 480 tests:
material/database migration and CRUD, complete default-layer parity, recipe
authority, structured preflight, deterministic planner goldens, toolpaths,
MachineService regressions, desktop material/layer integration, the real
startup-drained no-hardware action gate, dock wiring, and the full asynchronous
job-preflight desktop file. Repository Ruff, compileall, and diff checks also
pass. This increment requires no physical controller, motion, camera, arming,
or laser test.

The desktop project pipeline now has a Qt-neutral **structured job preflight**
before exact toolpath generation. `PreflightSeverity`, `PreflightFinding`,
`PreflightCounts`, and `JobPreflightReport` expose deterministic dotted finding
codes, structured context, severity counts, and one derived ready/blocker result.
`build_job_preflight_report()` inspects a detached `ProjectDocument` snapshot
against a detached `JobPreflightContext`; it does not flatten vector geometry,
decode raster pixels, build G-code, create Qt objects, contact a controller, or
change machine authority.

The report projects existing preparation rules rather than defining a second
planner. It covers project-versus-machine work-area agreement, machine versus
honeycomb-local coordinate authority, execution-grade support/frame and output-
polygon binding, calibration-profile identity, read-only bed-calibration
validity and honeycomb-support CURRENT state, layer/object/output eligibility,
operation-setting validity, configured machine work/travel feed ceilings,
bounded raster headers and aggregate resource limits, and known execution-
readiness facts. A stale bed calibration or support state blocks honeycomb-local
generation. Only provably exact local bounds for unrounded rectangles and valid
two-point lines become structured bounds blockers. Rounded rectangles, ellipses,
images, paths, and other complex geometry remain deferred with vector
flattening, fill/raster construction, placement, laser-spot correction, final
bounds, exact raster identity/decode, stream construction, and command
validation to the authoritative planner and guarded machine path.

Desktop Generate now runs snapshot, structured preflight, exact planning, and
Preview preparation under the existing owner-tokened asynchronous lifecycle. A
blocking report stops before `generate_project_gcode()` and opens a reusable,
non-modal structured findings dialog after releasing preparation ownership.
Ready and warning-only reports continue into exact planning and are embedded in
the window-modal exact Preview; warnings remain visible and non-blocking. The
view bounds rendered findings and structured context without truncating the
immutable report. STOP, project replacement, revision changes, and authority
changes retain their existing cancellation/stale-result behavior.

Focused Windows Python 3.13 verification passed **57 tests** across the core
report, reusable offscreen Qt view, embedded Preview, and planning-cache
contract; **64 tests** across the full desktop asynchronous job lifecycle;
**159 tests** across toolpath, JobPlan, staged planning, dependency digests,
cache behavior, and deterministic planning goldens; and **251 tests** across
raster assets, coordinate audit, calibration provenance/profiles, and
`MachineService` safety. Repository-wide Ruff, `compileall`, and final diff
checks are clean. This increment has no interactive GUI or physical controller,
motion, camera, arming, or laser verification and does not change their
authority or behavior.

The planner now has a behavior-preserving typed-stage spine for LINE output:
`SceneRevision -> NormalizedGeometryArtifact -> OperationArtifact ->
PlacedGeometryArtifact -> ControllerGeometryArtifact -> EncodedProgramArtifact
-> immutable JobPlan`. `SceneRevision` carries a canonical project-content
digest and the normalized, placed, and controller LINE artifacts carry
versioned dependency digests separate from their run-oriented artifact IDs.
`E3MainWindow` owns one bounded, lock-protected, in-memory `PlanningCache`
across exact background planning requests. Unchanged normalized geometry,
machine-beam placement, and controller geometry can therefore be reused while
fresh artifact metadata and the normal local/placed/controller safety
validation still run for every request. Operation wrapping, raster/fill
planning, encoded-program generation, and immutable `JobPlan` construction
remain uncached. The deterministic planning goldens remain unchanged.

Focused cache/planning verification passed **150 tests** with Ruff, compileall,
and diff checks clean before the benchmark-only addition. A repeatable Windows
benchmark using 8 LINE layers x 32 objects (256 objects), seven measured runs
per scenario, initially reported 325.598 ms median uncached generation and
317.806 ms warm identical regeneration. Cache hit/miss counts matched the
dependency model exactly, but warm identical planning improved only about
**2.4%**, showing that LINE geometry recomputation was not the dominant cost.
Profiling then identified repeated JobPlan G-code parsing as the actual hot
path. Two behavior-preserving follow-up changes first reduced each executable
JobPlan line from three word parses to one and then added a low-allocation scan
path that keeps the shared G-code regex and numeric semantics while avoiding
temporary `GcodeWord` objects and duplicate comment stripping in
`build_job_plan()`. The same 256-object benchmark improved to 221.688 ms median
uncached after the single-parse change and then to 199.619 ms after the
low-allocation scanner, with warm identical regeneration improving from
317.806 ms to 215.142 ms and then 195.586 ms. A further experiment that moved
JobPlan summary aggregates into the per-move loop produced no measurable
improvement and was rejected rather than merged. Routine optimization of this
roughly 0.20-second synthetic planning case is therefore paused; future
performance work should be driven by a user-visible slow workload such as a
large imported vector/raster job, not by chasing smaller benchmark-only gains.
These internal planning changes are automated-test and local-benchmark verified
only; no physical controller, motion, camera, or laser test was required.

The project layer now has a Qt-neutral **Importer Manifest / Registry**
foundation for foreign-file discovery before source content is committed into
an E3 project. `ImporterSpec`, `ImportCapability`, `ImportLayerManifest`,
`ImportScanManifest`, and `ImporterRegistry` provide immutable importer identity,
case-insensitive suffix lookup, file-size limits, capability declarations,
natural-size/layer scan facts, review warnings and approximations, and explicit
blocking errors or unsupported features. File manifests also carry the SHA-256
of the exact scanned source bytes. The default registry describes SVG, raster
images, LightBurn, and bounded foreign G-code using shared supported-suffix,
dialog-filter, and byte-limit constants.

LightBurn implements a bounded **scan -> strict parse** path on top of that
contract. `scan_lightburn_file()` and `scan_lightburn_project()` inspect bounded
XML structure without invoking the existing `_parse_shape()` geometry vectorizer.
The manifest reports the LightBurn format version, referenced cut layers, layer
names/mode hints/object counts, coordinate-processing facts, review warnings,
known approximations such as ellipse/rounded-rectangle/Bezier flattening and
vector-backup text, and explicit unsupported/blocking content. Embedded bitmaps,
text without a usable vector backup, unsupported shape/path types, malformed XML,
wrong extensions, and size-limit violations are surfaced fail-closed before
strict vector parsing. `load_lightburn_project()` reads the file once, performs
this scan, and enters the unchanged strict parser only when the manifest has no
blocking errors or unsupported features; the strict parser remains authoritative
for geometry conversion and detailed validation. Focused LightBurn scan/import,
manifest, and desktop-import tests reported **43 passed, 1 skipped**; the skip
was the PySide6-dependent desktop widget test in the local environment.

Foreign G-code now has the matching bounded **scan -> strict translate** path.
`scan_gcode_file()` and `scan_gcode_project()` follow modal units, absolute/
relative positioning, feed, power, laser mode, plane selection, and supported
G/M command state without calling `_motion_points()` or `_append_move()` and
therefore without sampling arcs or assembling E3 geometry during discovery.
The manifest reports source line/powered/travel counts, reconstructed feed/
power/M3-M4 operation combinations, coordinate-mode facts, stated or inferred
S-scale review information, arc-sampling approximations, and omitted controller
or work-coordinate behavior. Unsupported axes, words, G/M codes, block-delete
or checksum syntax, invalid/missing feed, conflicting or exceeded S-scale hints,
non-XY arc planes, and other known untranslatable constructs are reported
fail-closed before the existing strict translator runs. `load_gcode_project()`
reads the source once, scans it, and calls the unchanged strict translator only
when the manifest is ready. `ImportScanManifest` now also has immutable
`source_facts` for non-warning source statistics. Focused G-code/LightBurn scan
and importer plus manifest coverage reported **70 passed, 1 skipped**; the skip
was the PySide6-dependent G-code desktop widget test in the local environment.
Ruff, compileall, and diff checks were clean.

SVG now has the matching bounded scan and exact-source strict adapter.
`scan_svg_file()` hashes the exact bounded bytes and delegates to the capped SVG
parser only to produce detached geometry facts; it never constructs a
`SceneObject`. Natural physical dimensions, path/point counts, viewBox and
coordinate mapping, flattening approximations, parser errors, and incomplete
content are represented in the manifest. Existing fail-closed SVG semantics are
preserved: parser warnings become review blockers, and `load_svg_project()`
verifies the approved digest before the authoritative strict parse and native
object conversion.

Raster image discovery now reuses the bounded stable encoded-payload and header
metadata contract. `scan_raster_file()` reports exact encoded-byte SHA-256,
format and pixel dimensions, bit depth/channels/orientation/decode budget, and
the desktop's existing fitted-size and grayscale/dither facts without decoding
pixels or creating a project object. The post-review
`read_raster_asset_payload()` call requires the approved digest before any layer,
active-layer, history, selection, or object mutation. Newly created raster
layers are explicitly output-disabled; encoded-size, dimension, header,
decode-budget, display sizing, and one-/two-command undo behavior otherwise
remain unchanged.

All four formats now use that shared discovery contract in one native
desktop pre-import review flow. After file selection, the desktop runs the
format's bounded file scan and presents a reusable window-modal
`ImportReviewDialog` before invoking the existing strict loader or changing the
active authoring tool. The dialog shows source identity/size/format/capability
information, discovered layers or reconstructed operations, source and
coordinate facts, warnings, approximations, unsupported features, and errors,
including explicit empty states for facts a format does not report. Errors or
unsupported features disable **Import**; valid and warning-only manifests still
require an explicit **Import** action. Rendering is presentation-bounded to the
first 200 layer/operation rows and first 200 entries in each repeated fact or
message section; exact omitted counts remain visible and the immutable manifest
itself is not truncated. Cancel and blocked review return before
project layers, objects, history, selection, active layer, or creation/point-
pick authoring state changes. The existing strict SVG, raster, LightBurn, and
G-code paths remain authoritative and verify that newly read bytes match the
reviewed manifest's SHA-256; a changed source aborts without project/history/
selection/authoring mutation. Each format retains its existing undo/redo
transaction granularity. No project schema, controller path, motion, arming,
execution, or laser behavior changed. Focused Windows Python 3.13 verification
passed **204 tests** across the importer manifest, all four bounded scanners and
strict paths, the reusable offscreen Qt dialog, all four desktop integrations,
and their source/documentation contract. An additional raster-focused toolpath
run passed **32 tests** with 39 deselected.

Coverage includes explicit approval, warning-only acceptance, independent error
and unsupported-feature blockers, Cancel preservation of document/history/
selection/authoring state, deterministic UI truncation with exact omitted counts,
raw-byte digest generation and propagation, same-size source replacement after
approval, scan-before-strict ordering, strict-parser/probe rejection, and each
format's existing undo/redo behavior. Repository-wide Ruff, package compileall,
and diff checks also pass.

This flow is automated-test and offscreen-widget verified only; it required no
physical controller, motion, camera, or laser test.

Machine Setup now has a sixth **Coordinate Audit** tab after Accuracy
validation. Its refresh, JSON report copy, and clicked-point inspector are
read-only; only the explicit **Home / park and capture audit view** action uses
the existing laser-off parked precision-capture path. The audit reports the
detached running saved-machine/profile identity, expected and actually active
calibration profiles, controller/GRBL coordinate state, work and guarded beam/
carriage authorities, camera/lens/bed-map state, accepted support geometry, and
only the explicitly configured `machine.honeycomb_span_mm`. A missing physical
span or expected/active calibration mismatch is an explicit readiness blocker.
Bed Mapping now displays that same saved-machine span read-only and supplies it
unchanged to automatic four-edge detection and the three-hint fallback. An
unset span displays **Not configured** and blocks both detector workflows before
detection and without controller work, directing the operator to Machine
Manager instead of inventing a 190/191 mm value.
Captured evidence retains Home/park result, MPos/WPos/WCO, workspace/G92,
commanded-versus-reported error, before/after stability, timing, and bed-map
identity after normal motor-release cleanup clears current coordinate trust.
`MachineService` obtains these diagnostic samples with only the GRBL realtime
`?` byte through its existing transport, including `e3bridge://`; malformed or
missing frames fail the sample without granting authority or changing
controller state. Sampling refuses a running streamed job under the shared
command lock before transmitting the realtime byte and preserves job,
transport, coordinate, session, reconnect, authorization, and log state. The
audit overlay adds machine/work, guarded output, accepted support, and positive-
axis references; the shared Bed Mapping overlay remains axis-arrow-free by
default. A clicked audit point is bound to the published image, bed-map digest,
and accepted-support state/frame identity. It clears when a new audit capture
starts or any of that evidence changes, and copied reports recheck staleness so
they cannot retain an obsolete point. Follow-up review coverage now proves the
complete Home/park, before-sample, raw-burst, after-sample, motor-release, and
deferred-processing order; rejects capture-evidence publication when the image
write fails; directly exercises the optional Home-position snapshot through
`MachineService`; and verifies malformed realtime samples preserve existing
coordinate, reconnect, session, and authorization state. Permanent-fixture
reach editing and bounds proposals remain absent for the next increment. The
requested five-file focused Windows suite passes 276 tests, and the complete
11-file Increment 2 focused suite passes 434 tests; the precision-capture file
accounts for 19 tests. Repository-wide Ruff, compileall, and diff checks also
pass. This increment is automated-test and offscreen-widget verified only; no
physical controller, motion, camera, or laser test was performed.

The multi-machine foundation now carries an optional, validated physical
honeycomb ruler span on each saved machine. It remains unset for every generic
and Ender-3 S1 Pro starting profile until an operator explicitly configures it
in Machine Manager. `CoreRuntime` also passes a detached snapshot of the stable
running-machine, profile, camera, and calibration identities into `AppContext`.
The legacy Coordinate Audit fixture-reach evidence model is restored as
diagnostic-only state under
`<data_dir>/machine_state/<stable-machine-id>/fixture_reach.json`; renames retain
that path and duplicates begin without evidence. Preserved machine-state
directories permanently reserve their IDs even after registry deletion, so a
new or duplicated machine cannot inherit orphaned physical evidence. Only the
physical `legacy-config` machine can claim the old global `fixture_reach.json`,
using strict, no-clobber copy metadata; profile-created and duplicated machines
cannot win by launching first. The legacy source is never changed, malformed
evidence or claim metadata is ignored fail-safe, and a second machine cannot
inherit the claim. Explicitly saving valid scoped evidence clears a stale
in-process migration error because that scoped evidence is then authoritative.
Focused configuration, registry, runtime-identity, offscreen Machine Manager,
evidence isolation/restart, rename/duplicate, and migration tests pass. That
foundation increment changed no controller, motion, G-code, bounds, arming, or
laser behavior and was not physically tested.

The native desktop now has a bounded foreign G-code design importer for `.gc`,
`.gcode`, `.nc`, and `.tap`. It translates supported 2-D G0/G1/G2/G3 motion into
ordinary E3 path objects and reconstructs Line layers from modal feed/power
combinations. Imported layers are always output-disabled and foreign programs
are never streamed directly; subsequent execution still requires E3 generation,
exact Preview, and the guarded START JOB path. Unsupported coordinate-changing
or non-2-D commands fail import instead of being guessed. Focused parser and
offscreen desktop tests are included; this importer is not physically verified.

The native desktop now requires the final execution sequence **Generate -> exact
Preview -> START JOB** for both project programs and prepared Machine Setup
programs. The Preview is window-modal while it is open, so project authoring and
other main-window controls cannot mutate the reviewed source. Its distinct
bottom-right **START JOB** control closes the Preview and synchronously delegates
to the unchanged guarded `run_current_job()` path, leaving software STOP
accessible while preserving every stale-revision, support/map binding, raster
identity, connection, Home, motion, arming, bounds, and streamed-program check.
The main Job panel and Laser Tools menu can only open Preview; they no longer
offer a direct execution bypass. **Prepare Start Here…** still replaces rather
than executes a program, and the replacement must complete its own exact
Preview. Focused offscreen Qt acceptance and rejection tests verify modality,
blocked parent interaction, guarded handoff, Preview dismissal, STOP access,
stale rejection, bypass removal, Start Here non-execution, deferred rendering,
and unfinished-close invalidation. The mandatory exact-Preview execution gate
and its **START JOB** handoff were physically verified on 2026-08-16 through the
real Windows-laptop -> Raspberry-Pi -> controller/laser path described below.
Focused verification passed 333 tests:
15 exact-Preview tests, 57 desktop job tests, 49 compact-panel/layout/template/
runbook tests, 44 Machine Setup tests, and 168 core machine safety tests.

Earlier on 2026-08-16, a real powered job completed its streamed cutting
G-code, but automatic post-job Home / park did not finish and E3 remained in
the running state. A subsequent manual Home / park request was correctly
rejected with
`Cannot move to the photography position while a job is running` because the
completion worker still owned the machine. Ordinary Home / park already handled
this controller's missing terminal `$H` acknowledgement by requiring realtime
evidence of active `Home`, `Homing`, or the observed `Run` state followed by
`Idle`; automatic completion was still using the generic acknowledgement-only
running-job command path. Both paths now share the same fail-closed GRBL homing
acceptance state machine while retaining their distinct command-lock and
running-job/STOP ownership. Focused tests verify normal `ok`, each accepted
active-to-Idle transition, idle-only and malformed evidence, alarm/error,
disconnect, timeout, STOP cancellation, park/release ordering, and terminal job
publication. After that correction, the operator completed a physical acceptance
run on the same Windows-laptop -> Raspberry-Pi -> real-controller/laser rig:
**Generate -> modal exact Preview -> START JOB -> powered cut -> automatic Home
-> configured photography-position park -> motor release -> E3 Complete**. The
previous stuck `job.running=True` result did not recur. This physically verifies
the mandatory exact-Preview execution gate, the post-job GRBL homing correction,
and successful powered-job progression through Home, park, motor release, and
terminal Complete on this rig. It is not a safety certification and does not
physically verify STOP, alarm, error, timeout, disconnect, or other failure
paths; those remain automated-test evidence unless separately recorded.

Physical Pi 3 B+/C920 validation showed that OpenCV raw mode is not viable:
V4L2 negotiated MJPG at 1920×1080/30 fps, but `CAP_PROP_FORMAT=-1` was rejected
and `VideoCapture.read()` returned decoded 6,220,800-byte BGR frames. The
OpenCV raw-mode probe has therefore been removed. `CameraService` now first
attempts a narrow Linux V4L2 MMAP backend for persistent device paths. It
negotiates MJPG and the configured dimensions/rate, retains each bounded JPEG
packet unchanged, and decodes that same packet once for all ordinary camera and
precision consumers. Both representations share sequence, generation, and
capture timestamp. Native-size monitor requests forward the exact packet with
no resize or encode; unavailable native capture closes fully before the normal
decoded OpenCV fallback opens. That fallback is 1280×720/10 fps/quality 78,
while direct mode may deliver 1920×1080/10 fps. The V4L2 ABI abstraction,
buffer lifecycle, exact-byte path, fallback, camera lifecycle, precision, and
monitor behavior are automated-test verified without hardware. Physical native
V4L2 operation on the Pi 3 B+/C920 measured approximately 28.6% total CPU busy
(70.5% idle), roughly 116 MB RSS, and about 47.11 Mbps TX while the Raw Live
Monitor reported `DIRECT MJPEG` at 1920×1080 with a 10 fps monitor target. The
earlier approximately 1088 fps camera status was an accounting defect: the
sample was taken after V4L2 dequeue but before source-JPEG validation and decode,
so it did not represent a physical camera rate. Publication FPS now includes
validation and decode time; that correction is automated-test verified but has
not yet been physically rechecked. The physically measured prior transcoded
720p/10 fps baseline was about 18.11 Mbps TX, 2.2–2.4 CPU cores of active work,
and 146 MB RSS; each result is one observed configuration, not a universal
expectation.

The Raspberry Pi camera bridge now offers a bounded authenticated raw-monitor
mode on its existing `e3camera://` socket. One persistent connection carries
JPEG frames from the sole Pi-owned `CameraService`; the server and desktop both
use latest-frame replacement semantics, with two monitor clients maximum and a
4 MiB per-frame ceiling. The desktop now prefers 1920×1080 at 10 fps, offers
5/10/15 fps, and separately reports Pi-side usable-frame **Capture** FPS,
desktop socket **Network** receive FPS, Qt **Display** FPS after latest-frame
replacement, and source-frame **Age**, alongside the direct/transcoded mode.
It remains independent of machine connection and calibration authority. Focused
loopback, camera lifecycle, transport-timestamp, receive-accounting, and
offscreen desktop tests pass. The performance observation above is physical;
the corrected Capture / Network / Display / Age values are automated-test
verified only. Direct-path latency, controller responsiveness, precision-capture
coexistence, and go2rtc service impact remain physically unmeasured and must not
be inferred from desktop CI.

On 2026-08-16, physical Windows-laptop monitoring at 1920×1080 `DIRECT MJPEG`
measured Capture 17.4 fps, Network 10.1 fps, Display 7.7 fps, and source Age
7 ms with a 10 fps target. With a 15 fps target it measured Capture 17.2 fps,
Network 14.9 fps, Display 8.3 fps, and source Age 29 ms. The nearly proportional
increase in Network delivery without a corresponding Display increase localized
an approximately 8 fps ceiling to the Windows desktop presentation path while
Pi capture and socket delivery remained faster. The Raw Live Monitor now takes
the same bounded encoded JPEG packets through a narrow remote-camera API, keeps
only the latest received packet while a separate presentation worker is busy,
and uses Qt JPEG decoder-assisted scaling toward a thread-safe snapshot of the
current display size. The GUI thread now only constructs the `QPixmap`, presents
it, and updates diagnostics; ordinary decoded `monitor_frames()` callers remain
compatible. A repeatable local synthetic 1920×1080-to-899×506 comparison reduced
measured GUI-thread conversion/presentation work from 4.07 ms to 0.15 ms per
frame and total decode/preparation plus presentation from 8.49 ms to 4.82 ms;
the new 4.66 ms preparation occurs off the GUI thread and avoids full-resolution
BGR and QImage intermediates in this monitor path. The architecture, bounds,
dimensions, two-stage latest-frame replacement, resize behavior, diagnostics,
and lifecycle are automated-test and local-benchmark verified. The improvement
is **PHYSICALLY UNVERIFIED** until the real Windows-laptop 15 fps monitor test is
repeated; no 15 fps Display-performance conclusion may yet be inferred.

Explicit controller replacement now performs disconnect/laser-off cleanup
under the UI action's original STOP generation, then captures and binds the
post-cleanup generation for the replacement connection. The single generation
advance caused by disconnect is required; an additional concurrent STOP before
connect or a STOP during connect still cancels replacement. Both the native
Machine panel and Machine Setup use this shared service operation. Successful
replacement remains HOME REQUIRED with coordinate and jog references invalid;
there is no automatic Home, motion, job resume, arming, or laser authority.
This correction is automated-test verified and awaits physical STOP/reconnect
validation.

The desktop now presents an explicit **Reconnect** action when an established
controller session is marked RECONNECT REQUIRED. This operator action performs
one disconnect followed by the ordinary connection path; it never retries in
the background, homes, moves, resumes, or arms. A successful replacement
session remains HOME REQUIRED with coordinate and jog references invalid. A
failed replacement remains safely disconnected. Native modal message boxes
also receive one queued polish/update/repaint immediately after their first
show event. This application-wide, non-blocking workaround addresses the
observed Linux compositor/backing-store first-exposure failure without changing
modality or the dark theme; focused offscreen Qt coverage verifies visible
content, queued repaint execution, modal results, and parent usability. Both UI
corrections are automated-test verified and await physical Linux validation.

CI now validates the desktop on Windows only. Fast Development CI runs for
development pushes under `fix/**`, `feature/**`, `agent/**`, and `cleanup/**`;
it uses Windows Python 3.12 for Ruff, dependency/bytecode validation, and the
complete desktop-enabled pytest suite with four bounded xdist workers. Branches
outside those patterns, including `architecture/**`, receive the full automated
gate when opened as a pull request to `main`. The main compatibility workflow
runs Windows Python 3.10 without desktop extras, Windows Python 3.12 with desktop
extras, and a separate Windows Python 3.12 Ruff job for pushes/PRs targeting
`main` or `desktop-v1` and for manual dispatch. Linux desktop CI is no longer a
supported compatibility gate. Existing Linux/Pi runtime components and any
legacy Linux packaging path are separate concerns and require focused
verification when changed.

Physical reconnect after the software STOP test found the controller alive but
alarm-locked: settings queries succeeded while connection normalization's `M5`
was rejected with GRBL `error:9`. Connect now shares Home / park's narrow
pre-home recovery: only this exact consumed rejection, and only with mandatory
Home / park configured, permits `$X` followed by a second acknowledged `M5`.
The connection remains HOME REQUIRED with no coordinate or jog reference, and
Connect never homes or moves automatically. Other errors, alarms, unlock or
second-`M5` failures, disconnects, and timeouts fail closed. This correction is
automated-test verified but awaits physical reconnect and Home / park
validation on the controller.

Physical jog validation found that the requested feed was emitted on `G0`, so
GRBL used its configured rapid positioning rate and the Jog panel's speed field
did not control the observed motion. Guarded jogging now retains its trusted
absolute-target architecture but emits laser-off feed-controlled `G1` motion;
the requested feed and existing travel-feed ceiling therefore apply to the
controller move. This correction is automated-test verified but awaits a
repeat physical jog at both low and normal feed settings.

On 2026-08-15 the Raspberry Pi hardware-node candidate was physically exercised
with the installed controller and camera. The remote camera delivered the
configured 1920 x 1080 MJPG stream at 30 fps, and the authenticated controller
bridge connected and delivered commands to the physical GRBL-derived
controller. A `$H` command completed the physical double-touch homing motion,
but no terminal `ok` reached E3, so the prior acknowledgement-only Home / park
path timed out and correctly refused to issue the park move. The application
now prefers the normal `$H` acknowledgement but can verify this controller from
a realtime active-homing (`Home`/`Run`) to `Idle` transition; an immediately
idle, alarmed, disconnected, stopped, or otherwise ambiguous exchange fails
closed and requires reconnect. The bridge source and loopback coverage show
that complete serial lines, including `ok`, are forwarded without filtering,
but the physical session did not capture Pi-side raw serial traffic. Therefore
the available evidence cannot distinguish a controller-omitted acknowledgement
from a lower-level serial/bridge loss. The later 2026-08-16 powered-job
acceptance run described above physically verified the corrected shared homing
exchange and configured park pose in that successful completion path.

Initial transport opening now receives one bounded retry only before this
`MachineService` instance has established any trusted controller session.
Configuration, protocol, and bridge-authentication errors are not retried, and
an established session that becomes uncertain is never automatically
reconnected or resumed.

This historical entry describes the superseded `E3BRIDGE/1` raw-serial
candidate, not the current `E3MACHINE/2` ownership semantics. That earlier
Windows-to-Raspberry-Pi candidate placed authenticated controller and camera
transports underneath the existing guarded services. Its controller path kept
the desktop `MachineService` as the command owner and used a Pi-local realtime
stop/reset plus `M5` after client loss. The camera path
keeps V4L2 ownership and precision acquisition on the Pi, transfers retained
frames to the desktop, preserves sequence/generation/control diagnostics, and
rejects mismatched Pi/desktop capture profiles before startup. Twelve focused
loopback tests and Python bytecode compilation pass in an isolated harness. The
restored GitHub Actions matrix passes on Ubuntu with Python 3.10, 3.11, and
3.12, and on Windows with Python 3.10 and 3.12; the Python 3.12 jobs include the
desktop extras and offscreen Qt suite. Ruff, dependency checks, and bytecode
compilation pass in that same run. Local Linux verification also includes 1,758
repository-wide tests, 1,371 portable tests without PySide6, and the focused
network tests. The camera mode, bridge authentication, and controller command
delivery are now physically bring-up verified as described above. Network-loss
cleanup and calibration repeatability remain physically unverified. Corrected
post-job homing, photography parking, motor release, and powered completion were
physically exercised in the specific successful 2026-08-16 acceptance run; the
unexercised failure paths retain automated-test evidence only.

Fine-registration reset now immediately re-evaluates the retained eight-mark
capture against the restored base map instead of discarding the review and
leaving **Apply reviewed full-bed map** disabled. The full-map axis-span gate
also allows the support-contained pattern's measured 69.9% Y span (68% minimum,
with the independent 35% hull-coverage gate retained). The saved 2026-08-14
capture then qualifies with seven inliers, 0.084 mm RMS, 36.7% hull coverage,
and 0.695 mm maximum modeled correction. Focused reset and homography-gate tests
pass; applying this refinement has not yet been physically tested.

After applying that full-bed map, the first automatic honeycomb re-teach fell
back to unseeded segmentation because the accepted teaching metadata correctly
carried the superseded bed-map digest. It selected the outer right ruler edge
and failed the nominal-size gate by 14.38 mm. Setup re-teaching now permits the
integrity-checked prior teaching image to seed pixel registration even when its
map digest is stale; four fresh edges are still independently fitted and gated
through the new map before acceptance. The exact 2026-08-14 capture now resolves
the cutting surface with mapped side disagreement below the 2.85 mm teaching
limit. Execution continues to reject stale map/support bindings. Focused stale-
map and legacy-upgrade tests pass; the corrected button flow awaits live retry.

The powered dense 5×5 fit now places its five machine-axis nodes across an
exact 180 × 180 mm center span on the current support, retaining 5 mm crosses.
Every cross endpoint must remain inside both the freshly taught support and the
explicit configured honeycomb-output polygon. That exact polygon is stored with
the calibration session, used for generation and MachineService preflight, and
passed unchanged at Start. Profiles without an explicit polygon retain the
legacy conservative support/machine-rectangle layout. Focused 180 mm generation,
session-binding, and desktop calibration-job tests pass; the expanded pattern
has not yet been physically run.

New projects now contain the operator-supplied E3 10 W starting profiles in
Cuts / Layers slots 00–12: seven line-cut profiles (paper, two plywood types,
MDF, opaque black acrylic, vegetable-tanned leather, and cardboard/chipboard)
followed by six raster profiles. Speed, power, passes, raster interval, scan
angle, overscan, semantic colors, and zero power-correction values match the
2026-08-14 workbook except for the operator's corrected slot-00 paper cut:
1500 mm/min at 100% power. Existing saved projects are not rewritten. These are
unverified starting values for a machine with no air assist, not guaranteed
material settings; no profile has been physically acceptance-tested here.

Machine Setup jobs remain absolute machine-coordinate programs, but when the
active authoring canvas is honeycomb-local their workspace and popup previews
now use the current rigid support transform. This corrects a display-only bug
that drew valid fine-registration targets outside the visible support by
treating machine coordinates as local coordinates. Generated G-code and
machine preflight are unchanged.

The desktop now models an automatically detected honeycomb as a real movable
job coordinate system instead of conflating it with the persisted machine
rectangle. New projects created with a current, execution-verifiable schema-2
support use explicit `honeycomb_local` coordinates from X0/Y0 to the physical
span configured for the running saved machine; legacy schema-1 projects migrate
explicitly as `machine`. The four independently fitted and mapped corners are
reduced to a closest-fit right-handed rigid frame so small edge disagreement
cannot shear project geometry. Camera rectification, the authoring grid, Trace,
and toolpath preview can share that local frame.

Vector, fill, image-raster, and frame output is planned in local coordinates,
then rigidly placed in machine coordinates before laser-spot correction.
Generation independently checks local support bounds, placed beam geometry,
spot-corrected controller paths, and the selected execution authority. A prepared
honeycomb-local job binds the support pose, a digest of the complete bed map,
and the exact configured output polygon reviewed with the job; Preview, export,
Start Here, and Start reject stale bindings. Every powered segment in a
post-map Machine Setup pattern is likewise contained in the measured support,
the complete program remains machine-bounded, and the session is bound to that
exact support/map identity. Start first runs static program and machine-bound
preflight, rechecks the immutable support/map/output-polygon binding without a
camera capture, performs one laser-off Home, and begins the validated program
without parking at the photography pose. A missing, legacy, corrupt, or stale
support binding fails closed. The
powered base-map pattern is the intentional bootstrap exception because that
map is required to express a support in machine coordinates; it remains bounded
by the configured machine area and requires a restrained sacrificial sheet over
the exact reviewed pattern.
The complete 190 mm surface is available for authoring. On 2026-08-13 the
operator explicitly confirmed that the physical output authority covers a
210 Ã— 210 mm square centered on the detected support. The local hardware
configuration records that exact fixed machine-coordinate polygon, in support
order, as `(18.218005, 29.679375)`, `(228.217364, 30.198421)`,
`(227.698319, 240.197779)`, and `(17.698960, 239.678734)` mm. Its
machine-axis-aligned bounds are X17.698960..228.217364 and
Y29.679375..240.197779 mm. It is not inferred from later camera detections and
does not alter camera calibration or Home/park bounds. Unreachable geometry is
rejected.
Core coordinate, rectification, persistence, toolpath, Trace, and offscreen
desktop tests pass. This workflow has not yet been physically acceptance-tested,
and physical stops/controller max-travel values remain operator verification
items. An automatic schema-2 teaching reference was accepted on 2026-08-13,
but it has not yet passed a repeated fresh-capture or powered-job physical
acceptance test; do not treat its presence as proof of output accuracy.

The desktop live camera overlay and Trace review now rectify directly into a
current honeycomb's X0..width, Y0..height frame. Without a current frame they
retain the machine-coordinate camera-area fallback, which can expand beyond the
configured rectangle solely to avoid cropping visible evidence. The active
saved schema-2 support spans about machine X27.0..218.7 and Y38.7..231.1 and is
execution-verifiable in software, but is not physically verified.
A separate green polygon maps the explicit guarded-output square into
honeycomb coordinates. Its local bounds are Xâˆ’10..200, Yâˆ’10..200: exactly
10 mm beyond each edge of the 190 mm support. Trace, template review, project
generation, and `MachineService` preflight use the same polygon. Only a job
bound to the current honeycomb signature may opt into it; ordinary jobs retain
the legacy rectangular policy, and the immutable preflight result binds the
exact polygon so a config change invalidates it. Focused rectification, display,
detection-boundary, color-sampling, live-overlay routing, cache-isolation, and
authority-separation tests pass. Direct honeycomb-local live-overlay framing was
interactively confirmed on 2026-08-13. A follow-on Trace attempt exposed a stale
in-memory 192 × 192 mm empty project after accepting the 190 × 190 mm
support: camera framing had updated, but the project-frame callback ignored an
already-local document. Clean, empty, unsaved projects now reconcile
local-to-local dimensions when the support changes and again immediately before
Trace or color sampling. Saved, dirty, and nonempty projects retain the strict
mismatch rejection. Focused offscreen lifecycle tests pass; the corrected Trace
button flow has not yet been repeated on hardware.

On 2026-08-12, a live powered fine-registration run exposed that its historical
fixed work-area fractions were independent of the newly detected honeycomb.
The saved support began near machine Y37.3 mm while the generated cross extended
to Y32.5 mm, and the operator reported a mark beyond the honeycomb. Fine
registration now derives its targets in the current detected support frame,
clips them to the guarded machine rectangle, verifies the complete cross extents
inside both regions during generation, binds the prepared session to that exact
support reference, and repeats polygon containment on the exact powered G-code
immediately before job preflight. The same support/map binding, containment,
and Start-time revalidation now applies to accuracy validation, dense 5×5 fit,
4×4 mesh validation, and shifted confirmation jobs. Dense target rectangles
remain machine-axis aligned inside the shrunken support-contained region so the
Cartesian mesh remains valid. Focused generation/start acceptance and rejection
tests pass; this correction has not yet been physically run.

Base-grid detection now rejects duplicate, irregularly spaced, and
edge-contaminated 25-point OpenCV lattices and continues through its remaining
candidate thresholds. The saved 2026-08-12 C920 capture that previously chose
a duplicate lattice containing a false bottom-edge hardware point now resolves
the correct keyed 25-point grid. Honeycomb-ruler periodicity now refines the
integer autocorrelation peak to a fractional-pixel tick pitch, avoiding the
observed 5 px quantization that reported 206.8 ticks across a physical 190 mm
ruler. Focused synthetic detector tests pass; the honeycomb change has not yet
been repeated with a fresh physical three-hint detection.

Honeycomb hints no longer act as ruler endpoints. They select the X ruler,
approximate shared zero/intersection, and Y ruler.
Vision fits both baselines, measures fractional-pixel 1 mm pitch, uses their
intersection as the detected zero, and projects the configured physical span;
the active bed map still independently checks that projected span before the
optional reference can be saved. Focused unit, application, and offscreen UI
tests pass; this redesigned interaction awaits a live C920 retry.

Honeycomb reference detection is now automatic-first. Edge-density segmentation
locates one dominant rectangular honeycomb, fits all four cutting-surface edges,
and retains their four mapped intersections as measured evidence. The active
bed map orders those raw corners as origin, +X, opposite, and +Y; the configured
physical span defines the nominal honeycomb-local dimensions but does not
fabricate the observed edge lengths or corners. Printed tick recognition is not
required. Accepting the reviewed result creates an execution-verifiable schema-2
reference. The three-click path is explicitly a last-resort display/diagnostic
fallback for failed or ambiguous automatic results and cannot authorize
honeycomb-local or powered post-map execution. Synthetic segmentation and
focused application/UI tests pass; the full automatic pipeline awaits a live
C920 capture.

Accepting automatic detection stores the exact reviewed homed-bed teaching PNG
and metadata as atomic files bound by its four image corners, image digest,
bed-map digest, and support-frame digest. Automatic re-detection can register
that image from support-local matches with bounded count and spatial coverage.
Job Start deliberately does not recapture or register it after the operator has
traced and reviewed the current image.
The older annotated `1920x1080-manual-focus-010` template and schema-1 support
artifacts remain diagnostic only and cannot pass the execution predicate.
Synthetic support-local registration, moved-support, scale-mismatch, and
coverage-rejection tests pass. A 2026-08-13 live Start capture exposed that the
former automatic pose check both falsely rejected interrupted ruler edges and
caused a redundant Home/park/capture/release/Home sequence. At the operator's
direction, Start now uses one Home with no intervening camera pose check. This
correction has not yet completed a powered physical job.

Native Machine Setup camera views now support a validated clockwise quarter-turn
presentation transform. The local C920 hardware profile is set to 90 degrees so
its sideways mount displays machine X toward screen-right and machine Y toward
screen-top. Overlays are rotated as image pixels and pointer selections are
inverted back to the original sensor coordinates; lens images, bed points,
homographies, saved captures, controller axes, and output bounds remain
unchanged. Configuration and offscreen picker-coordinate tests pass. The rotated
view has not yet been interactively inspected in the live hardware process.

The cutting-template designer now authors twelve semantic shapes through one
Qt-independent geometry vocabulary: rectangle, rounded rectangle, circle,
ellipse, capsule, triangle, diamond, regular polygon, star, one-flat circle,
two-flat circle, and washer. New `shape_grid` recipes retain row-major identity
and bounding-box spacing; legacy `rectangle_grid` version-1 templates migrate
as rounded rectangles. Washer OD/ID is stored as one logical compound object,
and containment-aware vector ordering cuts nested closed contours deepest-first
before nearest-travel optimization. Every nested contour now completes all of
its configured passes before its containing parent begins, independent of
winding, while unrelated contours retain pass-major ordering. Template features
carry semantic shape and
optional hole ratio, while legacy/unknown matching retains geometric fallback.
Direct Trace classification now recognizes high-confidence circle, ellipse,
triangle, regular-polygon, and washer silhouettes without forcing weak
candidates. Washer recognition uses parent/child contour hierarchy only from
filled-region masks and requires independent circular residual, circularity,
diameter-ratio, and strict concentricity gates; its proposed vector retains
both contours as one semantic object.
The Trace **Geometry output** selector now names this mode **Best-fit analytic
shapes** rather than the obsolete **Fitted rounded rectangles**, and recognized
washer rows display their fitted outer and inner diameters explicitly.
Repeated-grid review now flags direct cells whose observed rotation/dimensions
or repaired center disagree materially with the shared family as **damaged?**.
It also compares shrunken-interior intensity variation and edge density across
the current grid, marks strong exposed-bed outliers **likely cut/open**, and
leaves both categories unchecked while retaining their proposed traces. This
texture fallback remains conservative. When the current schema-2 support has
an integrity-checked accepted empty-honeycomb photograph, Trace additionally
rectifies that image through the same support-local frame and marks cells whose
interiors strongly match the exposed honeycomb. Image hash, complete bed-map,
and support-frame digests must all match; stale evidence is ignored. Synthetic,
application, and controller wiring tests cover both paths.

The saved 2026-08-14 07:37 C920 recovery frame was replayed read-only through
the current post-mesh map. Trace finds 14 direct rounded rectangles as a coherent
2 x 7 grid at 100% confidence. The accepted honeycomb background leaves the four
already-open cells unchecked and selects the ten remaining labels. At zero
border offset, its shared 83.24 x 22.45 mm fit differs from the intact printed
borders by about 0.02 mm in width and 0.04 mm in height. The operator's visible
`-0.20 mm` uniform offset instead trims every proposed edge by 0.20 mm, so it is
not an alignment-preserving cleanup setting. No powered recovery cut was run as
part of this software verification.
Automated geometry, migration, UI, matching, Trace, and toolpath tests cover
the implementation, including three-pass washers, reversed contours, multiple
washers, imported compound paths, and three nesting depths. No generated shape
or containment ordering has been run on physical hardware.

Per-operation and material-recipe Power Correction is implemented as a bounded,
material-specific commanded-power bias layered over GRBL `M4`. Vector paths use
turn-angle severity and the configured acceleration model to add at most three
collinear ramp blocks on each side of a real junction. Raster correction first
credits laser-off overscan and changes image-area power only when that overscan
is shorter than the modeled braking distance. Zero correction retains the prior
program shape; raw G-code keeps `M4`, laser-off rapid travel, guarded inline `S`
on `G1`, and final `M5`. Projects and migrated material databases default both
new values to zero. Focused model, mapping, geometry, raster, exact-Preview, UI,
material, and guarded-stream tests pass. No corrected powered job has been run
on hardware. The platform-neutral suite passes 1,596 tests with the 103
loopback-server security tests run separately outside the socket-restricted
sandbox; all 1,699 tests pass. Repository-wide Ruff checks also pass.

On 2026-08-14, toggling an object's **Visible** checkbox exposed a native Qt
re-entrancy crash: the synchronous history listener rebuilt the object tree
while its `itemChanged` callback still owned the emitting row. Object edits now
use a queued connection so the native callback returns before the undoable
document refresh. The focused object-list, history, and workspace suites pass
64 offscreen tests; this fix has not yet been interactively retried.

On 2026-08-11, a read-only `$$` query against the connected controller reported
`$120=500.000` and `$121=500.000` mm/s², matching the configured
`laser.preview_acceleration_mm_s2=500`. It also reported `$110/$111=10000`
mm/min, `$30=1000`, and `$32=1`. Controller/firmware identity and physical
acceleration were not independently measured, so this is stored-setting
readback rather than physical verification.

Exact Job Preview operation rows now translate generated powered-motion feed
into mm/s and percentage of the configured work-feed limit, independently from
the requested percentage/controller `S` power pair. The live move readout uses
the configured travel limit for rapid moves and work limit otherwise. Values
come from the immutable parsed G-code plan; this is a review display change and
does not modify generated or submitted controller output, whose required `F`
words remain intact.

All editable desktop dimensional spin boxes now accept explicit metric or
imperial values while continuing to return canonical millimetres to project,
calibration, bounds, and machine code. This includes lengths, areas, feed
rates, template/grid geometry, Trace settings, material/layer settings,
Machine Setup values, and editable jog distance. The browser's coordinate,
size, calibration-point, feed-rate, and coordinate-CSV inputs provide the same
conversion. Focused unit/parser and affected desktop widget suites pass; no
controller, calibration, or G-code storage schema was changed.

Repeated-grid Trace gap suggestions now optionally inspect only the expected
cell ROI for grayscale boundary evidence after the direct cells establish a
shared rounded-rectangle geometry. Evidence can make a bounded center
refinement without changing the shared dimensions or angle; unsupported gaps
remain explicitly inferred/review-required. Synthetic Trace tests cover
lower-side/side-edge recovery beneath simulated glare, no-evidence fallback,
internal-text resistance, and disabled gap inference. Real C920 glare recovery
on the 2 × 4 label scene remains to be physically validated.

Powered Machine Setup calibration jobs now hand off automatically to their
matching Home / park precision capture and scoring operation after successful
completion. The handoff is bound to the exact prepared filename and is cleared
when a job fails, stops, or is replaced; ordinary project jobs are unchanged.
Preview's **START JOB** does not show a powered-job warning or typed arming
phrase; the guarded run path creates the exact program's one-use temporary
authorization internally and submits the prepared job immediately.

Trace review uses fixed-screen-size, high-contrast numbered badges so object
IDs remain readable over detailed camera imagery. A tri-state **Select /
deselect all** checkbox reflects none, mixed, and complete selection and can
change the whole detection list in one action. The focused desktop panel and
workspace widget suites pass 45 tests for the current implementation. Loose
identical-cell grids also repair only the affected center axis when a missed
edge makes one observed cell materially narrower or shorter than the repeated
size; unaffected placement and rotation remain independently observed.

Historical desktop-foundation branch marker: **`desktop-v1`**

The Linux-machine work through **`15c2c7a`** was preserved and pushed before
the precision-camera feature commit **`99450df`** was integrated by cherry-pick.
The current branch also includes the later calibration, trace, persistence,
transport, and release-hardening work described below; use Git history rather
than this status document as the authoritative source revision.

Baseline before consolidation: **`778532b` — Polish desktop controls and add camera focus workflow**

Consolidated feature commits:

- **`ccac7c2` — Add multi-object camera tracing**
- **`e091e82` — Add batch object insertion command**
- **`c54b143` — Add desktop camera trace workflow**
- **`421091a` — Add offline trace inspection tool**
- **`f42511a` — Exclude local trace artifacts from releases**

Release metadata: **`0.2.0.dev0` (alpha-stage development build)**

This document describes the branch, not only the last release. Update it
when verification, platform support, known gaps, or active feature work changes.

## Repository status at this snapshot

The integrated feature work adds precision multi-frame camera capture
for clarity-sensitive analysis. Fine registration and accuracy validation now
wait for settling, discard buffered frames, require unique fresh frames,
aggregate subpixel cross centers with median/MAD rejection, and reject excessive
temporal jitter. Camera controls are reapplied and V4L2 values are read back
where available. Persisted reports expose frame sequences, sharpness, control
status, inlier/outlier counts, and per-mark jitter. Machine Setup offers a
guarded no-home recapture after the camera pose has been established, allowing
camera/detection variation to be distinguished from homing/pose variation.
Trace, matching, workspace capture, and calibration stills use a stable sharp
frame; continuous preview and streaming remain immediate single-frame paths.

Camera acquisition now has an explicit single-owner contract. Precision bursts,
V4L2 control changes, restarts, and synthetic scene changes cannot overlap;
ordinary preview snapshots remain available as copies of immutable published
frames. Shutdown invalidates the active generation, releases a blocked backend
before joining its reader, and prevents late control or capture results from
being published. The precision timeout now covers control reapplication,
settling, discarded frames, and samples after ownership is acquired. Diagnostics
report negotiated/observed FPS and sequence gaps, and manual-focus readback plus
its fresh post-settle scoring frame are one owned operation. Parked precision
and Trace captures now end the temporary motor hold immediately after the final
raw frame; lens correction and clarity scoring run afterward. A local 45-frame
1080p benchmark measured roughly 0.73 seconds for clarity scoring that no longer
extends the hold. Forty-five focused
camera/control/precision/application tests cover concurrent bursts, preview
contention, restart and shutdown cancellation, blocked reads, bounded V4L2
timeouts, frame-copy ownership, acquisition-deadline semantics, deferred
post-hold scoring, and restart rejection during deferred analysis. Real C920
backend release timing, negotiated-mode reporting, sustained delivery, and
control settling remain physically unverified.

The Camera panel also provides a non-destructive **Test focus range…** operation.
It serially applies each manual value, records three fresh post-settle sharpness
scores, ranks their medians, and restores the original focus/autofocus controls
without saving configuration or invalidating calibration. This permits focus
comparison against an unchanged scene and calibration. Applying or saving a new
final focus remains an optical change and still requires lens and bed
recalibration before precision placement. The sweep lifecycle and result UI are
automated-test verified; physical C920 sweep repeatability remains unverified.

Calibration state is stored in optical profiles keyed by configured camera
resolution and locked manual-focus value. Saving a new focus selects that
profile on the next restart; its lens captures/model, bed map, registration and
validation sessions, and honeycomb reference remain separate. Returning to a
previously calibrated focus restores that stack. Existing unprofiled data is
copied once into the profile inferred from recorded bed-map camera provenance,
with the legacy source retained. Profile selection does not detect a camera
remount or work-plane-height change; those still require fresh calibration.

Machine Setup now has a dedicated fresh keyed 5×5 base-bed mapping workflow for
a remounted camera. It generates 23 regular crosses plus two larger interior
orientation keys through the ordinary zero-power Preview and guarded powered-job path;
no old homography or manual image/machine point entry is required. Unseeded blob
and symmetric-grid detection uses the two keys to resolve all eight grid
rotations/reflections, rejects incomplete, unkeyed, ambiguous, duplicate,
zero-power, stale, or altered sessions, and requires all 25 RANSAC inliers within `0.50 mm`
RMS and `0.80 mm` maximum fit error. Candidate review does not mutate the active
map. Accepted points and the homography are persisted transactionally with
rollback, clear corrections tied to the old map, and record the unambiguous
generated controller-coordinate labels as normal on both axes. Synthetic
rotations/reflections, generation safety, session rejection,
hold/Home/park/release ordering, and transaction rollback are automated-test
covered.

On 2026-08-09 the fresh base workflow was physically exercised with the C920 at
`1920 x 1080`, the configured GRBL serial profile, X/Y work bounds `10..210 mm`,
a 5 mm laser boundary margin, centers `40,75,110,145,180 mm`, `S400`/40% marking
power, and 1200 mm/min. The saved capture detected 25/25 keyed marks with 25/25
RANSAC inliers, `0.1136 mm` RMS fit error, and `0.2685 mm` maximum error; the
operator reviewed the numbered overlay and applied that base map. The already
running pre-change process stored null axis-label metadata, but the keyed map
itself is applied and does not need to be repeated. Future fresh keyed installs
record normal label metadata directly. Exact controller/firmware identity was
not recorded, so this is physical workflow evidence rather than verification of
a named hardware/firmware configuration or a safety claim.

Later on 2026-08-09, guarded laser-off jogging was physically exercised after
Home / park. The operator designated controller coordinate **X245 mm** as the
mechanical X maximum after successfully reaching it without contacting the hard
stop; the carriage had already moved beyond the complete 190 mm honeycomb
support. Direction was then clarified against the configured Home / park pose
`X15 Y195`: **X−10/X+230 mm** established the selected X5..245 envelope, and
**Y−190/Y+20 mm** established the selected Y5..215 envelope. Y−200 reached the
negative endstop near controller Y−5, while Y−190 retained the operator's 10 mm
clearance. The earlier Y−90/Y105 report was a transcription error and is
superseded. The fixed polygon now explicitly requested by the operator reaches
Y240.197779, beyond that earlier laser-off Y215 jog evidence. The operator's
2026-08-13 assertion authorizes the configured software polygon for this
installation, but neither controller travel nor physical beam reach at those
extremes has been acceptance-tested. These are measured mechanical-jog reaches
only. They are not the
camera/calibration rectangle or authorization for laser output. The local
machine work area remains the configured and previously calibrated X10..210,
Y10..210 rectangle; the operator has since clarified that it was never intended
to define the physical honeycomb. It therefore remains conservative execution
authority pending documented laser-spot reach verification, not evidence of the
support size;
with the 5 mm laser boundary margin and zero spot offset, ordinary machine-frame
jobs retain guarded output X15..205, Y15..205. Honeycomb-bound jobs instead use
the separately configured fixed four-corner output polygon. Jogging intentionally
permits travel beyond the camera/calibration rectangle so the mechanical envelope
can be measured without changing calibration provenance. Honeycomb-local display
alone does not grant motion authority.

One packaged, versioned Permanent Camera Setup Guide is now the canonical
operator sequence. It is available from the Machine Setup footer and the main
Help menu, opens modelessly at the current numbered tab, and explicitly covers
the exact-Preview **START JOB** handoff. It warns that timeline Play and
**⏮ Start** only animate and that main **Generate** replaces a prepared
calibration job.
Automated UI/content/package tests keep its five tab headings and exact action
labels synchronized with the application.

Step 3 records a vision-detected pose for the movable honeycomb after a
ruler-overlay capture. Automatic square detection fits four independent edges;
reviewing and saving it records the raw mapped corners, their semantic topology,
and the exact accepted teaching image as an execution-verifiable schema-2
reference. This is separate from camera calibration but establishes the rigid
local job frame. Trace rectifies directly into it while a green polygon shows
guarded machine output.
Three rough clicks remain a last-resort corridor hint. Their fitted
baselines/shared zero can be saved as a legacy visual/diagnostic reference, but
they do not contain four-corner evidence and cannot authorize a honeycomb-local
or powered post-map job.
While those three hints are being placed, the picker shows the clean captured
frame rather than the diagnostic coordinate overlay. Cursor-centered wheel zoom,
middle/right-button panning, and double-click-to-fit improve placement without
changing the source-image coordinates supplied to detection.
For the hinted fallback, each ruler's bed-map-measured span must agree with the
configured physical span within 2 mm (or 1 percent for larger rulers); a poorer fit
is rejected before it can replace the saved visual reference. Recording or
clearing either reference does not mutate the laser-burned keyed bed map,
configured machine area, or guarded laser limits. An accepted automatic
reference does determine whether support-bound execution is available, and
prepared jobs are bound to its digest and invalidated when it changes.
Automated tests compare calibration and output-review state across detection
and recording and cover the execution-grade/legacy distinction.

The desktop Machine panel now exposes separately tested incremental XY jogging.
Home / park establishes the only accepted starting pose; each request is
translated to an absolute feed-controlled `G1` bracketed by an initial `M5`,
explicit `G21` and `G90`, a configured travel-feed ceiling, and a
planner-completion barrier.
The configured work-area rectangle is intentionally not applied to jogs because
jogging is the operator control used to measure the physical travel envelope.
STOP, disconnect, jobs, controller uncertainty, and motor release invalidate
the tracked jog position, and jogging is unavailable while armed or busy.
Automated tests cover repeated and beyond-configured-area moves, numeric/feed
rejection, UI gating, and a STOP/ACK race. Direction and the selected mechanical
endpoints were exercised on the active GRBL machine; STOP/reconnect behavior
was not physically measured during that session.

The native default workspace uses layout `v7`: Cuts/Layers, Camera, Objects,
Shape, Templates, Trace, Machine, and Material Recipes share one full-height
right column. The lower raw-G-code and Laser/job docks no longer exist, so the
bed/camera workspace reaches the bottom palette and global status area. The
optional Console remains a separate hidden bottom dock. Compatible older window
geometry and active right-tab choices may migrate, but opaque `v6` dock state is
not restored. Templates and Trace expose the shared Generate action below their
Create controls. Preparation and controller execution progress occupy the
bottom status bar, while Connect/Reconnect, Disconnect, deliberately disabled
Pause, and always-available software STOP occupy the non-hideable runtime strip.
The strip reflows at compact widths, and Reset workspace layout recomputes that
responsive row rather than restoring a clipped toolbar. Offscreen production-
theme tests cover `1600x900`, `1080x780`, and `900x680`, including status/progress
containment, compact STOP reachability, zero horizontal inspector overflow, and
a 420-pixel default sidebar. Operation numeric fields still commit once on edit
completion. Interactive desktop review remains pending.

The parked-bed default requests 45 unique frames within eight seconds. This
fits the configured 15 fps deadline (and the 10 fps synthetic source) with
scheduling margin while bounding a 1080p raw burst to roughly 267 MiB.
Median/MAD and jitter analysis screens the full burst; frames that remain
inliers for every mark are ranked for clarity, and final coordinates use the
per-mark median of the best 15 stable frames. Diagnostics persist the consensus
indices and sharpest representative frame. The prior full-inlier median and
single-sharpest-frame behaviors remain configurable. The operator reported the
single-frame experiment initially improving average RMS from about `0.20 mm`
to about `0.12 mm`, but three subsequent home-first 4×4 captures varied from
`0.457` through `0.169 mm` RMS. The consensus default is therefore automated-
test verified only and now needs the same physical repeatability comparison.

GRBL parked-bed calibration captures now scope motor holding to the measurement
window. The service reads and saves `$1`, selects `$1=255` before Home / park,
keeps both axes energized through the final precision frame, and restores the
saved idle delay before CPU-side image analysis. Restoration on capture failure,
repair of a stale continuous-hold configuration, refusal to guess a missing
`$1` before capture, and simulator no-op behavior are automated-test covered. The
physical controller was read-only probed with `$1=250`; the temporary override
was observed holding the axes, but restoring `$1=250` followed by a planner
dwell—and a subsequent `$1=0` forced-idle experiment—did not de-energize them.
The revised release path restores `$1`, then uses FluidNC's explicit `$MD`
motor-disable command when supported. A rejected `$MD` falls back to standard
GRBL `$SLP` and the required soft reset. Either path invalidates the coordinate
reference because loose axes can move, so the next hardware operation must
home. This explicit-disable revision is automated-test verified and its
physical X/Y release remains to be checked.
The first physical `$SLP` release succeeded, but the next Detect action exposed
the documented post-reset alarm as `M5 error:9`. The fallback now clears that
expected alarm after reset, and Home / park can also recover from this exact
pre-home error by unlocking, reissuing `M5`, and immediately running mandatory
homing. Unrelated errors are not suppressed. Repeat detection remains to be
physically rechecked with this recovery. Every new serial GRBL connection sends
`M5` and checks `$1`. If `$1=255` persisted, it restores the configured finite
idle delay; if `$1` cannot be read, connection performs that best-effort finite
restore and then fails clearly instead of trusting unknown state. Ordinary
connection no longer sends `$SLP` plus a soft reset merely to release
already-idle motors, avoiding the controller's audible reset announcement.
Explicit release after powered jobs and held captures retains the `$MD` or
`$SLP`/reset fallback. An abnormal process or power loss can still interrupt
restoration and warrants checking `$1`.

Connect initialization, individual command/ack exchanges, complete Home / park
sequences, and scoped camera holds now have exclusive ownership of the serial
reply stream. The desktop reports **Connecting** and keeps Connect, Disconnect,
and Home / park disabled until initialization finishes; software Stop remains
available. This fixes a physically observed race in which Home / park consumed
the `$1` line from Connect's `$$` query, producing a false missing-setting error
followed by a false `G21 error:2`. Annotated, spaced, and integral-decimal `$1`
reports are also accepted. The race is automated-test reproduced and fixed;
the physical Connect-then-Home / park sequence still needs rechecking.

Controller-required actions now attempt connection themselves when the
controller is offline. This covers desktop jobs, Home / park, jogging,
diagnostics, all parked Machine Setup captures, and the equivalent HTTP command,
positioning, arming, and run routes. A prepared job therefore keeps **START JOB**
available inside its exact Preview. Connection failure is reported as the
operation failure and prevents the requested action; STOP generation
invalidation prevents queued work from reconnecting and continuing. An
untrusted connection after STOP or an uncertain acknowledgement remains blocked
until the explicit reconnect path replaces it.

`tools/live_desktop_driver.py` provides a narrow live Qt diagnostic driver for
named status, Connect, Home / park, and camera-frame operations. It always starts
the real runtime with hardware access enabled and process-wide laser lockout;
there is no option to permit positive laser output or submit arbitrary G-code.
Optional screenshots and JSON output make the exercised live state available
for repeatable diagnosis.

Normalized repeated-object tracing now estimates its shared rounded-rectangle
rotation from populated row-center baselines, then refits regular spacing in
that orientation. This avoids amplifying small `minAreaRect` angle errors from
blurred rounded silhouettes. A separate grid-pose toggle allows direct cells
to retain their observed center and rotation while still sharing canonical
width, height, and corner radius; inferred cells remain snapped to the lattice.
Both modes are automated-test verified and await comparison on the physical
label sheet.

Desktop **Detect objects** no longer assumes a prior Home / park. For a live
machine it starts the temporary stepper hold, homes and parks, selects a fresh
interactive stable frame, restores the original GRBL idle behavior, then
rectifies and analyzes after release. A frozen simulator workspace remains an
immediate copy-only path. The sequencing and simulator bypass are automated-
test verified; after explicit motor release the UI intentionally returns to
**HOME REQUIRED**. The complete physical trace cycle remains to be exercised.

Dense calibration now persists the 5×5 fit, 4×4 interstitial validation, and
shifted confirmation as separate sessions. Each capture action explicitly
selects its matching session, preventing a later 4×4 preparation from making
the 5×5 capture reuse 4×4 targets. This repair is automated-test verified and
was subsequently exercised against the restrained physical marked sheet.

Shifted-confirmation preparation now records mutually exclusive confirmation
metadata. The earlier UI path incorrectly set both validation and confirmation,
causing the matching capture action to reject the job it had just prepared.
Shifted confirmation also uses a narrow 14-pixel seeded search and rejects any
detection shifted more than 10 pixels from its predicted location. The earlier
broad search visibly selected older neighboring grid marks and reported false
errors as large as 16 mm.
Attempting to rescore the original interstitial marks after applying their
refinement now explains that those marks are the refinement's input rather than
an independent check and directs the operator to the shifted-confirmation
capture action by its exact label.

Dense review semantics now distinguish unreliable detections from an accepted
single inferred node. Invalid results expose `rejected_ids`, render those cells
red as REJECTED, and report no inferred IDs; amber INFERRED is used only when
exactly one excluded cell is safely reconstructed and the complete fit passes
all application gates.

The same 2026-08-09 physical setup subsequently completed the current fine and
holdout sequence. The eight-mark fine capture reported an `0.342 mm` translation
scatter and an 8/8-inlier full-bed candidate at `0.136 mm` in-sample RMS. The
independent five-point capture passed at `0.283 mm` RMS, `0.385 mm` maximum,
and mean error X `-0.087`, Y `-0.013 mm`. After the dense results recorded above,
the operator also cut a label perimeter that visually tracked the printed
outline closely. The photograph is useful workflow evidence but was not a
metrology setup, so it does not establish a general physical accuracy limit.

Interactive clarity-sensitive operations are separated from the 45-frame
parked-bed calibration profile. Trace, template matching, color sampling,
workspace capture, and ordinary stable stills now select the sharpest of five
fresh frames after a 0.1-second settle and two-frame discard, with a two-second
deadline. This removes the calibration-burst delay from interactive work while
keeping a small sharpness selection step. It is automated-test verified but its
perceived latency has not yet been timed in the physical UI.

The final 2026-08-09 adversarial software audit hardened the boundaries shared
by those workflows. Machine ownership now serializes reconnect, Home, jog, arm,
and STOP generations; serial reopen discards old acknowledgement state and
bounds receive data; motion-only completion drains the controller planner; and
validated receipt/program integrity is rechecked at the hazardous execution
boundary. Configuration, HTTP requests, project/material/template documents,
SVG, G-code inputs, images, camera frames, calibration evidence, and vision
options now reject duplicate keys, nonstandard constants, coerced types,
non-finite values, malformed containers/topology, and oversized resources before
side effects. Calibration state persists before publication, and generated
G-code/captures use exclusive collision-resistant publication. Release ZIPs use
only tracked regular files, reject every symlink component and checkout escape,
and derive their version from canonical package metadata. Automatic post-job
calibration scoring is bound to the exact start receipt and program digest, so a
stale or merely same-named completed job cannot trigger capture.

The integrated Linux checkout passes all 1476 automated tests. Precision capture
is covered for genuinely fresh unique frames, configurable settling/discard and
burst counts, camera-control readback, sharp-frame selection, temporal
median/MAD rejection, jitter limits, persisted diagnostics, home-first capture,
and guarded no-home recapture. Real C920/V4L2 control readback, capture timing,
vibration settling, jitter thresholds, homing repeatability, and physical
fine-alignment accuracy remain to be verified on the laser machine before these
defaults are treated as proven hardware settings.

Successful powered serial jobs now remain active through cancellation-aware
extended command acknowledgements, a final `M5`, a pre-home planner-completion
barrier, automatic homing, a bounded absolute move to the configured
photography pose, a second motion-completion barrier, normal-idle restoration,
and explicit motor release. At that historical verification snapshot the
default-disabled system did not change fan/coolant state; the active typed Air
Assist implementation recorded above now adds only its explicitly configured
OFF/ON/OFF program behavior and laser-first cleanup. Zero-power jobs and every
stop, failure, emergency, and disconnect path skip the additional homing
and parking motion. The Laser panel distinguishes drain, home, park, and release
phases after stream progress reaches 100%; a terminal background-job error now
raises one desktop alert and is also copied into the in-app machine log.
Every GRBL connection explicitly releases the motors; connection and camera
cleanup repair a persisted camera-only `$1=255` to configured
`machine.grbl_step_idle_delay_ms` (250 ms by default), preventing a stale camera
hold from becoming normal power-on behavior. Tests cover delayed final `M5`
acknowledgement, planner-busy homing rejection until the new barrier, successful
parking, home and park failures, failed powered streams, FluidNC `$MD`, and the
`$SLP`/reset fallback without issuing fan/coolant commands when Air Assist is
disabled. On 2026-08-08 the
operator twice observed the head remain at the last powered point without
homing or parking. Process start time, source timestamps, the loaded profile,
and the generated `M4 S100` job rule out the previously suspected stale process
or disabled completion setting. The prior 3-second job acknowledgement timeout
could expire while a synchronized final `M5` drained motion, and `$H` had no
explicit pre-home planner barrier; test doubles reproduce both paths and their
fixes. The exact 2026-08-08 controller error was not captured. The later
2026-08-16 end-to-end powered acceptance run physically verified post-job
homing, photography parking, explicit release, and terminal Complete on this
rig, while failure-path behavior remains automated-test evidence only.

The final MachineService boundary now rejects non-exact backend and boolean
hardware/motion gates, non-finite or excessive feeds, persistent normal
`$1=255`, and arm timeouts outside 1–600 seconds even when settings bypass the
configuration loader or are mutated after construction. Both Arm and Start
re-parse the exact immutable program lines and recompute their digest,
motion/power flags, and full safety profile. Forged or altered preflight tokens
are rejected before transport output, while STOP, disarm, disconnect, failure,
and scoped motor-release cleanup retain an independent `M5` path. These
guarantees are adversarially automated-test verified; they are not a safety
rating or physical-controller verification.

The object-tracing implementation was consolidated into focused vision,
project-command, desktop-workflow, offline-tool, and artifact-policy commits.
The documentation was then reconciled with that state.

The subsequent Windows portability update selects POSIX serial lazily. Safe
browser and native desktop simulation now start on Windows without loading
`termios`; serial hardware remains unavailable there.

The current desktop update adds a simulation-only, memory-resident corrected
camera source. An operator can load a full-bed PNG/JPEG or generate a selected
template at a known pose, run the normal trace and alignment pipeline on the
frozen frame, and then restore the synthetic camera. This path is unavailable
when hardware access or a non-simulator machine backend is enabled.

The desktop now also owns a native Machine Setup workflow covering configured
camera controls, raw preview, checkerboard lens calibration, manual and
CSV-assisted bed mapping, 5×5 cross-grid detection, residual review, and
workpiece/fiducial checks. It now includes a separate eight-point fine-
registration stage that prepares zero-power or normally guarded powered cross jobs,
classifies multi-point residuals, and can apply only a reviewed global
camera-map translation within a 5 mm cumulative limit. Validated G-code can be
exported from the desktop. The browser remains available, but no operator
capability requires it.

The Machine Setup Lens tab now works against the live camera's exact resolution
and readiness state. It exposes every capture's detection, sharpness, coverage,
region, and exposure evidence; supports confirmed single/all evidence deletion;
and presents structured solve gates with per-view worst errors. Capture, solve,
and model clearing use the shared `AppContext` readiness/invalidation paths.
Cold legacy catalogs now probe only bounded image headers on the calling thread;
pending checkerboard feedback is indexed on a separate worker with detector
inputs capped at `640 x 360`, exact source dimensions retained, visible progress,
and deterministic evidence-mutation/Close guards. That index is advisory only:
the solve re-decodes and detects the selected originals at full resolution.
Index records now require strict finite/type-consistent fields and a SHA-256
content identity; malformed or legacy stat-only rows remain read-only during
status refresh and appear pending. Index and solve read each selected file into
one capped immutable encoded payload and derive the digest, dimensions, and
decoded pixels from those exact bytes. They check path identity around analysis
and compare a newly read final content signature before commit, including for a
same-size and same-mtime replacement. The Lens tab exposes **Re-index all
captures** whenever evidence exists so a ready-looking digest mismatch can be
recovered without deleting captures. Mixed-case PNG/JPEG extensions are
discovered deterministically with lossless same-stem preference. Fresh captures
are atomically staged as lossless PNG and measured through the identical bounded
index pipeline; the table displays exact measurement dimensions so unlike
scales are not presented as directly comparable.
The Camera summary also exposes observed and negotiated FPS.
Replacing or clearing the lens model visibly marks its dependent bed map stale
and disables registration and validation actions until remapping. Compact
offscreen interaction and stale-provenance transitions are automated-test
covered; hardware control readback and a physical diverse-view lens solve remain
unverified.

Machine Setup now runs Home / park, corrected and precision stills, checkerboard
capture and solve, registration/base/dense/validation captures, and workpiece
camera analysis outside the Qt GUI thread as a single owned operation. Its modal
window provides indeterminate progress and its own always-available software
STOP; competing setup actions and Close remain held until worker cleanup
completes. STOP-tainted results are discarded, and starting or failing a new
capture clears prior review/apply state. Offscreen tests cover event-loop
responsiveness, single-flight submission, GUI-thread presentation, STOP result
suppression, request-generation rejection of Home / park queued before STOP,
deferred close, and failure invalidation. Saved axis orientation is
now reported accurately even when bed provenance is stale, while mutation stays
gated on a valid map. Physical motion/camera verification remains pending.

Machine Setup additionally provides an implemented but not yet physically
verified 5×5 dense local-correction workflow for residual error that varies by
bed position. It preserves the current homography underneath, bounds node
movement and local gradients, maps consistently in both directions, and can be
removed independently. A 4×4 interstitial job validates positions not used for
fitting with 0.30 mm RMS and 0.60 mm maximum software gates. Powered 5×5,
4×4, and shifted-confirmation sessions require the current automatic four-corner
support, are generated within both it and the configured machine area, and are
rechecked against the exact support/map binding at Start. These new containment
and Start-verification paths have automated coverage but no physical run.

One coherent failed interstitial result can now produce a reviewed, bounded,
one-time mesh refinement. The refinement is tied to the exact mesh revision and
cannot be applied twice. Final verification uses a separately generated shifted
16-point pattern on fresh material. On 2026-08-09 the physical 4×4 check passed
at `0.273 mm` RMS and `0.475 mm` maximum error, and the shifted confirmation
passed at `0.237 mm` RMS and `0.376 mm` maximum error. Those measurements verify
that session and surface, not general repeatability after a setup change.

Machine Setup now stores explicit X/Y mapping-orientation flags with the bed
calibration and presents unambiguous NORMAL/OFF and REVERSED/ON controls. Fresh
keyed maps record their generated labels as normal automatically. Legacy and
manually labeled maps may remain visibly unrecorded until the operator confirms
them after a laser-off direction check; that confirmation does not mirror
points. The direction/bounds check remains a pre-production hardware check and
does not block the Step 3-to-Step 4 calibration transition. Window geometry, selected tab,
simulation scene, cross sizes, and marking speeds persist in the active data
directory. Marking power intentionally resets to zero each time Setup opens.
All desktop checkbox-based boolean options now use the same compact gray-OFF,
green-ON switch presentation; the Machine Setup X/Y controls use those switches
instead of one-shot reversal buttons.

Machine Setup now also presents the shared controller connection state and a
Connect/Disconnect action above every calibration tab. It uses the existing
guarded `MachineService`; connecting does not bypass hardware authority,
motion, homing, or arming gates.

Fine-registration, accuracy-validation, dense-fit, dense-validation, and
dense-confirmation sessions persist the exact bed homography/residual-mesh
revision active when their mark job is prepared. Powered sessions also persist
the execution-verifiable support signature, four taught corners, and complete
bed-map digest. Capture and offline analysis reject a legacy unidentified
session or any map change; Start additionally rechecks the exact program's
powered segments and current immutable support binding before arming. This prevents an old
powered session from being accepted after a fresh base map, translation,
full-map refinement, mesh change, or support change.

Live camera-refresh errors are now latched before the first modal notification.
The operator acknowledges one Camera unavailable message; timer-driven repeats
remain silent until a frame succeeds or the operator explicitly selects Refresh
camera. Recovery clears the latch and posts a non-modal status notice. This
prevents a camera owned by another application from repeatedly stealing focus.
Explicit Refresh camera now distinguishes a healthy capture from an offline,
frame-less, or faulted one. A failed capture is released and the configured
V4L2 device is reopened asynchronously before the corrected image is retried.
An online camera with a stale, legacy, or otherwise untrusted bed map is now
reported separately as **Bed mapping required** rather than being wrapped in
the exclusive-camera warning. Invalid rectification is rejected before worker
submission, repeats are latched, and the recovery action opens Machine Setup at
Lens or Bed mapping according to the accepted lens-model state. Corrected-view
processing failures from an otherwise healthy camera have their own latched
overlay alert. When the camera is offline, a stale map remains visible as a
status-bar requirement without opening the recovery modal; the prompt is
online-only. Visible overlays are invalidated immediately by focus or mapping
changes, and every in-flight result is identity-bound to the exact lens and bed
models used to produce it; late results are discarded and one replacement is
queued after calibration review closes.

Trace color picking is an explicit canvas state and retains the sampled BGR/Lab
color for neutral targets. The 2026-08-09 physical C920 workflow then exposed a
new regression: Auto selected the bright horizontal seams between the two
columns of dark labels, reported them as a high-confidence `2 × 6` grid, and
placed their centers about half a row pitch from the actual objects. Replay of
that exact saved frame now selects filled global/adaptive contrast hypotheses,
returns 14 observed full label bodies plus the two genuinely occluded top-left
cells as a `2 × 8` grid, and fits about `80.54 × 21.52 mm` geometry. The overlay
edge error on that frame is 0.25 mm median and 0.75 mm at the 90th percentile.
Synthetic adversaries cover dark/light polarity, severe gradients, low
contrast, internal opposite-polarity highlight bands, missing cells, and pose
jitter. Grid numbering is stable row-major. Trace now distinguishes the
configured camera/work crop from the smaller guarded laser-output area after
boundary margin and laser-spot-offset intersection. On the exact saved frame,
all raw right-column observations end inside the X210 camera crop at
X209.75..209.99; shared identical-cell sizing alone moves them at most 0.32 mm
past that crop. The configured 5 mm guard is stricter: ten fitted cells cross
the X/Y15..205 output area by up to 5.32 mm right, 5.51 mm top, and 1.76 mm
bottom, while eight observed contours touch the right/top raster edge and may
be cropped. Those cells remain visible in red and unchecked. Template matching
also excludes them; exact-frame replay retains only six safe detections and
rejects the resulting 37.5% feature coverage instead of accepting a false
16/16 alignment. Fitted rounded-rectangle output now retains the existing
uniform border offset as its default and also supports independent offsets for
the rotated object's Top, Right, Bottom, and Left edges. A one-edge adjustment
moves that edge and its adjoining corners without moving the opposite edge;
focused core and offscreen panel regressions cover rotated top-only trimming,
mode applicability, and option validation.
Trace object creation now defaults to replacing objects created by earlier
Trace captures as one undoable document operation. This prevents a completed
physical workpiece from remaining in the next generated project job, while
preserving drawings, imported objects, and all other non-Trace content. The
operator can disable replacement to accumulate batches intentionally, and the
temporary overlay action is explicitly distinguished from project-object
removal.

Machine Setup Step 3 now provides a parked work-area ruler reference. It holds
the steppers through Home / park and the final raw frame, releases them before
scoring and annotation, then overlays a 10 mm machine grid, orange camera/work
boundary, and green margin/spot-offset-aware output boundary. Full-size Qt
swatches and 40 mm coordinate labels remain readable at 900x680 and 1080x780.
The reference never changes configuration automatically and explicitly keeps
movable honeycomb support separate from the configured calibration/output
rectangles and verified laser reach. The repaired trace and ruler overlay have been reviewed against
the real frame, but the created-object trace has not yet been physically cut.

Home/park setup and park commands now receive a scoped minimum six-second
acknowledgement window for the slow controller observed in the real workflow.
Homing and park-completion waits remain 120 seconds; ordinary streamed job
lines retain the configured `machine.read_timeout`. The first implementation
still required a GRBL realtime `<Idle...>` report after `$H`; the physical
controller completed its double-touch homing cycle but did not provide the
expected report, first exposing a later six-second setup timeout and then the
120-second idle timeout. Home/park now continues from the `$H` acknowledgement
received after the endstop sequence and sends `G4 P0.01` after the park move as
a short positive planner-synchronization dwell. Fine-registration and
accuracy-validation analysis also allows six seconds for the physical bed to
settle after Home/park returns and then waits for three additional frames, with
a separate six-second freshness timeout. This excludes both cached pre-motion
images and fresh frames captured while the slow bed is still completing its
queued park move. This correction is automated-test verified
but still requires a repeated physical Home/park check.

GRBL Home/park now captures the active workspace and the active `G54`-`G59`
and `G92` offsets using read-only `$G`/`$#` queries. Absolute-motion jobs
re-query that state immediately before streaming and are rejected if it changed
after the camera-position reference was established. The snapshot is exposed
in machine status and logged for diagnosis. Focused simulator-backed serial
tests cover unchanged-state acceptance and changed-offset rejection; real
Falcon responses and a physical rejection test remain unverified.

The native window title now begins with the application name, package version,
and a short fingerprint of the installed application files before the project
name. This makes restarted source builds visibly distinguishable; release
packaging can override the fingerprint with
`E3_POSITIONING_SYSTEM_REVISION`. Its application display name is intentionally
empty because Qt/X11 otherwise appends a duplicate product-name suffix to the
complete native caption; the application name itself remains configured.

The desktop now opens a dedicated graphical Preview after project generation,
zero-power framing, and registration/validation job preparation. An immutable
`JobPlan` is parsed from the exact finalized G-code stream and retains
controller-ignored layer/pass/source context, physical laser-spot coordinates,
per-move timing/feed/power, and cut/travel statistics. The Preview provides
scrubbing, animated playback, display-only travel/power/inversion controls,
live move details, warnings, fit/pan/zoom, PNG export, per-operation visibility
and statistics, keyboard timeline navigation, and a dynamic generated-layer
legend. Generation can use source or nearest-path order, and Preview reports
the latter's rapid-travel savings against source order. Raster rows are kept in
fixed serpentine order so individual dark islands cannot be reordered or given
separate acceleration cycles. Imported images are alpha-composited onto white,
sampled at the configured exact physical pitch and scan angle in the active
project frame, and converted with deterministic 8x8 grayscale dithering. Source
minification is area-prefiltered before affine sampling so high-frequency detail
does not depend on source pixel phase or resolution. Source top/mirror/rotation
orientation matches the canvas. Full-row lead-in, white
gaps, and lead-out remain laser-off at engraving feed; desired and spot-corrected
motion are bounds checked. A shared PNG/JPEG/BMP contract bounds encoded files,
dimensions, bit depth, channels, and a conservative 16 MiB decoded footprint
before decode; row/sample/vector-edge/span work and 250,000-command jobs are
also bounded. TIFF is intentionally rejected rather than depending on an
optional Qt image plugin. Generated project jobs carry SHA-256 identities for
their external raster sources, with a Qt-free verifier available to block a
changed or moved asset. Image-only and mixed projects now include
transformed image bounds in zero-power framing, and zero-power raster cut distance
matches the exact unpowered plan for raster, fill, and line output. Nearest-path
ordering falls back to recorded source order above 512 vector paths instead
of entering quadratic planning.
Closed-vector fill, binary vector raster, raster overscan, and configurable
acceleration/command-delay time estimation feed the same exact program model.
A confirmation-gated **Prepare Start Here** action creates a new
bounded absolute-mm program at a reviewed move boundary without starting the
machine. The replacement records the configured controller photography pose,
and its exact plan includes the laser-off physical-spot approach to the selected
boundary after Home/park. Prepared maximum
power is displayed independently from controller execution progress, fixing
the idle-polling presentation that previously replaced a generated power value
with `no active controller job / 0%`. Project revisions invalidate the plan and
close its Preview. The existing generation, homing, arming, validation, and
streaming path is unchanged.

Desktop exact-job preparation is now owner-tokened from snapshot through final
view construction. The project clone and all Qt-free planning/indexing run on
owned workers; authoring is held only while the live document is cloned, and
software STOP remains available. Raw G-code, workspace paths, dedicated Preview
paths, and large backward timeline jumps are built in bounded GUI-thread slices.
Closing an unfinished Preview, STOP, new/open, project revision, renderer error,
or application close cancels acceptance and cannot enable Run/export or clear a
newer renderer's busy state. Application shutdown retains worker ownership and
suppresses callbacks, but drains for at most one second before bounded runtime
teardown under the shared four-second process deadline. Generation no longer
writes an implicit G-code artifact;
explicit export is the only desktop file-write path. Offscreen tests cover 1k
and 100k early close, stale success/failure registration collisions, all three
renderer failure sites, zero-power framing, Start Here, project replacement/shutdown,
250k snapshot responsiveness, and 250k backward scrubbing.

Raster workspace items retain their exact payload-bound SHA across unrelated
document refreshes, eliminating repeated full-file hashes and decodes during
ordinary edits. Cache resolution is budgeted across all unique current project
sources; retained previews downscale as source pressure grows and reload from
their exact payload in cancellable one-source GUI slices when removals make a
larger resolution budget available.
If a source changes in place, the next generation compares its new job
identity with the displayed identity, refreshes the canvas from one exact stable
payload, rejects that result, and requires another Generate/Preview cycle before
Run or export. Tests cover stable-stat same-path mutation, one-read decode/hash
binding, five-source cache residency, zero-reread unrelated edits with a live Qt
heartbeat, sequential live-item/cache rebudgeting with quality recovery, and
first-generation rejection followed by reviewed acceptance. Start Here tests
cover photo-pose metadata, spot-offset approach parity, asset preservation, and
machine program preflight.

## Verified in the current Linux checkout

- **1476 tests passed in 374.33 seconds** with Qt using the offscreen platform,
  including the HTTP security tests with loopback socket access.
- A clean temporary wheel build produced
  `laser_camera_aligner-0.2.0.dev0-py3-none-any.whl` (440,290 bytes, SHA-256
  `0d54ead9f6269afa5205516e17dd019be39d7bc9d803f533fe4f90201256e3dc`).
  Its installed package was byte-identical to the live package tree, both
  entry-point help commands succeeded, packaged web/setup-guide resources were
  present, and the installed simulator produced a `1920 x 1080` frame.
- The tracked-manifest source ZIP contains 210 entries and passes `unzip -t`.
  It excludes local configuration, captures, calibration state, generated jobs,
  logs, caches, and build artifacts. All package/build/install outputs remained
  under `/tmp`; no repository-local artifact was produced.
- Exact-job Preview verification covers final-stream parsing, immutable move
  context, spot-offset recovery, powered-rapid warnings, time scrubbing,
  keyboard timeline navigation, operation visibility, planner comparison,
  fill/raster generation, area-prefiltered grayscale image dithering, alpha handling, canvas-
  consistent source orientation, absolute scan angles, exact non-integral pitch,
  contiguous serpentine rows, image/mixed framing, zero-power metrics, encoded
  and decoded source limits, content-identity invalidation, phase/resolution
  invariance, aggregate pre-iteration overscan/complexity rejection, and the
  large-vector planner fallback,
  guarded Start Here rebuilding, PNG rendering, and separation of prepared
  maximum power from controller progress. The complete dialog was also rendered
  and visually inspected offscreen at 1120 × 760. The mandatory exact-Preview
  -> **START JOB** execution gate was physically verified on the real hardware
  path on 2026-08-16; broader interactive Preview controls and rejection paths
  retain their existing automated or offscreen evidence unless separately noted.
- The icon-only Job toolbar now renders Preview as an original monitor/toolpath
  glyph rather than falling back to the action text. The glyph was rendered and
  visually inspected at high resolution in addition to its Qt mapping test.
- Build-identity verification covers content-sensitive source revisions,
  sanitized packaging overrides, and build-first project window titles.
- Full `E3MainWindow` construction under Qt's offscreen platform displayed the
  build-first identity in the native title bar.
- Focused coordinate-reference verification covers rejection of serial motion
  and arming before homing, successful home/park acceptance, emergency-reset
  invalidation, desktop preflight ordering, X/Y mapping reversal, and the
  hardware/simulation status presentation.
- Stock-layout verification covers schema-preserving Stock boundary
  persistence, exclusion from generated G-code and zero-power frame bounds,
  horizontal/vertical centering, jagged-edge simplification, rotation snapping,
  and fit-with-margin on rectangular and concave stock outlines.
- Focused Trace verification covers the complete button-to-canvas picker state,
  sampled neutral-color acceptance, configured maximum-area rejection, and
  contrast recovery of filled rounded rectangles on noisy wood-like images.
  It also covers global, corrected, adaptive, and signed contrast arbitration;
  bright inter-object seams and opposite-polarity internal highlights; dark and
  light targets; gradients; low contrast; repeated-grid normalization; missing
  cells; stable row-major numbering; retained work-boundary diagnostics; and
  explicit complete-grid selection including inferred cells.
- Focused Home/park verification confirms that setup acknowledgements use six
  seconds, job acknowledgements tolerate planner backpressure with a
  cancellation-aware extended timeout, queued motion drains before `$H`, and a
  delayed synchronized `M5` does not skip post-job completion. Interactive
  commands retain their configured timeout.
- Focused laser-offset verification covers zero-default configuration,
  configured-value loading and excessive-value rejection, desktop and browser
  coordinate correction, zero-power framing correction, camera-aligned preview, and
  rejection when corrected controller motion would leave the work area.
- Focused Machine Setup tests cover native tab availability, safe runtime
  authority, synthetic preview capture, manual bed-point add/delete, and
  explicit axis-reversal and fine-registration controls. They now also cover
  axis-state persistence across mapper/application reopen, legacy-state
  confirmation without point mutation, prominent reversed-state presentation,
  and persistence of non-power setup preferences.
- Focused lens-index tests cover header-only cold status, bounded detector
  inputs, exact-resolution groups, full-resolution solve re-detection,
  malformed/legacy index quarantine, exact-byte digest/decode identity,
  deterministic decode-time A-to-B-to-A replacement rejection during indexing
  and solving, same-stat replacement recovery through forced re-indexing,
  case-insensitive deterministic lossless discovery, fresh/re-indexed PNG
  metric equality, sharpness-scale provenance, atomic external-mutation rejection,
  deterministic capture/delete/clear/solve conflicts, lock-free detector and
  lossless-encode work, progress polling, Qt responsiveness, and deferred
  dialog close. The calibration/imaging/precision-capture/offscreen-Setup
  integration selection passes 128 tests on Linux. A read-only check of the 27
  local legacy `1920 x 1080` JPEGs against the current digest-index schema took
  `0.007794 s`, reported all 27 legacy entries pending, and left the existing
  index bytes unchanged. Before content-digest identity was added, the same
  isolated cold status benchmark fell from the recorded `25.27 s` / about
  `814 MB` peak to `0.0075 s` / `54,128 KiB`; the separate
  bounded background index took `2.909 s` / `147,436 KiB`, produced 27 ready
  entries with 21 preview detections and no errors, and used `640 x 360` inputs.
  Cold status remains header-only with the digest design; the stronger current
  index pass has not been re-benchmarked on that physical evidence set.
- Focused desktop-controller tests cover stale camera callbacks, one-notice
  latching across repeated and changing refresh errors, recovery reset, and
  explicit operator retry, including release/reopen before image refresh.
- Focused fine-registration verification covers bounded target placement,
  laser-off and powered G-code sequencing, zero-power rejection, sparse-cross
  detection, translation classification, position-dependent rejection,
  persistent translation application/reset, the 5 mm cumulative limit,
  seven-inlier full-map acceptance, six-inlier and low-confidence rejection,
  and persistent full-map rollback.
- Focused accuracy-validation verification covers distinct holdout placement,
  fixed-limit pass/fail classification, low-confidence rejection, laser-off
  session rejection, powered synthetic capture, persistence, stale-map
  rejection, and native job handoff.
- Focused precision-capture verification covers configurable settling,
  genuinely fresh discarded frames, unique multi-frame bursts, camera-control
  reapplication/readback, sharp-frame selection, median/MAD temporal outlier
  rejection, per-mark jitter reporting/rejection, home-first capture, no-home
  recapture, and persisted diagnostics.
- Repository-wide Ruff passes on the current Linux checkout.
- Fine-registration capture, reviewed exclusion, and a later 8/8-inlier
  full-map application have been interactively exercised against the C920.
  Independent five-point holdout validation then passed physically with
  `0.258 mm` RMS, `0.417 mm` maximum error, and mean X `+0.019`, Y `+0.078 mm`.

## Physical observation requiring confirmation

On 2026-08-06, a real powered rounded-rectangle job exposed a repeatable-looking
tool-reference displacement. The hardware profile selected GRBL over the
configured serial device, but the exact controller model and firmware identity
were not recorded, so this is **not** a physically verified configuration.

- Configuration at the time: work area X/Y `10..210` mm, boundary margin 5 mm,
  zero software spot offset, `M4 S500`, 2000 mm/min, one pass.
- Generated desired/controller bounds (offset was zero):
  X `86.326..164.326`, Y `115.585..135.585` mm; commanded center
  `(125.326, 125.585)` mm.
- The corrected 4 px/mm camera capture at
  `data/captures/workspace.jpg` placed the new cut center at approximately
  `(97.6, 117.3)` mm.
- Observed spot displacement was therefore approximately
  `(-27.7, -8.3)` mm. A provisional X `-28` mm, Y `-8` mm spot correction was
  tested, but a second cut moved still farther from the target. The later job
  commanded its X center about `+27.7` mm while the observed cut moved about
  `-27.7` mm in the corrected image. The ignored local profile has therefore
  been returned to zero spot offset; the provisional values must not be reused.

The bed map was solved from controller-positioned laser-burned crosses, so it
already references the laser spot. The failed correction instead exposes an
unresolved controller/workspace coordinate-reference problem. The operator
confirmed that Home / park completed before the second job, ruling out omitted
manual homing as the cause of this miss. The near-equal, opposite X response
was strong evidence that saved bed-point X labels were mirrored relative to the
controller. At that stage axis reversal was physically unverified and a
laser-off check was required. That check was not performed; the subsequent
powered result nevertheless confirmed the direction diagnosis.

The operator subsequently applied **Reverse X mapping** and performed a powered
10% rounded-rectangle job on 2026-08-06 at 20:10 despite the requested
laser-off check. The generated bounds were X `55..133`, Y `111..131` mm with
zero software spot offset. In the corrected 4 px/mm capture saved at 20:12, the
new burn is nearly coincident with the intended shaded rectangle. Visual
comparison places the remaining displacement at approximately 3 mm toward
negative X and no more than roughly 1 mm in Y, but overlapping old marks, burn
width, and the manually positioned target make that estimate unsuitable as a
calibration value. This physically confirms that X reversal removed the major
error; it does not yet verify final accuracy or justify a new spot offset.

The next hardware action at that time was a laser-off homed motion review followed by an
independently measured, sparse fine-registration check rather than another
overlapping full rectangle. Do not encode the estimated residual until
controller identity/firmware, work-coordinate offsets, homing state, workpiece
restraint, and X/Y directions are recorded and the displacement repeats at
multiple bed locations.

The first eight-point fine-registration job was physically marked and captured
on 2026-08-06 at 20:39. Seven detector overlays visually matched their crosses;
point 7 was obstructed by the laser head at the photography pose and produced
an obvious false result of approximately X `-8.46`, Y `-12.18` mm. Excluding
that point leaves a proposed camera-map correction of approximately X `+2.67`,
Y `+2.40` mm, but the remaining scatter is `1.23` mm RMS with a `2.24` mm
maximum. That is position-dependent under the current acceptance thresholds,
so no translation has been applied. The review UI now retains explicit Use
checkboxes, permits at most two reviewed exclusions, and moves the corresponding
future target away from the head/park corner.

The fine-registration review now also computes a separate, confirmation-gated
full-bed homography refinement directly from camera pixels and commanded mark
coordinates. It requires seven geometric inliers, broad coverage, bounded
residual/scale/whole-bed movement, and retains the prior solved map for reset.
The latest saved physical recapture at 20:47 was evaluated without applying it.
Its low-confidence review excluded points 2 and 7; of the remaining six, RANSAC
retained only points 1, 3, 4, 5, and 8 and rejected point 6. Its five-inlier
result is therefore refused. A fresh physical run using the relocated point 7
is required; the new full-map apply and rollback controls are automated-test
verified but not physically verified.

A subsequent physical capture at 21:03 detected all eight relocated marks. It
reported a translation candidate of approximately X `+3.019`, Y `+1.512` mm
with `0.613` mm centered scatter, and a full-map fit with 8/8 inliers, `0.262`
mm in-sample RMS, 53% convex-hull bed coverage, and `4.641` mm maximum modeled
bed correction. The operator applied that reviewed full-bed refinement; the
previous solved map is retained in `bed_calibration.json` for reset. This is a
physical application of the workflow, not yet an independent accuracy
verification.

Machine Setup now includes a separate five-point Accuracy validation workflow.
It prepares zero-power or normally guarded powered holdout jobs, binds the session to
the active homography, homes/parks for capture, and automatically reports
per-point, RMS, maximum, and mean error. A pass requires all five confident
detections, no more than `0.5 mm` RMS error, and no more than `1.0 mm` maximum
error. Zero-power-only and stale-map sessions are rejected, and validation has no path
that mutates calibration. On 2026-08-06 at 21:21, an independent powered
holdout capture passed: all five marks were detected, RMS error was `0.258 mm`,
maximum error was `0.417 mm`, and mean error was X `+0.019`, Y `+0.078 mm`.
This verifies the saved camera-to-laser map for that restrained surface,
material height, camera pose, controller connection, and session; it is not a
safety certification or a guarantee after the setup changes.

The local files `label-sheet-test.png`, `trace-preview.png`, and
`trace-result.json` are preserved for the developer who created them. They are
ignored by Git and explicitly excluded from release archives; they are not
test fixtures or product assets.

Use `git status --short --ignored` when those local files need to be audited;
normal `git status` intentionally omits them.

## Product shape

The repository contains:

1. A dependency-light legacy browser application for camera calibration, single-SVG
   placement, G-code generation, and guarded controller execution.
2. A PySide6 desktop application with native machine setup, a native workspace, multi-object
   projects, operation layers, undo/redo, project persistence, materials,
   toolpath preview, and guarded machine controls.
3. Shared camera, calibration, geometry, vision, G-code, and machine services.
4. A native camera-object tracing workflow whose real-camera seam-selection
   failure is reproduced by the exact saved frame and covered by
   synthetic/offscreen adversarial tests; the repaired normalized-grid
   created-object result still awaits a physical cut check. Loose normalized
   grids can retain either each observed center or each detected top edge
   without forcing direct observations onto an ideal lattice.
5. A reusable cutting-template workflow with a versioned library, manual
   selection, geometric candidate ranking, rigid alignment review, and
   undoable project-object creation, plus a dedicated parametric designer for
   regular rounded-rectangle grids and a safe-simulation alignment-image
   workflow.

The desktop is now the primary complete calibration interface. The browser
retains an equivalent single-SVG workflow but is not required for setup.

## Architecture

Browser path:

```text
laser_aligner.__main__
  -> AppContext
  -> AppHTTPServer
  -> web/index.html + web/app.js
  -> SVG placement
  -> gcode.generator
  -> MachineService
```

Desktop path:

```text
laser_aligner.desktop.main
  -> CoreRuntime
  -> AppContext
  -> DesktopController
  -> E3MainWindow / WorkspaceView / panels
  -> ProjectDocument + CommandStack
  -> project.toolpath
  -> MachineService
```

Shared camera/vision path:

```text
CameraService or SyntheticCameraService
  -> cached composed raw-camera-to-bed rectification map
     (lens distortion + bed homography + optional residual mesh)
  -> one cv2.remap interpolation into the top-down bed image
  -> configured machine coordinates or the current rigid honeycomb-local frame
  -> optional memory-only corrected-frame override in safe simulation
  -> workpiece / fiducial / object-trace detection
  -> geometry in the active project coordinate domain
```

Cutting-template path:

```text
rectangle-grid recipe or visible project output objects
  -> normalized cut objects and matching features
  -> versioned .e3template library item
  -> optional deterministic known-pose corrected test frame
  -> manual selection or geometric candidate ranking
  -> reviewed translation + rotation overlay with synchronized canvas controls
  -> one AddObjectsCommand into the active project layer
```

Execution path:

```text
generated G-code
  -> MachineService validation and safety gates
  -> SimulatedTransport or platform serial transport
```

See `docs/ARCHITECTURE.md` for module ownership and persistence boundaries.

## Dated Windows verification snapshot (2026-08-06)

Audit environment:

- Python 3.14
- PySide6 6.11.1

Results:

- **307 tests passed and 2 POSIX-only tests skipped.**
- The complete suite collected, including app simulation and machine-service
  tests.
- Focused template/test-image runs passed their model, library, renderer,
  matcher, controller, widget, workspace, and desktop-integration checks.
- The browser simulator served a healthy API response and its HTML interface.
- The native desktop started with the synthetic camera and simulated controller
  under both Qt's offscreen backend and a native Windows 1600 x 900 visual
  render, ran its event loop, and shut down cleanly.
- An offscreen `E3MainWindow` smoke test saved and reloaded a template, created
  aligned objects as one history command, and undid the operation.
- A second offscreen `E3MainWindow` smoke test drove the modal grid designer,
  saved and edited a template in place, added four rectangles as one history
  command, and undid the entire grid insertion.
- Layout regression tests cover both Save and Update designer actions, compact
  600 x 430 logical screens, 360 px inspector viewports, and 13 pt text without
  hidden horizontal content.
- Generated corrected frames pass the real color/contrast detector and rigid
  matcher at known poses. The desktop controller path recovers a known pose,
  source switching rejects stale camera results, and the 500-feature renderer
  is structurally verified to use local pixel regions instead of full-bed work
  per feature.
- Trace regressions verify that rounded output previews a clean proposed vector
  matching its fitted width, height, rotation, and radius; the analyzed frame
  stays frozen during review; stale callbacks are rejected; and exact or
  simplified contours retain their previewed world placement when created.
  Corrected-image pixel centers are also registered to their OpenCV/BedMapper
  machine coordinates without a half-pixel overlay shift or a non-integral-
  extent scale drift, and ideal discrete rounded masks recover their radius
  without a center-span off-by-one.
- Transient canvas geometry now has a dynamic key: selected Trace results are
  solid green, aligned template cuts are solid cyan, and fixed camera evidence
  is dashed amber. It defaults to the upper-left viewport corner, remains fixed
  during canvas/workpiece interaction, and retains a position set by dragging
  the key directly. Alignment review uses the same smooth fitted camera
  boundary as Trace and keeps both lines visible when they overlap. These key
  positioning and drag paths are covered by offscreen widget tests.
- The native shell has been visually checked on Windows in safe simulation;
  extended manual interaction and real camera/controller use remain unverified.
- Ruff was not available in the current virtual environment.

The cutting-template coverage includes versioned persistence, resilient
catalog scans, compound imported paths, rigid matching, ambiguity and weak-match
rejection, frozen-frame review, cancellation of stale results, transient
overlays, direct-canvas rigid drag/rotation, object creation/undo, generated-job
revision invalidation, strict full-bed image validation, copy-isolated in-memory
source state, deterministic known-pose rendering, source/timer restoration, and
control/badge state. Rectangle width/height/radius edits, regular-grid
generation, editable authoring metadata, exact-ID replacement, gap/pitch
conversion, live preview, and work-area/object-count rejection remain covered.
Toolpath coverage also verifies that microscopic floating-point noise at an
exact work-area edge is accepted while a real overflow is still rejected.

The two skipped tests require POSIX pseudoterminals and `termios`. These results
describe the dated Windows snapshot, not the later Linux branch verification
recorded above.

## Historically verified on Linux

The 0.1.0 release documentation records:

- package compilation and automated tests;
- synthetic camera and automatic bed-map startup;
- a simulated HTTP workflow;
- guarded machine behavior;
- POSIX pseudoterminal serial framing and streamed jobs.

Those claims apply to the earlier release state. They are not evidence that the
consolidated desktop/object-trace branch passes unchanged on Linux.

## Implemented feature set

### Shared core

- Validated JSON configuration.
- Synthetic and OpenCV camera services.
- Linux V4L2 camera control application.
- Checkerboard lens calibration.
- RANSAC bed homography and perspective rectification.
- Workpiece, ArUco, and crosshair-grid detection.
- SVG shape/path parsing, curve flattening, and explicit physical-unit/viewBox
  mapping at the CSS 96 px/in reference conversion. Unsupported CSS
  stylesheets, clipping, masks, and geometry-changing presentation semantics
  are rejected rather than silently flattened incorrectly.
- Bounds-checked vector G-code and zero-power framing.
- Simulator and guarded machine service.

### Browser

- Camera, lens, and bed-calibration pages.
- Automatic and manual bed-point workflows.
- Single-SVG placement, sizing, rotation, and mirroring.
- Workpiece detection.
- G-code generation and download.
- Controller connection, diagnostics, arming, execution, and software stop.

### Desktop

- Native workspace with explicit machine or honeycomb-local coordinates, grid,
  rulers, pan, zoom, snap,
  and a fully adjustable corrected-camera overlay whose control and renderer
  share a 70% default.
- LightBurn-inspired desktop hierarchy with original compact icons, a bright
  drafting bed, a non-hideable responsive runtime/safety strip, always-present
  numeric properties, a full-height design inspector, compact bottom G-code and
  runtime/material docks, and a fixed 30-color operation palette.
- Multiple objects and operation layers.
- Rectangle, rounded rectangle, ellipse, line, vector outline text,
  stencil-safe bridged text, and SVG-path objects.
  Desktop SVG import applies parsed physical dimensions through transformed
  groups, preserves the requested placement center, and stops before object
  creation on any lossy parser warning. Absolute-unit and viewBox-only sizing,
  transformed placement, and fail-closed import behavior are parser- and
  offscreen-desktop-test covered to `0.01 mm`; interactive import review remains
  pending.
- Persistent press-drag-release rectangle drawing with a live active-layer
  outline, endpoint snapping, normalized drag direction, exact-size commit,
  immediate selection, and one-step undo/redo.
- Numeric width, height, and corner-radius editing for a selected rectangle,
  applied as one undoable validated shape change.
- Direct single-object corner resize and rotation handles with live preview,
  anchored-corner resizing, 15-degree Shift snapping, and undoable commits.
- Five-column operation summaries for mode, speed/power, output, and
  visibility, with inline toggles, operation-color editing, ordering controls,
  and scan interval, angle, and raster overscan controls.
- Single-selected-image raster vectorization with original/mask/overlay review,
  physical cleanup and fit controls, hierarchy-preserving compound PATH output,
  one-step Replace or Keep/hide undo/redo, and an automatic visible 0%-power,
  output-disabled Line layer when the active layer is not already appropriate.
- Transform, mirror, duplicate, delete, group, ungroup, align, distribute, and
  z-order commands.
- Undo/redo.
- `.e3laser` save/load, backup, autosave, and recovery.
- SQLite material recipes.
- Multi-layer vector toolpaths, zero-power framing, previews, and estimates.
- Automatic invalidation of generated G-code and toolpath previews after any
  project revision changes.
- Camera focus controls and sharpness measurement.
- Guarded machine connection, park, diagnostics, run, and software stop.
- Native Machine Setup with camera control application, raw preview, synthetic
  scenes, checkerboard capture/solve, manual and CSV-assisted point entry,
  automatic 5×5 grid detection, bed-map solve/residuals, eight-point fine
  registration, workpiece detection, and fiducial inspection.
- Validated generated-G-code export.
- Simulation-only loading or deterministic generation of frozen corrected
  alignment frames, with camera-control gating and a persistent workspace badge.

### Camera-object tracing

- Automatic color/contrast detection.
- Click-to-sample hue.
- Direct and inferred regular-grid detections.
- Analytic fitted rounded rectangles plus simplified and exact pixel-derived
  contours.
- Separate observed and proposed-vector contours, with the workspace preview
  showing the geometry that object creation will consume.
- Border offsets.
- Review and selective conversion to editable project objects.
- Optional post-Create geometric Straighten review for selected, finished,
  non-grid native Cut artwork. The combined object or complete separate-object
  batch is selected automatically, analyzed in current world coordinates, and
  rotated about one shared native-bounds pivot through normal undoable project
  history. Ambiguous evidence, grids, failed native fits, and unrelated objects
  receive no offer; eligible suppressed selections receive a muted reason.
- One captured corrected frame held across detection review, with monotonic
  request cancellation and stale-result rejection.
- One-step undo for a created detection set.
- A **Stock boundary (layout only)** Trace purpose that creates one locked,
  camera-aligned construction outline. The boundary persists in the normal
  project model but is excluded from all laser-output and framing paths.
- A contextual Stock layout toolbar for horizontal/vertical centering, rotation
  parallel to the nearest or named meaningful stock edge, and fit-to-stock with
  an uncut margin. Irregular traced contours are simplified only for edge
  selection; the original stock outline remains authoritative for fit checks.

The trace algorithms and native review lifecycle pass synthetic and offscreen
behavioral tests. Operator-reported Coleman runs now cover successful manual and
Auto native Trace generation, but the controller/firmware/configuration and
measured result were not recorded as formal physical acceptance. Straighten has
not been exercised end to end with the real camera and calibration.

### Reusable cutting templates

- Versioned `.e3template` JSON with atomic, safe-filename library storage.
- Resilient catalog scans that keep valid unique templates available while
  reporting malformed files and excluding duplicate persistent IDs.
- Creation from visible, output-enabled project objects without mutating the
  source project.
- Dedicated regular-grid designer with a live preview, rows/columns, cut
  width/height/radius, and spacing entered as edge gap or center pitch.
- A 500-object grid limit and project-work-area validation before either saving
  a grid template or adding its editable rectangles to the current project.
- Versioned rectangle-grid authoring metadata, preserving template identity
  across parameter edits and distinguishing editable grids from arbitrary
  project-authored geometry.
- Direct creation of a grid in the active project layer as one undoable batch.
- Template-local normalization around the combined cut bounds.
- Per-outer-contour matching features for compound imported SVG paths, with
  contained holes excluded.
- Manual library selection plus synchronized numeric and direct-canvas
  center/rotation adjustment of the complete transient cut preview.
- A role-labeled overlay key and color-independent solid/dashed styling for
  distinguishing aligned cut geometry from camera-detected feature edges.
- Synthetic geometry-based template ranking, weak-match rejection, and
  template/pose ambiguity warnings.
- One corrected frame shared across all candidate trace settings and frozen
  while an accepted overlay is reviewed.
- Safe-simulation loading of corrected full-bed PNG/JPEG images with a strict
  uniform-scale contract and Unicode-safe paths.
- Deterministic corrected-frame generation from a selected template at known
  X/Y/rotation, with optional noise and missing labels; maximum-size grids use
  per-label rendering regions and exact discrete rounded silhouettes that do
  not introduce a detectable antialias fringe.
- One in-memory test frame shared by the workspace, tracer, and matcher, with
  stale-source rejection and explicit restoration of the synthetic camera.
- Rigid translation/rotation placement with scale differences reported but
  never applied.
- New object identities, active-layer assignment, and one-step batch undo.
- Optional `marker_id` schema metadata reserved for future identification.

Automatic matching requires at least three features; one- and two-cell grids
remain available for manual placement only. Matching compares feature centers,
dimensions, and orientation but not rounded-corner radius, so templates that
differ only in radius require manual selection and overlay review.

The portable model/library, generator, and matcher have focused synthetic tests,
and the native controls, review overlay, test-source lifecycle, application,
undo, stale-result handling, and generated-job invalidation have behavioral
offscreen coverage. The generated frame is intentionally idealized and the
workflow has not been verified with real corrected label-sheet images or
physical placement. No marker detector is implemented. See
[docs/CUT_TEMPLATES.md](docs/CUT_TEMPLATES.md).

## Known gaps

### Cross-platform

- No Windows serial backend, hardware camera discovery/control layer, or
  install/launch scripts exist.
- Selecting real serial hardware on Windows fails clearly and directs the user
  back to the simulator.
- Camera hardware handling assumes V4L2 and `/dev/video*`.
- Autosaves and material recipes share an OS-native writable per-user data
  root (XDG/userbase on Linux and LocalAppData/AppData on Windows). Existing
  legacy-root data is copied forward without deleting the source, with fallback
  to the legacy file if migration cannot complete.
- CI covers the portable suite on Windows and Linux; Linux also runs the full
  supported Python-version matrix and repository-wide Ruff.

### Desktop and authoring

- Guarded jogging is implemented and automated-test covered. Direction and the
  selected X5..245/Y5..215 mechanical envelope were operator-exercised, but the
  controller/firmware identity and physical STOP/reconnect response were not
  recorded.
- No tested pause/resume behavior.
- New text is converted immediately to PATH geometry for output. The source
  text, font, mode, height, bridge width, and bridge count are retained as
  metadata, but reopening the text-creation dialog to edit an existing vector
  text object is not implemented yet.
- No DXF import. Raster image import currently stores an external absolute
  asset path; managed or embedded portable assets, selectable dither methods,
  and calibrated grayscale power modulation are not implemented. PNG, JPEG,
  and BMP sources use deterministic ordered dithering; TIFF is unsupported.
  Raster vectorization is single-foreground only, not full-color or multi-layer;
  threshold, source resolution, and smoothing affect its estimated fit quality,
  and final projects retain fitted native line/cubic PATH segments. Preview and
  planning point sequences are bounded transient derivatives.
- Ellipse and line creation remain one-shot centered inserts; only rectangles
  currently have the persistent canvas drawing interaction.
- Single visible, unlocked objects have corner resize and rotation handles.
  Shared multi-selection transform boxes, node editing, proportional resize
  gestures, and smart guides are not implemented. The transient
  cutting-template preview retains its separate rigid-body drag and rotation
  controls.
- No full interactive end-to-end GUI automation.
- Cutting-template matching uses provisional software acceptance gates, but has
  no real-camera validation dataset or physically measured accuracy threshold.
- Object tracing has no sub-pixel edge estimator or real-camera accuracy
  dataset. At the default 4 pixels/mm, one corrected-image pixel is 0.25 mm;
  fitted dimensions and radii remain raster- and threshold-dependent. Highly
  pixel-constrained `A` and `S` glyphs can still vary at narrow counters and
  curved shoulders; requiring a cleaner or higher-resolution source for those
  cases is an accepted first-release quality limitation.
- Loaded test images must already be corrected full-bed views; the loader does
  not infer bed corners or calibrate an ordinary photograph. Generated images
  reuse ideal template geometry and therefore cannot expose lens, homography,
  parallax, material-height, lighting, or mounting errors.
- Automatic template ranking cannot distinguish otherwise identical layouts
  whose only difference is rounded-corner radius.
- `marker_id` is stored but no QR/ArUco/marker identification path consumes it.
- Template placement intentionally supports translation and rotation only; it
  will not scale geometry to conceal calibration or material-height errors.

### Hardware

- GRBL is selected and powered output has been observed, but controller
  identity/firmware and the power scale remain unverified.
- The physical cut response confirmed the historical X-map reversal diagnosis;
  the later fresh keyed map records normal controller labels. Mechanical limits
  were manually probed, but firmware identity, repeatability, and photo-pose
  accuracy remain unverified.
- C920 control readbacks, the lens workflow, and real calibration residuals were
  exercised on the current rig. Repeatability after remounting, material-height
  sensitivity, and parallax remain unverified.
- Powered base, registration, validation, and label-placement output has been
  observed. The latest independent five-point, 4×4, and shifted checks passed,
  and the operator reported a close label-perimeter cut; no metrology-backed
  general placement specification or verified power scale has been established.

## Recommended next sequence

1. Manually exercise the safe native UI on Windows, including loaded and
   generated alignment images, and record usability issues.
2. Add PowerShell setup/launch scripts.
3. Keep the Windows/Linux CI matrix and Linux Python-version coverage green.
4. Separate portable OpenCV capture from Linux V4L2 discovery/control.
5. Keep the complete Linux suite and release-package smoke green.
6. Extend behavioral Qt coverage for the remaining project-editing and
   object-tracing workflows.
7. Validate template matching against curated corrected camera images at known
   material heights and define residual/confidence acceptance thresholds.
8. Verify that release archives continue to exclude local camera/trace output.
9. Only then proceed with documented physical camera/controller bring-up.

## Evidence terminology

- **Tested** — covered by a currently passing automated test.
- **Smoke-tested** — imported or constructed, but not exercised end to end.
- **Implemented, unverified** — source exists but lacks current execution
  evidence.
- **Historically verified** — recorded for an earlier commit or release.
- **Physically verified** — exercised on identified real hardware with recorded
  configuration and results.

## Browser CI timeout investigation - cause unresolved (2026-10-16)

After PR #50, [compatibility CI 38942261224](https://github.com/lukelave-boop/E3/actions/runs/38942261224)
failed on main `b1c6c4b67a847dd0850acd2f16e15599ea2ce9d9` in Windows Python
3.10 job `117112558655`. The delayed-placement browser scenario exceeded the
unchanged 20-second deadline (20.141 seconds observed). Node 22.23.3 emitted its
start marker and remained alive until bounded cleanup killed and reaped it.
This establishes child noncompletion, not a pipe-EOF wait alone; the existing
output does not identify the stalled stage. PySide6 was absent in that job.

The unchanged scenario passed 984 local Windows probe runs: 400 on Node 24.19.0
with Python 3.10.20, and 584 on the official, checksum-verified Node 22.23.3 binary
(424 with Python 3.10.20 and 160 with Python 3.12.13). The slowest was under
0.108 seconds. Another 36 Node 22 runs with synchronous phase tracing completed
and reached natural exit with no active resources. The scenario's five awaits
resolve immediately in these probes; no real timer or network activity was
observed. These local results do not establish a root cause or a full suite pass.
The subsequent unchanged [main CI 38945218375](https://github.com/lukelave-boop/E3/actions/runs/38945218375)
at `6fa43a6c6bd7ccf22a5a0fba37a87e66ed48701d` passed all four compatibility jobs.

A test-only diagnostic candidate records synchronous stage, elapsed-time and
CPU breadcrumbs around module loading, context construction, source reading,
VM evaluation, each await, completion and natural exit. On Windows, the parent
samples child CPU time before timeout cleanup. Diagnostic failure must not mask
the original timeout. The candidate retains all 14 scenario assertions, explicit
completion validation, natural-exit enforcement, the 20-second deadline and
bounded cleanup. It adds no heartbeat, retry or forced successful exit.

Focused Windows Python 3.14.4 / Node 22.23.3 verification passes all ten tests,
including the real 20-second natural-exit rejection, native CPU sampling before
termination, diagnostic fault injection and portable fallback. Node 24.19.0
passes the other nine tests; its duplicate 20-second cleanup check was not rerun.
Ruff, compileall and whitespace checks pass. Hosted candidate verification is
pending; these diagnostics are not a claimed repair.

No application code, machine configuration, calibration, launcher, deployment,
hardware behavior or publication workflow is changed by this investigation.
