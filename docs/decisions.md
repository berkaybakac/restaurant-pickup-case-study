# Design decisions

I designed and operate this [restaurant's ordering and pickup system](../README.md#field-results) on its own network. These trade-offs describe the reviewed release candidate.

## Allocate ticket numbers by the restaurant's day

I number tickets by the restaurant's calendar day so the sequence resets at local midnight. SQLite reserves the next number in the ticket transaction and enforces a unique day and number pair. Removing a ticket leaves its number reserved.

## Recover a ticket and retry printing separately

Before sending an order, the till saves it in protected storage. If the reply is lost, the till can retry with the same request ID. After confirmation, the till tries to clear the saved draft and prints both receipts in one job. The open form can reprint the accepted ticket. A retry keeps the number and can print extra copies if the earlier job reached the printer.

## Commit the ready call with the status change

I save the first READY event and its pickup call together. Startup can retry an interrupted call once while the ticket is ready. Undo withdraws a waiting call. The worker checks readiness again after fading the music. Audio that has already started can finish. After a power cut, a retried call can repeat part or all of the number.

## Rebuild the board after reconnect

The till and React displays request fresh orders on WebSocket reconnect. During a disconnect, the customer display polls, slows down after failed reads and resumes its normal interval after a successful read.

## Give the LED panel its own renderer

The panel's browser struggled to start React. I traced startup with image requests and tested a standalone page on the panel. It polls for orders and briefly highlights newly ready numbers before paging resumes. Modern screens use React, so I maintain two layouts.

## Share the order contract across clients

The browser uses its page's origin. The till selects its server at runtime and supplies its terminal identity and cashier credential. I keep their HTTP clients separate and share the TypeScript order types and event reducer.

## Reserve the Pi's address at the router

The till and displays need a stable Pi address. I reserve it through router DHCP instead of assigning it on the Pi. The router becomes part of installation, and the field health report checks for address conflicts.
