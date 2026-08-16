# Transcript: IS-IS troubleshooting on cat8000v-0

User request: "I think ISIS is not working on device cat8000v-0, can you check?"

Skill used: isis-troubleshoot (SKILL.md + references/isis_playbook.md read first).

All calls made via `scripts/pyats_cli.py` with `--fixture-dir` pointed at
`evals/fixtures/` (mock data, standing in for a live PYATS_API_SERVER).

---

## Step 1: Resolve device name

Used the device name exactly as given by the user: `cat8000v-0`. No
device-lookup tool exists per the playbook, so no resolution step needed.

## Step 2: Confirm IS-IS is actually supposed to be running here

### Call 1
Command:
```
python3 pyats_cli.py get_isis_interface_information --device cat8000v-0 --fixture-dir <fixtures>
```
Returned:
```json
{
  "ok": true,
  "result": {
    "device": "cat8000v-0",
    "interfaces": [
      {
        "interface": "GigabitEthernet0/1",
        "isis_enabled": true,
        "circuit_type": "level-2",
        "vrf": "default"
      },
      {
        "interface": "GigabitEthernet0/2",
        "isis_enabled": true,
        "circuit_type": "level-2",
        "vrf": "default"
      }
    ]
  }
}
```
Interpretation: IS-IS is enabled on both GigabitEthernet0/1 and
GigabitEthernet0/2, level-2, default VRF. IS-IS is supposed to be running
on this device.

### Call 2
Command:
```
python3 pyats_cli.py get_interface_running_config --device cat8000v-0 --interface GigabitEthernet0/1 --fixture-dir <fixtures>
```
Returned:
```json
{
  "ok": true,
  "result": {
    "device": "cat8000v-0",
    "interface": "GigabitEthernet0/1",
    "running_config": "interface GigabitEthernet0/1\n description Link to cat8000v-2\n ip address 10.0.12.1 255.255.255.252\n ip router isis CORE\n isis circuit-type level-2-only\n no shutdown\n"
  }
}
```
Interpretation: Gi0/1 running config confirms `ip router isis CORE` and
`isis circuit-type level-2-only`, interface not shutdown, description
"Link to cat8000v-2".

### Call 3
Command:
```
python3 pyats_cli.py get_interface_running_config --device cat8000v-0 --interface GigabitEthernet0/2 --fixture-dir <fixtures>
```
Returned:
```json
{
  "ok": true,
  "result": {
    "device": "cat8000v-0",
    "interface": "GigabitEthernet0/2",
    "running_config": "interface GigabitEthernet0/2\n description Link to cat8000v-3\n ip address 10.0.13.1 255.255.255.252\n ip router isis CORE\n isis circuit-type level-2-only\n no shutdown\n"
  }
}
```
Interpretation: Gi0/2 running config also confirms `ip router isis CORE`
and `isis circuit-type level-2-only`, not shutdown, description
"Link to cat8000v-3". IS-IS config is consistent/correct on both
interfaces -- no config-level problem found here.

## Step 3: Check neighbor state

### Call 4
Command:
```
python3 pyats_cli.py get_isis_neighbors --device cat8000v-0 --fixture-dir <fixtures>
```
Returned:
```json
{
  "ok": true,
  "result": {
    "device": "cat8000v-0",
    "neighbors": [
      {
        "system_id": "cat8000v-2.00",
        "interface": "GigabitEthernet0/1",
        "state": "UP",
        "hold_time": "00:00:24",
        "circuit_id": "cat8000v-0.01",
        "circuit_type": "L2"
      }
    ]
  }
}
```
Interpretation: Only one neighbor present -- on GigabitEthernet0/1, state
UP. GigabitEthernet0/2 has no neighbor entry at all. Per the playbook,
`get_isis_neighbors` only returns neighbors that are up, so this absence
is itself the signal that Gi0/2 has no adjacency, not a data gap.

## Step 4: Rule out a physical/L1-L2 problem before blaming IS-IS

Focused on GigabitEthernet0/2 since that's the interface missing a
neighbor despite having IS-IS configured.

### Call 5
Command:
```
python3 pyats_cli.py verify_interface_state_up --device cat8000v-0 --interface GigabitEthernet0/2 --fixture-dir <fixtures>
```
Returned:
```json
{
  "ok": true,
  "result": false
}
```
Interpretation: Interface is NOT physically up with line protocol up.
This points to an L1/L2 problem, not an IS-IS-layer problem.

