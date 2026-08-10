-- ==========================================================
-- CT Image Denoising Analysis
-- Database schema
-- ==========================================================

PRAGMA foreign_keys = ON;

-- ==========================================================
-- TABLE: denoising_methods
-- Stores all denoising methods.
-- ==========================================================

CREATE TABLE denoising_methods (
    method_id INTEGER PRIMARY KEY,

    name TEXT NOT NULL UNIQUE,

    category TEXT NOT NULL
        CHECK(category IN ('classical', 'deep_learning'))
);

-- ==========================================================
-- TABLE: processing_configs
-- One configuration corresponds to one denoising method
-- and one parameter value.
-- ==========================================================

CREATE TABLE processing_configs (
    config_id INTEGER PRIMARY KEY,

    method_id INTEGER NOT NULL,

    noise_level INTEGER NOT NULL
        CHECK(noise_level >= 0),

    parameter_value REAL,

    source_intensity_file TEXT NOT NULL,

    source_edge_file TEXT NOT NULL,

    FOREIGN KEY (method_id)
        REFERENCES denoising_methods(method_id)
        ON DELETE CASCADE,

    UNIQUE(method_id, noise_level, parameter_value),
    UNIQUE(source_intensity_file),
    UNIQUE(source_edge_file)
);

-- ==========================================================
-- TABLE: images
-- Original noisy images.
-- ==========================================================

CREATE TABLE images (
    image_id INTEGER PRIMARY KEY,

    noise_level INTEGER NOT NULL
        CHECK(noise_level >= 0),

    image_number INTEGER NOT NULL
        CHECK(image_number > 0),

    phantom_id INTEGER NOT NULL,

    filename TEXT NOT NULL,

    filepath TEXT NOT NULL,

    FOREIGN KEY (phantom_id)
        REFERENCES phantoms(phantom_id),

    UNIQUE(noise_level, image_number),
    UNIQUE(filepath)
);

-- ==========================================================
-- TABLE: processed_images
-- Connects original images with processing configurations.
-- ==========================================================

CREATE TABLE processed_images (
    processed_image_id INTEGER PRIMARY KEY,

    image_id INTEGER NOT NULL,

    config_id INTEGER NOT NULL,

    processed_image_path TEXT NOT NULL,

    created_at TEXT DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (image_id)
        REFERENCES images(image_id)
        ON DELETE CASCADE,

    FOREIGN KEY (config_id)
        REFERENCES processing_configs(config_id)
        ON DELETE CASCADE,

    UNIQUE(image_id, config_id),
    UNIQUE(processed_image_path)
);

-- ==========================================================
-- TABLE: phantoms
-- Phantom models.
-- ==========================================================

CREATE TABLE phantoms (

    phantom_id INTEGER PRIMARY KEY,

    name TEXT NOT NULL UNIQUE,

    -- Image width in pixels
    width INTEGER NOT NULL
        CHECK (width > 0),

    -- Image height in pixels
    height INTEGER NOT NULL
        CHECK (height > 0),

    reference_image_path TEXT NOT NULL UNIQUE
);

-- ==========================================================
-- TABLE: ROI definitions
-- ROI definitions for phantom models.
-- ==========================================================


CREATE TABLE roi_definitions (

    roi_id INTEGER PRIMARY KEY,

    phantom_id INTEGER NOT NULL,

    roi_label TEXT NOT NULL,

    roi_type TEXT NOT NULL
        CHECK (
            roi_type IN (
                'homogeneous',
                'edge'
            )
        ),

    nominal_intensity REAL,

    left_nominal_intensity REAL,

    right_nominal_intensity REAL,

    CHECK (
        (
            roi_type = 'homogeneous'
            AND nominal_intensity IS NOT NULL
            AND left_nominal_intensity IS NULL
            AND right_nominal_intensity IS NULL
        )
        OR
        (
            roi_type = 'edge'
            AND nominal_intensity IS NULL
            AND left_nominal_intensity IS NOT NULL
            AND right_nominal_intensity IS NOT NULL
        )
    ),

    FOREIGN KEY (phantom_id)
        REFERENCES phantoms(phantom_id)
        ON DELETE CASCADE,

    UNIQUE(
        phantom_id,
        roi_label
    )
);


-- ==========================================================
-- TABLE: intensity_measurements
-- Intensity measurements calculated for processed images.
-- ==========================================================

CREATE TABLE intensity_measurements (
    intensity_measurement_id INTEGER PRIMARY KEY,

    processed_image_id INTEGER NOT NULL,

    roi_id INTEGER NOT NULL,

    area REAL NOT NULL
        CHECK(area >= 0),

    mean REAL NOT NULL,

    stddev REAL NOT NULL
        CHECK(stddev >= 0),

    min REAL NOT NULL,

    max REAL NOT NULL,

    FOREIGN KEY (processed_image_id)
        REFERENCES processed_images(processed_image_id)
        ON DELETE CASCADE,

    FOREIGN KEY (roi_id)
        REFERENCES roi_definitions(roi_id)
        ON DELETE CASCADE,

    UNIQUE(processed_image_id, roi_id)
);


-- ==========================================================
-- TABLE: edge_measurements
-- Edge preservation measurements.
-- ==========================================================


CREATE TABLE edge_measurements (
    edge_measurement_id INTEGER PRIMARY KEY,

    processed_image_id INTEGER NOT NULL,

    roi_id INTEGER NOT NULL,

    max_gradient REAL NOT NULL
        CHECK(max_gradient >= 0),

    FOREIGN KEY (processed_image_id)
        REFERENCES processed_images(processed_image_id)
        ON DELETE CASCADE,

    FOREIGN KEY (roi_id)
        REFERENCES roi_definitions(roi_id)
        ON DELETE CASCADE,

    UNIQUE(processed_image_id, roi_id)
);


-- ==========================================================
-- TABLE: reference_intensity_measurements
-- Intensity measurements for the reference phantom image.
-- ==========================================================

CREATE TABLE reference_intensity_measurements (

    reference_intensity_id INTEGER PRIMARY KEY,

    phantom_id INTEGER NOT NULL,

    roi_id INTEGER NOT NULL,

    area REAL NOT NULL
        CHECK(area >= 0),

    mean REAL NOT NULL,

    stddev REAL NOT NULL
        CHECK(stddev >= 0),

    min REAL NOT NULL,

    max REAL NOT NULL,

    FOREIGN KEY (phantom_id)
        REFERENCES phantoms(phantom_id)
        ON DELETE CASCADE,

    FOREIGN KEY (roi_id)
        REFERENCES roi_definitions(roi_id)
        ON DELETE CASCADE,

    UNIQUE(
        phantom_id,
        roi_id
    )
);

-- ==========================================================
-- TABLE: reference_edge_measurements
-- Edge measurements for the reference phantom image.
-- ==========================================================

CREATE TABLE reference_edge_measurements (

    reference_edge_id INTEGER PRIMARY KEY,

    phantom_id INTEGER NOT NULL,

    roi_id INTEGER NOT NULL,

    max_gradient REAL NOT NULL
        CHECK(max_gradient >= 0),

    FOREIGN KEY (phantom_id)
        REFERENCES phantoms(phantom_id)
        ON DELETE CASCADE,

    FOREIGN KEY (roi_id)
        REFERENCES roi_definitions(roi_id)
        ON DELETE CASCADE,

    UNIQUE(
        phantom_id,
        roi_id
    )
);
