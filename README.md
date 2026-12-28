# handoff-latency

Find how long a task waits between teams and compare alternative schedules. Install with **npx skills add pulsarier/handoff-latency --skill handoff-latency** or extract the release into your agent's skills directory.

Ask your agent to compare baseline.json and earlier.json, identify who waits and explain the difference between an earlier finish and a shorter workflow.

## Run locally

Use Python 3.11+ with IANA timezone data. If your system lacks timezone data, run python -m pip install tzdata first.

    python scripts/simulate.py examples/baseline.json
    python scripts/simulate.py examples/earlier.json
    python -m unittest -v

## A Friday handoff

New York prepares a document for one hour. London reviews it for 30 minutes. Kolkata publishes it in 30 minutes. All three fictional teams work weekdays from 09:00 to 17:00 local time.

| Sample | Start in New York | Time waiting between teams | Finish in UTC |
| --- | --- | --- | --- |
| [Baseline](examples/baseline.json) | Friday Jan 9, 2026 at 11:00 | 64 hours | Monday Jan 12 at 10:00 |
| [Earlier](examples/earlier.json) | Friday Jan 9 at 10:00 | 59 hours | Monday Jan 12 at 04:00 |
| [London holiday](examples/holiday.json) | Friday Jan 9 at 11:00 | 88 hours | Tuesday Jan 13 at 10:00 |

The original document reaches London at Friday closing. Moving preparation one hour earlier lets London finish at 16:30 on Friday. Kolkata has already closed and resumes Monday morning. The workflow takes five fewer hours and finishes six hours earlier because it also starts an hour earlier.

The [spring](examples/spring.json) and [fall](examples/fall.json) examples model a Sunday shift in New York. Two elapsed hours starting at 01:00 finish at 04:00 during the spring transition and 02:00 during the fall transition.

## Model your workflow

Use a JSON object with start as an ISO timestamp with explicit offset and whole minutes. Supply a nonempty steps array in dependency order. Each step needs a name, IANA zone, positive integer minutes of active work and local open and close times in HH:MM. Optional days uses Monday 1 through Sunday 7 and defaults to weekdays. Optional holidays lists local YYYY-MM-DD dates.

The runner advances one UTC minute at a time and checks the owner's local calendar. Opening is inclusive and closing exclusive. Repeated clock minutes count twice and skipped minutes never occur. Output timestamps carry offsets. Wait measures delay before a step starts. Paused counts time outside working hours after work starts. All durations are minutes. Compare finish_utc across runs to measure delivery changes.

The model assumes sequential tasks, immediate handoff, resumable work and one daytime interval per step. Split overnight schedules manually. The horizon is 366 days. Review availability, parallel tasks and competing work separately. Inputs and outputs stay local.

MIT license
