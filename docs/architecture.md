# Architecture

## From the till to the Pi

The Windows till collects a name, a dine-in or takeaway choice and optional preparation notes. Electron sends the order to a Fastify REST API on the restaurant's Raspberry Pi 4. One Node.js process serves the browser interfaces, publishes WebSocket events and runs the music player and announcement worker. SQLite holds tickets, status history and queued calls. The till itself sends the receipt to the printer over the LAN.

## One order from entry to handoff

1. **Create.** The server allocates the next pickup number for the local calendar day, inserts the ticket as PREPARING and records its first event in one transaction. A unique index enforces the day and number pair. After commit, the server broadcasts the order and the till uses the accepted ticket for both receipt copies.
2. **Mark ready.** When staff mark the ticket READY, a second transaction records the ready time, appends the event and queues the pickup call. The staff board moves the ticket to its ready column and customers see its number among the ready orders.
3. **Call the customer.** The worker takes one pending call at a time, oldest first. It waits for the music to fade, signals the pickup display that the call is playing, plays the numbered clip and starts restoring the volume when playback finishes.
4. **Hand over.** Staff mark the order DELIVERED at the till. The service records the handoff time and the event, and the staff board moves the ticket to its delivered column.
5. **Undo a ready ticket.** Before handoff, staff can return a READY ticket to PREPARING. The transaction clears the ready time and removes a waiting call. If the worker has already started the call, undo leaves that call in progress.

The state machine also allows cancellation from PREPARING or READY. DELIVERED and CANCELLED are final. The statistics view retains cancellations in its status breakdown and uses delivered tickets for its delivery-time comparisons.

## What reaches each screen

| Screen | What staff or customers see | How it stays in sync |
| --- | --- | --- |
| Till | Active tickets, names, notes and status controls | Loads the order list, applies socket events and refreshes the list after reconnect |
| Staff board | Preparing, ready and delivered columns, with service statistics available to staff | Reads orders and statistics separately so a failed statistics request can leave the ticket list usable |
| Pickup display | Preparing and ready numbers, with an indicator during the pickup call | Applies WebSocket events, clears the call indicator on disconnect and polls until reconnection |
| LED panel | Pickup numbers sized for the panel, with a newly ready number held in view | A standalone HTML page polls the same order list and reads display settings separately |

## Trust boundaries

The server accepts order creation and status changes with either a cashier credential or a signed session cookie from the management console. Management actions such as deleting a ticket or changing settings require the management console cookie. The staff orders channel requires a shared WebSocket key.

Display reads are designed for the restaurant LAN. Customer screens show pickup numbers, and the staff board shows ticket details.
