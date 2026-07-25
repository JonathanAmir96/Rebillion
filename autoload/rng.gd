extends Node

## The one seeded RNG service. Algorithm, int->float construction, stream split and run-seed rule
## are all fixed by `docs/30_engineering/ENGINEERING_STANDARDS.md`'s **Seeded RNG (ES-007)**
## section; this file implements that pseudocode line for line and adds nothing.
##
## Why it is not `RandomNumberGenerator`: the Elixir server re-implements this and the two must
## reproduce the same stream **bit for bit** (`70_integrations/GAMEPLAY_SIMULATION.md` §3). An
## inherited generator cannot be pinned that way. Every arithmetic result masks to 32 bits and
## every `>>` is a logical shift on a value already inside `[0, 2^32)`.
##
## The service exposes **only** `next()`, `next53()` and `uniform(a, b)`. There is deliberately no
## integer-range primitive: a discrete choice compares one `next53()` against cumulative
## normalized weights, so no modulo-bias convention exists to disagree about.

const M: int = 0xFFFFFFFF

## `fnv1a32(name)` per stream, transcribed from ES-007's stream table so both ports can assert
## them before anything else — a wrong string encoding is otherwise invisible until the vectors
## disagree. `_ready()` recomputes each one and asserts the match.
const STREAMS: Dictionary = {
	&"hit": 0x02D2B8AA,
	&"crit": 0x9654058D,
	&"variance": 0x0DD0B0BE,
	&"drop": 0xA9A58D8C,
	&"spawn": 0x3A224D98,
	&"enhancement": 0xD5E0CA91,
}

## One `u32` per run. Never sent to the client by a server: a client that could seed a roll could
## pre-empt it. In the solo build this side owns the run's authority
## (`10_systems/PERSISTENCE.md` §5), so it draws its own.
var run_seed: int = 0

var _states: Dictionary = {}


func _ready() -> void:
	for name: StringName in STREAMS:
		assert(fnv1a32(String(name)) == STREAMS[name],
			"Rng: fnv1a32(%s) disagrees with ES-007's stream table" % name)
	begin_run(draw_run_seed())


## Draw a run seed from the platform CSPRNG (ES-007 "Run seed").
static func draw_run_seed() -> int:
	var bytes := Crypto.new().generate_random_bytes(4)
	return bytes.decode_u32(0)


## Start a new run: one map/instance process lifetime server-side, one map session solo. Reseeds
## every stream from `stream_seed = run_seed ^ fnv1a32(name)`.
func begin_run(seed_value: int) -> void:
	run_seed = seed_value & M
	_states.clear()
	for name: StringName in STREAMS:
		_states[name] = _seed_state(run_seed ^ STREAMS[name])


## Next raw `u32` from `stream`. States are per-(run, stream) and never interleaved.
func next(stream: StringName) -> int:
	var s: PackedInt64Array = _state_of(stream)
	var r := _mul32(_rotl32(_mul32(s[1], 5), 7), 9)
	var t := (s[1] << 9) & M
	s[2] ^= s[0]
	s[3] ^= s[1]
	s[1] ^= s[2]
	s[0] ^= s[3]
	s[2] ^= t
	s[3] = _rotl32(s[3], 11)
	_states[stream] = s
	return r


## Float in `[0, 1)` built from two draws. The two lines are named deliberately: written inline,
## the expression has no guaranteed evaluation order across languages, and swapping the draws
## yields a different, equally "correct" float (ES-007).
func next53(stream: StringName) -> float:
	var hi := next(stream) >> 5   # 27 bits — FIRST draw
	var lo := next(stream) >> 6   # 26 bits — SECOND draw
	return float(hi * 67108864 + lo) / 9007199254740992.0


## `a + (b - a) * next53()` (ES-007).
func uniform(stream: StringName, a: float, b: float) -> float:
	return a + (b - a) * next53(stream)


## ES-007 `fnv1a32(s)`. Exposed because both ports assert the stream constants against it.
static func fnv1a32(text: String) -> int:
	var h := 0x811C9DC5
	for b in text.to_ascii_buffer():
		h = _mul32(h ^ b, 0x01000193)
	return h


func _state_of(stream: StringName) -> PackedInt64Array:
	var s: Variant = _states.get(stream)
	if s == null:
		# A roller never invents a stream name at the call site (ES-007): a new one adds a row to
		# the standards' table first.
		# A roller never invents a stream name at the call site (ES-007): a new one adds a row to
		# the standards' table first.
		#
		# The `assert` is contained in `_fail` deliberately. Inline, it unwound `_state_of` and
		# returned an EMPTY PackedInt64Array, which `next()` immediately indexed at `s[1]` —
		# so dev crashed out of bounds while prod got a value. Same hazard, same fix, as
		# `Database._fail`.
		_fail("Rng: '%s' is not an ES-007 stream" % stream)
		return _seed_state(run_seed)
	return s


## Fail loud in dev, loud-and-continue in prod. See `Database._fail` for why the `assert` is
## isolated in a `void` helper rather than written at the call site.
func _fail(message: String) -> void:
	push_error(message)
	assert(false, message)


## ES-007 `seed_state(k)`.
static func _seed_state(k: int) -> PackedInt64Array:
	var s := PackedInt64Array([0, 0, 0, 0])
	var key := k & M
	for i in 4:
		key = (key + 0x9E3779B9) & M
		s[i] = _mix32(key)
	if s[0] == 0 and s[1] == 0 and s[2] == 0 and s[3] == 0:
		s[0] = 1  # the all-zero state is illegal and self-perpetuating
	return s


## ES-007 `mix32(x)`.
static func _mix32(x: int) -> int:
	x ^= x >> 16
	x = _mul32(x, 0x7FEB352D)
	x ^= x >> 15
	x = _mul32(x, 0x846CA68B)
	x ^= x >> 16
	return x


## ES-007 `rotl32(x, k)`.
static func _rotl32(x: int, k: int) -> int:
	return ((x << k) | (x >> (32 - k))) & M


## 32-bit multiply, split into 16-bit halves. A direct `(a * b) & M` overflows GDScript's signed
## 64-bit int for operands near 2^32 — silently, and only for some inputs, which is exactly the
## asymmetry a bit-exactness bug hides in.
static func _mul32(a: int, b: int) -> int:
	var lo := (a & 0xFFFF) * b
	var hi := ((a >> 16) * b) & 0xFFFF
	return (lo + (hi << 16)) & M
