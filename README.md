# Restaurant Order Pickup

**A restaurant counter cannot stop when the internet does. I built its ordering and pickup around a Raspberry Pi inside the restaurant, with no cloud behind it. It has recorded over 15,000 orders, and in October 2026 it handled about 2.5 times May's volume.**

The cashier enters each order once at the Windows till, and from there the order has to read the same everywhere: on the printed receipt, the staff board, the customer pickup screen, the LED panel and the call over the music. Ticket numbers follow the restaurant's business day, the ready call is committed together with the status change, a failed print is retried without touching the order, and a screen that reconnects rebuilds from the Pi instead of trusting updates it may have missed. I built and run it end to end. When I checked the Pi, its order service had been [running for over 100 days without a restart](#field-results).

[Follow one order](docs/architecture.md#one-order-from-entry-to-handoff) · [Pi and till releases](docs/operations.md#release-the-pi-and-windows-till) · [Field results](#field-results)

![Staff board groups preparing, ready and delivered tickets. Customer and LED displays show pickup numbers.](assets/pickup-screens.png)

*Real screens with 46 test orders. This LED layout fits four preparing and four ready numbers.*

<sub>The source is private company property. This repository contains no production code or customer data.</sub>

## Field results

Order measures cover 20 April to 27 November 2026.

| Measure | Observed value |
| --- | --- |
| Retained orders | 15,728 across 205 order dates. 15,674 marked delivered, 53 cancelled (0.3%) and one preparing. |
| Orders excluding cancellations | Median 73 per order date, peak 142. Four consecutive full months above 2,000 in 2026: July 2,111, August 2,603, September 2,344 and October 2,914. |
| Order type | 11,848 dine-in and 3,880 takeaway. |
| Entry to ready | Across 15,683 intervals with READY at or after entry and under four hours later, the median was 8.8 min and p90 was 18.3 min. |
| Pickup call queue | All 15,695 retained rows marked `played` on 28 November 2026. Legacy disabled calls and silent fallbacks could receive this marker. |
| Order service in systemd | Active for about 105 days, from 15 August to the 28 November 2026 probe. |

Read-only aggregates and a service probe supply these figures. The 28 November read did not identify the installed revision. The implementation below describes the reviewed release candidate.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/orders-by-month-dark.svg">
  <img src="assets/orders-by-month-light.svg" alt="2026 orders excluding cancellations. Apr 669 from the 20th, May 1,178, Jun 1,499, Jul 2,111, Aug 2,603, Sep 2,344, Oct 2,914, Nov 2,357 through the 27th.">
</picture>

*Non-cancelled orders rose from 1,178 in May to 2,914 in October 2026. [Full-size chart](assets/orders-by-month-light.svg?raw=true).*

## At a glance

| Area | Details |
| --- | --- |
| Role | Sole software engineer |
| In the field | In use since April 2026 |
| Runs on | Raspberry Pi 4 on the restaurant's LAN, a Windows till and browser displays |
| Integrates with | Thermal printer, LED panel and shared speaker |
| Delivery | Separate Windows installer and a staged Pi release path in the reviewed candidate |
| Stack | TypeScript across Electron, React and Node.js, with Fastify serving the REST API and SQLite storing orders |

```mermaid
%%{init: {"flowchart": {"diagramPadding": 40}}}%%
flowchart TB
    Till["Windows till<br/>Electron"]
    Pi["Raspberry Pi 4<br/>Fastify and SQLite<br/>WebSocket hub and announcement worker"]
    Printer["Thermal printer"]
    Board["Staff order board"]
    Display["Customer pickup display"]
    LED["LED panel"]
    Speaker["Speaker"]
    Till <-->|REST and WebSocket| Pi
    Till -->|Print over LAN| Printer
    Pi -->|HTTP and WebSocket| Board
    Pi -->|HTTP and WebSocket| Display
    Pi -->|Page and polled orders| LED
    Pi -->|Music and pickup calls| Speaker
```

*The till prints over the LAN. The Pi serves the displays and plays pickup calls.*

## Real-time order updates

The Pi broadcasts ticket creation and status changes over WebSocket after commit. The pickup display polls during a disconnect and requests a fresh order list on reconnect.

## Data integrity from ticket to receipt

SQLite saves the daily number, ticket and first event together. The first READY transition saves the ready time, event and pickup call in a second transaction. The till retries unconfirmed orders with the same request ID. It prints both receipts in one job and can reprint the accepted ticket.

## Hardware integration at the counter

The LED panel's browser struggled to load React. I tested a standalone page on the panel that polls for orders and briefly highlights newly ready numbers. The till sends ESC/POS receipts in the printer's Turkish code page. I verified the music fade by listening on site.

## Key decisions

| Decision | Why | Alternative |
| --- | --- | --- |
| Run the API, screens and audio on site | Orders, receipts and calls work without internet access | A cloud backend |
| Number tickets by local date | Receipt numbers follow the restaurant's day | UTC dates |
| Reprint the accepted ticket | The cashier keeps the original pickup number | Resubmit the order form |
| Requeue eligible calls on startup | An interrupted call can retry once while the ticket is still ready | Leave the call marked as playing |
| Fetch a snapshot on reconnect | A fresh read can recover missed changes | Resume with the next socket event alone |
| Serve the LED panel its own page | Its browser can show and highlight ready numbers | Load the full React interface on the panel |

## Proof of quality

On 1 December 2026, **553 tests** in 80 files and type checks passed locally on the candidate. On 28 November 2026, the baseline passed lint, type checks and 496 tests in 75 files, with 86.8% server statement and 83.2% branch coverage. Separately, main and pull request CI builds shared and web, checks lint and types, and enforces 75% server coverage for statements, branches, functions and lines.

## How I work

I work with restaurant staff, verify hardware on site and own field support. I use Claude Code and Codex daily, review changes and make release decisions.

## Read more

- [Architecture and the path of one order](docs/architecture.md)
- [Design decisions and trade-offs](docs/decisions.md)
- [Pi operations, field diagnostics and Windows releases](docs/operations.md)

Other production work: [Turnstile](https://github.com/berkaybakac/turnstile-case-study) · [Retail Price Checker](https://github.com/berkaybakac/retail-price-checker-case-study) · [Havale Bildirim](https://github.com/berkaybakac/havale-bildirim-case-study) · [all projects](https://github.com/berkaybakac)
