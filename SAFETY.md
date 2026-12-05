# Safety requirements

## Manual workpiece height

An explicit manual workpiece height may replace workpiece probing, using operator-entered thickness and spacers. It cannot establish the machine Z reference or teach gauge calibration. A compatible gauge, current reference/session, known position at clearance and existing surface/Z limits remain mandatory. Applying is idle/disarmed and sends no movement or probe command. Manual dimensions are unverified assertions, identified in the UI; the existing guarded job path remains authoritative. Changing height requires regenerating the job. This feature is not safety-rated.


Desktop **Stop job** requests priority feed hold/reset and M5 on GRBL without
waiting for accepted planner motion. It never resumes a paused job, moves to
clearance or homes automatically. XY and workpiece authority are revoked. The
matching Pi companion may retain an independently stationary Ender Z datum only
after unchanged-controller/firmware/configuration, known-position and stowed-probe
readback matches the job's last verified Z. Active/uncertain Z falls back to full
interruption; red software STOP always interrupts the secondary and discards Z.
An explicit Home / park may raise retained Z to its prior clearance before XY
homing, without probing. New workpiece selection, generation and arming remain
required. A returned request is not physical stop verification. Neither control
is safety-rated. The retained candidate is memory-only and grants no authority
across a process restart or power loss.
The legacy `job.cancel` RPC remains a buffered-tail drain for older clients; the
current desktop Stop job button does not use it.

Compressed uploads are inert transport data. Input frames, compressed pieces,
expanded chunks and total job size are bounded independently. Only exact decoded
bytes enter the durable store; digest, whole-program validation and explicit Start
remain required. Prepared polygon edges and source-length stream bounds avoid
repeated computation without changing output/travel tolerances or authority.

Preparation may reuse only this process's exact validated immutable program
facts. Changed text receives full preflight; current policy, material, focus,
session and arming authority are rechecked independently of cached metadata.
Powered endpoint proofs are local to one analysis and include the physical spot;
laser-off travel does not establish a powered proof. Reusing a preceding travel
endpoint is valid for the convex rectangle fast path; schema-2 surface travel
still checks every complete segment against the exact verified union. The
canonical parser's 256-character decimal grammar guarantees finite parsed
magnitudes; other syntax and computed coordinates retain their existing finite
and bounds checks.

Pause / Resume is a job-continuation feature, not an emergency stop or a
safety-rated control. It requires a GRBL handshake, observed laser mode and verified
motor holding. The app requests suspension and waits for controller status;
neither that status nor the UI proves physical laser-off or a safe work area.
STOP, disarm, disconnect and failure retain their existing reset/M5 cleanup.
See [Pause / Resume](docs/JOB_PAUSE.md) for implementation and physical-test limits.


Continuous GRBL G1 streaming retains per-write motion, process, arming, focus
and session checks against original validated commands. Pending bytes and
acknowledgements are bounded; unknown receive capacity permits one outstanding
line. Non-motion/control commands fence the stream. Stop/disarm/disconnect and
faults retain priority abort/M5/close attempts, exact-session quarantine and no
automatic replay. Lossless wire encoding grants no new authority. Controller
bandwidth and physical speed remain unverified until an operator test is
recorded; see [command streaming](docs/COMMAND_STREAMING.md).

## Separate raster engraving and carriage travel

New desktop raster programs require an explicit verified machine carriage
travel envelope. An optional separately confirmed surface record authorizes
the exact calibrated surface in carriage coordinates, accounting for the laser
spot offset. Travel may use the union of that polygon and the unchanged verified
carriage rectangle. It must not use the union's enclosing rectangle. Laser-off
motion outside the surface remains limited to the independent rectangle;
surface confirmation does not establish external overscan clearance or enlarge powered output.
Positive output remains inside the exact calibrated surface and the configured
output authority with beam/head offset checks. Every straight serialized segment,
including row transfers and initial approach, must be wholly contained in the
verified union. Valid endpoints alone are insufficient when the union is
nonconvex. Generated laser-off transfers may route through its verified overlap;
each resulting segment remains checked. Positive mode
changes and inline power words are checked at the segment start as well as end.

