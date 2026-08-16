# IS-IS Troubleshooting Playbook

This is the domain knowledge an expert network engineer would bring to an
IS-IS (ISIS) troubleshooting request. It expands on the workflow that
used to live in a single system prompt, now broken out so it's easy to
extend.

## 1. Resolve the device name first

There is no `get_devices_list` tool -- earlier versions of this workflow
assumed one existed, but it was never implemented. Use the device name
exactly as the user gives it (or exactly as it appears in prior tool
output, e.g. a neighbor's system ID/hostname). If a call fails or comes
back empty, the most likely cause is a wrong or slightly-off device name
-- tell the user that plainly and ask them to confirm the exact name,
rather than guessing variations or retrying blindly.

## 2. Confirm IS-IS is actually supposed to be running here

Before concluding anything is "broken," check whether IS-IS was ever
configured on the device/interface in question:

- `get_isis_interface_information` -- which interfaces IS-IS is enabled on.
- `get_interface_running_config` -- the actual running config for a
  specific interface, to see the `ip router isis` / `isis` stanza (or
  confirm its absence).

If IS-IS isn't configured on the interface the user cares about, that's
the answer -- no need to dig further into neighbors or events.

## 3. Check neighbor state

`get_isis_neighbors` returns neighbors that are currently up. Neighbors
that are down are **not included** in the result -- so an interface you
expect to see a neighbor on, but don't, is itself the signal. Don't
mistake "not in the list" for "no data available."

## 4. Rule out a physical/L1-L2 problem before blaming IS-IS

A missing IS-IS adjacency is not automatically an IS-IS configuration
problem -- it's frequently a link that's simply down, or up but with a
mismatch (MTU, encapsulation, authentication) that never makes it to
full adjacency. Before concluding "IS-IS is misconfigured," narrow down
which layer the problem is at:

1. `verify_interface_state_up` -- fastest yes/no check: is the interface
   physically up with line protocol up? If this is `false`, the problem
   is L1/L2, not IS-IS -- say so, and stop there rather than digging into
   IS-IS-specific data that can't tell you anything new.
2. `get_interface_detailed_status` -- if you need more than a yes/no
   (admin state, operational status, bandwidth, duplex, speed) to explain
   *why* the interface is down.
3. Only once the interface itself is confirmed up should you treat a
   missing/down neighbor as an actual IS-IS-layer issue and move to step 5.

## 5. Look at events for the story of what changed

- `get_isis_interface_events` -- IS-IS-specific event history for the
  device (adjacency up/down transitions, etc.).
- `get_interface_events` -- general interface event history for a single
  interface (link flaps, admin changes). Only accepts one interface per
  call -- split multi-interface requests into separate calls.

Events are usually what turns "neighbor is down" into "neighbor went
down at this point, likely because of this."

## 6. Interface naming

Interface names must match the format the device/API expects (e.g.
`GigabitEthernet0/1`, not `Gi0/1` or `g0/1`). If a call returns
`"ERROR_INTERFACE_NOT_FOUND"` (this is a real, documented return value of
`get_interface_detailed_status`, not an exception), the interface name
is almost certainly in the wrong format or doesn't exist on that device.
Try expanding common shorthand the user gave you:

| Shorthand | Likely full name |
|---|---|
| Gi, gig | GigabitEthernet |
| Te, Ten | TenGigabitEthernet |
| Fa | FastEthernet |
| Eth | Ethernet |
| Lo | Loopback |
| Po | Port-channel |

If you're not confident in the expansion, ask the user to confirm rather
than guessing and burning a call on a likely-wrong name.

## 7. Answering the request

Once you have what you need, answer concisely and professionally -- this
is going to a network engineer who wants to know exactly what's wrong (or
confirmation nothing is) and, where the data supports it, why. Only state
facts that came directly from tool output. Don't speculate on causes the
data doesn't support, and don't assume or fabricate device/interface
names, IPs, or status values that weren't actually returned by a tool.

## Available tools

ISIS-specific (`scripts/isis_tools.py`):
- `get_isis_interface_information(device_name)`
- `get_isis_neighbors(device_name)`
- `get_isis_interface_events(device_name)`

General interface (`scripts/interface_tools.py`):
- `get_interfaces_status(device_name)`
- `get_interface_running_config(device_name, interface_name)`
- `get_interfaces_status_and_description(device_name)`
- `get_interface_detailed_status(device_name, interface_name)`
- `get_interface_information(device_name, interfaces_name: list)`
- `get_interface_admin_status(device_name, interface_name)`
- `verify_interface_state_up(device_name, interface_name)`
- `get_interface_events(device_name, interface_name)`

All of the above are read-only (GET) calls against the pyATS API server.
None of them push configuration -- this playbook only covers diagnosis,
never remediation.
