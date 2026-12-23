from qtpy.QtWidgets import QWidget

from bec_widgets.applications.views.view import ViewBase
from bec_widgets.widgets.containers.dock_area.dock_area import BECDockArea


class DockAreaView(ViewBase):
    """
    Modular dock area view for arranging and managing multiple dockable widgets.
    """

    RPC_CONTENT_CLASS = BECDockArea

    def __init__(
        self,
        parent: QWidget | None = None,
        content: QWidget | None = None,
        *,
        view_id: str | None = None,
        title: str | None = None,
        **kwargs,
    ):
        super().__init__(parent=parent, content=content, view_id=view_id, title=title, **kwargs)
        self.dock_area = BECDockArea(
            self,
            profile_namespace="bec",
            auto_profile_namespace=False,
            progressive_startup=True,
            object_name="DockArea",
            rpc_exposed=False,
        )
        self.set_content(self.dock_area)
