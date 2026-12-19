# E3 Home calibration

If discovery fails on a new PC, enter the Pi’s private IPv4 address on the welcome page and click **Load Home from Pi**. Leave it blank to retry discovery. On an empty installation E3 attempts discovery and import before showing the welcome page.

On an existing PC with an unlinked machine, choose **Help → Load Home from Pi**, confirm, and restart E3. The original machine and its settings stay separate. Choose **Help → Return to previous setup** and restart to switch back. Verify camera alignment before use.

The owner installs the Home service once. The Pi stores the shared camera
settings and calibration. The hardware service still owns live Z, probe
calibration, machine sessions, motion and laser controls. The Home service
has no serial or camera device access.

## Install from the calibrated Windows PC

Close E3 and use the owner's installed Home machine with the Pi's numeric LAN
address, controller port 8765 and camera port 8766. The migration helper looks
at the last successfully launched installed version (0.8.60 or later), using
1920 × 1080 manual focus 10. DEV TEST folders, backup profiles and other
machines are skipped. The owner PC keeps its original files.

The private installer wrapper runs the following from its extracted directory.
The source also works with Python 3.10+ and OpenSSH on Windows. Replace the
placeholders with the existing Pi details.

```powershell
python -m scripts.install_home_sync --host <Pi-LAN-IPv4> --user <Pi-user> --identity <SSH-identity-file> --owner-kit <private-owner-cmd>
```

Keep the original private owner file outside version control. The installer
reads the certificate pair from it as data or reuses the existing Pi pair.
The public application contains only the certificate fingerprint. SSH requires
a known host key. The Pi needs the existing E3 Python environment under
`~/Projects/laser-camera-aligner/.venv`, sudo for service management and a
physical LAN interface with a stable private IPv4 address.

Every device on the trusted Pi subnet can obtain the controller credential
and submit calibration changes. Isolate guest and untrusted devices. Do not
forward the service port. Discovery uses UDP 38767 and profile exchange uses
TLS 1.3 on TCP 38767. The client checks the exact pinned certificate before
requesting the profile or sending edits. Keep the owner kit private.

The installer starts `e3-home-sync.service` and checks a pinned response from
the laptop. It disables the older onboarding service if present and attempts
to restore it on activation or verification failure. It leaves the hardware
service running. Reinstalling preserves the Pi database. Keep the laptop
backup until alignment has been checked.

## Use another PC

Open the updated release on the same LAN. An empty profile discovers the Pi
automatically. If the wizard appears, check that provisioning succeeded and
that the LAN passes broadcasts. A saved Home profile contacts the configured
IP directly. An empty matching machine can adopt the Pi's focus and map.
A different existing calibration stays in place until you choose **Help >
Pi calibration > Use Pi on next launch** and restart E3. Verify the machine,
camera view and alignment against known landmarks before engraving.

When linked, leave E3 open until it reports the saved revision. E3 checks
every ten seconds, uploading only after two matching samples of a complete
map. A new focus needs a matching solved calibration and an explicit optical
binding in Machine Setup. Pending local edits are checked on a later launch.
An open client reports a newer revision and loads it on restart. Never rely
on stale placement if the Pi is unavailable. A failed check does not erase
a local profile. A competing edit cannot overwrite a newer revision. Use
the Help action to back up local files and adopt the Pi version. Backups are
in the current installed scope under `backups/home-calibration`.

The seed includes the selected machine settings, including laser spot offsets.
Later sync is restricted to camera optics, solved lens and bed maps, support
references, registration, surface and verification records. PCs with mismatched
work area, controller protocol, laser offsets or pixel scale require review.
Projects, lens training photos, captures, fixture travel approvals and local
machine permissions are excluded from ongoing sync. Existing camera identity,
registration and physical checks still apply.

## Pi revision history

The Pi keeps the seed and ten recent snapshots. For local maintenance, close
E3 on all PCs, check the service interface using
`systemctl cat e3-home-sync.service` and run the following on the Pi with
that interface in place of INTERFACE.

```sh
cd "$HOME/.e3-home-sync/current"
"$HOME/Projects/laser-camera-aligner/.venv/bin/python" -m laser_aligner.home_node \
  --interface INTERFACE --state ../state/revisions.db --profile ../state/seed.json --history
```

Replace `--history` with `--restore REVISION` to republish a checked snapshot
as a new revision. Restart clients and review alignment. To stop provisioning
and synchronization, run `sudo systemctl disable --now e3-home-sync.service`.
This retains history and does not revoke credentials already issued.
