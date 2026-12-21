# PARALLAX

<p align="left">
  <a href="https://github.com/antofallea/parallax/actions/workflows/checks.yml">
    <img src="https://img.shields.io/github/actions/workflow/status/antofallea/parallax/checks.yml?style=for-the-badge&label=CI&logo=githubactions" alt="CI" />
  </a>
  <img src="https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.11+" />
  <img src="https://img.shields.io/badge/Planner-Adaptive_Minimax-f59e0b?style=for-the-badge" alt="Adaptive Minimax Planner" />
  <a href="https://github.com/antofallea/rift">
    <img src="https://img.shields.io/badge/Built_On-RIFT_Worlds-7c3aed?style=for-the-badge" alt="Built on RIFT" />
  </a>
  <a href="https://github.com/antofallea/abyss">
    <img src="https://img.shields.io/badge/Ecosystem-ABYSS_Stack-0ea5e9?style=for-the-badge" alt="ABYSS Stack" />
  </a>
</p>

**Which observation is worth buying next?**

Compute a contingent plan for a Boolean question over RIFT worlds. Costs are
positive integers in caller-defined units. Outcomes are assumed exact and
repeatable. The planner guarantees its budget across every feasible path.

## Try it

With a sibling checkout named `rift`, on Python 3.11+:

```sh
export PYTHONPATH=../rift
python3 -m parallax examples/echo.json archive --budget 3
python3 -m unittest discover -v
python3 -m benchmarks.compare
```

Alternatively run `python3 -m pip install ../rift .` for the `parallax` CLI.

[Echo](examples/echo.json) has two potential senders. Identify the sender
for one credit, then check only that recorder for two. The cheapest fixed
set costs five credits. The [measured comparison](benchmarks/echo.json)
uses simulated costs and exhausts all 32 fixed subsets.

## API

```python
from rift import Snapshot
from parallax import Probe, plan

s = Snapshot.create(["a", "b"], {"exclusive": {"one": ["a", "b"]}})
result = plan(s, "a", [Probe("scan b", "b", 1)], budget=1)
assert result.yes.status == "false"
assert result.no.status == "true"
print(result.report(tree=True))
```

A JSON case extends RIFT's atoms, rules and questions with a `probes` object.
Each named probe has a RIFT `expr`, integer `cost` and optional text `prompt`.

| Result | Meaning |
|---|---|
| true / false | No more measurements needed |
| ask | Take the named probe, then follow yes or no |
| conflict | No consistent world |
| over_budget | The minimum guaranteed price exceeds the limit |
| unobservable | Opposing witnesses agree on all available measurements |

## Recurrence and limits

For a resolved nonempty world set S the cost V(S) is zero. Otherwise minimize
`cost(p) + max(V(S ∩ p), V(S ∩ ¬p))` across probes with two nonempty outcomes.
Every recursion descends to a strict subset and previously asked probes become
constant. A cached RIFT handle therefore suffices as the state. Equal worst
costs favor smaller immediate cost and then lexicographic name. With no
informative test, any opposing pair certifies impossibility.

Worst-case search is exponential. The default limit is 12,000 distinct states
and a maximum of 12 probes. Exceeding a limit raises `LimitExceeded`.
Noisy tests, changing prices and probabilistic objectives require a different
model. Tests compare all 256 truth tables on three bits to explicit search and
replay all eight assignments for each.
