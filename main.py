import sys

from PyQt6.QtWidgets import (
    QApplication
)

from config.settings_manager import (
    load_settings
)

from gui.main_window import (
    MainWindow
)


def main():

    app = QApplication(sys.argv)

    settings = load_settings()

    try:

        window = MainWindow(
            settings
        )

    except Exception as ex:

        from PyQt6.QtWidgets import QMessageBox

        QMessageBox.critical(
            None,
            "Startup Error",
            str(ex)
        )

        raise

    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()