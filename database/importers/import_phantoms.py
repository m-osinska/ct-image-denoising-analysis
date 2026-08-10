from database.db import get_connection

from database.models import PhantomRecord
from database.phantoms.ct_phantom import CT_PHANTOM


# ==========================================================
# Record builders


def build_phantoms() -> list[PhantomRecord]:
    """
    Builds phantom records.
    """

    return [
        CT_PHANTOM.phantom,
    ]


# ==========================================================
# Database conversion


def phantom_to_tuple(
    phantom: PhantomRecord,
) -> tuple[
    str,
    int,
    int,
    str,
]:
    """
    Converts a phantom record into
    a tuple for database insertion.
    """

    return (
        phantom.name,
        phantom.width,
        phantom.height,
        phantom.reference_image_path,
    )


# ==========================================================
# Import


def import_phantoms() -> None:
    """
    Imports phantom definitions into the database.
    """

    with get_connection() as connection:

        cursor = connection.cursor()

        cursor.execute("""
            SELECT COUNT(*)
            FROM phantoms
        """)

        if cursor.fetchone()[0] > 0:
            raise RuntimeError(
                "Table 'phantoms' already contains data."
            )

        phantoms = build_phantoms()

        cursor.executemany(
            """
            INSERT INTO phantoms (
                name,
                width,
                height,
                reference_image_path
            )
            VALUES (?, ?, ?, ?)
            """,
            [
                phantom_to_tuple(
                    phantom,
                )
                for phantom in phantoms
            ],
        )

        connection.commit()

    print(
        f"Imported {len(phantoms)} phantom(s)."
    )


if __name__ == "__main__":
    import_phantoms()


    