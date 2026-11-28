# Operations

## Deploy the Pi before the till

I update the backend first so the Windows till can rely on the API it was packaged against. The release script builds the software and syncs the server and web assets to the Pi in place. It preserves the SQLite database and its sidecar files, the device configuration and uploaded music.

The update installs production dependencies, ships the SQL migrations, applies them and restarts the systemd service. Initial setup also installs the service unit and seeds the database. After restart, the release script checks the running audio configuration and available ALSA devices, then polls the HTTP health endpoint.

## Read the device health report

The May 2026 field runbook starts with one report that brings together boot history, power flags, recent network events, service health and the audio output level. Boot markers and minute-by-minute device metrics give support a record from before the call came in.

| Layer | First check | What it tells support |
| --- | --- | --- |
| Power | Compare current and latched undervoltage flags with boot history | A latched flag records an earlier event during this boot. An active flag points to the supply and cable as the first physical checks. |
| LAN | Check the router reservation, gateway reachability and recent address conflicts | The Pi gets its address by DHCP. A reservation keeps the till and displays pointed at the same device. |
| Service | Check the local service and its HTTP health response, then read the disk, worker and socket fields | A successful health response establishes that SQLite answered the probe. The other fields describe the rest of the running service. |
| Audio | Check the selected output, its volume and the boot audio log | Startup restores a known volume. The on-site listening check covers what the customer hears when the music gives way to the call. |

## Package and validate the Windows till

Electron Builder produces a Windows x64 NSIS installer separately from the Pi deployment. The release gate requires same-day Windows checks for changes to the installer, global hotkey, printer, file handling or reconnect flow. The gate calls for a manual checklist before release and another check on a real Windows device before rollout.

## Release history

| Release | Scope |
| --- | --- |
| v1.0.0, April 2026 | Restaurant use, the renderer running on the site's LED panel and on-site listening tests of the music fade and numbered call |
| v1.0.1, May 2026 | Pi health reporting and boot audio normalization, with a field runbook for power, network, service and sound checks |
