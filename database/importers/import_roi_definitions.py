from database.db import get_connection
from database.models import ROIDefinitionRecord
from database.import_helpers import load_phantom_id
from database.phantoms.ct_phantom import CT_PHANTOM

# ==========================================================
# Record builders


def build_homogeneous_roi_definitions(
    phantom_id: int,
) -> list[ROIDefinitionRecord]:
    """
    Builds homogeneous ROI definitions.
    """

    return [
        ROIDefinitionRecord(
            phantom_id=phantom_id,
            roi_label=roi_label,
            roi_type="homogeneous",
            nominal_intensity=float(nominal_intensity),
            left_nominal_intensity=None,
            right_nominal_intensity=None,
        )
        for roi_label, nominal_intensity
        in CT_PHANTOM.homogeneous_rois
    ]


def build_edge_roi_definitions(
    phantom_id: int,
) -> list[ROIDefinitionRecord]:
    """
    Builds edge ROI definitions.
    """

    return [
        ROIDefinitionRecord(
            phantom_id=phantom_id,
            roi_label=roi_label,
            roi_type="edge",
            nominal_intensity=None,
            left_nominal_intensity=float(left_value),
            right_nominal_intensity=float(right_value),
        )
        for (
            roi_label,
            left_value,
            right_value,
        ) in CT_PHANTOM.edge_rois
    ]


def build_roi_definitions(
    phantom_id: int,
) -> list[ROIDefinitionRecord]:
    """
    Builds all ROI definitions for the selected phantom.
    """

    return [
        *build_homogeneous_roi_definitions(
            phantom_id,
        ),
        *build_edge_roi_definitions(
            phantom_id,
        ),
    ]


# ==========================================================
# Database conversion


def roi_definition_to_tuple(
    roi: ROIDefinitionRecord,
) -> tuple[
    int,
    str,
    str,
    float | None,
    float | None,
    float | None,
]:    
    """
    Converts a ROI definition record into
    a tuple for database insertion.
    """

    return (
        roi.phantom_id,
        roi.roi_label,
        roi.roi_type,
        roi.nominal_intensity,
        roi.left_nominal_intensity,
        roi.right_nominal_intensity,
    )


# ==========================================================
# Import


def import_roi_definitions() -> None:
    """
    Imports ROI definitions into the database.
    """

    with get_connection() as connection:

        cursor = connection.cursor()

        cursor.execute("""
            SELECT COUNT(*)
            FROM roi_definitions
        """)

        if cursor.fetchone()[0] > 0:
            raise RuntimeError(
                "Table 'roi_definitions' already contains data."
            )

        phantom_id = load_phantom_id(
            cursor,
            CT_PHANTOM.phantom.name,
        )

        roi_definitions = build_roi_definitions(
            phantom_id,
        )

        cursor.executemany(
            """
            INSERT INTO roi_definitions (
                phantom_id,
                roi_label,
                roi_type,
                nominal_intensity,
                left_nominal_intensity,
                right_nominal_intensity
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            [
                roi_definition_to_tuple(roi)
                for roi in roi_definitions
            ],
        )

        connection.commit()

    print(
        f"Imported {len(roi_definitions)} ROI definitions."
    )


if __name__ == "__main__":
    import_roi_definitions()