The `E3RASTER` directive is immutable application data intercepted before the
controller; local and Pi guards reject missing, unverified or mismatched travel.
Surface records require schema 2 and the matching `pi-raster-surface-travel-v2`
capability. They bind exact surface corners, calibration provenance and spot
offset; changes invalidate prepared jobs. Records without a surface preserve
their original schema-1 behavior and digest. Existing project schemas are unchanged.
Homing, zero-work-offset checks, motion permission, temporary arming, standalone
M5 bracketing and stop/disconnect/failure cleanup remain required. Old programs
without this directive retain the stricter original output-boundary checks.

Travel evidence is recorded operator physical verification, not an automatic
hardware qualification. The proposal helper writes only a new review artifact;
it does not apply settings or perform a physical test. Historical X travel and
provisional Y235 are insufficient for a current whole carriage envelope. Do not
load wider settings until the current
controller, firmware, coordinate reference, configuration and entire cable/fixture
path have been physically verified. The acceleration model is only a planning
estimate; validate adequate run-up/run-out at intended speeds. These controls
are not safety-rated. See [raster validation](docs/RASTER_OVERSCAN.md).

Saved raster-travel records are parsed strictly and remain separate from the
calibrated engraving surface. Expanded laser-off travel requires the existing
explicit verification record; positive output remains within the surface and
guarded authority. Exact program metadata, current envelope digest, controller
offsets and matching companion capability are checked. Image masks still gate
powered spans after dithering, before laser-off clearance is constructed.
This compatibility repair does not establish new physical travel verification.

Camera address aliases preserve calibration only after authenticated stable
camera identity and optical settings match an enrolled mapping. They do not
detect camera/mount movement or grant motion authority. Preview's measured-focus
gate is an early read-only indication; authoritative checks still run at START.
The two-million-command capacity retains absolute-mm allowlist, byte, bounds,
arming and laser-off checks. Physical enlarged-raster execution is unverified.

Large-job preparation remains inert on the Pi. An explicit START request may
wait through upload and verification before creating its temporary one-use
authorization; STOP, disarm, boot or controller-session changes revoke the
pending request. Legacy pre-armed submissions still expire. Reused validation
is process-local and bound to immutable command fields, current safety policy,
and freshly checked committed bytes; it is not a client-supplied trust token.
Neither the fast parser nor a longer preparation deadline grants output or
weakens status/STOP deadlines. Physical large-job execution remains unverified.

Saved honeycomb height is an explicit signed datum, not a clearance bound or
flatness tolerance. Updating it is idle and disarmed, sends no motion, and
invalidates workpiece/preview/job selection. Jobs require a new measurement and
revalidate the datum; negative derived thickness remains rejected. Raw contact Z,
gauge calibration and all focus/clearance bounds remain authoritative.


Retained Z is conditional software knowledge, not an absolute position sensor.
Only a verified clean idle Pi disconnect/shutdown at or above saved clearance
may save the border datum and Z. A checkpoint is consumed before the next
connection; failed/interrupted shutdown, STOP, changed configuration/firmware or
failed controller validation requires a new reference. Restoration sends no
travel/probe command and separately enables Z motor hold; XY must still Home.
Measurements, previews and job selections do not survive this restoration.
Compatible material settings can create a fresh binding after verified Home /
park, assuming unchanged material/supports. Clear the height when they change.
See [saved material focus](docs/SAVED_MATERIAL.md).

Manual Z movement, unpowered axis drift, probe-mount changes and border/support
movement while off cannot be detected by this feature. After any such change,
choose **Forget saved Z** and **Reference border** again. Forgetting preserves
taught gauge calibration; changed mounting may require re-teaching, and a
firmware update still invokes the existing exact-firmware compatibility check.
No retained-Z hardware installation or physical power-cycle acceptance is yet
recorded. This feature is not safety-rated. See [saved Z](docs/Z_RETENTION.md).

Live Z telemetry is an observational executed-step count, not an encoder or
collision detector. Homing coordinates are provisional until the existing
completion/readback checks succeed. Missing/stale telemetry removes the live
number and never grants motion authority. Laser-off focus may use the union
of the saved machine rectangle and the explicitly configured fixed honeycomb
polygon; every transfer segment is contained in that union. No camera-derived
boundary, bounding-box expansion, or telemetry sample authorizes travel.

