#!/usr/bin/env python3
"""Clean CLI checker for short GitHub and Discord-style usernames."""

from __future__ import annotations

import argparse
import json
import random
import string
import sys
import time
import urllib.error
import urllib.request
from dataclasses import dataclass

ALPHABET = string.ascii_lowercase + string.digits
VALID = set(ALPHABET)


@dataclass
class Result:
    name: str
    platform: str
    status: str
    detail: str


def github_check(name: str) -> Result:
    request = urllib.request.Request(
        f"https://api.github.com/users/{name}",
        headers={"Accept": "application/vnd.github+json", "User-Agent": "nickcheck/1.0"},
    )
    try:
        with urllib.request.urlopen(request, timeout=8) as response:
            if response.status == 200:
                return Result(name, "GitHub", "TAKEN", "profile exists")
            return Result(name, "GitHub", "UNKNOWN", f"HTTP {response.status}")
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return Result(name, "GitHub", "FREE", "profile not found")
        if error.code == 403:
            return Result(name, "GitHub", "UNKNOWN", "API rate limit reached")
        return Result(name, "GitHub", "UNKNOWN", f"HTTP {error.code}")
    except (urllib.error.URLError, TimeoutError) as error:
        return Result(name, "GitHub", "UNKNOWN", f"network error: {error.reason if hasattr(error, 'reason') else error}")


def discord_check(name: str) -> Result:
    # Discord does not expose a public endpoint for checking username availability.
    # We still validate the exact supported character/length format locally.
    return Result(name, "Discord", "UNKNOWN", "Discord does not provide a public availability API")


def valid_name(name: str) -> bool:
    return 3 <= len(name) <= 5 and all(char in VALID for char in name)


def make_names(length: int, count: int) -> list[str]:
    seen: set[str] = set()
    while len(seen) < count:
        seen.add("".join(random.choice(ALPHABET) for _ in range(length)))
    return sorted(seen)


def print_results(results: list[Result]) -> None:
    print("\n  NAME   PLATFORM   STATUS    DETAILS")
    print("  " + "─" * 58)
    colors = {"FREE": "\033[92m", "TAKEN": "\033[91m", "UNKNOWN": "\033[93m"}
    for item in results:
        status = f"{colors[item.status]}{item.status}\033[0m"
        print(f"  {item.name:<6} {item.platform:<10} {status:<18} {item.detail}")
    print()


def main() -> int:
    parser = argparse.ArgumentParser(description="Check short nicknames on GitHub and Discord")
    parser.add_argument("names", nargs="*", help="nicknames to check")
    parser.add_argument("-g", "--generate", type=int, metavar="N", help="generate N random names")
    parser.add_argument("-l", "--length", type=int, choices=range(3, 6), default=4, help="generated name length (3-5)")
    parser.add_argument("-p", "--platform", choices=("github", "discord", "both"), default="both")
    parser.add_argument("--json", action="store_true", help="print machine-readable JSON")
    args = parser.parse_args()
    names = list(args.names)
    if args.generate:
        if not 1 <= args.generate <= 500:
            parser.error("--generate must be between 1 and 500")
        names.extend(make_names(args.length, args.generate))
    if not names:
        parser.error("provide a name or use --generate N")
    invalid = [name for name in names if not valid_name(name)]
    if invalid:
        parser.error("invalid name(s): " + ", ".join(invalid) + ". Use 3-5 lowercase letters or digits.")
    results: list[Result] = []
    for name in names:
        if args.platform in ("github", "both"):
            results.append(github_check(name))
        if args.platform in ("discord", "both"):
            results.append(discord_check(name))
        time.sleep(0.08)
    if args.json:
        print(json.dumps([r.__dict__ for r in results], ensure_ascii=False, indent=2))
    else:
        print("\n  NICKCHECK  ·  GitHub / Discord\n")
        print_results(results)
    return 0


if __name__ == "__main__":
    sys.exit(main())
