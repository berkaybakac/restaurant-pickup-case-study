# Design decisions

## Allocate ticket numbers by the restaurant's day

A customer who orders just after local midnight should receive a number for the new day. A UTC date would still place that ticket on the previous day. I chose the restaurant's time zone for the counter and a unique day and number pair in SQLite. Creating each ticket takes a lookup of that day's highest number inside the write transaction.

## Retry the receipt independently

Resubmitting the order form after a printer error could give the cashier a second ticket for the same customer. I keep the accepted ticket in the open form for reprint and send the staff and customer copies as one print job. A retry uses the same ticket number and can produce another paper copy if the printer already received the first attempt.

## Commit the ready call with the status change

I save the call in SQLite in the same transaction as the READY event. Leaving an interrupted call marked as playing would keep it out of the pending queue. On startup the worker makes it eligible for playback again, so a customer may hear the number repeated after a power cut. Undoing READY removes a pending call while letting one already playing finish.

## Rebuild the board after reconnect

A screen that simply resumes its WebSocket stream can miss the moment an order moves from preparing to ready. I fetch the order list again when the connection returns. That costs one more LAN read on reconnect, plus polling while the customer display is disconnected. Failed polls back off and a successful read restores the normal interval.

## Give the LED panel its own renderer

I tried a legacy build of the React interface and used image requests to trace how far the panel's browser got during startup. I chose a self-contained HTML page that polls for orders and holds a newly ready number on screen before paging resumes. Modern screens keep the React interface. I maintain a second layout and checked it on the restaurant's actual panel.

## Share the order contract across clients

The browser sends requests to the server that served its page. The till selects its server at runtime and supplies its terminal identity and cashier credential. One shared HTTP client would carry desktop connection logic into the browser. I maintain separate HTTP clients and share the TypeScript order types and event reducer so both clients apply the same status change.

## Reserve the Pi's address at the router

The till and displays need a stable address for the Pi. I chose DHCP on the Pi with a reservation at the restaurant router. Setting a static address on the Pi would leave the router's address allocation to coordinate separately. The reservation makes router configuration part of installation, and the field health report checks for address conflicts.
