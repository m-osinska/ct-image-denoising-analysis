from database.db import get_connection
import sqlite3
from database.phantoms.ct_phantom import CT_PHANTOM

# ==========================================================
# Phantom


def load_phantom_id(
    cursor: sqlite3.Cursor,
    phantom_name: str,
) -> int:
    """
    Returns the database ID of a phantom.
    """

    cursor.execute(
        """
        SELECT phantom_id
        FROM phantoms
        WHERE name = ?
        """,
        (phantom_name,),
    )

    row = cursor.fetchone()

    if row is None:
        raise RuntimeError(
            f"Unknown phantom: {phantom_name}"
        )

    return row["phantom_id"]


def load_reference_phantom_id(
    cursor: sqlite3.Cursor,
) -> int:
    """
    Returns the database ID of the reference phantom.
    """

    return load_phantom_id(
        cursor,
        CT_PHANTOM.phantom.name,
    )


# ==========================================================
# Denoising methods


def load_method_lookup(
    cursor: sqlite3.Cursor,
) -> dict[str, int]:
    """
    Returns a mapping:

        method_name -> method_id
    """

    cursor.execute("""
        SELECT
            method_id,
            name
        FROM denoising_methods
    """)

    return {
        row["name"]: row["method_id"]
        for row in cursor.fetchall()
    }


def get_method_id(
    lookup: dict[str, int],
    method_name: str,
) -> int:
    """
    Returns method_id for a denoising method.
    """

    if method_name not in lookup:
        raise ValueError(
            f"Unknown denoising method: {method_name}"
        )

    return lookup[method_name]


# ==========================================================
# Images


def load_image_lookup(
    cursor: sqlite3.Cursor,
) -> dict[tuple[int, int], int]:
    """
    Returns a mapping:

        (noise_level, image_number) -> image_id
    """

    cursor.execute("""
        SELECT
            image_id,
            noise_level,
            image_number
        FROM images
    """)

    return {
        (
            row["noise_level"],
            row["image_number"],
        ): row["image_id"]
        for row in cursor.fetchall()
    }


def get_image_id(
    lookup: dict[tuple[int, int], int],
    noise_level: int,
    image_number: int,
) -> int:
    """
    Returns image_id for a noisy image.
    """

    key = (
        noise_level,
        image_number,
    )

    if key not in lookup:
        raise ValueError(
            "No matching image found:\n"
            f"  noise level: {noise_level}\n"
            f"  image number: {image_number}"
        )

    return lookup[key]


# ==========================================================
# Processing configurations


def load_processing_config_lookup(
    cursor: sqlite3.Cursor,
) -> dict[tuple[str, int, float], int]:
    """
    Returns a mapping:

        (
            method_name,
            noise_level,
            parameter_value
        )

    to

        config_id
    """

    cursor.execute("""
        SELECT
            pc.config_id,
            dm.name AS method_name,
            pc.noise_level,
            pc.parameter_value

        FROM processing_configs pc

        JOIN denoising_methods dm
            ON pc.method_id = dm.method_id
    """)

    return {
        (
            row["method_name"],
            row["noise_level"],
            row["parameter_value"],
        ): row["config_id"]
        for row in cursor.fetchall()
    }


def get_processing_config_id(
    lookup: dict[tuple[str, int, float], int],
    method_name: str,
    noise_level: int,
    parameter_value: float,
) -> int:
    """
    Returns config_id for a processing configuration.
    """

    key = (
        method_name,
        noise_level,
        parameter_value,
    )

    if key not in lookup:
        raise ValueError(
            "No matching processing configuration found:\n"
            f"  method: {method_name}\n"
            f"  noise level: {noise_level}\n"
            f"  parameter value: {parameter_value}"
        )

    return lookup[key]


# ==========================================================
# Processed images


def load_processed_image_lookup(
    cursor: sqlite3.Cursor,
) -> dict[
    tuple[
        str,
        str,
        int,
        float,
    ],
    int,
]:
    """
    Returns a mapping:

    (
        filename,
        method_name,
        noise_level,
        parameter_value,
    )

    to

        processed_image_id
    """

    cursor.execute("""
        SELECT
            pi.processed_image_id,
            i.filename,
            dm.name,
            pc.noise_level,
            pc.parameter_value
        FROM processed_images pi
        JOIN images i
            ON pi.image_id = i.image_id
        JOIN processing_configs pc
            ON pi.config_id = pc.config_id
        JOIN denoising_methods dm
            ON pc.method_id = dm.method_id
    """)

    return {
        (
            filename,
            method_name,
            noise_level,
            parameter_value,
        ): processed_image_id
        for (
            processed_image_id,
            filename,
            method_name,
            noise_level,
            parameter_value,
        ) in cursor.fetchall()
    }


def get_processed_image_id(
    lookup: dict[tuple[str, str, int, float], int],
    filename: str,
    method_name: str,
    noise_level: int,
    parameter_value: float,
    source_file: str,
) -> int:
    """
    Returns processed_image_id for a processed image.
    """

    key = (
        filename,
        method_name,
        noise_level,
        parameter_value,
    )

    if key not in lookup:
        raise ValueError(
            "No matching processed image found:\n"
            f"  source file: {source_file}\n"
            f"  image: {filename}\n"
            f"  method: {method_name}\n"
            f"  noise level: {noise_level}\n"
            f"  parameter value: {parameter_value}"
        )

    return lookup[key]


# ==========================================================
# ROI definitions


def load_roi_lookup(
    cursor: sqlite3.Cursor,
    phantom_id: int,
) -> dict[str, int]:
    """
    Returns a mapping:

        roi_label -> roi_id
    """

    cursor.execute(
        """
        SELECT
            roi_id,
            roi_label

        FROM roi_definitions

        WHERE phantom_id = ?
        """,
        (phantom_id,),
    )

    return {
        row["roi_label"]: row["roi_id"]
        for row in cursor.fetchall()
    }


def get_roi_id(
    lookup: dict[str, int],
    roi_label: str,
) -> int:
    """
    Returns roi_id for a ROI definition.
    """

    if roi_label not in lookup:
        raise ValueError(
            f"Unknown ROI: {roi_label}"
        )

    return lookup[roi_label]


