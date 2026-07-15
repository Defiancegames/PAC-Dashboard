from PyQt6.QtCore import QObject, pyqtSignal
from PyQt6.QtWidgets import (
    QMainWindow,
    QTabWidget
)

from gui.source_files_tab import SourceFilesTab
from gui.rules_tab import RulesTab
from gui.run_tab import RunTab


class SettingsEvents(QObject):

    settings_changed = pyqtSignal()


class MainWindow(QMainWindow):

    def __init__(self, settings):

        super().__init__()

        self.settings = settings

        self.events = SettingsEvents()

        self.setWindowTitle(
            "PAC Dashboard Builder"
        )

        self.resize(
            1400,
            900
        )

        tabs = QTabWidget()

        self.source_tab = SourceFilesTab(
            settings,
            self.events
        )

        self.rules_tab = RulesTab(
            settings,
            self.events
        )

        self.run_tab = RunTab(
            settings,
            self.events
        )

        tabs.addTab(
            self.source_tab,
            "Source Files"
        )

        tabs.addTab(
            self.rules_tab,
            "Rules"
        )

        tabs.addTab(
            self.run_tab,
            "Generate Dashboard"
        )

        self.setCentralWidget(
            tabs
        )