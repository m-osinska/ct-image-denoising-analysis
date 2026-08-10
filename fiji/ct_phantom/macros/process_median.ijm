// ==========================================================
// Input

input_folder =
    "C:/PyProjects/ct-image-denoising-analysis/raw_data/noisy/noise_30/";

// ==========================================================
// Processing parameters

kernel_sizes = newArray(
    1,
    2,
    3,
    4,
    5,
    6
);

// ==========================================================
// File collection

image_list = getFileList(
    input_folder
);

// ==========================================================
// Image processing

setBatchMode(true);

for (s = 0; s < kernel_sizes.length; s++) {

    kernel = kernel_sizes[s];

    output_folder =
        "C:/PyProjects/ct-image-denoising-analysis/processed_data/"
        + "median/"
        + "noise_30/"
        + "kernel_"
        + kernel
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
            "Median...",
            "radius=" + kernel
        );

        saveAs(
            "Tiff",
            output_folder
            + image_name
        );

        close();
    }
}

setBatchMode(false);