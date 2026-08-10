from pathlib import Path
from database.models import ImageRecord, ProcessingConfigRecord

# ==========================================================
# Paths

DATABASE_DIR = Path(__file__).resolve().parent

PROJECT_ROOT = DATABASE_DIR.parent

RAW_DATA_DIR = PROJECT_ROOT / "raw_data"

NOISY_IMAGES_DIR = RAW_DATA_DIR / "noisy"

MEASUREMENTS_DIR = RAW_DATA_DIR / "measurements"

INTENSITY_MEASUREMENTS_DIR = MEASUREMENTS_DIR / "intensity"

EDGE_MEASUREMENTS_DIR = MEASUREMENTS_DIR / "edge"

PHANTOM_DIR = RAW_DATA_DIR / "phantom"

REFERENCE_INTENSITY_FILE = PHANTOM_DIR / "results_phantom.csv"

REFERENCE_EDGE_FILE = PHANTOM_DIR / "resultsedge_phantom.csv"

# ==========================================================
# Processing methods

METHODS = {
    "gaussian": {
        "display_name": "Gaussian",
        "parameter": "sigma",
        "directory": "gaussian",
        "order": 0,
    },
    "median": {
        "display_name": "Median",
        "parameter": "kernel",
        "directory": "median",
        "order": 1,
    },
    "mean": {
        "display_name": "Mean",
        "parameter": "kernel",
        "directory": "mean",
        "order": 2,
    },
    "rdunet": {
        "display_name": "RDU-Net",
        "parameter": None,
        "directory": "cnn/rdunet",
        "order": 3,
    },
}

# =========================================================
# Processing methods utilities

def get_display_name(method: str) -> str:
    """
    Returns the human-readable name
    of a denoising method.
    """

    try:
        return METHODS[method]["display_name"]

    except KeyError as error:
        raise ValueError(
            f"Unknown denoising method: {method}"
        ) from error


def get_parameter_name(method: str) -> str | None:
    """
    Returns the configurable parameter
    of a denoising method.
    """

    try:
        return METHODS[method]["parameter"]

    except KeyError as error:
        raise ValueError(
            f"Unknown denoising method: {method}"
        ) from error


def get_method_order(method: str) -> int:
    """
    Returns the display order
    of a denoising method.
    """

    try:
        return METHODS[method]["order"]

    except KeyError as error:
        raise ValueError(
            f"Unknown denoising method: {method}"
        ) from error

# ==========================================================
# Image utilities


def collect_images() -> list[Path]:
    """
    Returns all noisy images sorted by
    noise level and image number.
    """

    image_paths = list(NOISY_IMAGES_DIR.rglob("*.tif"))

    return sorted(
        image_paths,
        key=lambda path: parse_image_filename(path)
    )


def parse_image_filename(image_path: Path) -> tuple[int, int]:
    """
    Example:
        noise_15_7.tif

    Returns:
        (15, 7)
    """

    parts = image_path.stem.split("_")

    if len(parts) != 3 or parts[0] != "noise":
        raise ValueError(
            f"Invalid filename: {image_path.name}"
        )

    noise_level = int(parts[1])
    image_number = int(parts[2])

    return noise_level, image_number


# ==========================================================
# Processing filename utilities


def is_processing_file(file_path: Path) -> bool:
    """
    Returns True if the file represents
    a denoising configuration.
    """

    parts = file_path.stem.split("_")

    return len(parts) >= 4  


def processing_sort_key(path: Path) -> tuple[int, int, float]:
    """
    Returns a sorting key for processing files.

    Files are sorted by:
        1. noise level
        2. denoising method
        3. parameter value
    """

    parts = path.stem.split("_")

    _, _, noise_level, method = parts[:4]

    order = METHODS[method]["order"]

    if METHODS[method]["parameter"] is None:
        parameter = 0.0
    else:
        parameter = float(parts[5])

    return (
        int(noise_level),
        order,
        parameter,
    )


