import pandas as pd
from pathlib import Path


def tidy_nhs_number(df):

    df["NHS Number"] = (
        df["NHS Number"]
        .astype(str)
        .str.replace(" ", "", regex=False)
    )

    df["NHS Number"] = pd.to_numeric(
        df["NHS Number"],
        errors="coerce"
    )

    df.dropna(
        subset=["NHS Number"],
        inplace=True
    )

    df["NHS Number"] = (
        df["NHS Number"]
        .astype("int64")
    )

    df.set_index(
        "NHS Number",
        inplace=True,
        drop=False
    )

    return df


def build_mask(df, rules):

    mask = pd.Series(
        True,
        index=df.index
    )

    for rule in rules:

        field = rule["field"]
        operator = rule["operator"].lower()

        if field not in df.columns:
            continue

        if operator == "=":

            mask &= (
                df[field]
                == rule["value"]
            )

        elif operator == "!=":

            mask &= (
                df[field]
                != rule["value"]
            )

        elif operator == "<":

            mask &= (
                df[field]
                < rule["value"]
            )

        elif operator == "<=":

            mask &= (
                df[field]
                <= rule["value"]
            )

        elif operator == ">":

            mask &= (
                df[field]
                > rule["value"]
            )

        elif operator == ">=":

            mask &= (
                df[field]
                >= rule["value"]
            )

        elif operator == "between":

            mask &= (
                df[field]
                .between(
                    rule["min"],
                    rule["max"],
                    inclusive="both"
                )
            )

    return mask


def build_frailty_mask(
    df,
    moderate_required,
    severe_required
):

    if (
        not moderate_required
        and
        not severe_required
    ):

        return pd.Series(
            True,
            index=df.index
        )

    if (
        moderate_required
        and
        severe_required
    ):

        return (
            df["Moderate eFI"]
            |
            df["Severe eFI"]
        )

    if moderate_required:

        return df["Moderate eFI"]

    return df["Severe eFI"]


def load_practice_files(settings):

    moderate_dfs = []
    severe_dfs = []
    exclude_dfs = []

    for practice in settings["practices"]:

        moderate_dfs.append(
            tidy_nhs_number(
                pd.read_excel(
                    practice["moderate"]
                )
            )
        )

        severe_dfs.append(
            tidy_nhs_number(
                pd.read_excel(
                    practice["severe"]
                )
            )
        )

        exclude_dfs.append(
            tidy_nhs_number(
                pd.read_excel(
                    practice["exclude"]
                )
            )
        )

    return (
        pd.concat(moderate_dfs),
        pd.concat(severe_dfs),
        pd.concat(exclude_dfs)
    )


