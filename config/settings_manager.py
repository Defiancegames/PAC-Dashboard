import json
import os
from pathlib import Path


APP_NAME = "PAC Dashboard Builder"

SETTINGS_DIR = (
    Path(os.getenv("APPDATA"))
    / APP_NAME
)

SETTINGS_DIR.mkdir(
    parents=True,
    exist_ok=True
)

SETTINGS_FILE = (
    SETTINGS_DIR
    / "settings.json"
)


def default_settings():

    return {

        "brave_file": "",

        "output_file": "",

        "practices": [
            {
                "name": "Example Practice",
                "moderate": "",
                "severe": "",
                "exclude": ""
            }
        ],

        "workstreams": {

            "upstream": {
                "rules": [{
                    "field": "age",
                    "operator": ">=",
                    "value": 18
                }],
                "sort_column": "brave_complexity_score",
                "moderate_efi": True,
                "severe_efi": True
            },

            "downstream": {
                "rules": [],
                "sort_column": "percent_change",
                "moderate_efi": True,
                "severe_efi": True
            },

            "ot": {
                "rules": [],
                "sort_column": "brave_complexity_score",
                "moderate_efi": False,
                "severe_efi": False
            }
        }
    }


def load_settings():

    print(
        f"Loading settings from: {SETTINGS_FILE}"
    )

    if SETTINGS_FILE.exists():

        with open(
            SETTINGS_FILE,
            "r",
            encoding="utf-8"
        ) as f:

            settings = json.load(f)

        return settings

    settings = default_settings()

    save_settings(settings)

    return settings


def save_settings(settings):
    print(SETTINGS_DIR)

    SETTINGS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        SETTINGS_FILE,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            settings,
            f,
            indent=4
        )
