// CT Image Denoising Analysis
// Fiji macro: Intensity measurements

// ==========================================================
// Configuration


projectRoot = "C:/PyProjects/ct-image-denoising-analysis/";

inputFolder =
    projectRoot +
    "processed_data/gaussian/noise_30/sigma_2/";

// inputFolder =
//     projectRoot +
//     "raw_data/noisy/noise_30/";

// inputFolder =
//     projectRoot +
//     "raw_data/phantom/";

roiFile =
    projectRoot +
    "fiji/ct_phantom/rois/intensity_rois.zip";

outputCSV =
    projectRoot +
    "raw_data/measurements/intensity/results_noise_30_gaussian_sigma_2.csv";


// ==========================================================
// Functions


function loadROIs() {

    roiManager("Reset");
    roiManager("Open", roiFile);

    roiCount = roiManager("count");

    if (roiCount == 0)
        exit("No ROI definitions loaded.");

    return roiCount;
}


function measureROI(
    roiIndex,
    filename
) {

    roiManager("Select", roiIndex);

    run("Measure");

    row = nResults - 1;

    setResult(
        "Image",
        row,
        filename
    );

    setResult(
        "ROI",
        row,
        Roi.getName()
    );

    updateResults();
}


function processImage(
    imagePath,
    filename
) {

    open(imagePath);

    roiCount = loadROIs();

    for (
        roiIndex = 0;
        roiIndex < roiCount;
        roiIndex++
    ) {

        measureROI(
            roiIndex,
            filename
        );

    }

    close();
}


// ==========================================================
// Main


run("Clear Results");

imageList = getFileList(
    inputFolder
);

for (
    imageIndex = 0;
    imageIndex < imageList.length;
    imageIndex++
) {

    filename = imageList[imageIndex];

    if (!endsWith(filename, ".tif"))
        continue;

    processImage(
        inputFolder + filename,
        filename
    );
}


// ==========================================================
// Save


saveAs(
    "Results",
    outputCSV
);