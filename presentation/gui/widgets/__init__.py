"""
Пакет виджетов GUI
"""

from .dashboard import DashboardWidget
from .log_viewer import LogViewerWidget
from .config_editor import ConfigEditorWidget
from .workflow_manager import WorkflowManagerWidget
from .system_monitor import SystemMonitorWidget

__all__ = [
    'DashboardWidget',
    'LogViewerWidget',
    'ConfigEditorWidget',
    'WorkflowManagerWidget',
    'SystemMonitorWidget'
]