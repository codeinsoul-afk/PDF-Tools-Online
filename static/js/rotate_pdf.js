
const rotateFile = document.getElementById("rotateFile");
const rotateFileName = document.getElementById("rotateFileName");
const rotateButton = document.getElementById("rotateButton");

rotateFile.addEventListener("change", function () {

    if (rotateFile.files.length > 0) {
        rotateFileName.textContent =
            "Selected file: " + rotateFile.files[0].name;
    } else {
        rotateFileName.textContent = "No file selected";
    }

});

rotateFile.form.addEventListener("submit", function () {

    if (!rotateFile.files.length) {
        alert("Please select a PDF file.");
        return;
    }

    rotateButton.disabled = true;
    rotateButton.textContent = "Rotating PDF...";

});