def parse_processing_filename(
    intensity_file: Path,
    edge_file: Path,
) -> ProcessingConfigRecord:
    """
    Parses processing configuration
    from measurement filenames.
    """

    parts = intensity_file.stem.split("_")

    if len(parts) < 4:
        raise ValueError(
            f"Invalid filename: {intensity_file.name}"
        )

    _, _, noise_level, method = parts[:4]

    if method not in METHODS:
        raise ValueError(
            f"Unknown method: {method}"
        )

    method_info = METHODS[method]

    technical_name = method
    expected_parameter = method_info["parameter"]

    if expected_parameter is None:

        parameter_name = None
        parameter_value = None

    else:

        if len(parts) != 6:
            raise ValueError(
                f"Invalid filename: {intensity_file.name}"
            )

        parameter_name = parts[4]

        if parameter_name != expected_parameter:
            raise ValueError(
                f"{technical_name} expects '{expected_parameter}', "
                f"got '{parameter_name}'."
            )

        parameter_value = float(parts[5])

    return ProcessingConfigRecord(
        method_name=technical_name,
        noise_level=int(noise_level),
        parameter_name=parameter_name,
        parameter_value=parameter_value,
        intensity_filepath=intensity_file.relative_to(PROJECT_ROOT).as_posix(),
        edge_filepath=edge_file.relative_to(PROJECT_ROOT).as_posix(),
    )

# ==========================================================
# Measurement file collection


def collect_intensity_files() -> list[Path]:
    """
    Returns all intensity measurement files.
    """

    intensity_files = [
        file
        for file in INTENSITY_MEASUREMENTS_DIR.glob("*.csv")
        if is_processing_file(file)
    ]

    return sorted(
        intensity_files,
        key=processing_sort_key,
    )


def collect_edge_files() -> list[Path]:
    """
    Returns all edge measurement files.
    """

    edge_files = [
        file
        for file in EDGE_MEASUREMENTS_DIR.glob("*.csv")
        if is_processing_file(file)
    ]

    return sorted(
        edge_files,
        key=processing_sort_key,
    )


# ==========================================================
# Measurement file matching


def _find_matching_file(
    source_file: Path,
    source_prefix: str,
    target_prefix: str,
    target_directory: Path,
) -> Path:
    """
    Returns the corresponding file by replacing the filename prefix
    and searching in the target directory.
    """

    target_filename = source_file.name.replace(
        source_prefix,
        target_prefix,
        1,
    )

    target_file = target_directory / target_filename

    if not target_file.exists():
        raise FileNotFoundError(
            f"Matching file not found:\n{target_file}"
        )

    return target_file


def find_matching_edge_file(intensity_file: Path) -> Path:
    """
    Returns the corresponding edge measurement file.
    """

    return _find_matching_file(
        source_file=intensity_file,
        source_prefix="results_",
        target_prefix="resultsedge_",
        target_directory=EDGE_MEASUREMENTS_DIR,
    )


def find_matching_intensity_file(edge_file: Path) -> Path:
    """
    Returns the corresponding intensity measurement file.
    """

    return _find_matching_file(
        source_file=edge_file,
        source_prefix="resultsedge_",
        target_prefix="results_",
        target_directory=INTENSITY_MEASUREMENTS_DIR,
    )


# ==========================================================
# Processed image utilities


def build_processed_filepath(
    method_name: str,
    noise_level: int,
    parameter_value: float | None,
    filename: str,
) -> str:
    """
    Builds the relative path to a processed image.
    """

    method = method_name.lower()

    method_config = METHODS[method]

    directory = method_config["directory"]
    parameter_name = method_config["parameter"]

    base_path = (
        Path("processed_data")
        / directory
        / f"noise_{noise_level}"
    )

    if parameter_name is None:

        path = (
            base_path
            / filename
        )

    else:

        if parameter_value.is_integer():
            parameter = str(
                int(parameter_value)
            )
        else:
            parameter = str(
                parameter_value
            )

        path = (
            base_path
            / f"{parameter_name}_{parameter}"
            / filename
        )

    return path.as_posix()

