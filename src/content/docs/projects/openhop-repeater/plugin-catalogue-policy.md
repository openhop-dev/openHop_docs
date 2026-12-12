---
title: Plugin Catalogue Policy
description: Which plugins openHop lists, why mesh bots are excluded, and how to show that a plugin protects shared airtime.
sidebar:
  order: 18.2
---

**The openHop plugin catalogue does not accept mesh bots.** We welcome tools
that help people use the mesh or help operators keep it running. Examples
include coverage maps, diagnostics, spam filters, accessible messaging clients
and dashboards that show where airtime goes.

This policy applies to new listings and updates in the public catalogue. You
can still [install a trusted wheel locally](/projects/openhop-repeater/plugins/#install-a-downloaded-wheel)
without a listing.

## No mesh bots

We don't accept chatbots, command bots, automated posting bots or frameworks
for running them. This includes bot features bundled with another tool, even
if they're off by default, rate limited or restricted to one channel or region.

One channel command can reach several installations. If each one answers,
repeaters may forward every reply. Even when each bot stays within its own
limits, their combined traffic leaves less airtime for everyone else.

We judge a plugin by what it does. For example:

- **Diagnostics:** A dashboard can show a route from packet history. Listening
  for `!path` and automatically posting an answer on the mesh makes it a
  command bot.
- **Messaging:** A person can use a client to choose what to send, when and to
  whom. A plugin that holds conversations on its own is a chatbot, even in
  direct messages.
- **Monitoring:** Collecting metrics or alerting an operator off the mesh is
  fine. Automatically posting a recurring feed to a mesh channel is not.

The rule doesn't prohibit local automation or normal protocol operations such
as acknowledgements.

## Protect shared airtime

Even a useful tool can cause a flood. If a plugin can transmit, directly or
through another service, it must protect against spam and unnecessary traffic.

- **Keep traffic local where possible.** Use data the repeater already has
  before sending a new request. Let operators choose the destination and use
  [regional scopes](/projects/openhop-repeater/transport-keys/) where appropriate.
- **Limit bursts and sustained traffic.** Cap sends per action and across the
  whole plugin. Count every packet in a multipart message and every retry.
- **Prevent loops and duplicates.** A bridge must not echo a message back to
  its source or turn one event into repeated broadcasts.
- **Recover quietly.** Bound queues, back off between retries and discard stale
  work. A restart or reconnect must not release a burst of queued traffic.
- **Give operators control.** Keep unsolicited announcements off by default.
  Turning off transmission must stop pending sends as well as new ones.

## Before you submit

Explain who the plugin helps and how. If it never transmits on the mesh, say
so. Otherwise, include these details in your catalogue pull request:

1. What triggers each transmission, where it goes and what happens by default.
2. The maximum packet count per action and per time window, including retries.
3. How you tested duplicate events, simultaneous requests, reconnects and
   disabling transmission with work still queued. A simulated radio is fine;
   identify what you simulated and what you observed.

Maintainers review the plugin's behavior, not just its metadata. Passing the
catalogue checks or having an earlier release listed does not guarantee approval.
For packaging and submission steps, see
[Publish for catalogue approval](/projects/openhop-repeater/plugin-development/#publish-for-catalogue-approval).
