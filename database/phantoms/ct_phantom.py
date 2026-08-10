from database.models import (
    PhantomRecord,
    PhantomSpecification
)

CT_PHANTOM = PhantomSpecification(
    phantom=PhantomRecord(
        name="CT Phantom",
        width=512,
        height=512,
        reference_image_path=(
            "raw_data/phantom/phantom.tif"
        ),
    ),
    
    homogeneous_rois=[
    ("0", 0),
    ("32", 32),
    ("64", 64),
    ("96", 96),
    ("128", 128),
    ("160", 160),
    ("192", 192),
    ("224", 224),
    ("255", 255),
    ],

    edge_rois=[
        ("0_128", 0, 128),
        ("32_128", 32, 128),
        ("64_128", 64, 128),
        ("96_128", 96, 128),
        ("160_128", 160, 128),
        ("192_128", 192, 128),
        ("224_128", 224, 128),
        ("255_128", 255, 128),
    ]
)

CT_BACKGROUND_ROI_BY_SIGNAL = {
    "32": "128",
    "64": "128",
    "96": "128",
    "128": "0",
    "160": "128",
    "192": "128",
    "224": "128",
    "255": "128",
}

CT_SIGNAL_ROIS = {
    roi_label
    for roi_label, _ in CT_PHANTOM.homogeneous_rois
    if roi_label != "0"
}
