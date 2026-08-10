// CT Image Denoising Analysis
// Fiji macro: Edge measurements

// ==========================================================
// Configuration


projectRoot = "C:/PyProjects/ct-image-denoising-analysis/";

inputFolder =
    projectRoot +
    "processed_data/gaussian/noise_5/sigma_0.5/";

// inputFolder =
//     projectRoot +
//     "raw_data/noisy/noise_5/";

// inputFolder =
//     projectRoot +
//     "raw_data/phantom/";

roiFile =
    projectRoot +
    "fiji/ct_phantom/rois/edge_rois.zip";

outputCSV =
    projectRoot +
    "raw_data/measurements/edge/resultsedge_noise_5_gaussian_sigma_0.5.csv";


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


function calculateMaxGradient() {

    profile = getProfile();

    maxGradient = 0;

    for (
        point = 0;
        point < profile.length - 1;
        point++
    ) {

        gradient =
            abs(
                profile[point + 1]
                - profile[point]
            );

        if (
            gradient > maxGradient
        )
            maxGradient = gradient;

    }

    return maxGradient;
}


function measureROI(
    roiIndex,
    filename
) {

    roiManager(
        "Select",
        roiIndex
    );

    row = nResults;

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

    setResult(
        "MaxGradient",
        row,
        calculateMaxGradient()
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

    filename = imageList[
        imageIndex
    ];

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