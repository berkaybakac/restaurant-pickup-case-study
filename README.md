# Restaurant Order Pickup

**Offline-first restaurant ordering and pickup: an on-site Raspberry Pi 4 runs the service behind a Windows till, a real-time order board, a customer pickup display, an LED panel and spoken pickup calls, with no cloud dependency. As the sole software engineer, I designed, built and deployed it end to end, and it has run at a restaurant in Türkiye since April 2026.**

From 20 April to 27 November 2026 it handled **more than 15,700 orders**, and non-cancelled orders rose from **1,178 in May to 2,914 in October**. The cashier enters each order once and prints the receipts; the manager follows the order board; customers watch for their number on the screens and hear it called over the music.

![Staff order board with ticket details, customer pickup display and standalone LED page showing the same order numbers](assets/pickup-screens.png)

*The staff order board the manager follows, the customer pickup display and the LED panel's standalone page all show the same synthetic orders rendered by the real interface.*

<sub>The source is private company property. This repository contains no production code or customer data.</sub>

## Field results

| Measure | 20 April to 27 November 2026 |
| --- | --- |
| Orders | 15,728 across 205 business days, with 0.3% cancelled |
| Orders per business day | Median 73, busiest day 142 |
| Preparation | 15,683 orders from entry to READY: median 8.8 minutes, 90th percentile 18.3 |
| Pickup calls | 15,695 queued calls marked played; none failed or pending at the 28 November read |
| Continuous service | More than 100 days without a restart, 15 August to 28 November 2026 |

The figures come from read-only aggregates of the restaurant's database and the service start time, with no customer data. The sections below describe the system's design.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/orders-by-month-dark.svg">
  <img src="assets/orders-by-month-light.svg" alt="2026 orders excluding cancellations. Apr 669 from the 20th, May 1,178, Jun 1,499, Jul 2,111, Aug 2,603, Sep 2,344, Oct 2,914, Nov 2,357 through the 27th.">
</picture>

## At a glance

| Area | Details |
| --- | --- |
| Role | Sole software engineer with end-to-end ownership of the full-stack system |
| In the field | In production since April 2026 at a restaurant in Türkiye, with the till, LED panel, receipt printer and speaker on site |
| Runs on | A Raspberry Pi 4 on the restaurant LAN, a Windows till and browser displays |
| Integrates with | A thermal receipt printer, an LED panel and a speaker shared by music and pickup calls |
| Delivery | In-place Pi updates and a separate Windows installer for the till |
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

## Resilient real-time order updates

The counter keeps working when the internet drops: orders, receipts, screens and calls all run on the restaurant's own network. The Pi broadcasts order creation and status changes over WebSocket after SQLite commits them. A disconnected pickup display keeps polling the Pi and fetches the order list on reconnect to catch up on missed handoffs.

## Data integrity from ticket to receipt

One SQLite transaction saves the local day's pickup number, the ticket and its first event, and marking an order ready queues its call in the same transaction as the status change. The till prints after the order is saved and can reprint the same ticket after a printer error without creating another order.

## Hardware integration at the counter

The restaurant's LED panel runs an embedded browser that could not reliably boot the React interface, so the Pi serves it a self-contained page that polls for orders and holds a newly ready number in view; I validated it on the panel at the site. The till writes ESC/POS straight to the receipt printer over the LAN and converts Turkish text to the printer's code page. For each call, the Pi fades the music, plays the recorded number and then restores the volume; I verified the fade by listening on site.

## Key decisions

| Chosen | Why | Rejected |
| --- | --- | --- |
| Run the API, screens and audio on site | Orders, receipts and calls work without internet access | A cloud backend |
| Number tickets by local date | Receipt numbers follow the restaurant's day | UTC dates |
| Reprint the accepted ticket | The cashier keeps the original pickup number | Resubmit the order form |
| Requeue interrupted calls on startup | The worker can retry a number after a power cut | Leave the call marked as playing |
| Fetch a snapshot on reconnect | A returning screen catches up on missed changes | Resume with the next socket event alone |
| Serve the LED panel its own page | Its browser can show and highlight ready numbers | Load the full React interface on the panel |

## Proof of quality

In November 2026, **496 automated tests passed** in 75 files across four workspaces. Lint and type checks passed, and server coverage reached 86.8% of statements and 83.2% of branches. On every push to the main branch and every pull request, CI builds the shared package and web app, runs lint and type checks, and enforces a 75% server coverage gate for statements, branches, functions and lines.

## How I work

I work with restaurant staff and my employer on the counter workflow and own field support. I verify hardware changes on a Pi and on site. Till installer, printer and reconnect changes require a real Windows check. I use Claude Code and Codex daily as coding agents under repository rules, review each change and own the release decision.

## Read more

- [Architecture and the path of one order](docs/architecture.md)
- [Design decisions and trade-offs](docs/decisions.md)
- [Pi operations, field diagnostics and Windows releases](docs/operations.md)

Other production work: [Turnstile](https://github.com/berkaybakac/turnstile-case-study) · [Retail Price Checker](https://github.com/berkaybakac/retail-price-checker-case-study) · [all projects](https://github.com/berkaybakac)
