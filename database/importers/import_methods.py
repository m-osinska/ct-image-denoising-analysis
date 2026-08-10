from database.db import get_connection
from database.models import DenoisingMethodRecord


METHODS = [
    DenoisingMethodRecord(
        name="gaussian",
        category="classical",
    ),
    DenoisingMethodRecord(
        name="median",
        category="classical",
    ),
    DenoisingMethodRecord(
        name="mean",
        category="classical",
    ),
    DenoisingMethodRecord(
        name="rdunet",
        category="deep_learning",
    ),

]


# ==========================================================
# Record builders


def build_methods() -> list[DenoisingMethodRecord]:
    """
    Builds denoising method records.
    """

    return METHODS


# ==========================================================
# Database conversion


def method_to_tuple(
    method: DenoisingMethodRecord,
) -> tuple[
    str,
    str,
]:
    """
    Converts a denoising method record into
    a tuple for database insertion.
    """

    return (
        method.name,
        method.category,
    )


# ==========================================================
# Import


def import_methods() -> None:
    """
    Imports denoising methods into the database.
    """

    with get_connection() as connection:

        cursor = connection.cursor()

        cursor.execute("""
            SELECT COUNT(*)
            FROM denoising_methods
        """)

        if cursor.fetchone()[0] > 0:
            raise RuntimeError(
                "Table 'denoising_methods' already contains data."
            )

        methods = build_methods()

        cursor.executemany(
            """
            INSERT INTO denoising_methods (
                name,
                category
            )
            VALUES (?, ?)
            """,
            [
                method_to_tuple(method)
                for method in methods
            ],
        )

        connection.commit()

    print(
        f"Imported {len(methods)} denoising methods."
    )


if __name__ == "__main__":
    import_methods()