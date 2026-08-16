IS-IS Check on cat8000v-0

Short answer: IS-IS itself is not misconfigured. One of the two IS-IS-enabled
interfaces has lost its adjacency, but the root cause is a physical/line-protocol
problem on that link, not an IS-IS issue.

Details

cat8000v-0 has IS-IS enabled on two interfaces (both level-2):
- GigabitEthernet0/1
- GigabitEthernet0/2

GigabitEthernet0/1 - healthy
- Interface: up/up
- IS-IS neighbor: cat8000v-2 (system ID cat8000v-2.00), state UP, hold time 00:00:24
- Most recent event: ADJACENCY_UP to cat8000v-2.00 at 2026-07-16 14:02:11Z
This side is working correctly.

GigabitEthernet0/2 - adjacency down
- Interface: admin up ("no shutdown"), but line protocol is DOWN and operational
  status is DOWN (verify_interface_state_up returns false).
- IS-IS config is present and correct: "ip router isis CORE" and
  "isis circuit-type level-2-only" are configured on the interface, so this is
  not a missing-configuration problem.
- No IS-IS neighbor is currently listed for this interface (expected, since a
  neighbor was previously present here for the link to cat8000v-3).
- Event history explains the timeline:
  - 09:12:40Z - line protocol came up
  - 13:47:02Z - line protocol went DOWN (INTERFACE_DOWN)
  - 13:47:03Z - IS-IS ADJACENCY_DOWN, detail: "Adjacency lost: interface line
    protocol down"

Conclusion

The IS-IS process/configuration on cat8000v-0 is fine. What's actually
happening is that the link on GigabitEthernet0/2 (to cat8000v-3) dropped line
protocol at 13:47:02Z today, which took the IS-IS adjacency down as a direct
consequence a second later. This is a Layer 1/Layer 2 problem (cabling,
transceiver, or the neighboring device's interface on cat8000v-3), not an
IS-IS bug or misconfiguration.

Recommended next step: check the physical link and the corresponding
interface on cat8000v-3 (and/or GigabitEthernet0/2 on cat8000v-0 itself) for
errors, since the IS-IS layer has nothing wrong to fix here - it is correctly
reporting the adjacency down because the underlying link is down.
