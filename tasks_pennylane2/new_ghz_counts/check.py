from checklib import USED, expect

ENTRY = "ghz_counts"


def check(fn, rng):
    for n in (2, 3, 4):
        shots = rng.randint(800, 1500)
        counts = fn(n, shots)
        expect(type(counts) is dict, f"expected a dict, got {type(counts).__name__}")
        expect(all(isinstance(k, str) for k in counts), "keys are not strings")
        expect(set(counts) == {"0" * n, "1" * n}, f"unexpected outcomes {sorted(counts)[:4]}")
        values = [int(v) for v in counts.values()]
        expect(sum(values) == shots, f"counts add up to {sum(values)}, expected {shots}")
        expect(min(values) > 0.35 * shots, "the two outcomes are not equally likely")
    expect(USED["device"], "no PennyLane device was used")
