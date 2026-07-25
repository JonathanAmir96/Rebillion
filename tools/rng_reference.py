#!/usr/bin/env python3
"""Reference implementation of the seeded RNG, transcribed from ES-007.

`docs/30_engineering/ENGINEERING_STANDARDS.md`'s **Seeded RNG (ES-007)** section is the
authority; this file restates no rule, it transcribes the pseudocode. It exists for one reason:
the GDScript client and the Elixir server must reproduce the same stream bit for bit
(`docs/30_engineering/CODING_PASS_BRIEF.md` §0.1), and a single implementation cannot prove that
about itself. Python has arbitrary-precision integers, so this side needs none of the 32-bit
overflow care the ported sides do — which is what makes it a useful independent check.

`--vectors` prints the fixed-seed expectations pinned in `tests/test_rng.gd`. Regenerate them
only when ES-007 itself changes, and only through that file's amendment channel (Law 5).
"""

from __future__ import annotations

import json
import sys

M = 0xFFFFFFFF


def mix32(x: int) -> int:
    x ^= x >> 16
    x = (x * 0x7FEB352D) & M
    x ^= x >> 15
    x = (x * 0x846CA68B) & M
    x ^= x >> 16
    return x


def rotl32(x: int, k: int) -> int:
    return ((x << k) | (x >> (32 - k))) & M


def fnv1a32(s: str) -> int:
    h = 0x811C9DC5
    for b in s.encode("ascii"):
        h = ((h ^ b) * 0x01000193) & M
    return h


# ES-007's stream table. Both ports assert these before anything else.
STREAMS = {
    "hit": 0x02D2B8AA,
    "crit": 0x9654058D,
    "variance": 0x0DD0B0BE,
    "drop": 0xA9A58D8C,
    "spawn": 0x3A224D98,
    "enhancement": 0xD5E0CA91,
}


def seed_state(k: int) -> list[int]:
    s = [0, 0, 0, 0]
    k &= M
    for i in range(4):
        k = (k + 0x9E3779B9) & M
        s[i] = mix32(k)
    if s == [0, 0, 0, 0]:
        s[0] = 1  # the all-zero state is illegal and self-perpetuating
    return s


class Xoshiro128SS:
    def __init__(self, stream_seed: int) -> None:
        self.s = seed_state(stream_seed)

    def next(self) -> int:
        s = self.s
        r = (rotl32((s[1] * 5) & M, 7) * 9) & M
        t = (s[1] << 9) & M
        s[2] ^= s[0]
        s[3] ^= s[1]
        s[1] ^= s[2]
        s[0] ^= s[3]
        s[2] ^= t
        s[3] = rotl32(s[3], 11)
        return r

    def next53_numerator(self) -> int:
        """The exact 53-bit integer `next53()` divides. This, not the decimal float, is what the
        vectors pin: a base-10 float is a lossy transport between languages (Godot's decimal
        parse lands one ULP off strtod on some values), and ES-007's parity claim is about the
        integer stream. Every port divides the same numerator by the same power of two."""
        hi = self.next() >> 5   # 27 bits — FIRST draw
        lo = self.next() >> 6   # 26 bits — SECOND draw
        return hi * 67108864 + lo

    def next53(self) -> float:
        return self.next53_numerator() / 9007199254740992.0

    def uniform(self, a: float, b: float) -> float:
        return a + (b - a) * self.next53()


def stream(run_seed: int, name: str) -> Xoshiro128SS:
    """ES-007 Streams: `stream_seed = run_seed ^ fnv1a32(name)`, then `seed_state(...)`."""
    return Xoshiro128SS((run_seed & M) ^ STREAMS[name])


# Fixed seeds. 0 is the edge case worth pinning (it makes `stream_seed == fnv1a32(name)`);
# 0x1234ABCD is an ordinary one; 0xFFFFFFFF exercises the top of the u32 range.
VECTOR_SEEDS = [0, 0x1234ABCD, 0xFFFFFFFF]


def vectors() -> dict:
    """Fixed-seed expectations, one block per (run_seed, stream). Each block reads from a fresh
    generator, so a port can check any line independently of the others."""
    out: dict = {"fnv1a32": dict(STREAMS), "runs": []}
    for run_seed in VECTOR_SEEDS:
        run: dict = {"run_seed": run_seed, "streams": {}}
        for name in STREAMS:
            gen = stream(run_seed, name)
            run["streams"][name] = {
                "next4": _first_n(stream(run_seed, name), 4),
                # Exact integers only — see `next53_numerator`. A port divides these itself.
                "next53_numerator_2": [gen.next53_numerator(), gen.next53_numerator()],
            }
        out["runs"].append(run)
    return out


def _first_n(gen: Xoshiro128SS, n: int) -> list[int]:
    return [gen.next() for _ in range(n)]


def selftest() -> None:
    for name, expected in STREAMS.items():
        assert fnv1a32(name) == expected, f"fnv1a32({name}) != ES-007 table value"
    # next53() must land in [0, 1) and must consume exactly two draws, hi before lo.
    gen = stream(0, "drop")
    raw = _first_n(stream(0, "drop"), 2)
    assert gen.next53() == (raw[0] >> 5) * 67108864 / 9007199254740992.0 + (raw[1] >> 6) / 9007199254740992.0
    for run_seed in VECTOR_SEEDS:
        for name in STREAMS:
            values = _first_n(stream(run_seed, name), 64)
            assert all(0 <= v <= M for v in values), "a draw escaped [0, 2^32)"
            assert len(set(values)) > 32, "the generator is degenerate for this seed"
            u = stream(run_seed, name).next53()
            assert 0.0 <= u < 1.0, "next53 escaped [0, 1)"
    # Distinct streams of one run must not coincide.
    firsts = {n: _first_n(stream(0x1234ABCD, n), 1)[0] for n in STREAMS}
    assert len(set(firsts.values())) == len(STREAMS), "two streams produced the same first draw"
    # The all-zero guard: seed_state never returns the illegal state.
    assert seed_state(0) != [0, 0, 0, 0]
    print("tools/rng_reference.py: self-test OK")


if __name__ == "__main__":
    if "--vectors" in sys.argv:
        print(json.dumps(vectors(), indent=2))
    else:
        selftest()
