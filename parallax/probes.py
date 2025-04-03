from dataclasses import dataclass


@dataclass(frozen=True)
class Probe:
    """A reliable yes/no measurement at a fixed integer price."""

    name: str
    expr: object
    cost: int
    prompt: str = ""

    def __post_init__(self):
        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("expected a nonempty probe name")
        if type(self.cost) is not int or self.cost < 1:
            raise ValueError(f"{self.name}: expected a positive integer cost")
        if not isinstance(self.prompt, str):
            raise ValueError(f"{self.name}: expected a text prompt")


def read_probes(data: dict) -> tuple[Probe, ...]:
    if not isinstance(data, dict):
        raise ValueError("expected a probes object")
    result = []
    for name, spec in data.items():
        if (not isinstance(spec, dict) or not {"expr", "cost"} <= spec.keys()
                or spec.keys() - {"expr", "cost", "prompt"}):
            raise ValueError(f"{name}: expected expr, cost and optionally prompt")
        result.append(Probe(name, spec["expr"], spec["cost"], spec.get("prompt", "")))
    return tuple(result)
