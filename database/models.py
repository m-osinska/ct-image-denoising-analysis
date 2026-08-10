from dataclasses import dataclass


# ==========================================================
# Images


@dataclass(slots=True)
class ImageRecord:
    """
    Represents one noisy image.
    """

    phantom_id: int

    noise_level: int
    image_number: int

    filename: str
    filepath: str


@dataclass(slots=True)
class ProcessedImageRecord:
    """
    Represents one processed image.
    """

    image_id: int
    config_id: int

    processed_image_path: str


# ==========================================================
# Processing


@dataclass(slots=True)
class ProcessingConfigRecord:
    """
    Represents one denoising configuration.
    """

    method_name: str

    noise_level: int

    parameter_name: str | None
    parameter_value: float | None

    intensity_filepath: str
    edge_filepath: str


@dataclass(slots=True)
class DenoisingMethodRecord:
    """
    Represents one denoising method.
    """

    name: str
    category: str


# ==========================================================
# Phantom


@dataclass(slots=True)
class PhantomRecord:
    """
    Represents one phantom.
    """

    name: str

    width: int
    height: int

    reference_image_path: str


@dataclass(slots=True)
class ROIDefinitionRecord:
    """
    Represents one ROI definition.
    """

    phantom_id: int

    roi_label: str
    roi_type: str
    # Used only for homogeneous ROIs
    nominal_intensity: float | None
    # Used only for edge ROIs
    left_nominal_intensity: float | None
    right_nominal_intensity: float | None


@dataclass(slots=True)
class PhantomSpecification:
    """
    Defines a phantom together with its
    homogeneous and edge ROI definitions.
    """
    phantom: PhantomRecord

    homogeneous_rois: list[tuple[str, float]]

    edge_rois: list[tuple[str, float, float]]

# ==========================================================
# Measurements


@dataclass(slots=True)
class IntensityMeasurementRecord:
    """
    Represents one homogeneous ROI measurement.
    """

    processed_image_id: int

    roi_id: int

    area: float
    mean: float
    stddev: float
    minimum: float
    maximum: float


@dataclass(slots=True)
class EdgeMeasurementRecord:
    """
    Represents one edge measurement.
    """

    processed_image_id: int

    roi_id: int

    max_gradient: float


# ==========================================================
# Reference measurements


@dataclass(slots=True)
class ReferenceIntensityMeasurementRecord:
    """
    Represents one reference intensity
    measurement for the phantom image.
    """
    phantom_id: int

    roi_id: int

    area: float
    mean: float
    stddev: float
    minimum: float
    maximum: float


@dataclass(slots=True)
class ReferenceEdgeMeasurementRecord:
    """
    Represents one reference edge
    measurement for the phantom image.
    """
    phantom_id: int

    roi_id: int

    max_gradient: float



