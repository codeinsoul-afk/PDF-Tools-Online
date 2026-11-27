
const compressFile = document.getElementById("compressFile");
const compressFileName = document.getElementById("compressFileName");
const compressButton = document.getElementById("compressButton");

compressFile.addEventListener("change", function () {

    if (compressFile.files.length > 0) {
        compressFileName.textContent =
            "Selected file: " + compressFile.files[0].name;
    } else {
        compressFileName.textContent = "No file selected";
    }

});

compressFile.form.addEventListener("submit", function () {

    if (!compressFile.files.length) {
        alert("Please select a PDF file.");
        return;
    }

    compressButton.disabled = true;
    compressButton.textContent = "Compressing PDF...";

});