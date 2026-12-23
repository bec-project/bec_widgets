"""
Where every tool of the tool panel is and what is open, without any widgets. The panel draws this
state; it is saved per user.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field, fields

MIN_WIDTH = 380
DEFAULT_WIDTH = 460


@dataclass
class PanelState:
    """
    The layout of the tool panel: tools are pinned one under the other or wait as tabs in the
    drawer, which shows one of them or is folded to its strip of tabs.

    Args:
        is_open(bool): Whether the panel is shown.
        pinned(list[str]): The pinned tools, from top to bottom.
        tabs(list[str]): The tools in the drawer, from left to right.
        removed(list[str]): The tools taken out of the panel.
        active(str | None): The tool of the drawer that is open or was open last.
        drawer_open(bool): Whether the drawer is unfolded.
        folded(list[str]): The pinned tools that only show their header.
        width(int): Width of the panel in pixels.
        weights(dict[str, float]): Share of the height of each pinned tool.
        drawer_weight(float): Height of the drawer relative to one unfolded pinned tool, so that
            it gives way when more tools are pinned.
    """

    is_open: bool = True
    pinned: list[str] = field(default_factory=list)
    tabs: list[str] = field(default_factory=list)
    removed: list[str] = field(default_factory=list)
    active: str | None = None
    drawer_open: bool = False
    folded: list[str] = field(default_factory=list)
    width: int = DEFAULT_WIDTH
    weights: dict[str, float] = field(default_factory=dict)
    drawer_weight: float = 1.2

    ################################################################################
    # Questions
    ################################################################################

    def on_screen(self, tool: str) -> bool:
        """Whether the full widget of a tool can be seen."""
        if not self.is_open:
            return False
        if tool in self.pinned:
            return tool not in self.folded
        return self.drawer_open and tool == self.active

    @property
    def open_pins(self) -> int:
        """How many pinned tools are unfolded."""
        return sum(tool not in self.folded for tool in self.pinned)

    ################################################################################
    # Changes
    ################################################################################

    def click(self, tool: str) -> None:
        """
        A click on the pill of a tool: show it, or fold the drawer if the tool is open there. A
        pinned tool stays; a tool that is not in the panel comes back into the drawer.
        """
        was_open, self.is_open = self.is_open, True
        if tool in self.pinned:
            self._unfold(tool)
        elif tool in self.tabs and was_open:
            self.toggle_tab(tool)
        else:
            self.open_tab(tool)

    def open_tab(self, tool: str) -> None:
        """Unfold the drawer on a tool; adds it to the drawer if it is not in the panel."""
        self._take_out(tool)
        if tool not in self.tabs:
            self.tabs.append(tool)
        self.active = tool
        self.drawer_open = True

    def toggle_tab(self, tool: str) -> None:
        """A click on a tab: open its tool, or fold the drawer if it is the open one."""
        if self.drawer_open and self.active == tool:
            self.drawer_open = False
        else:
            self.active = tool
            self.drawer_open = True

    def pin(self, tool: str) -> None:
        """Move a tool from the drawer below the pinned ones and fold the drawer."""
        if tool in self.pinned:
            return
        self._take_out(tool, tabs=True)
        self.pinned.append(tool)
        self.drawer_open = False

    def unpin(self, tool: str) -> None:
        """Move a pinned tool into the drawer, and show it there."""
        if tool in self.pinned:
            self.open_tab(tool)

    def remove(self, tool: str) -> None:
        """Take a tool out of the panel; its pill or the menu brings it back."""
        self._take_out(tool, tabs=True)
        self.removed.append(tool)

    def toggle_fold(self, tool: str) -> None:
        """Fold a pinned tool to its header, or unfold it."""
        if tool in self.folded:
            self._unfold(tool)
        elif tool in self.pinned:
            self.folded.append(tool)

    def move(self, tool: str, index: int) -> bool:
        """Move a tool among the pinned ones or the tabs; False if nothing changed."""
        for tools in (self.pinned, self.tabs):
            if tool in tools:
                index = max(0, min(index, len(tools) - 1))
                if tools.index(tool) == index:
                    return False
                tools.remove(tool)
                tools.insert(index, tool)
                return True
        return False

    def _unfold(self, tool: str) -> None:
        if tool in self.folded:
            self.folded.remove(tool)

    def _take_out(self, tool: str, tabs: bool = False) -> None:
        """Remove a tool from where it is; a tab keeps its place unless ``tabs`` is set."""
        for tools in (self.pinned, self.folded, self.removed):
            if tool in tools:
                tools.remove(tool)
        if tabs and tool in self.tabs:
            self.tabs.remove(tool)
            if self.active == tool:
                self.active = self.tabs[0] if self.tabs else None
                self.drawer_open = False

    ################################################################################
    # Default, saving and loading
    ################################################################################

    @classmethod
    def default(cls, tools: list[str], pinned: list[str]) -> "PanelState":
        """The layout of a new user: some tools pinned, the others in the folded drawer."""
        tabs = [tool for tool in tools if tool not in pinned]
        return cls(pinned=list(pinned), tabs=tabs, active=tabs[0] if tabs else None)

    def to_json(self) -> str:
        """The state as text for the settings file."""
        return json.dumps(asdict(self))

    @classmethod
    def from_json(cls, text: str, tools: list[str], pinned: list[str]) -> "PanelState":
        """
        Read a saved state. Tools that no longer exist are dropped and new ones wait in the
        drawer; anything unreadable gives the default.

        Args:
            text(str): What to_json() returned.
            tools(list[str]): The tools there are now.
            pinned(list[str]): The tools pinned by default.
        """
        default = cls.default(tools, pinned)
        try:
            data = json.loads(text)
            if "pinned" not in data:
                return default
            state = cls(**{f.name: data[f.name] for f in fields(cls) if f.name in data})
            left = list(tools)
            for name in ("pinned", "tabs", "removed"):
                kept = []
                for tool in getattr(state, name):
                    if tool in left:
                        left.remove(tool)
                        kept.append(tool)
                setattr(state, name, kept)
            state.tabs += left
            state.folded = [tool for tool in state.folded if tool in state.pinned]
            if state.active not in state.tabs:
                state.active = state.tabs[0] if state.tabs else None
            state.drawer_open = bool(state.drawer_open and state.tabs)
            state.is_open = bool(state.is_open)
            state.width = max(MIN_WIDTH, int(state.width))
            state.weights = {str(k): max(0.05, float(v)) for k, v in state.weights.items()}
            state.drawer_weight = max(0.05, float(state.drawer_weight))
        except (AttributeError, TypeError, ValueError):
            return default
        return state
