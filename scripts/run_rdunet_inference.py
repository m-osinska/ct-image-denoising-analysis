"""
Run inference using the pretrained grayscale RDU-Net model.

The script processes all noisy phantom images stored in
`raw_data/noisy` and saves the denoised images to
`processed_data/cnn/rdunet`, preserving the original
directory hierarchy.
"""

from pathlib import Path

import time
import numpy as np
import torch
from skimage import io

from external.rdunet.model import RDUNet
from external.rdunet.utils import (
    load_image,
    mod_pad,
    build_ensemble,
    predict_ensemble,
    separate_ensemble,
)

# =================================================
# Configuration

PROJECT_ROOT = Path(__file__).resolve().parents[1]

INPUT_ROOT = PROJECT_ROOT / "raw_data" / "noisy"

OUTPUT_ROOT = (
    PROJECT_ROOT
    / "processed_data"
    / "cnn"
    / "rdunet"
)

# Parameters required by the pretrained grayscale RDUNet model.
MODEL_CHANNELS = 1
MODEL_BASE_FILTERS = 128

MODEL_CONFIG = {
    "channels": MODEL_CHANNELS,
    "base filters": MODEL_BASE_FILTERS,
}

MODEL_PATH = (
    PROJECT_ROOT
    / "external"
    / "rdunet"
    / "model_gray.pth"
)

DEVICE = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)

SUPPORTED_EXTENSIONS = {
    ".tif",
    ".tiff",
}

PADDING = 8

IMAGE_SCALE = 255.0

# =================================================
# Validation

def validate_project_structure() -> None:
    """
    Validate the required project structure before running inference.
    """

    required_paths = {
        "Input directory": INPUT_ROOT,
        "Model file": MODEL_PATH,
    }

    for name, path in required_paths.items():

        if not path.exists():
            raise FileNotFoundError(
                f"{name} not found:\n{path}"
            )

        print(f"✓ {name}: {path}")

    OUTPUT_ROOT.mkdir(
        parents=True,
        exist_ok=True,
    )

    print(f"✓ Output directory: {OUTPUT_ROOT}")

    noise_dirs = [
        d for d in INPUT_ROOT.iterdir()
        if d.is_dir()
    ]

    if not noise_dirs:
        raise FileNotFoundError(
            f"No noise directories found in {INPUT_ROOT}"
        )

    print(f"✓ Found {len(noise_dirs)} input directories.")

# ==================================================
# Load the pretrained model

def load_model(
    model_path: Path,
    device: torch.device,
) -> RDUNet:
    """
    Load pretrained grayscale RDU-Net.

    Parameters
    ----------
    model_path
        Path to model_gray.pth.
    device
        CPU or CUDA device.

    Returns
    -------
    RDUNet
        Loaded model ready for inference.
    """

    model = RDUNet(**MODEL_CONFIG)

    state_dict = torch.load(
        model_path,
        map_location=device,
    )

    model.load_state_dict(state_dict)

    model.to(device)
    model.eval()

    print(f"Using device: {device}")

    return model


# =================================================
# Image processing


def denoise_image(
    image: np.ndarray,
    model: RDUNet,
) -> np.ndarray:
    """
    Denoise a single grayscale image using the pretrained RDU-Net model.

    Parameters
    ----------
    image
        Input grayscale image as a NumPy array.
    model
        Pretrained RDU-Net model.

    Returns
    -------
    np.ndarray
        Denoised image as a NumPy array.
    """

#    print("      → Normalizing image")
    image = image.astype(np.float32) / IMAGE_SCALE

#    print("      → Padding image")
    image_pad, original_size = mod_pad(
        image,
        PADDING,
    )

#    print("      → Building ensemble")
    ensemble = build_ensemble(
        image_pad,
        normalize=False,
    )

    print("      → Running RDUNet")
    prediction = predict_ensemble(
        model,
        ensemble,
        next(model.parameters()).device,
    )

#    print("      → Separating ensemble")
    prediction = separate_ensemble(prediction)

#    print("      → Removing padding")
    prediction = prediction[
        : original_size[0],
        : original_size[1],
        ...
    ]

#    print("      → Converting to uint8")
    prediction = np.squeeze(prediction)

    prediction = np.clip(
        prediction * IMAGE_SCALE,
        0,
        IMAGE_SCALE,
    ).astype(np.uint8)

    return prediction


def save_image(
    image: np.ndarray,
    output_path: Path,
) -> None:
    """
    Save a NumPy array as an image file.

    Parameters
    ----------
    image
        NumPy array representing the image to be saved.
    output_path
        Path where the image will be saved.
    """

    io.imsave(
        output_path,
        image,
        check_contrast=False,
    )


def process_directory(
    input_dir: Path,
    output_dir: Path,
    model: RDUNet,
) -> None:
    """
    Process all images in a directory using the pretrained RDU-Net model.

    Parameters
    ----------
    input_dir
        Path to the directory containing input images.
    output_dir
        Path to the directory where denoised images will be saved.
    model
        Pretrained RDU-Net model.
    """

    output_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    image_paths = sorted(
        path
        for extension in SUPPORTED_EXTENSIONS
        for path in input_dir.glob(f"*{extension}")
    )

    if not image_paths:
        print(f"No images found in {input_dir.name}")
        return

    print(f"\n{input_dir.name}")

    for i, image_path in enumerate(image_paths, start=1):

        print(
            f"    [{i}/{len(image_paths)}] {image_path.name}"
        )

        image = load_image(
            image_path,
            channels=1,
        )

        prediction = denoise_image(
            image,
            model,
        )

        output_path = output_dir / image_path.name

        save_image(
            prediction,
            output_path,
        )


def run_inference(
    model: RDUNet,
) -> None:
    """
    Run inference for all noise-level directories in the experiment.

    Parameters
    ----------
    model
        Pretrained RDU-Net model.
    """

    noise_dirs = sorted(
        d for d in INPUT_ROOT.iterdir()
        if d.is_dir()
    )

    print(f"Found {len(noise_dirs)} noise-level directories.")

    for noise_dir in noise_dirs:

        process_directory(

            input_dir=noise_dir,

            output_dir=OUTPUT_ROOT / noise_dir.name,

            model=model,
        )

# ================================================
# Main

def main() -> None:

    print("Validating project structure...")

    validate_project_structure()

    print("\nLoading pretrained model...")

    model = load_model(
        MODEL_PATH,
        DEVICE,
    )

    print("Model loaded.")

    # Number of trainable parameters
    num_params = sum(
        p.numel()
        for p in model.parameters()
    )

    print(f"Number of parameters: {num_params:,}")

    print("\nRunning inference...")

    start = time.perf_counter()

    run_inference(model)

    end = time.perf_counter()

    print(
        f"\nTotal inference time: {end - start:.2f} s"
    )

    print("\nInference completed.")

if __name__ == "__main__":
    main()
