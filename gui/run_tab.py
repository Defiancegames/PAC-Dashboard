from datetime import datetime
from pathlib import Path

from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QLineEdit,
    QFileDialog,
    QTextEdit,
    QProgressBar,
    QMessageBox
)

from config.settings_manager import (
    save_settings
)

from processing.dashboard_engine import (
    generate_dashboard
)


class RunTab(QWidget):

    def __init__(
        self,
        settings,
        events
    ):
        super().__init__()

        self.settings = settings
        self.events = events

        layout = QVBoxLayout()

        output_row = QHBoxLayout()

        output_row.addWidget(
            QLabel("Output File")
        )

        self.output_box = QLineEdit(
            settings.get(
                "output_file",
                ""
            )
        )

        self.output_box.textChanged.connect(
            self.validate
        )

        output_row.addWidget(
            self.output_box
        )

        browse_btn = QPushButton(
            "Browse"
        )

        browse_btn.clicked.connect(
            self.browse_output
        )

        output_row.addWidget(
            browse_btn
        )

        layout.addLayout(
            output_row
        )

        self.generate_btn = QPushButton(
            "Generate Dashboard"
        )

        self.generate_btn.clicked.connect(
            self.run_dashboard
        )

        layout.addWidget(
            self.generate_btn
        )

        self.progress = QProgressBar()

        layout.addWidget(
            self.progress
        )

        self.log = QTextEdit()

        self.log.setReadOnly(True)

        layout.addWidget(
            self.log
        )

        layout.addStretch()

        self.setLayout(layout)

        self.events.settings_changed.connect(
            self.validate
        )

        self.validate()

    def browse_output(self):

        file, _ = QFileDialog.getSaveFileName(
            self,
            "Output File",
            "",
            "Excel (*.xlsx)"
        )

        if file:

            self.output_box.setText(
                file
            )

    def validate(self):

        output_file = (
            self.output_box.text().strip()
        )

        brave_file = (
            self.settings
            .get(
                "brave_file",
                ""
            )
            .strip()
        )

        practices = (
            self.settings
            .get(
                "practices",
                []
            )
        )

        valid = True

        if not output_file:
            valid = False

        if not brave_file:
            valid = False

        if len(practices) == 0:
            valid = False

        for practice in practices:

            if not practice.get("name"):
                valid = False

            if not practice.get("moderate"):
                valid = False

            if not practice.get("severe"):
                valid = False

            if not practice.get("exclude"):
                valid = False

        self.generate_btn.setEnabled(
            valid
        )

        if valid:

            self.generate_btn.setToolTip(
                ""
            )

        else:

            self.generate_btn.setToolTip(
                "Complete Source Files setup first."
            )

    def add_log(
        self,
        message
    ):

        timestamp = datetime.now().strftime(
            "%H:%M:%S"
        )

        self.log.append(
            f"[{timestamp}] {message}"
        )

    def progress_callback(
        self,
        message,
        percent
    ):

        self.progress.setValue(
            percent
        )

        self.add_log(
            message
        )

    def run_dashboard(self):

        try:

            output_file = (
                self.output_box.text()
            )

            self.settings[
                "output_file"
            ] = output_file

            save_settings(
                self.settings
            )

            self.log.clear()

            self.progress.setValue(0)

            generate_dashboard(
                self.settings,
                self.progress_callback
            )

            QMessageBox.information(
                self,
                "Complete",
                "Dashboard created"
            )

        except Exception as ex:

            QMessageBox.critical(
                self,
                "Error",
                str(ex)
            )