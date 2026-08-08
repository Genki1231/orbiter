"""Blender-independent core logic: the rename engine and its supporting parts.

CRITICAL: no module under this package may import `bpy`.

Keeping this layer free of Blender is what makes two things possible:
  1. Unit tests run without launching Blender.
  2. The Before/After preview is computed instantly, with no round trip to the
     Bridge, even for several hundred rows.

Planned modules (see docs and spec v0.3 section 10):
  rename_engine.py - applies the rule pipeline to a set of names
  collision.py     - two-phase rename planner that avoids name clashes
  config.py        - per-OS configuration directory resolution
"""
