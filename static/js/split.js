
const splitForm = document.getElementById("splitForm");
const pdfFile = document.getElementById("pdfFile");
const selectedFile = document.getElementById("selectedFile");
const splitButton = document.getElementById("splitButton");

pdfFile.addEventListener("change", function () {
    if (pdfFile.files.length > 0) {
        selectedFile.textContent =
            "Selected file: " + pdfFile.files[0].name;
    } else {
        selectedFile.textContent = "No file selected";
    }
});

splitForm.addEventListener("submit", function () {
    if (!pdfFile.files.length) {
        alert("Please select a PDF file.");
        return;
    }

    splitButton.disabled = true;
    splitButton.textContent = "Splitting PDF...";
});