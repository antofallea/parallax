import argparse
import json
from pathlib import Path

from rift import LimitExceeded, Snapshot, loads

from . import plan, read_probes


def main():
    parser = argparse.ArgumentParser(description="Compute a minimax observation policy")
    parser.add_argument("case", type=Path)
    parser.add_argument("question")
    parser.add_argument("--budget", type=int)
    args = parser.parse_args()
    try:
        data = loads(args.case.read_text("utf-8"))
        if not isinstance(data, dict) or not isinstance(data.get("questions"), dict):
            raise ValueError("expected an object with named questions")
        state = Snapshot.create(data["atoms"], data["rules"])
        decision = plan(state, data["questions"][args.question],
                        read_probes(data["probes"]), budget=args.budget)
        print(json.dumps(decision.report(tree=True), indent=2, ensure_ascii=False))
    except (ValueError, KeyError, LimitExceeded, OSError, RecursionError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