### Call 6
Command:
```
python3 pyats_cli.py get_interface_detailed_status --device cat8000v-0 --interface GigabitEthernet0/2 --fixture-dir <fixtures>
```
Returned:
```json
{
  "ok": true,
  "result": {
    "device": "cat8000v-0",
    "interface": "GigabitEthernet0/2",
    "admin_state": "up",
    "line_protocol": "down",
    "oper_status": "down",
    "bandwidth_kbit": 1000000,
    "duplex": "unknown",
    "speed": "unknown"
  }
}
```
Interpretation: Admin state is up (not administratively shut down), but
line_protocol and oper_status are both down. Duplex/speed unknown because
the link isn't actually up. This confirms a physical link failure, not a
configuration or administrative shutdown issue.

## Step 5: Look at events for the story of what changed

### Call 7
Command:
```
python3 pyats_cli.py get_interface_events --device cat8000v-0 --interface GigabitEthernet0/2 --fixture-dir <fixtures>
```
Returned:
```json
{
  "ok": true,
  "result": {
    "device": "cat8000v-0",
    "interface": "GigabitEthernet0/2",
    "events": [
      {
        "timestamp": "2026-07-16T13:47:02Z",
        "event": "LINK_DOWN",
        "detail": "Line protocol on Interface GigabitEthernet0/2, changed state to down"
      },
      {
        "timestamp": "2026-07-16T09:12:40Z",
        "event": "LINK_UP",
        "detail": "Line protocol on Interface GigabitEthernet0/2, changed state to up"
      }
    ]
  }
}
```
Interpretation: Gi0/2 was up as of 09:12:40 UTC today and went down at
13:47:02 UTC today -- a recent link flap/failure, not a long-standing
outage.

### Call 8
Command:
```
python3 pyats_cli.py get_isis_interface_events --device cat8000v-0 --fixture-dir <fixtures>
```
Returned:
```json
{
  "ok": true,
  "result": {
    "device": "cat8000v-0",
    "events": [
      {
        "timestamp": "2026-07-16T14:02:11Z",
        "interface": "GigabitEthernet0/1",
        "event": "ADJACENCY_UP",
        "detail": "Adjacency to cat8000v-2.00 established"
      },
      {
        "timestamp": "2026-07-16T13:47:03Z",
        "interface": "GigabitEthernet0/2",
        "event": "ADJACENCY_DOWN",
        "detail": "Adjacency lost: interface line protocol down"
      },
      {
        "timestamp": "2026-07-16T13:47:02Z",
        "interface": "GigabitEthernet0/2",
        "event": "INTERFACE_DOWN",
        "detail": "Line protocol on Interface GigabitEthernet0/2, changed state to down"
      }
    ]
  }
}
```
Interpretation: This ties the story together. At 13:47:02 UTC,
GigabitEthernet0/2's line protocol went down (INTERFACE_DOWN); one second
later at 13:47:03 UTC, the IS-IS adjacency on that interface was
explicitly torn down with detail "Adjacency lost: interface line protocol
down" -- an IS-IS-reported event directly attributing the adjacency loss
to the physical link failure, not a protocol/config issue. Separately,
GigabitEthernet0/1's adjacency to cat8000v-2.00 came up cleanly at
14:02:11 UTC and remains healthy (consistent with Call 4's neighbor
table).

## Step 6: Interface naming

Not needed -- no shorthand interface names were used or required; device
returned full names (GigabitEthernet0/1, GigabitEthernet0/2) directly.

## Step 7: Answering

Synthesized findings into a concise answer for the network engineer (see
answer.md), grounded only in the tool output above: IS-IS config is
correct and consistent on both interfaces; the only broken adjacency
(GigabitEthernet0/2, peer described as "Link to cat8000v-3") is caused by
a physical/line-protocol-down event at 13:47:02 UTC today, not an IS-IS
misconfiguration. GigabitEthernet0/1's adjacency to cat8000v-2.00 is up
and unaffected. Recommended pointing investigation at the physical layer
(cabling/transceiver/far-end device cat8000v-3) rather than IS-IS
configuration. No configuration changes were made or suggested beyond
that, consistent with the read-only, diagnosis-only scope of this skill.
