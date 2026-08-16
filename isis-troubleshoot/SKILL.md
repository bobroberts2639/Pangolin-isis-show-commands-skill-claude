---
name: isis-troubleshoot
description: Diagnose IS-IS (ISIS) interior gateway routing protocol issues on Cisco network devices -- down or missing adjacencies/neighbors, interfaces not participating in IS-IS, unexpected topology changes -- by querying a live pyATS API server for neighbor tables, interface IS-IS state, running config, and interface/event history. Use this whenever the user mentions IS-IS or ISIS in a networking/routing context (never the militant group), asks to check or troubleshoot routing adjacencies, neighbor relationships, or interface participation in IS-IS on a named network device, or describes symptoms like "ISIS neighbor is down", "adjacency won't come up", "interface isn't showing up in ISIS", or "is ISIS even configured on this box." Also use it for general Cisco interface health checks (admin/oper status, running config, interface events) even without an explicit ISIS angle, since the same read-only tool set covers both.
---

# IS-IS Troubleshooting

Diagnose IS-IS routing protocol issues on network devices by querying a
pyATS API server. This replaces an older LangGraph/OpenAI-based agent
with the same underlying tools -- you (Claude) now run the tool calls and
do the reasoning directly, no second LLM involved.

## Before you start

This skill requires a `PYATS_API_SERVER` environment variable pointing at
a running pyATS API server, and the `pyats_client` Python package
installed in the environment `scripts/pyats_cli.py` runs in. If either is
missing, calls will fail with a clear JSON error (`"ok": false`) -- surface
that to the user directly rather than retrying or fabricating data. If
you don't have a live server available (e.g. you're testing), pass
`--fixture-dir` to `pyats_cli.py` to run against mock data instead -- see
`evals/fixtures/`.

All tools here are **read-only**. Nothing in this skill pushes
configuration to a device. If a user asks you to *fix* something (not
just diagnose it), say so explicitly -- that's out of scope.

## How to call a tool

Every tool is invoked through one CLI, from the `scripts/` directory:

```bash
python pyats_cli.py <function_name> --device <device_name> [--interface <name>] [--interfaces <name1> <name2> ...]
```

It always prints one JSON object: `{"ok": true, "result": ...}` on
success, or `{"ok": false, "error": "...", "error_type": "..."}` on
failure. Check `"ok"` before trusting `"result"`.

Full tool list and when to use each one: `references/isis_playbook.md`.
Read that file before your first tool call on a new request -- it covers
the diagnostic order (config check -> neighbors -> physical/L1-L2 check
-> events), the fact that `get_isis_neighbors` only returns neighbors
that are *up* (down ones are simply absent, not flagged), and how to
expand interface shorthand like "Gi0/1" into the full name the API
expects.

## Device names

There is no device-lookup/resolver tool. Use the device name exactly as
the user provides it. If a call fails or returns empty, tell the user the
device name may not match what the pyATS server knows it as -- don't
guess variations.

## Answering

Once you've gathered what you need, give a concise, professional answer
aimed at a network engineer: what you checked, what you found, and what
it means -- grounded only in what the tools actually returned. Don't
state a fact (an IP, an interface name, a status) that didn't come from a
tool call.
