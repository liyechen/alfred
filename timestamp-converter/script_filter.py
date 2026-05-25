#!/usr/bin/env python3
import json
import re
import sys
from datetime import datetime, timedelta, timezone


GMT = timezone(timedelta(0), "GMT")
GMT8 = timezone(timedelta(hours=8), "GMT+8")


def alfred_json(items):
    print(json.dumps({"items": items}, ensure_ascii=False))


def normalize_query(argv):
    query = " ".join(arg.strip() for arg in argv[1:] if arg.strip()).strip()
    if query.lower().startswith("ts "):
        query = query[3:].strip()
    return query


def parse_timestamp(query):
    if not re.fullmatch(r"[+-]?\d+(?:\.\d+)?", query):
        raise ValueError("请输入 Unix timestamp，例如 1779690569")

    value = float(query)
    abs_value = abs(value)

    # Treat common millisecond timestamps as milliseconds.
    if abs_value >= 10_000_000_000:
        value = value / 1000

    return value


def format_time(dt):
    return dt.strftime("%Y-%m-%d %H:%M:%S %Z")


def build_items(timestamp):
    epoch = datetime(1970, 1, 1, tzinfo=GMT)
    utc_dt = epoch + timedelta(seconds=timestamp)
    gmt8 = format_time(utc_dt.astimezone(GMT8))
    gmt = format_time(utc_dt)

    return [
        {
            "title": f"GMT+8: {gmt8}",
            "subtitle": "按 Enter 复制 GMT+8 时间字符串",
            "arg": gmt8,
            "valid": True,
            "text": {"copy": gmt8, "largetype": gmt8},
        },
        {
            "title": f"GMT: {gmt}",
            "subtitle": "按 Enter 复制 GMT 时间字符串",
            "arg": gmt,
            "valid": True,
            "text": {"copy": gmt, "largetype": gmt},
        },
    ]


def main():
    query = normalize_query(sys.argv)

    if not query:
        alfred_json(
            [
                {
                    "title": "输入 Unix timestamp",
                    "subtitle": "例如：ts 1779690569",
                    "valid": False,
                }
            ]
        )
        return

    try:
        timestamp = parse_timestamp(query)
        items = build_items(timestamp)
    except (OverflowError, ValueError) as error:
        items = [
            {
                "title": "无法转换时间戳",
                "subtitle": str(error),
                "valid": False,
            }
        ]

    alfred_json(items)


if __name__ == "__main__":
    main()
