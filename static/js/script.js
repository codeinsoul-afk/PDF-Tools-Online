
const form = document.getElementById("converterForm");
const fileInput = document.getElementById("wordFile");

const fileName = document.getElementById("fileName");
const button = document.getElementById("convertButton");

const progressSection = document.getElementById("progressSection");
const progressBar = document.getElementById("progressBar");
const progressPercent = document.getElementById("progressPercent");
const progressStatus = document.getElementById("progressStatus");
const progressMessage = document.getElementById("progressMessage");

const spinner = document.getElementById("loadingSpinner");
const successMessage = document.getElementById("successMessage");
const errorMessage = document.getElementById("errorMessage");

// Display selected filename

const dropZone = document.getElementById("dropZone");

// Display selected file
function displayFile(file) {

    if (!file.name.toLowerCase().endsWith(".docx")) {
        alert("Please select a DOCX file.");
        fileInput.value = "";
        fileName.textContent = "No file selected";
        return;
    }

    fileName.textContent = "Selected: " + file.name;
}

fileInput.addEventListener("change", function () {

    if (fileInput.files.length > 0) {
        displayFile(fileInput.files[0]);
    }

});

// Drag over
dropZone.addEventListener("dragover", function (event) {
    event.preventDefault();
    dropZone.classList.add("drag-active");
});

// Drag leave
dropZone.addEventListener("dragleave", function () {
    dropZone.classList.remove("drag-active");
});

// Drop file
dropZone.addEventListener("drop", function (event) {

    event.preventDefault();

    dropZone.classList.remove("drag-active");

    const files = event.dataTransfer.files;

    if (files.length > 0) {

        fileInput.files = files;
        displayFile(files[0]);

    }

});

// Handle form submission
form.addEventListener("submit", function (event) {

    event.preventDefault();

    const file = fileInput.files[0];

    if (!file) {
        alert("Please select a Word document.");
        return;
    }

    if (!file.name.toLowerCase().endsWith(".docx")) {
        alert("Please select a DOCX file.");
        return;
    }

    // Reset previous messages
    progressSection.hidden = false;
    successMessage.hidden = true;
    errorMessage.hidden = true;

    button.disabled = true;
    button.textContent = "Processing...";

    progressBar.style.width = "0%";
    progressPercent.textContent = "0%";

    progressStatus.textContent = "Uploading...";
    progressMessage.textContent = "Uploading your Word document...";

    spinner.hidden = true;

    const formData = new FormData(form);

    const xhr = new XMLHttpRequest();

    xhr.open("POST", form.action, true);

    xhr.responseType = "blob";

    // Track upload progress
    xhr.upload.addEventListener("progress", function (event) {

        if (event.lengthComputable) {

            const percentage = Math.round(
                (event.loaded / event.total) * 100
            );

            progressBar.style.width = percentage + "%";
            progressPercent.textContent = percentage + "%";

        }

    });

    // Upload completed, server is processing
    xhr.upload.addEventListener("load", function () {

        progressStatus.textContent = "Converting...";
        progressMessage.textContent =
            "Your file is being converted into PDF. Please wait.";

        spinner.hidden = false;

    });

    // Conversion response received
    xhr.onload = function () {

        const contentType = xhr.getResponseHeader("Content-Type") || "";

        if (
            xhr.status >= 200 &&
            xhr.status < 300 &&
            contentType.includes("application/pdf")
        ) {

            const pdfBlob = xhr.response;

            const downloadUrl = URL.createObjectURL(pdfBlob);

            const downloadLink = document.createElement("a");

            downloadLink.href = downloadUrl;

            downloadLink.download =
                file.name.replace(/\.docx$/i, ".pdf");

            document.body.appendChild(downloadLink);

            downloadLink.click();

            downloadLink.remove();

            URL.revokeObjectURL(downloadUrl);

            progressBar.style.width = "100%";
            progressPercent.textContent = "100%";

            progressStatus.textContent = "Completed!";
            progressMessage.textContent = "Your PDF is ready.";

            spinner.hidden = true;

            successMessage.hidden = false;

        } else {

            spinner.hidden = true;

            errorMessage.textContent =
                "Conversion failed. Please try another DOCX file.";

            errorMessage.hidden = false;

            progressSection.hidden = true;

        }

        button.disabled = false;
        button.textContent = "Convert to PDF";

    };

    // Network error
    xhr.onerror = function () {

        spinner.hidden = true;

        errorMessage.textContent =
            "Network error. Please check your connection and try again.";

        errorMessage.hidden = false;
        progressSection.hidden = true;

        button.disabled = false;
        button.textContent = "Convert to PDF";

    };

    xhr.send(formData);

});