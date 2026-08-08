"""Individual rename rules, applied in order as a pipeline.

Pipeline order (spec v0.3 section 7.1):

    original name -> strip -> replace -> prefix/suffix -> numbering -> final name

Each rule can be enabled, disabled and reordered by the user.

Regular-expression matching must be OPT-IN, never the default. Blender names
routinely contain dots (`Cube.001`), and in a regular expression `.` matches
any character, so a search for `Cube.001` would also match `CubeX001`.
"""
