
const pdfWordFile = document.getElementById("pdfWordFile");
const pdfWordFileName = document.getElementById("pdfWordFileName");
const pdfWordButton = document.getElementById("pdfWordButton");

pdfWordFile.addEventListener("change", function () {

    if (pdfWordFile.files.length > 0) {
        pdfWordFileName.textContent =
            "Selected file: " + pdfWordFile.files[0].name;
    } else {
        pdfWordFileName.textContent = "No file selected";
    }

});

pdfWordFile.form.addEventListener("submit", function () {

    if (!pdfWordFile.files.length) {
        alert("Please select a PDF file.");
        return;
    }

    pdfWordButton.disabled = true;
    pdfWordButton.textContent = "Converting PDF to Word...";

});
