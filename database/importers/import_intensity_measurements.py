from pathlib import Path

from database.csv_utils import read_intensity_csv
from database.db import get_connection
from database.import_helpers import (
    get_processed_image_id,
    get_roi_id,
    load_phantom_id,
    load_processed_image_lookup,
    load_roi_lookup,
)
from database.models import IntensityMeasurementRecord
from database.phantoms.ct_phantom import CT_PHANTOM
from database.utils import (
    collect_intensity_files,
    find_matching_edge_file,
    parse_processing_filename,
)


# ==========================================================
# Record builders


def build_intensity_records(
    intensity_file: Path,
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
) -> list[IntensityMeasurementRecord]:

    """
    Builds intensity measurement records
    from one intensity CSV file.
    """

    edge_file = find_matching_edge_file(
        intensity_file,
    )

    config = parse_processing_filename(
        intensity_file,
        edge_file,
    )

    dataframe = read_intensity_csv(
        intensity_file,
    )

    records = []

    for _, row in dataframe.iterrows():

        processed_image_id = get_processed_image_id(
            lookup=processed_lookup,
            filename=row["Image"],
            method_name=config.method_name,
            noise_level=config.noise_level,
            parameter_value=config.parameter_value,
            source_file=intensity_file.name,
        )

        roi_id = get_roi_id(
            roi_lookup,
            str(row["ROI"]),
        )

        records.append(
            IntensityMeasurementRecord(
                processed_image_id=processed_image_id,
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


def intensity_record_to_tuple(
    record: IntensityMeasurementRecord,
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
    Converts an intensity measurement record into
    a tuple for database insertion.
    """

    return (
        record.processed_image_id,
        record.roi_id,
        record.area,
        record.mean,
        record.stddev,
        record.minimum,
        record.maximum,
    )


# ==========================================================
# Import


def import_intensity_measurements() -> None:
    """
    Imports intensity measurements into the database.
    """

    intensity_files = collect_intensity_files()

    with get_connection() as connection:

        cursor = connection.cursor()

        processed_lookup = load_processed_image_lookup(
            cursor,
        )

        cursor.execute("""
            SELECT COUNT(*)
            FROM intensity_measurements
        """)

        if cursor.fetchone()[0] > 0:
            raise RuntimeError(
                "Table 'intensity_measurements' already contains data.\n"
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

        intensity_records = []

        for intensity_file in intensity_files:

            records = build_intensity_records(
                intensity_file,
                processed_lookup,
                roi_lookup,
            )

            intensity_records.extend(
                records,
            )

            print(
                f"{intensity_file.name}: "
                f"{len(records)} records"
            )

        cursor.executemany(
            """
            INSERT INTO intensity_measurements (
                processed_image_id,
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
                intensity_record_to_tuple(
                    record,
                )
                for record in intensity_records
            ],
        )

        connection.commit()

    print()
    print(
        f"Imported {len(intensity_records)} intensity measurements."
    )


if __name__ == "__main__":
    import_intensity_measurements()