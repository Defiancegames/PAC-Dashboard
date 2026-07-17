import json

from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QFileDialog,
    QMessageBox,
    QLabel,
    QComboBox,
    QCheckBox,
    QTabWidget,
    QListWidget,
    QListWidgetItem,
    QLineEdit,
    QGroupBox
)

from config.settings_manager import (
    save_settings
)

from gui.constants import (
    AVAILABLE_FIELDS,
    OPERATORS
)


class RuleEditor(QWidget):

    def __init__(
        self,
        settings,
        events,
        workstream
    ):
        super().__init__()

        self.settings = settings
        self.events = events
        self.workstream = workstream

        layout = QVBoxLayout()

        #
        # Rule Builder
        #

        builder_group = QGroupBox(
            "Add Rule"
        )

        builder_layout = QVBoxLayout()

        builder_layout.addWidget(
            QLabel("Field")
        )

        self.field_combo = QComboBox()

        self.field_combo.setEditable(
            False
        )

        self.field_combo.addItems(
            AVAILABLE_FIELDS
        )

        builder_layout.addWidget(
            self.field_combo
        )

        builder_layout.addWidget(
            QLabel("Operator")
        )

        self.operator_combo = QComboBox()

        self.operator_combo.addItems(
            OPERATORS
        )

        self.operator_combo.currentTextChanged.connect(
            self.operator_changed
        )

        builder_layout.addWidget(
            self.operator_combo
        )

        self.value_label = QLabel(
            "Value"
        )

        builder_layout.addWidget(
            self.value_label
        )

        self.value_box = QLineEdit()

        builder_layout.addWidget(
            self.value_box
        )

        self.max_label = QLabel(
            "Maximum Value"
        )

        builder_layout.addWidget(
            self.max_label
        )

        self.max_box = QLineEdit()

        builder_layout.addWidget(
            self.max_box
        )

        self.add_rule_btn = QPushButton(
        "Add Rule"
        )

        self.add_rule_btn.clicked.connect(
            self.add_rule
        )

        builder_layout.addWidget(
            self.add_rule_btn
        )


        builder_group.setLayout(
            builder_layout
        )

        layout.addWidget(
            builder_group
        )

        #
        # Existing Rules
        #

        rules_group = QGroupBox(
            "Current Rules"
        )

        rules_layout = QVBoxLayout()

        rules_label = QLabel(
            "Double click a rule below to edit it above."
        )

        rules_layout.addWidget(
            rules_label
        )

        self.rule_list = QListWidget()

        self.rule_list.itemDoubleClicked.connect(
            self.edit_rule
        )

        rules_layout.addWidget(
            self.rule_list
        )

        remove_btn = QPushButton(
            "Remove Selected Rule"
        )

        remove_btn.clicked.connect(
            self.remove_rule
        )

        rules_layout.addWidget(
            remove_btn
        )

        rules_group.setLayout(
            rules_layout
        )

        layout.addWidget(
            rules_group
        )

        #
        # Sorting
        #

        sort_group = QGroupBox(
            "Sorting"
        )

        sort_layout = QVBoxLayout()

        sort_layout.addWidget(
            QLabel("Sort By")
        )

        self.sort_combo = QComboBox()

        self.sort_combo.setEditable(
            True
        )

        self.sort_combo.addItems(
            AVAILABLE_FIELDS
        )

        sort_layout.addWidget(
            self.sort_combo
        )

        sort_group.setLayout(
            sort_layout
        )

        layout.addWidget(
            sort_group
        )

        #
        # Frailty
        #

        frailty_group = QGroupBox(
            "Frailty Requirement"
        )

        frailty_layout = QVBoxLayout()

        self.moderate_cb = QCheckBox(
            "Moderate eFI"
        )

        self.severe_cb = QCheckBox(
            "Severe eFI"
        )

        frailty_layout.addWidget(
            self.moderate_cb
        )

        frailty_layout.addWidget(
            self.severe_cb
        )

        frailty_group.setLayout(
            frailty_layout
        )

        layout.addWidget(
            frailty_group
        )

        #
        # Save
        #

        save_btn = QPushButton(
            "Save Workstream Rules"
        )

        save_btn.clicked.connect(
            self.save
        )

        layout.addWidget(
            save_btn
        )

        layout.addStretch()

        self.rules = []
        self.editing_index = None

        self.load_existing()

        self.operator_changed()

        self.setLayout(layout)

    def operator_changed(self):

        is_between = (
            self.operator_combo.currentText().lower()
            == "between"
        )

        self.max_label.setVisible(
            is_between
        )

        self.max_box.setVisible(
            is_between
        )

        if is_between:

            self.value_label.setText(
                "Minimum Value"
            )

        else:

            self.value_label.setText(
                "Value"
            )

    def rule_to_text(self, rule):

        if rule["operator"] == "between":

            return (
                f"{rule['field']} "
                f"between "
                f"{rule['min']} and "
                f"{rule['max']}"
            )

        return (
            f"{rule['field']} "
            f"{rule['operator']} "
            f"{rule['value']}"
        )

    def refresh_rule_list(self):

        self.rule_list.clear()

        for rule in self.rules:

            self.rule_list.addItem(
                QListWidgetItem(
                    self.rule_to_text(rule)
                )
            )

    def add_rule(self):

        field = (
            self.field_combo.currentText()
        )

        operator = (
            self.operator_combo.currentText()
        )

        try:

            if operator.lower() == "between":

                rule = {

                    "field": field,

                    "operator": "between",

                    "min": float(
                        self.value_box.text()
                    ),

                    "max": float(
                        self.max_box.text()
                    )
                }

            else:

                rule = {

                    "field": field,

                    "operator": operator,

                    "value": float(
                        self.value_box.text()
                    )
                }

            if self.editing_index is None:

                self.rules.append(rule)

            else:

                self.rules[
                    self.editing_index
                ] = rule

                self.editing_index = None

                self.add_rule_btn.setText(
                    "Add Rule"
                )

            self.refresh_rule_list()

            self.value_box.clear()
            self.max_box.clear()

        except ValueError:

            QMessageBox.warning(
                self,
                "Invalid Value",
                "Please enter valid numeric values."
            )

    def remove_rule(self):

        row = self.rule_list.currentRow()

        if row >= 0:

            self.rules.pop(row)

            self.editing_index = None

            self.add_rule_btn.setText(
                "Add Rule"
            )

            self.refresh_rule_list()

    def load_existing(self):

        config = (
            self.settings
            .get("workstreams", {})
            .get(
                self.workstream,
                {}
            )
        )

        self.rules = config.get(
            "rules",
            []
        )

        self.refresh_rule_list()

        self.sort_combo.setCurrentText(
            config.get(
                "sort_column",
                AVAILABLE_FIELDS[0]
            )
        )

        self.moderate_cb.setChecked(
            config.get(
                "moderate_efi",
                False
            )
        )

        self.severe_cb.setChecked(
            config.get(
                "severe_efi",
                False
            )
        )

    def save(self):

        self.settings[
            "workstreams"
        ][self.workstream] = {

            "rules": self.rules,

            "sort_column":
            self.sort_combo.currentText(),

            "moderate_efi":
            self.moderate_cb.isChecked(),

            "severe_efi":
            self.severe_cb.isChecked()
        }

        save_settings(
            self.settings
        )

        self.events.settings_changed.emit()

        QMessageBox.information(
            self,
            "Saved",
            f"{self.workstream} rules saved."
        )

    def edit_rule(self, item):

        row = self.rule_list.row(item)

        rule = self.rules[row]

        self.editing_index = row

        self.field_combo.setCurrentText(
            rule["field"]
        )

        self.operator_combo.setCurrentText(
            rule["operator"]
        )

        self.operator_changed()

        if rule["operator"] == "between":

            self.value_box.setText(
                str(rule["min"])
            )

            self.max_box.setText(
                str(rule["max"])
            )

        else:

            self.value_box.setText(
                str(rule["value"])
            )

            self.max_box.clear()

        self.add_rule_btn.setText(
            "Update Rule"
        )


