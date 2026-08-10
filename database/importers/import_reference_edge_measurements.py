from pathlib import Path

from database.db import get_connection
from database.import_helpers import (
    get_roi_id,
    load_reference_phantom_id,
    load_roi_lookup,
)
from database.csv_utils import (
    read_reference_edge_csv,
)
from database.models import ReferenceEdgeMeasurementRecord
from database.utils import REFERENCE_EDGE_FILE

# ==========================================================
# Record builders
# ==========================================================

def build_reference_edge_records(
    csv_path: Path,
    phantom_id: int,
    roi_lookup: dict[str, int],
) -> list[ReferenceEdgeMeasurementRecord]:
    """
    Builds reference edge measurement records.
    """

    dataframe = read_reference_edge_csv(
        csv_path,
    )

    records = []

    for _, row in dataframe.iterrows():

        roi_id = get_roi_id(
            roi_lookup,
            str(row["ROI"]),
        )

        records.append(
            ReferenceEdgeMeasurementRecord(
                phantom_id=phantom_id,
                roi_id=roi_id,
                max_gradient=float(row["MaxGradient"]),
            )
        )

    return records

# ==========================================================
# Database conversion
# ==========================================================

def reference_edge_to_tuple(
    record: ReferenceEdgeMeasurementRecord,
) -> tuple[
    int,
    int,
    float,
]:
    """
    Converts a reference edge measurement
    into a database tuple.
    """

    return (
        record.phantom_id,
        record.roi_id,
        record.max_gradient,
    )


# ==========================================================
# Import
# ==========================================================

def import_reference_edge_measurements() -> None:
    """
    Imports reference edge measurements.
    """

    with get_connection() as connection:

        cursor = connection.cursor()

        cursor.execute("""
            SELECT COUNT(*)
            FROM reference_edge_measurements
        """)

        if cursor.fetchone()[0] > 0:
            raise RuntimeError(
                "Table 'reference_edge_measurements' already contains data."
            )

        phantom_id = load_reference_phantom_id(
            cursor,
        )

        roi_lookup = load_roi_lookup(
            cursor,
            phantom_id,
        )

        records = build_reference_edge_records(
            csv_path=REFERENCE_EDGE_FILE,
            phantom_id=phantom_id,
            roi_lookup=roi_lookup,
        )

        cursor.executemany(
            """
            INSERT INTO reference_edge_measurements (
                phantom_id,
                roi_id,
                max_gradient
            )
            VALUES (?, ?, ?)
            """,
            [
                reference_edge_to_tuple(record)
                for record in records
            ],
        )

        connection.commit()

    print(
        f"Imported {len(records)} reference edge measurements."
    )


if __name__ == "__main__":
    import_reference_edge_measurements()

