
const jpgFile = document.getElementById("jpgFile");
const jpgFileName = document.getElementById("jpgFileName");
const jpgButton = document.getElementById("jpgButton");

jpgFile.addEventListener("change", function () {

    if (jpgFile.files.length > 0) {
        jpgFileName.textContent =
            "Selected file: " + jpgFile.files[0].name;
    } else {
        jpgFileName.textContent = "No file selected";
    }

});

jpgFile.form.addEventListener("submit", function () {

    if (!jpgFile.files.length) {
        alert("Please select a PDF file.");
        return;
    }

    jpgButton.disabled = true;
    jpgButton.textContent = "Converting PDF to JPG...";

});