from pathlib import Path

from database.csv_utils import read_edge_csv
from database.db import get_connection
from database.import_helpers import (
    get_processed_image_id,
    get_roi_id,
    load_phantom_id,
    load_processed_image_lookup,
    load_roi_lookup,
)
from database.models import EdgeMeasurementRecord
from database.phantoms.ct_phantom import CT_PHANTOM
from database.utils import (
    collect_edge_files,
    find_matching_intensity_file,
    parse_processing_filename,
)


# ==========================================================
# Record builders


def build_edge_records(
    edge_file: Path,
    processed_lookup: dict[
        tuple[
            str,
            str,
            int,
            float,
        ],
        int,
    ],
    roi_lookup: dict[str, int],
) -> list[EdgeMeasurementRecord]:
    """
    Builds edge statistics records from one edge CSV file.
    """

    intensity_file = find_matching_intensity_file(
        edge_file,
    )

    config = parse_processing_filename(
        intensity_file,
        edge_file,
    )

    dataframe = read_edge_csv(
        edge_file,
    )

    records = []

    for _, row in dataframe.iterrows():

        processed_image_id = get_processed_image_id(
            lookup=processed_lookup,
            filename=row["Image"],
            method_name=config.method_name,
            noise_level=config.noise_level,
            parameter_value=config.parameter_value,
            source_file=edge_file.name,
        )

        roi_id = get_roi_id(
            roi_lookup,
            str(row["ROI"]),
        )

        records.append(
            EdgeMeasurementRecord(
                processed_image_id=processed_image_id,
                roi_id=roi_id,
                max_gradient=float(
                    row["MaxGradient"]
                ),
            )
        )

    return records


# ==========================================================
# Database conversion


def edge_record_to_tuple(
    record: EdgeMeasurementRecord,
) -> tuple[
    int,
    int,
    float,
]:
    """
    Converts an edge statistics record into
    a tuple for database insertion.
    """

    return (
        record.processed_image_id,
        record.roi_id,
        record.max_gradient,
    )


# ==========================================================
# Import


def import_edge_measurements() -> None:
    """
    Imports edge measurements into the database.
    """

    edge_files = collect_edge_files()

    with get_connection() as connection:

        cursor = connection.cursor()

        processed_lookup = load_processed_image_lookup(
            cursor,
        )

        cursor.execute("""
            SELECT COUNT(*)
            FROM edge_measurements
        """)

        if cursor.fetchone()[0] > 0:
            raise RuntimeError(
                "Table 'edge_measurements' already contains data.\n"
                "Clear the table before importing again."
            )

        phantom_id = load_phantom_id(
            cursor,
            CT_PHANTOM.phantom.name,
        )

        roi_lookup = load_roi_lookup(
            cursor,
            phantom_id,
        )

        edge_records = []

        for edge_file in edge_files:

            records = build_edge_records(
                edge_file,
                processed_lookup,
                roi_lookup,
            )

            edge_records.extend(
                records,
            )

            print(
                f"{edge_file.name}: "
                f"{len(records)} records"
            )

        cursor.executemany(
            """
            INSERT INTO edge_measurements (
                processed_image_id,
                roi_id,
                max_gradient
            )
            VALUES (?, ?, ?)
            """,
            [
                edge_record_to_tuple(
                    record,
                )
                for record in edge_records
            ],
        )

        connection.commit()

    print()

    print(
        f"Imported {len(edge_records)} edge measurements."
    )


if __name__ == "__main__":
    import_edge_measurements()