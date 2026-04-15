from __future__ import annotations

import argparse

from scheduler.env import load_env
from scheduler.flows import topic_run


def main() -> None:
    load_env()
    parser = argparse.ArgumentParser(description="Run one topic research cycle.")
    parser.add_argument("--topic", required=True, help="Topic tag (e.g. macro, ml, fintech)")
    parser.add_argument("--limit", type=int, default=20)
    args = parser.parse_args()
    topic_run(topic=args.topic, limit=args.limit)


if __name__ == "__main__":
    main()
