# E3 Home onboarding

A fresh install can automatically import one machine from a trusted E3 Home node on the same LAN. The owner must enable provisioning once. Everyone on that network can then obtain the shared machine credential and camera settings. Keep guests on an isolated network. With no verified node the setup wizard remains available.

During first run only, IPv4 broadcast locates a candidate. TLS 1.3 and an exact certificate pin authenticate the local server before import. Configuration and registry endpoints must match the responding host. Files use create-only publication, with configuration last. The node must restrict provisioning to the trusted physical LAN. Its certificate key, profile and shared bridge credential stay outside the public build.

Local tests cover automatic import, rejection, rollback and relaunch. Windows packaging and a live LAN installation still need verification. No bridge, motion or job protocol changes.

Confirm a fresh Windows install on wired and wireless Home networks, then verify relaunch and absence of discovery on configured PCs.

Added automatic setup from a trusted local E3 Home node for new installations.