The new [gauge-focus setup](docs/LASER_FOCUS.md) is an explicit laser-off
calibration/positioning workflow. It requires surface-height V2 firmware and
the matching Pi service; it does not enable the suspended legacy probe path.
Its taught offset and expanded native probe envelope are implemented for
operator validation, not physically qualified by earlier firmware tests.
Measured top-surface elevation includes supports and is not material thickness.
Preview is read-only; movement requires current measurement/session/geometry
and bounds checks. A clearance restriction blocks ordinary XY/arming/job
starts after a focus descent until an acknowledged clearance lift. Home / park
first requests that verified lift. A selected measured-focus job lifts before
arming, approaches at clearance, lowers only after XY completion, and lifts
after acknowledged laser-off and draining before successful final Home / park.
Measurement now selects that job focus automatically and requires one flat job surface and confirmed gauge removal and
clear Z/XY paths. STOP, failed moves and unknown Z never initiate recovery motion.
The operator
must still confirm the actual path, flat patch, gauge fit and changed workpiece.
The workpiece height is reusable after successful jobs, framing, XY jogging and
Home / park only with verified clearance and unchanged reference/controller
authority. New measurement replaces the height. Compatible material settings
are reused only after a clean verified restart and Home / park; failed or dirty
restarts never restore job authority. Once focus is required, a missing or invalid datum blocks
powered jobs instead of allowing a job to omit its Z move. Changing gap is an
explicit no-motion recalculation; status polling cannot change the selected gap.
No focus actions fire the laser or provide safety-rated stopping or collision
detection. A selected flat job height may survive successful Home / park only
with verified clearance and unchanged primary/Ender sessions, firmware and Z
reference. Current probing/reference/preview authority is still cleared at Home.
The complete physical job sequence and focus accuracy require operator qualification.