def generate_dashboard(
    settings,
    progress_callback=None
):

    def progress(
        message,
        percent
    ):

        print(message)

        if progress_callback:

            progress_callback(
                message,
                percent
            )

    progress(
        "Loading Brave Export...",
        5
    )

    brave_raw_df = pd.read_csv(
        settings["brave_file"]
    )

    brave_raw_df.set_index(
        "nhs_number",
        drop=False,
        inplace=True
    )

    brave_raw_df.index.names = [
        "NHS Number"
    ]

    progress(
        "Loading Practice Files...",
        20
    )

    (
        mod_efi_df,
        sev_efi_df,
        exclude_df
    ) = load_practice_files(
        settings
    )

    progress(
        "Building Master Dataset...",
        40
    )

    master_df = pd.merge(
        brave_raw_df,
        mod_efi_df,
        indicator=True,
        left_index=True,
        right_index=True,
        how="left"
    ).rename(
        columns={
            "_merge":
            "Moderate eFI"
        }
    )

    master_df = pd.merge(
        master_df,
        sev_efi_df,
        indicator=True,
        left_index=True,
        right_index=True,
        how="left"
    ).rename(
        columns={
            "_merge":
            "Severe eFI"
        }
    )

    master_df["Moderate eFI"] = (
        master_df["Moderate eFI"]
        == "both"
    )

    master_df["Severe eFI"] = (
        master_df["Severe eFI"]
        == "both"
    )

    master_df = master_df[
        ~master_df.index.isin(
            exclude_df.index
        )
    ]

    for col in [
        "NHS Number_x",
        "NHS Number_y"
    ]:

        if col in master_df.columns:

            master_df.drop(
                columns=col,
                inplace=True
            )

    progress(
        "Applying Rules...",
        60
    )

    upstream = (
        settings["workstreams"]
        ["upstream"]
    )

    downstream = (
        settings["workstreams"]
        ["downstream"]
    )

    ot = (
        settings["workstreams"]
        ["ot"]
    )

    upstream_mask = build_mask(
        master_df,
        upstream["rules"]
    )

    downstream_mask = build_mask(
        master_df,
        downstream["rules"]
    )

    ot_mask = build_mask(
        master_df,
        ot["rules"]
    )

    upstream_mask &= (
        build_frailty_mask(
            master_df,
            upstream["moderate_efi"],
            upstream["severe_efi"]
        )
    )

    downstream_mask &= (
        build_frailty_mask(
            master_df,
            downstream["moderate_efi"],
            downstream["severe_efi"]
        )
    )

    ot_mask &= (
        build_frailty_mask(
            master_df,
            ot["moderate_efi"],
            ot["severe_efi"]
        )
    )

    progress(
        "Creating Workstreams...",
        75
    )

    pac_upstream_df = (
        master_df[
            upstream_mask
        ]
        .sort_values(
            by=upstream[
                "sort_column"
            ],
            ascending=False
        )
        .head(
            upstream.get(
                "cohort_size",
                30
            )
        )
    )

    downstream_full = (
        master_df[
            downstream_mask
        ]
        .sort_values(
            by=downstream[
                "sort_column"
            ],
            ascending=False
        )
    )

    pac_downstream_df = (
        downstream_full[
            ~downstream_full.index.isin(
                pac_upstream_df.index
            )
        ]
        .head(
            downstream.get(
                "cohort_size",
                30
            )
        )
    )

    pac_ot_df = (
        master_df[
            ot_mask
        ]
        .sort_values(
            by=ot[
                "sort_column"
            ],
            ascending=False
        )
        .head(
            ot.get(
                "cohort_size",
                30
            )
        )
    )

    counts_df = pd.DataFrame({

        "Workstream": [
            "Upstream",
            "Downstream",
            "OT"
        ],

        "Total Found": [

            master_df[
                upstream_mask
            ].shape[0],

            downstream_full[
                ~downstream_full.index.isin(
                    pac_upstream_df.index
                )
            ].shape[0],

            master_df[
                ot_mask
            ].shape[0]
        ],

        "Showing": [

            pac_upstream_df.shape[0],

            pac_downstream_df.shape[0],

            pac_ot_df.shape[0]
        ]
    })

    progress(
        "Exporting Workbook. Dont Panic! This can take a few minutes",
        90
    )

    output_file = Path(
        settings["output_file"]
    )

    if output_file.exists():

        writer_kwargs = {
            "engine": "openpyxl",
            "mode": "a",
            "if_sheet_exists": "replace"
        }

    else:

        writer_kwargs = {
            "engine": "openpyxl",
            "mode": "w"
        }

    with pd.ExcelWriter(
        output_file,
        **writer_kwargs
    ) as writer:

        pac_upstream_df.to_excel(
            writer,
            sheet_name="PAC Upstream",
            index=False
        )

        pac_downstream_df.to_excel(
            writer,
            sheet_name="PAC Downstream",
            index=False
        )

        pac_ot_df.to_excel(
            writer,
            sheet_name="PAC OT",
            index=False
        )

        master_df.to_excel(
            writer,
            sheet_name="Raw List",
            index=False
        )

        counts_df.to_excel(
            writer,
            sheet_name="Counts",
            index=False
        )

    progress(
        "Complete",
        100
    )