from database.db import get_connection

from database.import_helpers import (
    get_method_id,
    load_method_lookup,
)

from database.models import ProcessingConfigRecord

from database.utils import (
    collect_intensity_files,
    find_matching_edge_file,
    parse_processing_filename,
)

# ==========================================================
# Record builders


def build_processing_configs() -> list[ProcessingConfigRecord]:
    """
    Builds processing configurations
    from measurement filenames.
    """

    return [
        parse_processing_filename(
            intensity_file,
            find_matching_edge_file(
                intensity_file,
            ),
        )
        for intensity_file in collect_intensity_files()
    ]


# ==========================================================
# Database conversion


def processing_config_to_tuple(
    config: ProcessingConfigRecord,
    method_lookup: dict[str, int],
) -> tuple[
    int,
    int,
    float | None,
    str,
    str,
]:
    """
    Converts a processing configuration into
    a tuple for database insertion.
    """

    return (
        get_method_id(
            method_lookup,
            config.method_name,
        ),
        config.noise_level,
        config.parameter_value,
        config.intensity_filepath,
        config.edge_filepath,
    )


# ==========================================================
# Import


def import_processing_configs() -> None:
    """
    Imports processing configurations
    into the database.
    """

    with get_connection() as connection:

        cursor = connection.cursor()

        cursor.execute("""
            SELECT COUNT(*)
            FROM processing_configs
        """)

        if cursor.fetchone()[0] > 0:
            raise RuntimeError(
                "Table 'processing_configs' already contains data."
            )

        method_lookup = load_method_lookup(
            cursor,
        )

        configs = build_processing_configs()

        cursor.executemany(
            """
            INSERT INTO processing_configs (
                method_id,
                noise_level,
                parameter_value,
                source_intensity_file,
                source_edge_file
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            [
                processing_config_to_tuple(
                    config,
                    method_lookup,
                )
                for config in configs
            ],
        )

        connection.commit()

    print(
        f"Imported {len(configs)} processing configurations."
    )


if __name__ == "__main__":
    import_processing_configs()