from database.db import get_connection

DATABASE_TABLES = (
    "denoising_methods",
    "phantoms",
    "roi_definitions",

    "reference_intensity_measurements",
    "reference_edge_measurements",

    "images",
    "processing_configs",
    "processed_images",

    "intensity_measurements",
    "edge_measurements",
)
# ==========================================================
# Queries
# ==========================================================


def get_table_counts(cursor) -> list[tuple[str, int]]:
    """
    Returns the number of records stored
    in each database table.
    """

    tables = DATABASE_TABLES

    counts = []

    for table in tables:

        cursor.execute(
            f"""
            SELECT COUNT(*)
            FROM {table}
            """
        )

        counts.append(
            (
                table,
                cursor.fetchone()[0],
            )
        )

    return counts


# ==========================================================
# Display
# ==========================================================


def print_database_summary(
    table_counts: list[tuple[str, int]],
) -> None:
    """
    Prints a database summary.
    """

    print()
    print("=" * 60)
    print("DATABASE SUMMARY")
    print("=" * 60)

    for table, count in table_counts:

        print(
            f"{table:.<35}{count:>6}"
        )

    print("=" * 60)


# ==========================================================
# Verification
# ==========================================================


def verify_database() -> None:
    """
    Prints a summary of the current database.
    """

    with get_connection() as connection:

        cursor = connection.cursor()

        table_counts = get_table_counts(
            cursor,
        )

    print_database_summary(
        table_counts,
    )


if __name__ == "__main__":
    verify_database()