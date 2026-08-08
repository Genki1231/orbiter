"""Data structures shared by the UI, the rename engine and the OBP client.

Datablocks are identified by an opaque handle (`<TYPE>:<uid>[:<index>]`), never
by name. A rename tool changes names by definition, so a name-keyed identifier
loses track of its target partway through a batch.

Name uniqueness is not global: Object and Material names are unique per file,
while Bone and Shape Key names are unique only within their owner. Collision
detection must therefore be performed per scope.
"""
