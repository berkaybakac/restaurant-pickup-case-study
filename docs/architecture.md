# Architecture

[In use since April 2026](../README.md#field-results), the system runs dine-in and takeaway ordering and pickup on the restaurant network. This page describes the reviewed release candidate.

The Windows Electron till sends names, service type and preparation notes to Fastify on a Raspberry Pi 4 and prints over the LAN. Node.js serves the browser screens, WebSocket updates, music and the call worker. SQLite stores tickets, status history and queued calls.

## One order from entry to handoff

1. **Create.** In one transaction, SQLite reserves the next number for the restaurant's calendar day, saves the PREPARING ticket and records its first event. A unique index enforces the day and number pair. After commit, the server broadcasts the new ticket and the till uses it for both receipts.
2. **Mark ready.** The first transition to READY saves the ready time, event and pickup call in one transaction. If staff undo and repeat READY while that call is marked playing, the queue keeps the existing entry. The staff board and the pickup display show the ticket as ready.
3. **Call the customer.** The worker claims the oldest pending call for a ready ticket and fades the music if present. It checks the ticket is still ready, signals the display and plays the numbered clip. On exit it attempts to restore music and clear the indicator. The candidate records played, skipped and failed separately. The legacy played marker could include silent calls.
4. **Mark delivered.** Staff mark the order DELIVERED at the till. The service timestamps the change, and the staff board shows the ticket as delivered.
5. **Undo ready.** Staff can return a ready ticket to preparing. The service clears its ready time and withdraws a waiting call. Audible playback already underway can finish.

Staff can cancel preparing or ready tickets. DELIVERED and CANCELLED are final and withdraw pending calls. The console reports cancellations separately and compares entry-to-delivery times for staff-marked deliveries with a target and the previous period.

## What reaches each screen

| Screen | What staff or customers see | How it stays in sync |
| --- | --- | --- |
| Till | Tickets, names, notes and status controls | Attempts to refresh the list on reconnect |
| Staff order board | Preparing, ready and delivered tickets | Reads orders separately, so a statistics error can leave tickets visible |
| Pickup display | Preparing and ready numbers and the call indicator | Receives WebSocket updates, clears the indicator on disconnect and polls until reconnection |
| LED panel | Pickup numbers with brief highlights for newly ready tickets | Standalone HTML polls the pickup list and reads display settings separately |

Managers configure display layouts, music, calls and till note presets in the console.

## Trust boundaries

Cashiers and signed-in managers create tickets and change status. Managers alone delete tickets and change settings. Staff WebSockets accept a manager session or a single-use till ticket. The candidate can require HTTPS for staff. Public order responses carry ticket IDs, pickup numbers, statuses and display timestamps. The separate LAN display settings response includes configured fields.
