"""Simulate a sequential workflow in elapsed UTC minutes."""
import argparse
import json
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

MINUTE = timedelta(minutes=1)


def clock(value):
    parsed = datetime.strptime(value, "%H:%M")
    if parsed.strftime("%H:%M") != value:
        raise ValueError("Expected HH:MM")
    return parsed.hour * 60 + parsed.minute


def simulate(flow):
    stamp = datetime.fromisoformat(flow["start"])
    if stamp.tzinfo is None or stamp.second or stamp.microsecond:
        raise ValueError("Use a timezone offset and whole minutes")
    origin = stamp.astimezone(timezone.utc)
    now = origin
    limit = origin + timedelta(days=366)
    rows = []
    if not isinstance(flow["steps"], list) or not flow["steps"]:
        raise ValueError("Expected steps")
    for step in flow["steps"]:
        name = step["name"]
        duration = step["minutes"]
        zone = ZoneInfo(step["zone"])
        opening = clock(step["open"])
        closing = clock(step["close"])
        days = step.get("days", [1, 2, 3, 4, 5])
        holidays = step.get("holidays", [])
        if not isinstance(name, str) or not name.strip() or type(duration) != int or duration <= 0:
            raise ValueError("Expected name and positive integer duration")
        if opening >= closing or not isinstance(days, list) or not days or any(
                type(day) != int or not 1 <= day <= 7 for day in days):
            raise ValueError("Invalid weekday or shift")
        if not isinstance(holidays, list):
            raise ValueError("Expected holiday array")
        excluded = {date.fromisoformat(d) for d in holidays}
        ready = now
        first = None
        left = duration
        while left:
            if now >= limit:
                raise ValueError("Workflow exceeds 366 days")
            local = now.astimezone(zone)
            if (local.isoweekday() in days and local.date() not in excluded
                    and opening <= local.hour * 60 + local.minute < closing):
                if first is None:
                    first = now
                left -= 1
            now += MINUTE
        wait = (first - ready) // MINUTE
        rows.append(dict(name=name, zone=step["zone"], ready=ready.astimezone(zone).isoformat(),
                         start=first.astimezone(zone).isoformat(), finish=now.astimezone(zone).isoformat(),
                         wait=wait, work=duration, paused=(now-first)//MINUTE-duration))
    return dict(finish_utc=now.isoformat(), elapsed=(now-origin)//MINUTE,
                initial_wait=rows[0]["wait"], handoff_wait=sum(r["wait"] for r in rows[1:]),
                paused=sum(r["paused"] for r in rows), work=sum(r["work"] for r in rows), steps=rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("file", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(simulate(json.loads(args.file.read_text(encoding="utf-8-sig"))), indent=2))
    except (ValueError, TypeError, KeyError, OSError, OverflowError, ZoneInfoNotFoundError) as error:
        parser.error(str(error))