class RulesTab(QWidget):

    def __init__(
        self,
        settings,
        events
    ):
        super().__init__()

        self.settings = settings
        self.events = events

        layout = QVBoxLayout()

        tabs = QTabWidget()

        tabs.addTab(
            RuleEditor(
                settings,
                events,
                "upstream"
            ),
            "Upstream"
        )

        tabs.addTab(
            RuleEditor(
                settings,
                events,
                "downstream"
            ),
            "Downstream"
        )

        tabs.addTab(
            RuleEditor(
                settings,
                events,
                "ot"
            ),
            "OT"
        )

        layout.addWidget(
            tabs
        )

        button_row = QHBoxLayout()

        # export_btn = QPushButton(
        #     "Export Workstream Rules"
        # )

        # import_btn = QPushButton(
        #     "Import Workstream Rules"
        # )

        # export_btn.clicked.connect(
        #     self.export_settings
        # )

        # import_btn.clicked.connect(
        #     self.import_settings
        # )

        # button_row.addWidget(
        #     export_btn
        # )

        # button_row.addWidget(
        #     import_btn
        # )

        button_row.addStretch()

        layout.addLayout(
            button_row
        )

        self.setLayout(layout)

    # def export_settings(self):

    #     filename, _ = (
    #         QFileDialog.getSaveFileName(
    #             self,
    #             "Export Rules",
    #             "",
    #             "JSON Files (*.json)"
    #         )
    #     )

    #     if not filename:
    #         return

    #     payload = {
    #         "workstreams":
    #         self.settings["workstreams"]
    #     }

    #     with open(
    #         filename,
    #         "w",
    #         encoding="utf-8"
    #     ) as f:

    #         json.dump(
    #             payload,
    #             f,
    #             indent=4
    #         )

    #     QMessageBox.information(
    #         self,
    #         "Exported",
    #         "Rules exported successfully."
    #     )

    # def import_settings(self):

    #     filename, _ = (
    #         QFileDialog.getOpenFileName(
    #             self,
    #             "Import Rules",
    #             "",
    #             "JSON Files (*.json)"
    #         )
    #     )

    #     if not filename:
    #         return

    #     with open(
    #         filename,
    #         "r",
    #         encoding="utf-8"
    #     ) as f:

    #         payload = json.load(f)

    #     self.settings[
    #         "workstreams"
    #     ] = payload[
    #         "workstreams"
    #     ]

    #     save_settings(
    #         self.settings
    #     )

    #     QMessageBox.information(
    #         self,
    #         "Imported",
    #         "Rules imported. Restart application to reload tabs."
    #     )