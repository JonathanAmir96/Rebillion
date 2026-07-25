extends Node

## Pure signal declarations, zero logic. Owned by `docs/30_engineering/CODING_PASS_BRIEF.md` §4.1.
##
## Hard rules from §4.1, restated nowhere else because this file *is* where they bite:
##   - No state, no helper methods, no conditional emitting. If it needs an `if`, it belongs in a
##     system, not here.
##   - Payloads pass **ids and numbers, never node references**, so the same signal is emittable
##     server-side later (`10_systems/PERSISTENCE.md` boundary).
##
## **Deliberately empty at M0.** §4.1 says to start with the signals the slice actually needs and
## add only on demand — "a speculative signal is dead flexibility" (ENGINEERING_STANDARDS
## directive 1). M0 is the project skeleton and the data pipeline: nothing emits and nothing
## listens. §4.1's minimum set for M1–M6 is a menu for the milestone that first emits each
## signal, not a list to pre-declare here. Add a signal in the commit that emits it.


## A map transition completed. `SceneManager.change_map` is the only emitter.
##
## Ids only — a `Node2D` payload would be unemittable server-side and would outlive the map that
## sent it. Emitted after the arriving scene is current, never during teardown of the outgoing
## one, so a listener that reacts by touching the tree cannot touch a half-torn-down one.
signal map_changed(map_id: StringName, spawn_id: StringName)
