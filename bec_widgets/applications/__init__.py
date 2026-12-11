import bec_widgets.widgets.containers.qt_ads as QtAds

# Default QtAds configuration
QtAds.CDockManager.setConfigFlag(QtAds.CDockManager.eConfigFlag.FocusHighlighting, True)
QtAds.CDockManager.setConfigFlag(
    QtAds.CDockManager.eConfigFlag.RetainTabSizeWhenCloseButtonHidden, True
)
# The tabs menu arrow only shows when the tabs of an area overflow
QtAds.CDockManager.setConfigFlag(
    QtAds.CDockManager.eConfigFlag.DockAreaDynamicTabsMenuButtonVisibility, True
)
# Dragging a dock shows its content and follows the target area instead of a fixed frame
QtAds.CDockManager.setConfigFlag(QtAds.CDockManager.eConfigFlag.DragPreviewIsDynamic, True)
QtAds.CDockManager.setConfigFlag(QtAds.CDockManager.eConfigFlag.DragPreviewShowsContentPixmap, True)
# Splitters resize the docks live while dragging, not after release
QtAds.CDockManager.setConfigFlag(QtAds.CDockManager.eConfigFlag.OpaqueSplitterResize, True)
