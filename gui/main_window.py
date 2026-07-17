from PyQt6.QtCore import QObject, pyqtSignal
from PyQt6.QtWidgets import (
    QMainWindow,
    QTabWidget,
    QMessageBox,
    QFileDialog
)

from PyQt6.QtGui import QAction
from config.settings_manager import save_settings
from gui.source_files_tab import SourceFilesTab
from gui.rules_tab import RulesTab
from gui.run_tab import RunTab
from version import APP_VERSION
from config.update_checker import (
    check_for_updates)
import webbrowser
import json

class SettingsEvents(QObject):

    settings_changed = pyqtSignal()


class MainWindow(QMainWindow):

    def __init__(self, settings):

        super().__init__()

        self.settings = settings

        self.setWindowTitle(
            f"PAC Dashboard v{APP_VERSION}")

        self.events = SettingsEvents()

        self.setWindowTitle(
            "PAC Dashboard Builder"
        )

        self.resize(
            1400,
            900
        )

        tabs = QTabWidget()

        ## Build menu ##
        self.build_menu()

        ## Build tabs ##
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

        self.check_updates()

    def check_updates(self):

        update_info = check_for_updates()

        if not update_info:
            return

        if update_info["update_available"]:

            QMessageBox.information(
                self,
                "Update Available",
                f"""
                Current Version:
                {update_info['current']}

                Latest Version:
                {update_info['latest']}

                Please download the latest version
                from GitHub: 
                https://github.com/Defiancegames/PAC-Dashboard/releases. 
                """
            )
    def build_menu(self):

        menu_bar = self.menuBar()

        # -----------------
        # FILE MENU
        # -----------------

        file_menu = menu_bar.addMenu("File")

        import_action = QAction(
            "Import Settings",
            self
        )

        export_action = QAction(
            "Export Settings",
            self
        )

        # template_action = QAction(
        #     "Download EMIS Template",
        #     self
        # )

        exit_action = QAction(
            "Exit",
            self
        )

        import_action.triggered.connect(
            self.import_settings
        )

        export_action.triggered.connect(
            self.export_settings
        )

        # template_action.triggered.connect(
        #     self.export_emis_template
        # )

        exit_action.triggered.connect(
            self.close
        )

        file_menu.addAction(
            import_action
        )

        file_menu.addAction(
            export_action
        )

        file_menu.addSeparator()

        # file_menu.addAction(
        #     template_action
        # )

        file_menu.addSeparator()

        file_menu.addAction(
            exit_action
        )

        # -----------------
        # HELP MENU
        # -----------------

        help_menu = menu_bar.addMenu("Help")

        help_action = QAction(
            "User Guide",
            self
        )

        about_action = QAction(
            "About PAC Metrics",
            self
        )

        help_action.triggered.connect(
            self.show_help
        )

        about_action.triggered.connect(
            self.show_about
        )

        help_menu.addAction(
            help_action
        )

        help_menu.addAction(
            about_action
        )

    def show_about(self):

        QMessageBox.about(
            self,
            "About PAC Dashboard",
            f"""
            PAC Dashboard Builder

            Version: {APP_VERSION}

            Developed for proactive care teams using BraveAI.

            Provides:
            • Removal of already seen paitents in the last 12months
            • Adds eFI2 Moderate and Servere Frailty filtering 
            • Cohort Rules Builder
            • Exports dashboard to xlsx
            """
        )

    def show_help(self):

        webbrowser.open(
            "https://github.com/Defiancegames/PAC-Dashboard/blob/main/README.md"
        )

    def import_settings(self):

        filename, _ = QFileDialog.getOpenFileName(
            self,
            "Import Configuration",
            "",
            "JSON Files (*.json)"
        )

        if not filename:
            return

        with open(
            filename,
            "r",
            encoding="utf-8"
        ) as f:

            imported = json.load(f)

        self.settings.clear()
        self.settings.update(imported)

        save_settings(
            self.settings
        )

        self.events.settings_changed.emit()

        QMessageBox.information(
            self,
            "Import Complete",
            "Restart the application to reload imported settings."
        )
            
    def export_settings(self):

        filename, _ = QFileDialog.getSaveFileName(
            self,
            "Export Configuration",
            "PAC Configuration.json",
            "JSON Files (*.json)"
        )

        if not filename:
            return

        with open(
            filename,
            "w",
            encoding="utf-8"
        ) as f:

            json.dump(
                self.settings,
                f,
                indent=4
            )

        QMessageBox.information(
            self,
            "Export Complete",
            "Configuration exported successfully."
        )
