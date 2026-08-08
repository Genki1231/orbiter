"""Orbiter - a standalone companion app for Blender.

This package holds everything that runs OUTSIDE Blender: the user interface,
the rename engine and the OBP client. It must never import `bpy`. The only
contact with Blender happens over the Orbiter Bridge Protocol, which is
defined in `docs/obp.md`.
"""

# Kept in sync with orbiter_bridge/blender_manifest.toml by hand for now.
# Spec v0.3 Q9 (how to align the app and bridge versions) is still open.
__version__ = "0.1.0"
