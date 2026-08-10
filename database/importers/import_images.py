from pathlib import Path
from database.db import get_connection
from database.import_helpers import load_phantom_id
from database.models import ImageRecord
from database.phantoms.ct_phantom import CT_PHANTOM
from database.utils import (
    PROJECT_ROOT,
    collect_images,
    parse_image_filename,
)


# ==========================================================
# Record builders


def build_image_record(
    image_path: Path,
    phantom_id: int,
) -> ImageRecord:
    """
    Builds an ImageRecord from a noisy image.
    """

    noise_level, image_number = parse_image_filename(
        image_path,
    )

    filepath = image_path.relative_to(
        PROJECT_ROOT,
    ).as_posix()

    return ImageRecord(
        phantom_id=phantom_id,
        noise_level=noise_level,
        image_number=image_number,
        filename=image_path.name,
        filepath=filepath,
    )


# ==========================================================
# Database conversion


def image_record_to_tuple(
    image: ImageRecord,
) -> tuple[
    int,
    int,
    int,
    str,
    str,
]:
    """
    Converts an ImageRecord into
    a tuple for database insertion.
    """

    return (
        image.phantom_id,
        image.noise_level,
        image.image_number,
        image.filename,
        image.filepath,
    )


# ==========================================================
# Import


def import_images() -> None:
    """
    Imports noisy images into the database.
    """

    with get_connection() as connection:

        cursor = connection.cursor()

        cursor.execute("""
            SELECT COUNT(*)
            FROM images
        """)

        if cursor.fetchone()[0] > 0:
            raise RuntimeError(
                "Table 'images' already contains data."
            )

        phantom_id = load_phantom_id(
            cursor,
            CT_PHANTOM.phantom.name,
        )

        image_records = [
            build_image_record(
                image_path,
                phantom_id,
            )
            for image_path in collect_images()
        ]

        cursor.executemany(
            """
            INSERT INTO images (
                phantom_id,
                noise_level,
                image_number,
                filename,
                filepath
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            [
                image_record_to_tuple(record)
                for record in image_records
            ],
        )

        connection.commit()

    print(
        f"Imported {len(image_records)} images."
    )


if __name__ == "__main__":
    import_images()