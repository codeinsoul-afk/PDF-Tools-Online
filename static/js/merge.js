
const mergeForm = document.getElementById("mergeForm");
const pdfInput = document.getElementById("pdfFiles");
const dropZone = document.getElementById("mergeDropZone");

const selectedFiles = document.getElementById("selectedFiles");
const mergeButton = document.getElementById("mergeButton");

const progress = document.getElementById("mergeProgress");
const bar = document.getElementById("mergeBar");
const percent = document.getElementById("mergePercent");
const status = document.getElementById("mergeStatus");
const message = document.getElementById("mergeMessage");

const spinner = document.getElementById("mergeSpinner");
const success = document.getElementById("mergeSuccess");
const error = document.getElementById("mergeError");

// Display selected files
function showFiles(files) {
    selectedFiles.textContent = files.length
        ? files.map(file => file.name).join(" | ")
        : "No files selected";
}

// Validate PDF files
function validateFiles(files) {

    if (files.length < 2 || files.length > 10) {
        alert("Please select between 2 and 10 PDF files.");
        return false;
    }

    if (files.some(file => !file.name.toLowerCase().endsWith(".pdf"))) {
        alert("Please select PDF files only.");
        return false;
    }

    return true;
}

// File selection
pdfInput.addEventListener("change", function () {
    showFiles(Array.from(pdfInput.files));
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

// Drop files
dropZone.addEventListener("drop", function (event) {

    event.preventDefault();
    dropZone.classList.remove("drag-active");

    const files = Array.from(event.dataTransfer.files);

    if (!validateFiles(files)) return;

    const dataTransfer = new DataTransfer();

    files.forEach(file => dataTransfer.items.add(file));

    pdfInput.files = dataTransfer.files;

    showFiles(files);
});

// Submit merge request
mergeForm.addEventListener("submit", function (event) {

    event.preventDefault();

    const files = Array.from(pdfInput.files);

    if (!validateFiles(files)) return;

    progress.hidden = false;
    success.hidden = true;
    error.hidden = true;

    mergeButton.disabled = true;
    mergeButton.textContent = "Merging...";

    bar.style.width = "0%";
    percent.textContent = "0%";

    status.textContent = "Uploading...";
    message.textContent = "Uploading your PDF files...";

    spinner.hidden = true;

    const xhr = new XMLHttpRequest();

    xhr.open("POST", mergeForm.action, true);
    xhr.responseType = "blob";

    // Upload progress
    xhr.upload.addEventListener("progress", function (event) {

        if (event.lengthComputable) {

            const value = Math.round(
                (event.loaded / event.total) * 100
            );

            bar.style.width = value + "%";
            percent.textContent = value + "%";
        }
    });

    // Upload completed
    xhr.upload.addEventListener("load", function () {

        status.textContent = "Merging PDFs...";

        message.textContent =
            "Combining your PDF documents. Please wait.";

        spinner.hidden = false;
    });

    // Server response
    xhr.onload = function () {

        const contentType =
            xhr.getResponseHeader("Content-Type") || "";

        if (
            xhr.status >= 200 &&
            xhr.status < 300 &&
            contentType.includes("application/pdf")
        ) {

            const url = URL.createObjectURL(xhr.response);

            const link = document.createElement("a");

            link.href = url;
            link.download = "merged_document.pdf";

            document.body.appendChild(link);

            link.click();
            link.remove();

            setTimeout(() => URL.revokeObjectURL(url), 1000);

            bar.style.width = "100%";
            percent.textContent = "100%";

            status.textContent = "Completed!";
            message.textContent = "Your merged PDF is ready.";

            spinner.hidden = true;
            success.hidden = false;

        } else {

            error.textContent =
                "Unable to merge PDFs. Please check your files.";

            error.hidden = false;
            progress.hidden = true;
            spinner.hidden = true;
        }

        mergeButton.disabled = false;
        mergeButton.textContent = "Merge PDF";
    };

    // Network error
    xhr.onerror = function () {

        error.textContent = "Network error. Please try again.";

        error.hidden = false;
        progress.hidden = true;
        spinner.hidden = true;

        mergeButton.disabled = false;
        mergeButton.textContent = "Merge PDF";
    };

    xhr.send(new FormData(mergeForm));
});