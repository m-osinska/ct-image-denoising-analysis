from pathlib import Path
import pandas as pd


# ==========================================================
# Expected CSV columns

INTENSITY_COLUMNS = [
    "Area",
    "Mean",
    "StdDev",
    "Min",
    "Max",
    "Image",
    "ROI",
]

EDGE_COLUMNS = [
    "Image",
    "ROI",
    "MaxGradient",
]


# ==========================================================
# Internal utilities


def _clean_dataframe(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:
    """
    Removes the first column created by Fiji and strips
    whitespace from column names.
    """

    dataframe = dataframe.copy()

    dataframe.columns = [
        column.strip()
        for column in dataframe.columns
    ]

    first_column = dataframe.columns[0]

    if first_column == "":
        dataframe = dataframe.drop(columns=first_column)

    return dataframe


def _validate_columns(
    dataframe: pd.DataFrame,
    expected_columns: list[str],
    csv_path: Path,
) -> None:
    """
    Validates that a CSV file contains
    all required columns.
    """

    missing = (
        set(expected_columns)
        - set(dataframe.columns)
    )

    if missing:
        raise ValueError(
            f"{csv_path.name} is missing columns: "
            f"{sorted(missing)}"
        )


def _read_measurement_csv(
    csv_path: Path,
    expected_columns: list[str],
) -> pd.DataFrame:
    """
    Reads, cleans and validates
    a Fiji measurement CSV file.
    """

    dataframe = pd.read_csv(
        csv_path,
    )

    dataframe = _clean_dataframe(
        dataframe,
    )

    _validate_columns(
        dataframe,
        expected_columns,
        csv_path,
    )

    return dataframe[
        expected_columns
    ]


# ==========================================================
# Public API


def read_intensity_csv(
    csv_path: Path,
) -> pd.DataFrame:
    """
    Reads intensity measurements
    exported from Fiji.
    """

    return _read_measurement_csv(
        csv_path,
        INTENSITY_COLUMNS,
    )


def read_edge_csv(
    csv_path: Path,
) -> pd.DataFrame:
    """
    Reads edge measurements
    exported from Fiji.
    """

    return _read_measurement_csv(
        csv_path,
        EDGE_COLUMNS,
    )


def read_reference_intensity_csv(
    csv_path: Path,
) -> pd.DataFrame:
    """
    Reads reference intensity measurements
    exported from Fiji.
    """

    return read_intensity_csv(
        csv_path,
    )


def read_reference_edge_csv(
    csv_path: Path,
) -> pd.DataFrame:
    """
    Reads reference edge measurements
    exported from Fiji.
    """

    return read_edge_csv(
        csv_path,
    )