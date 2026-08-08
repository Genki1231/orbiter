"""Whitelisted OBP method handlers.

Every handler runs on Blender's main thread, invoked by the dispatcher through
`bpy.app.timers`. Never call `bpy` from the receiving thread: `bpy` is not
thread safe and doing so crashes Blender.

Only the methods listed in `docs/obp.md` are exposed. A handler that executes
an arbitrary Python string must never be added - that would be a backdoor.

Handlers are executors, not decision makers. All rename logic lives in
`orbiter_app.core`; a handler only lists datablocks and applies the exact
names it was given.
"""