For a retained focus-clearance restriction after a failure, the separate
**Recover XY at current height** action is available only with split GRBL XY /
Ender Z controllers and a primary connection requiring Home. Restore Ender
communications separately, then freshly confirm physical probe retraction and
clearance along the entire XY homing/search/parking path at the actual height.
M119 is only an electrical consistency check. Recovery issues no Ender Z travel,
retains the clearance restriction, and requires a separate confirmed border
reference afterwards. STOP and both controller sessions remain guarded through
final readback; the automatic Home clearance lift cannot bypass this recovery
state. Normal jogging, jobs and arming remain blocked.
An unknown reset Z near zero is not physical height. The subsequent reference's
initial 5 mm lift requires independently confirmed physical headroom; arbitrary
unknown nonzero Z remains rejected. See the [recovery sequence](docs/LASER_FOCUS.md#recover-xy-after-a-failed-probe).
A generic `PROBE_FAILED` report does not establish a physical failure mechanism,
and automated recovery tests do not verify probe contact or physical clearance.

The current [mainboard firmware](firmware/marlin_mainboard/README.md) is ready
for operator physical validation. It adds independent real fan outputs; these
are no longer BENCH simulation. MachineService admits only typed idle controls,
and manual Z is homed, confirmed and bounded. Both fans participate in cleanup;
native kill clears their PWM state and GPIO outputs. Emergency-parser presence
and compiled fake-register checks do not make software stopping safety-rated.
Use the included SD installation and attached-hardware validation procedures.

The experimental Marlin G39 material mode is separate from ordinary bed probing.
Its fixed contact interval, offset-aware retract headroom, homed/absolute/mm
preconditions and explicit failure reports are software guardrails. The host
requires the exact capability and unchanged session identity and never retries
or falls back after a failed contact. Bare-board startup/unhomed-rejection tests
do not qualify physical probe deployment, motor stopping or material accuracy.
See [the prototype boundary](firmware/marlin_material/README.md).

For the current five-tab calibration order, use the canonical
[Permanent Camera Setup Runbook](laser_aligner/operator_docs/PERMANENT_CAMERA_SETUP.md).
This file defines safety boundaries and does not replace that operator sequence.

This repository controls equipment capable of causing permanent eye injury, fire, toxic smoke exposure, and mechanical injury. It is experimental software and is not a safety-rated control system.

A Raspberry Pi network hardware node does not change that boundary. Wi-Fi, the
Pi, TCP, and the USB links can fail independently. For the current Pi-owned job
protocol, loss of Windows, Wi-Fi, or the authenticated monitoring connection is
deliberately **not** a run-enable failure after the Pi has durably accepted START
for the exact uploaded job. The Pi continues that job locally. A connected software
STOP remains available, but its network and serial delivery can fail. A Pi
process crash, reboot, or power loss never auto-resumes a persisted job; the next
service start marks it interrupted, but a sudden failure may also prevent any
software `M5` or reset from being delivered. These semantics make the physical
emergency stop, enclosure/interlock, and removal of hazardous energy more—not
less—important. Never expose the service directly to the public Internet, and
never rely on reconnection or software status as proof that motion or laser
energy has stopped.

## Required physical safeguards

Use a fully enclosed laser area designed for the laser wavelength and power. The enclosure should include a hardware door interlock that removes laser-enable power, a readily accessible hardware emergency stop that removes hazardous energy, appropriate extraction exhausting safely outdoors, a nonflammable spoil surface, and a suitable fire extinguisher within reach.

Do not depend on the webcam, browser, operating system, USB connection, G-code sender, or a software `M5` command for personnel protection. Any of them can freeze, disconnect, reset, or behave unexpectedly.

The raw Live Monitor is observational only. Its image may be stale, delayed,
cropped, disconnected, or misleading and grants no motion, laser, calibration,
interlock, or safety authority. Never use it as proof that motion or laser
emission has stopped or that the area is safe to enter.

## Before every real job

- Source CLI reference-border/measure-height are separate operator-confirmed
  motion tests. Homing establishes a border frame; a single border G30 check
  precedes material contacts. They retain firmware probe handling and require
  observed clearance and a retracted pin. The new measurement combination is
  physically unverified and does not enable legacy desktop probe actions.

- Material-height probing is currently suspended after an operator observed
  descent without pin deployment. Do not run Reference border or Measure Z
  offset on earlier feature builds. The updated Pi rejects both actions before
  any controller command; this software restriction is not safety-rated.

- The separate native-cycle diagnostic moves Z on explicit operator request.
  It requires the Ender at reset or homed Z 20 clearance, a retracted steady pin, solid border under
  the probe, disconnected Creality XY, laser unable to emit and space for the initial
  5 mm lift and final Z 20 mm clearance. It verifies an initial lift, runs one native homing cycle,
  and verifies final clearance. Homing changes Z zero; this is not a material
  height result. The installed firmware reports no emergency parser, so software
  STOP/M112 is not assurance of immediate interruption. See the
  [native-cycle procedure](docs/MATERIAL_HEIGHT.md#single-native-fastslow-cycle-test).

- Separate pin diagnostics are operator-triggered one action at a time. Inspect
  issues no servo or axis command; Deploy and Stow move only the pin and require
  at least 10 mm of space below it with the laser unable to emit. All actions
  establish acknowledged laser/fan OFF through the existing connections. They
  never home, reopen a serial connection, retry, or automatically stow. An ACK,
  M119 endstop report or M114 position is not proof of physical pin deployment
  and grants no authority for a subsequent descent. See the diagnostic procedure
  in [MATERIAL_HEIGHT.md](docs/MATERIAL_HEIGHT.md#operator-run-pin-diagnostics).

- The optional Material height tab moves the Creality Z axis with the existing
  CR Touch. Reference only over the solid border at Home / park, with Creality
  XY motors disconnected and the entered clearance physically available. Jog
  only while the probe is retracted clear of the material. A missing or failed
  contact is not a height measurement. STOP invalidates the reference and attempts
  primary M5 before independent secondary M112/close; delivery and emergency-parser
  behavior remain physically unverified. The probe workflow temporarily disables
  the secondary motor idle timeout without saving EEPROM; motor hold is not a
  brake. See [the probe procedure](docs/MATERIAL_HEIGHT.md).

- Confirm that the intended material is appropriate for blue-diode laser processing and does not produce prohibited or highly hazardous fumes.
- Confirm extraction flow and the exhaust destination.
- Remove flammable debris from the enclosure.
- Confirm focus, workpiece restraint, cable clearance, and unobstructed axis travel.
- Treat **Detect objects** as a motion command on hardware: it automatically
  homes and parks before capturing. Keep the complete travel path clear even
  though tracing never requests positive laser output.
- Trace may display camera pixels beyond the camera-calibration rectangle.
  Only the separate green guarded-output outline indicates software-authorized
  output; red observations outside it remain blocked. Camera visibility is not
  evidence of laser reach. The local hardware profile contains an explicit,
  fixed machine-coordinate polygon for honeycomb-bound jobs. It is not inferred
  or moved by live detection; ordinary jobs retain the guarded machine rectangle.
- A honeycomb-local project displays the complete physical support span
  configured for the running saved machine. The separately configured green
  machine-coordinate polygon remains the output authority; it is not inferred
  from the support span or expanded by detection. Generation rejects powered or
  laser-off controller motion that leaves that polygon; the display never grants
  reach. Honeycomb-local jobs
  require an accepted automatic four-edge teaching image and bind its four
  measured corners, rigid pose, and complete bed-map digest. A legacy schema-1
  or three-hint visual reference is not execution evidence. **START JOB** rechecks the
  prepared support/map/output-polygon identity but does not capture another
  camera image. Do not move the honeycomb or workpiece after tracing or job
  generation; if either moves, recapture, re-detect, and regenerate. Camera
  alignment is not safety-rated and does not replace physical restraint, end
  stops, or a zero-power frame.
- Inspect the dedicated generated-job Preview, including maximum planned power,
  powered/travel motion, bounds, and warnings. Preview is a review aid, not a
  safety function and not a substitute for reviewing a zero-power frame.
- Verify the generated bounds and the machine coordinate origin.
- Verify that Home / park succeeds after every controller connection or reset.
  The desktop repeats this homing/parking preflight automatically at job start;
  a failed preflight blocks motion and arming.
- Desktop Jog starts with work-area limits on; the machine service rejects a rounded XY jog target outside the configured rectangle. Full control explicitly permits manual XY travel beyond that rectangle. Clearance, feed, arming, controller-session and motion-permission guards still apply. Physical obstacles may lie inside the rectangle. Home again after lost steps or manual axis movement.
- With unknown reset Z, the daily Home / park / reference action requires physical confirmation of a stowed probe, at least 5 mm of headroom, and a clear XY search and parking path at the raised height. It verifies the relative upward lift and parked XY before native border homing. An interrupted probe follows its existing separate recovery path. These software checks are not safety-rated.
- A successful powered serial job automatically issues primary-controller `M5`,
  waits behind all accepted toolpath motion, homes, parks at the configured
  camera pose, waits for that move to finish, and verifies continuous GRBL
  stepper hold before retaining motion readiness. Secondary-controller Air Assist
  programs carry strict non-comment `E3AIRASSIST <mapping-sha256> ON|OFF`
  instructions in the immutable program bytes. The Pi validates and intercepts
  them before the primary GRBL stream; the primary never receives those
  instructions or Marlin fan commands. The Pi-owned secondary connection must
  establish acknowledged OFF before work, enable only for powered requesting
  layers, and acknowledge OFF after primary `M5` before completion motion. Keep
  the complete homing and parking path clear until the job reports completion.
  Stops, job failures, emergency actions, disconnects, and zero-power jobs do
  not initiate this convenience motion.
  For a START-accepted Pi-owned job both execution paths run on the Pi and do not
  depend on the Windows connection. Closing or detaching the monitoring client
  sends no fan transition. Explicit STOP prevents normal completion motion and
  acts on the primary controller first; bounded independent secondary-OFF
  cleanup follows and cannot hold primary STOP behind an acknowledgement.
  Secondary rejection or timeout fails the job and preserves the authoritative
  primary `M5`/STOP cleanup. A Pi restart marks an active job interrupted, never
  resumes it, and attempts acknowledged secondary OFF using the exact typed
  binding durably accepted with that job, even if current configuration changed.
  Failed or ambiguous recovery remains pending and blocks later START. Sudden
  controller, Pi process, serial, or power failure can still prevent software
  cleanup.
  Physical bring-up has verified only exact FAN2 ON (`M106 S255`) on the
  identified secondary Creality/Marlin controller. Intended OFF (`M106 S0`) and
  the complete lifecycle remain pending physical confirmation; this mapping
  never uses a `P` parameter or `M107`.
- On GRBL, Home / park records the active `G54`-`G59` and `G92` offsets. Every
  subsequent absolute-motion job re-reads them and is blocked if they changed
  after the parked camera alignment. This detects coordinate-state drift but
  does not prove that an unchanged offset matches the one used for calibration.
- Verify any configured laser-spot offset and inspect the generated controller
  bounds; a wrong sign moves the beam farther from the intended location.
- For a fresh automatic bed map, inspect the keyed 25-cross Preview and its
  complete bounds. Use only a previously established visible-
  marking power on a clean, restrained sacrificial sheet. Review all numbered
  detections before application and then verify both controller directions with
  laser-off motion. Automatic orientation and a low fit residual do not prove
  the physical origin, usable travel, focus plane, or beam location.
- For fine registration, review the zero-power eight-cross path first. Use only a
  previously established visible-marking power on a clean, restrained
  sacrificial surface; inspect every detected point before applying a result.
- Every powered post-map Machine Setup job—fine registration, dense 5×5 fit,
  five-cross accuracy validation, 4×4 mesh validation, and shifted
  confirmation—requires a current accepted automatic four-corner support. Its
  powered segments are generated inside that support and its complete program
  remains inside the configured machine area. The prepared session binds the
  exact program, support, and bed map; **START JOB** rechecks containment and the
  immutable prepared binding before arming. These are software guardrails,
  not proof of physical containment or a substitute for zero-power review.
- The powered keyed base-map job is the sole setup bootstrap exception because
  that map is required before support corners can be expressed in machine
  coordinates. It remains machine-bounded. Review its exact pattern and use a
  rigidly restrained sacrificial sheet that covers every displayed target.
- Parked-bed precision capture requires the continuous GRBL hold established by
  Home / park and retains it through the camera burst. Its explicit cleanup
  restores the configured finite step-idle setting. Releasing motors invalidates trusted position and requires
  another Home / park before subsequent hardware work. Motor
  holding is not a safety brake. After an application crash or power fault,
  verify that the axes and controller idle-delay setting returned to the
  expected state before touching or operating the machine.
- Continuous GRBL hold (`$1=255`) is required while `READY_MOTION` is published.
  A fresh serial connection restores configured `machine.grbl_step_idle_delay_ms`
  (250 ms by default) and remains `HOME_REQUIRED`; only successful Home / park
  establishes and verifies the hold. Intentional release restores the finite
  delay and immediately invalidates motion readiness.
- For accuracy validation, inspect the separate five-cross holdout path in
  Preview before running its powered job. It remains subject to the automatic
  four-corner support binding above. Validation reports camera-to-laser error
  but is not a safety test or proof that unattended operation is safe.
- Keep the operator present for the entire job.

## Software guardrails in this repository

E3 has no simulated machine or camera runtime. A configured but unavailable
controller or camera remains honestly offline. Every normal application launch
grants the exact boolean process hardware authority, but does not connect merely
because it started. `MachineService` retains that hardware-authority guard for
internal and test callers; real motion separately requires the exact boolean
`machine.allow_motion` gate and a successfully
homed coordinate reference for the current connection; the desktop performs one
laser-off Home before each hardware job, then arms only after that preflight. Positive
laser commands require temporary arming bounded to 1–600 seconds; arming is
cleared after every job;
low-power framing is disabled; streamed jobs are restricted to a conservative
G-code subset; generated paths are checked against either the guarded machine
rectangle or the exact fixed polygon explicitly bound to a honeycomb job;
rapid travel is blocked while laser state is active; and `M5` is
placed before travel and at job end.

MachineService revalidates those gates and numeric ceilings even when settings
are constructed or mutated programmatically. It also re-parses the immutable
program lines and recomputes their digest, motion/power flags, and safety
profile at both Arm and Start. A forged, stale, or altered preflight object is
rejected before controller output, and rejection does not suppress cleanup
`M5`.

For an `e3bridge://` machine, Windows uploads bounded canonical G-code to an
application-owned Pi job store before START. The Pi independently verifies the
byte count, SHA-256 digest, UTF-8 program, exact controller/safety-policy binding,
guarded output polygon, motion and power flags, and the normal `MachineService`
  preflight. Partial or merely prepared uploads are inert. The ownership boundary
  is the Pi's durable `ownership_accepted` record; the later START response only
  reports that boundary to Windows. After START is sent, a missing or failed
  response is ownership-uncertain and Windows must query the same UUID rather
  than cancelling or retrying blindly. Once accepted, the one Pi-local
  `MachineService` owns serial writes and acknowledgements until a local terminal
  result. No Windows heartbeat is required or interpreted as permission to keep
  emitting.

Ordinary serial operations own their complete command/ack exchange, and
multi-command Home / park and camera-hold sequences cannot interleave with
another ordinary controller operation. Connect is not reported ready until its
private candidate has established a quiet receive boundary, positively
identified GRBL, acknowledged `M5`, validated the finite step-idle setting, and
completed modal, coordinate-offset, and realtime-state queries. A GRBL Connect
may unlock only an exact consumed `error:9` rejection of its laser-off command,
only when Home / park is mandatory, and must then receive acknowledgement for a
second `M5`. It performs no motion and does not establish coordinate trust.

Software STOP remains outside ordinary serialization so it can request
interruption immediately. It permanently quarantines the exact old controller
session, revokes coordinate/arming/job authority, and may begin a bounded fresh
communication-only recovery. Recovery never Homes, moves, arms, enables output,
enables Air Assist, or resumes work. A synchronized replacement remains **HOME
REQUIRED** until the operator explicitly completes Home / park once. Any
uncertain write, read, acknowledgement, framing, or ownership result also closes
that exact generation rather than retrying on a possibly shifted response
stream. These are protocol-integrity guards, not emergency-stop or
functional-safety mechanisms; USB, Pi, process, network, and controller faults
can still prevent software commands from arriving.

Fine registration may apply only a reviewed, multi-point global camera-map
translation no larger than 5 mm. Low-confidence, excessive, or
position-dependent results are rejected as translations. A separate reviewed
full-bed homography refinement requires at least seven geometric inliers, broad
bed coverage, bounded residuals, preserved orientation/local scale, and bounded
modeled movement across the bed. It is confirmation-gated and retains the prior
map for rollback. These are alignment guardrails, not safety functions or proof
of beam location.

Independent accuracy validation uses a separate guarded five-cross job. It
requires every holdout detection, rejects zero-power-only and stale-map sessions, and
reports fixed RMS/maximum acceptance limits without modifying calibration.
Precision capture and **Recapture without homing** are measurement operations:
they do not arm the laser or send motion. The recapture control is available
only after the current Machine Setup session establishes the camera pose. Its
jitter and control-readback diagnostics improve rejection of unreliable
measurements, but are not safety functions or proof of beam location.

These controls reduce accidental commands. They do not meet any functional-safety performance level and do not make an open Class 4 laser safe.

The desktop graphical Preview is constructed from the exact finalized G-code
text and is invalidated when the project changes. Its display and playback
controls cannot edit that text or bypass generation, homing, motion, arming,
bounds, streamed-command, rapid-with-laser, stop, or disconnect checks. A
window-modal Preview is the only normal desktop location for **START JOB**; that
control closes Preview and enters the same guarded run path so software STOP is
available during execution. This workflow is not safety-rated, and a
correct-looking Preview is not proof that the controller, calibration, focus,
workpiece, or physical beam path is correct.

Fill and raster scanlines can create much longer powered jobs than outlines.
Raster overscan motion is emitted only with the laser off and is included in
controller-space bounds validation. Imported grayscale images use deterministic
ordered dithering at the configured exact physical line pitch and scan angle in
the active project frame, with area prefiltering when that pitch minifies the
source. Honeycomb-local rows are rigidly placed in machine coordinates before
the controller checks them. Their lead-in, white gaps, and lead-out are
emitted at engraving feed with the laser off; rows are never passed through
nearest-path reordering. Raster planning accepts only bounded PNG/JPEG/BMP
metadata, file size, and conservative decoded bytes before full decode, then
caps aggregate row, sample, vector-edge, span, and command work. Programs
beyond the 1,000,000 streamed-command limit are rejected. Inspect the powered
pattern and maximum power in Preview. Nonzero Power Correction deliberately
changes commanded `S` values near modeled corners or insufficiently overscanned
raster edges while retaining GRBL `M4`; positive correction can increase the
commanded value above the layer's base power up to the configured controller
limit. Treat every correction change as a new material/process setting, review
the exact Preview, and validate it only with small supervised sacrificial tests.
A Start Here program
intentionally omits earlier motion. It is prepared only at a complete move
boundary, begins with `G21`, `G90`, and `M5`, positions with the laser off, and
does not bypass the ordinary homing, arming, or execution gates.

## Camera sensor protection

The C920 is not a laser power sensor or a protective viewing system. Direct or specular reflected laser energy can damage an image sensor. Position and shield it so the lens cannot receive a direct beam or a strong specular reflection. Do not place an unverified optical filter over the camera and assume it provides personnel protection.

## Emergency behavior

In an actual emergency, use the hardware emergency stop or disconnect power. The red software stop sends primary-controller reset/stop commands and `M5` first, then attempts bounded independent secondary Air Assist OFF cleanup, but software, network, USB, serial, controller, and power failures can prevent delivery. Neither software control is safety-rated.
