"""User interface layer.

The UI stack is not decided yet (spec v0.3 Q5: PySide6 versus a browser-based
UI), so this package is expected to change shape.

Dependencies point one way only: `ui` may import `core`, but `core` must never
import `ui`. That is what keeps the rename engine testable without a UI
toolkit installed.
"""
