
const jpgPdfFiles = document.getElementById("jpgPdfFiles");
const jpgPdfFileNames = document.getElementById("jpgPdfFileNames");
const jpgPdfButton = document.getElementById("jpgPdfButton");

jpgPdfFiles.addEventListener("change", function () {

    if (jpgPdfFiles.files.length > 0) {

        const names = Array.from(jpgPdfFiles.files)
            .map(file => file.name);

        jpgPdfFileNames.textContent =
            "Selected " + names.length + " image(s): " + names.join(", ");

    } else {
        jpgPdfFileNames.textContent = "No files selected";
    }

});

jpgPdfFiles.form.addEventListener("submit", function () {

    if (!jpgPdfFiles.files.length) {
        alert("Please select at least one image.");
        return;
    }

    jpgPdfButton.disabled = true;
    jpgPdfButton.textContent = "Converting images to PDF...";

});
