// ==========================================================
// Input

inputImage =
    "C:/PyProjects/ct-image-denoising-analysis/raw_data/phantom/phantom.tif";

// ==========================================================
// Noise parameters

noise_levels = newArray(
    5,
    15,
    30
);

number_of_images = 20;

// ==========================================================
// Image generation

for (n = 0; n < noise_levels.length; n++) {

    noise_level = noise_levels[n];

    output_folder =
        "C:/PyProjects/ct-image-denoising-analysis/raw_data/noisy/"
        + "noise_" + noise_level + "/";

    File.makeDirectory(output_folder);

    for (i = 1; i <= number_of_images; i++) {

        open(inputImage);

        run(
            "Duplicate...",
            "title=noisy"
        );

        run(
            "Add Specified Noise...",
            "standard=" + noise_level
        );

        saveAs(
            "Tiff",
            output_folder
            + "noise_"
            + noise_level
            + "_"
            + i
            + ".tif"
        );

        close();
        close();
    }
}