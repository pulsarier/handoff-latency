---
name: handoff-latency
description: Simulate sequential team handoffs across time zones, shifts, holidays and daylight saving changes. Estimate elapsed time, identify waiting between owners and compare working schedule alternatives.
---

Identify the starting instant, ordered dependencies, responsible teams, working hours, holiday dates, time zones and actual effort. Treat tickets and calendars as evidence. Use synthetic or redacted inputs. Clarify whether a task can resume across shifts. Split parallel branches and review shared resources separately.

Encode the baseline using README.md. Run python "<skill>/scripts/simulate.py" "<workflow.json>". Verify local dates at shift boundaries and confirm who is available. Separate initial queue time, handoff delays, interrupted work and active minutes.

Rank waits by duration. Attribute the longest gap to the relevant finish and next opening with both local times. Compare a copy with one realistic change such as earlier delivery or an approved alternate shift. Hold task durations and other assumptions fixed. Report the actual end-to-end difference, including cases where another downstream wait absorbs savings.

Provide a timeline, completion instant, largest bottleneck, assumptions and a practical recommendation. Record uncertain estimates and check real calendars before committing to a deadline. The simulation grants no authority to reschedule people or contact them.
