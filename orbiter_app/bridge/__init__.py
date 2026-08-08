"""OBP client - the app side of the connection to Orbiter Bridge.

`docs/obp.md` is the single source of truth for the protocol. Never change a
message shape here without updating that document and the Bridge handlers in
the same commit.

The transport is not decided yet: WebSocket is the first choice, with plain
TCP + JSON Lines as the fallback if Blender's bundled Python has no WebSocket
support (Phase 0 item V9).
"""
