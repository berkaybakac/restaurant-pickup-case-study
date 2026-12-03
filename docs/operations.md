# Operations

I support the Raspberry Pi and Windows till at [one restaurant in Türkiye](../README.md#field-results). The 28 November field read did not identify the installed revision. The steps below describe the reviewed release candidate.

## Release the Pi and Windows till

The Pi workflow stages a clean commit, checks the active database, integrity-checks its snapshot and rehearses migrations on a copy. After migration, health checks verify the build and database in maintenance. Site configuration and media stay outside the bundle.

For credential cutover, the runbook reconciles unconfirmed orders, isolates staff traffic and pauses orders while the tills and server are updated. Before reopening, check HTTPS sign-in, a paired till order, both receipts, LED polling and a numbered call with music returning.

## Read the device health report

The field health report collects network, service and power readings. If it ends at the power flags, check boot history and audio separately. Where monitoring is installed, minute samples help trace earlier issues.

| Layer | First check | What it tells support |
| --- | --- | --- |
| Power | Compare current and latched undervoltage flags with boot history | A latched flag records an earlier event during this boot. An active flag points to the supply and cable as the first physical checks. |
| LAN | Check the router reservation, gateway reachability and recent address conflicts | The Pi gets its address by DHCP. A reservation keeps the till and displays pointed at the same device. |
| Service | Check the local service and its HTTP health response, then read the disk, worker and socket fields | A successful health response establishes that SQLite answered the probe. The other fields describe the rest of the running service. |
| Audio | Check the output, volume and boot log | Startup applies a mixer baseline when supported. Listen on site for the music fade and numbered call. |

## Package and validate the Windows till

Electron Builder packages a separate Windows x64 NSIS installer. Changes to the installer, global hotkey, printer, file handling or reconnect require a release checklist and same-day verification on a real Windows device before rollout.

## Source release history

The November field read did not identify the installed revision.

| Release | Scope |
| --- | --- |
| v1.0.0, April 2026 | Restaurant use, on-site LED validation and listening checks of the music fade and its timing |
| v1.0.1, May 2026 | Pi health report, boot audio normalization and field diagnostics runbook |

A separate Pi rehearsal on 6 April 2026 reported passing runtime and audio checks.
