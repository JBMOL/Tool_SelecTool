"""SelecTool for Autodesk Maya."""

from .ui import SelectionManager


def show():
    """Open the selection manager."""
    return SelectionManager()
