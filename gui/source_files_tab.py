import shutil
import sys
from pathlib import Path

from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QFileDialog,
    QLabel,
    QLineEdit,
    QMessageBox,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QGroupBox
)

from config.settings_manager import save_settings


class FilePickerCell(QWidget):

    def __init__(self, initial_value=""):

        super().__init__()

        self.full_path = initial_value

        layout = QHBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)

        self.path_box = QLineEdit()

        self.path_box.setReadOnly(True)

        self.set_path(initial_value)

        browse_btn = QPushButton("...")

        browse_btn.setMaximumWidth(35)

        browse_btn.clicked.connect(
            self.browse
        )

        layout.addWidget(self.path_box)
        layout.addWidget(browse_btn)

        self.setLayout(layout)

    def set_path(self, path):

        self.full_path = path

        filename = Path(path).name if path else ""

        self.path_box.setText(filename)

        self.path_box.setToolTip(path)

    def browse(self):

        file_name, _ = QFileDialog.getOpenFileName(
            self,
            "Select File"
        )

        if file_name:

            self.set_path(file_name)

    def value(self):

        return self.full_path


class SourceFilesTab(QWidget):

    def __init__(
        self,
        settings,
        events
    ):

        super().__init__()

        self.settings = settings
        self.events = events

        if getattr(sys, "frozen", False):

            self.base_path = Path(
                sys._MEIPASS
            )

        else:

            self.base_path = (
                Path(__file__)
                .resolve()
                .parent.parent
            )

        main_layout = QVBoxLayout()

        #
        # Brave Export Section
        #

        brave_group = QGroupBox(
            "Brave Export"
        )

        brave_layout = QVBoxLayout()

        brave_layout.addWidget(
            QLabel(
                "Select the Brave Export.csv file."
            )
        )

        brave_row = QHBoxLayout()

        self.brave_box = QLineEdit()

        self.brave_box.setReadOnly(True)

        brave_path = settings.get(
            "brave_file",
            ""
        )

        if brave_path:

            self.brave_box.setText(
                Path(brave_path).name
            )

            self.brave_box.setToolTip(
                brave_path
            )

        brave_row.addWidget(
            self.brave_box
        )

        brave_browse = QPushButton(
            "Browse"
        )

        brave_browse.clicked.connect(
            self.browse_brave
        )

        brave_row.addWidget(
            brave_browse
        )

        brave_layout.addLayout(
            brave_row
        )

        brave_group.setLayout(
            brave_layout
        )

        main_layout.addWidget(
            brave_group
        )

        #
        # Practice Files Section
        #

        practice_group = QGroupBox(
            "Practice Files"
        )

        practice_layout = QVBoxLayout()

        template_label = QLabel(
            "Download the standard PAC search templates used "
            "to generate the eFI and exclusion files."
        )

        practice_layout.addWidget(
            template_label
        )

        template_button = QPushButton(
            "Download EMIS Search Templates"
        )

        template_button.clicked.connect(
            self.export_emis_template
        )

        practice_layout.addWidget(
            template_button
        )

        file_label = QLabel(
            "After running and exporting the searches in EMIS "
            "add them below to the relevent practice."
        )

        practice_layout.addWidget(
            file_label
        )

        self.table = QTableWidget()

        self.table.setColumnCount(4)

        self.table.setHorizontalHeaderLabels([
            "Practice Name",
            "Moderate eFI",
            "Severe eFI",
            "Exclude List"
        ])

        self.table.horizontalHeader().setSectionResizeMode(
            0,
            QHeaderView.ResizeMode.ResizeToContents
        )

        self.table.horizontalHeader().setSectionResizeMode(
            1,
            QHeaderView.ResizeMode.Stretch
        )

        self.table.horizontalHeader().setSectionResizeMode(
            2,
            QHeaderView.ResizeMode.Stretch
        )

        self.table.horizontalHeader().setSectionResizeMode(
            3,
            QHeaderView.ResizeMode.Stretch
        )

        practice_layout.addWidget(
            self.table
        )

        button_row = QHBoxLayout()

        add_btn = QPushButton(
            "Add Practice"
        )

        remove_btn = QPushButton(
            "Delete Practice"
        )

        add_btn.clicked.connect(
            self.add_practice
        )

        remove_btn.clicked.connect(
            self.delete_practice
        )

        button_row.addWidget(
            add_btn
        )

        button_row.addWidget(
            remove_btn
        )

        button_row.addStretch()

        practice_layout.addLayout(
            button_row
        )

        practice_group.setLayout(
            practice_layout
        )

        main_layout.addWidget(
            practice_group
        )

        #
        # Save Button
        #

        save_row = QHBoxLayout()

        save_btn = QPushButton(
            "Save Source Files"
        )

        save_btn.clicked.connect(
            self.save
        )

        save_row.addWidget(
            save_btn
        )

        save_row.addStretch()

        main_layout.addLayout(
            save_row
        )

        self.load_practices()

        self.setLayout(
            main_layout
        )

    def browse_brave(self):

        file_name, _ = QFileDialog.getOpenFileName(
            self,
            "Select Brave Export"
        )

        if file_name:

            self.settings["brave_file"] = file_name

            self.brave_box.setText(
                Path(file_name).name
            )

            self.brave_box.setToolTip(
                file_name
            )

    def load_practices(self):

        practices = self.settings.get(
            "practices",
            []
        )

        self.table.setRowCount(0)

        for practice in practices:

            self.insert_practice_row(
                practice
            )

    def insert_practice_row(
        self,
        practice=None
    ):

        if practice is None:

            practice = {
                "name": "",
                "moderate": "",
                "severe": "",
                "exclude": ""
            }

        row = self.table.rowCount()

        self.table.insertRow(row)

        self.table.setItem(
            row,
            0,
            QTableWidgetItem(
                practice["name"]
            )
        )

        self.table.setCellWidget(
            row,
            1,
            FilePickerCell(
                practice["moderate"]
            )
        )

        self.table.setCellWidget(
            row,
            2,
            FilePickerCell(
                practice["severe"]
            )
        )

        self.table.setCellWidget(
            row,
            3,
            FilePickerCell(
                practice["exclude"]
            )
        )

    def add_practice(self):

        self.insert_practice_row()

    def delete_practice(self):

        row = self.table.currentRow()

        if row >= 0:

            self.table.removeRow(
                row
            )

    def save(self):

        practices = []

        for row in range(
            self.table.rowCount()
        ):

            name_item = self.table.item(
                row,
                0
            )

            name = (
                name_item.text().strip()
                if name_item
                else ""
            )

            moderate_widget = (
                self.table.cellWidget(row, 1)
            )

            severe_widget = (
                self.table.cellWidget(row, 2)
            )

            exclude_widget = (
                self.table.cellWidget(row, 3)
            )

            practices.append({
                "name": name,
                "moderate": moderate_widget.value(),
                "severe": severe_widget.value(),
                "exclude": exclude_widget.value()
            })

        self.settings[
            "practices"
        ] = practices

        save_settings(
            self.settings
        )

        self.events.settings_changed.emit()

        QMessageBox.information(
            self,
            "Saved",
            "Source files saved successfully."
        )

    def export_emis_template(self):

        template_source = (
            self.base_path /
            "templates" /
            "PAC Dashboard Searches.xml"
        )

        if not template_source.exists():

            QMessageBox.critical(
                self,
                "Template Missing",
                f"Template not found:\n{template_source}"
            )

            return

        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save EMIS Template",
            "PAC Dashboard Searches.xml",
            "XML Files (*.xml)"
        )

        if not file_path:
            return

        try:

            shutil.copyfile(
                template_source,
                file_path
            )

            QMessageBox.information(
                self,
                "Template Exported",
                f"Template saved to:\n{file_path}"
            )

        except Exception as ex:

            QMessageBox.critical(
                self,
                "Export Failed",
                str(ex)
            )