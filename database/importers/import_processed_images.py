from database.db import get_connection

from database.models import ProcessedImageRecord

from database.utils import (
    build_processed_filepath,
)

# ==========================================================
# Queries


def load_images(cursor):
    """
    Returns all noisy images.
    """

    cursor.execute("""
        SELECT
            image_id,
            noise_level,
            filename

        FROM images

        ORDER BY
            noise_level,
            image_number
    """)

    return cursor.fetchall()


def load_processing_configs(cursor):
    """
    Returns all processing configurations.
    """

    cursor.execute("""
        SELECT
            pc.config_id,
            pc.noise_level,
            pc.parameter_value,
            dm.name AS method_name

        FROM processing_configs pc

        JOIN denoising_methods dm
            ON pc.method_id = dm.method_id

        ORDER BY
            pc.noise_level,
            dm.name,
            pc.parameter_value
    """)

    return cursor.fetchall()


# ==========================================================
# Record builders


def build_processed_images(
    images,
    configs,
) -> list[ProcessedImageRecord]:
    """
    Builds processed image records.
    """

    records = []

    for image in images:

        for config in configs:

            if (
                image["noise_level"]
                != config["noise_level"]
            ):
                continue

            records.append(
                ProcessedImageRecord(
                    image_id=image["image_id"],
                    config_id=config["config_id"],
                    processed_image_path=build_processed_filepath(
                        method_name=config["method_name"],
                        noise_level=image["noise_level"],
                        parameter_value=config["parameter_value"],
                        filename=image["filename"],
                    ),
                )
            )

    return records


# ==========================================================
# Database conversion


def processed_image_to_tuple(
    record: ProcessedImageRecord,
) -> tuple[
    int,
    int,
    str,
]:
    """
    Converts a processed image record into
    a tuple for database insertion.
    """

    return (
        record.image_id,
        record.config_id,
        record.processed_image_path,
    )


# ==========================================================
# Import


def import_processed_images() -> None:
    """
    Imports processed images into the database.
    """

    with get_connection() as connection:

        cursor = connection.cursor()

        cursor.execute("""
            SELECT COUNT(*)
            FROM processed_images
        """)

        if cursor.fetchone()[0] > 0:
            raise RuntimeError(
                "Table 'processed_images' already contains data."
            )

        images = load_images(
            cursor,
        )

        configs = load_processing_configs(
            cursor,
        )

        processed_images = build_processed_images(
            images,
            configs,
        )

        cursor.executemany(
            """
            INSERT INTO processed_images (
                image_id,
                config_id,
                processed_image_path
            )
            VALUES (?, ?, ?)
            """,
            [
                processed_image_to_tuple(
                    record,
                )
                for record in processed_images
            ],
        )

        connection.commit()

    print(
        f"Imported {len(processed_images)} processed images."
    )


if __name__ == "__main__":
    import_processed_images()


