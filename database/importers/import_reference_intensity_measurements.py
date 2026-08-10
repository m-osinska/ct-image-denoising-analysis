from pathlib import Path

from database.db import get_connection
from database.csv_utils import (
    read_reference_intensity_csv,
)
from database.import_helpers import (
    get_roi_id,
    load_reference_phantom_id,
    load_roi_lookup,
)
from database.models import ReferenceIntensityMeasurementRecord
from database.utils import REFERENCE_INTENSITY_FILE

# ==========================================================
# Record builders
# ==========================================================

def build_reference_intensity_records(
    csv_path: Path,
    phantom_id: int,
    roi_lookup: dict[str, int],
) -> list[ReferenceIntensityMeasurementRecord]:
    """
    Builds reference intensity measurement records.
    """

    dataframe = read_reference_intensity_csv(
        csv_path,
    )

    records = []

    for _, row in dataframe.iterrows():

        roi_id = get_roi_id(
            roi_lookup,
            str(row["ROI"]),
        )

        records.append(
            ReferenceIntensityMeasurementRecord(
                phantom_id=phantom_id,
                roi_id=roi_id,
                area=float(row["Area"]),
                mean=float(row["Mean"]),
                stddev=float(row["StdDev"]),
                minimum=float(row["Min"]),
                maximum=float(row["Max"]),
            )
        )

    return records

# ==========================================================
# Database conversion
# ==========================================================

def reference_intensity_to_tuple(
    record: ReferenceIntensityMeasurementRecord,
) -> tuple[
    int,
    int,
    float,
    float,
    float,
    float,
    float,
]:
    """
    Converts a reference intensity measurement
    into a database tuple.
    """

    return (
        record.phantom_id,
        record.roi_id,
        record.area,
        record.mean,
        record.stddev,
        record.minimum,
        record.maximum,
    )

# ==========================================================
# Import
# ==========================================================

def import_reference_intensity_measurements() -> None:
    """
    Imports reference intensity measurements.
    """

    with get_connection() as connection:

        cursor = connection.cursor()

        cursor.execute("""
            SELECT COUNT(*)
            FROM reference_intensity_measurements
        """)

        if cursor.fetchone()[0] > 0:
            raise RuntimeError(
                "Table 'reference_intensity_measurements' already contains data."
            )

        phantom_id = load_reference_phantom_id(
            cursor,
        )

        roi_lookup = load_roi_lookup(
            cursor,
            phantom_id,
        )

        records = build_reference_intensity_records(
            csv_path=REFERENCE_INTENSITY_FILE,
            phantom_id=phantom_id,
            roi_lookup=roi_lookup,
        )

        cursor.executemany(
            """
            INSERT INTO reference_intensity_measurements (
                phantom_id,
                roi_id,
                area,
                mean,
                stddev,
                min,
                max
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            [
                reference_intensity_to_tuple(record)
                for record in records
            ],
        )

        connection.commit()

    print(
        f"Imported {len(records)} reference intensity measurements."
    )


if __name__ == "__main__":
    import_reference_intensity_measurements()

