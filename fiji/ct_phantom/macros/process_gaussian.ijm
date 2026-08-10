// ==========================================================
// Input

input_folder =
    "C:/PyProjects/ct-image-denoising-analysis/raw_data/noisy/noise_15/";

// ==========================================================
// Processing parameters

sigma_values = newArray(
    0.50,
    0.75,
    1.00,
    1.25,
    1.50,
    1.75,
    2.00
);

// ==========================================================
// File collection

image_list = getFileList(
    input_folder
);

// ==========================================================
// Image processing

for (s = 0; s < sigma_values.length; s++) {

    sigma = sigma_values[s];

    output_folder =
        "C:/PyProjects/ct-image-denoising-analysis/processed_data/"
        + "gaussian/"
        + "noise_15/"
        + "sigma_"
        + sigma
        + "/";

    File.makeDirectory(
        output_folder
    );

    for (i = 0; i < image_list.length; i++) {

        image_name = image_list[i];

        if (!endsWith(image_name, ".tif"))
            continue;

        open(
            input_folder
            + image_name
        );

        run(
            "Gaussian Blur...",
            "sigma=" + sigma
        );

        saveAs(
            "Tiff",
            output_folder
            + image_name
        );

        close();
    }
}