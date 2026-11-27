
import os
import uuid
import subprocess
import shutil
import fitz
import zipfile

from flask import Flask, render_template, request, send_file, send_from_directory
from werkzeug.utils import secure_filename
from pypdf import PdfWriter, PdfReader
from PIL import Image
from pdf2docx import Converter


app = Flask(__name__)

@app.route("/robots.txt")
def robots():
    return send_from_directory(app.root_path, "robots.txt")


@app.route("/sitemap.xml")
def sitemap():
    return send_from_directory(app.root_path, "sitemap.xml")
# -------------------------
# PROJECT FOLDERS
# -------------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
OUTPUT_FOLDER = os.path.join(BASE_DIR, "outputs")

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# Maximum upload size: 20 MB
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024

# -------------------------
# CROSS-PLATFORM SOFTWARE PATHS
# -------------------------

if os.name == "nt":
    SOFFICE = r"C:\Program Files\LibreOffice\program\soffice.exe"
    GHOSTSCRIPT = r"C:\Program Files\gs\gs10.08.0\bin\gswin64c.exe"
else:
    SOFFICE = shutil.which("soffice") or "soffice"
    GHOSTSCRIPT = shutil.which("gs") or "gs"


# -------------------------
# HOME PAGE
# -------------------------

@app.route("/")
def home():
    return render_template("index.html")


# -------------------------
# ABOUT PAGE
# -------------------------

@app.route("/about")
def about():
    return render_template("about.html")


# -------------------------
# CONTACT PAGE
# -------------------------

@app.route("/contact")
def contact():
    return render_template("contact.html")


# -------------------------
# PRIVACY POLICY PAGE
# -------------------------

@app.route("/privacy-policy")
def privacy_policy():
    return render_template("privacy_policy.html")


# -------------------------
# WORD TO PDF
# -------------------------

@app.route("/word-to-pdf", methods=["GET", "POST"])
def word_to_pdf():

    if request.method == "POST":

        if not os.path.isfile(SOFFICE) and shutil.which(SOFFICE) is None:
            return render_template(
                "word_to_pdf.html",
                error="LibreOffice installation not found."
            )

        file = request.files.get("file")

        if not file or file.filename == "":
            return render_template(
                "word_to_pdf.html",
                error="Please select a Word document."
            )

        filename = secure_filename(file.filename)

        if not filename.lower().endswith(".docx"):
            return render_template(
                "word_to_pdf.html",
                error="Please upload a DOCX file only."
            )

        job_id = str(uuid.uuid4())

        job_upload = os.path.join(UPLOAD_FOLDER, job_id)
        job_output = os.path.join(OUTPUT_FOLDER, job_id)

        os.makedirs(job_upload, exist_ok=True)
        os.makedirs(job_output, exist_ok=True)

        input_path = os.path.join(job_upload, filename)

        file.save(input_path)

        try:
            result = subprocess.run(
                [
                    SOFFICE,
                    "--headless",
                    "--convert-to", "pdf",
                    "--outdir", job_output,
                    input_path
                ],
                capture_output=True,
                text=True,
                timeout=120
            )

            pdf_name = os.path.splitext(filename)[0] + ".pdf"
            pdf_path = os.path.join(job_output, pdf_name)

            if result.returncode != 0 or not os.path.isfile(pdf_path):
                raise RuntimeError("Conversion failed")

            response = send_file(
                pdf_path,
                as_attachment=True,
                download_name=pdf_name
            )

            @response.call_on_close
            def cleanup():
                shutil.rmtree(job_upload, ignore_errors=True)
                shutil.rmtree(job_output, ignore_errors=True)

            return response

        except subprocess.TimeoutExpired:
            shutil.rmtree(job_upload, ignore_errors=True)
            shutil.rmtree(job_output, ignore_errors=True)

            return render_template(
                "word_to_pdf.html",
                error="Conversion timed out. Try a smaller document."
            )

        except Exception as e:
            print("Word to PDF error:", e)

            shutil.rmtree(job_upload, ignore_errors=True)
            shutil.rmtree(job_output, ignore_errors=True)

            return render_template(
                "word_to_pdf.html",
                error="Conversion failed. Please try another DOCX file."
            )

    return render_template("word_to_pdf.html")


# -------------------------
# MERGE PDF
# -------------------------

@app.route("/merge-pdf", methods=["GET", "POST"])
def merge_pdf():

    if request.method == "POST":

        files = request.files.getlist("files")
        files = [f for f in files if f and f.filename]

        if len(files) < 2:
            return render_template(
                "merge_pdf.html",
                error="Please select at least two PDF files."
            )

        if len(files) > 10:
            return render_template(
                "merge_pdf.html",
                error="You can merge a maximum of 10 PDF files at once."
            )

        for file in files:
            if not file.filename.lower().endswith(".pdf"):
                return render_template(
                    "merge_pdf.html",
                    error="Only PDF files are allowed."
                )

        job_id = str(uuid.uuid4())

        job_upload = os.path.join(UPLOAD_FOLDER, job_id)
        job_output = os.path.join(OUTPUT_FOLDER, job_id)

        os.makedirs(job_upload, exist_ok=True)
        os.makedirs(job_output, exist_ok=True)

        writer = PdfWriter()

        try:
            for index, file in enumerate(files):

                filename = secure_filename(file.filename)

                input_path = os.path.join(
                    job_upload,
                    f"{index}_{filename}"
                )

                file.save(input_path)
                writer.append(input_path)

            pdf_path = os.path.join(
                job_output,
                "merged_document.pdf"
            )

            with open(pdf_path, "wb") as output_file:
                writer.write(output_file)

            writer.close()

            response = send_file(
                pdf_path,
                as_attachment=True,
                download_name="merged_document.pdf",
                mimetype="application/pdf"
            )

            @response.call_on_close
            def cleanup():
                shutil.rmtree(job_upload, ignore_errors=True)
                shutil.rmtree(job_output, ignore_errors=True)

            return response

        except Exception as e:
            print("PDF merge error:", e)

            writer.close()

            shutil.rmtree(job_upload, ignore_errors=True)
            shutil.rmtree(job_output, ignore_errors=True)

            return render_template(
                "merge_pdf.html",
                error="Unable to merge these PDFs. Please check your files."
            )

    return render_template("merge_pdf.html")


# -------------------------
# SPLIT PDF
# -------------------------

@app.route("/split-pdf", methods=["GET", "POST"])
def split_pdf():

    if request.method == "POST":

        file = request.files.get("file")
        pages_input = request.form.get("pages", "").strip()

        if not file or file.filename == "":
            return render_template(
                "split_pdf.html",
                error="Please select a PDF file."
            )

        filename = secure_filename(file.filename)

        if not filename.lower().endswith(".pdf"):
            return render_template(
                "split_pdf.html",
                error="Please upload a PDF file only."
            )

        if not pages_input:
            return render_template(
                "split_pdf.html",
                error="Please enter the page numbers to extract."
            )

        job_id = str(uuid.uuid4())

        job_upload = os.path.join(UPLOAD_FOLDER, job_id)
        job_output = os.path.join(OUTPUT_FOLDER, job_id)

        os.makedirs(job_upload, exist_ok=True)
        os.makedirs(job_output, exist_ok=True)

        input_path = os.path.join(job_upload, filename)
        output_path = os.path.join(job_output, "split_document.pdf")

        try:
            file.save(input_path)

            reader = PdfReader(input_path)

            if reader.is_encrypted:
                raise ValueError("Encrypted PDFs are not supported.")

            total_pages = len(reader.pages)

            selected_pages = []

            for part in pages_input.split(","):
                part = part.strip()

                if "-" in part:
                    start, end = part.split("-", 1)
                    start = int(start.strip())
                    end = int(end.strip())

                    if start > end:
                        raise ValueError("Invalid page range.")

                    selected_pages.extend(range(start, end + 1))

                else:
                    selected_pages.append(int(part))

            if not selected_pages:
                raise ValueError("No pages selected.")

            if len(set(selected_pages)) != len(selected_pages):
                raise ValueError("Duplicate page numbers are not allowed.")

            for page in selected_pages:
                if page < 1 or page > total_pages:
                    raise ValueError(
                        f"Page numbers must be between 1 and {total_pages}."
                    )

            writer = PdfWriter()

            for page in selected_pages:
                writer.add_page(reader.pages[page - 1])

            with open(output_path, "wb") as output_file:
                writer.write(output_file)

            writer.close()
            reader.close()

            response = send_file(
                output_path,
                as_attachment=True,
                download_name="split_document.pdf",
                mimetype="application/pdf"
            )

            @response.call_on_close
            def cleanup():
                shutil.rmtree(job_upload, ignore_errors=True)
                shutil.rmtree(job_output, ignore_errors=True)

            return response

        except Exception as e:
            print("PDF split error:", e)

            shutil.rmtree(job_upload, ignore_errors=True)
            shutil.rmtree(job_output, ignore_errors=True)

            return render_template(
                "split_pdf.html",
                error=str(e) if isinstance(e, ValueError)
                else "Unable to split this PDF. Please check your file."
            )

    return render_template("split_pdf.html")


# -------------------------
# COMPRESS PDF
# -------------------------

@app.route("/compress-pdf", methods=["GET", "POST"])
def compress_pdf():

    if request.method == "POST":

        file = request.files.get("file")

        if not file or file.filename == "":
            return render_template(
                "compress_pdf.html",
                error="Please select a PDF file."
            )

        filename = secure_filename(file.filename)

        if not filename.lower().endswith(".pdf"):
            return render_template(
                "compress_pdf.html",
                error="Please upload a PDF file only."
            )

        if shutil.which(GHOSTSCRIPT) is None and not os.path.isfile(GHOSTSCRIPT):
            return render_template(
                "compress_pdf.html",
                error="Ghostscript installation not found."
            )

        job_id = str(uuid.uuid4())

        job_upload = os.path.join(UPLOAD_FOLDER, job_id)
        job_output = os.path.join(OUTPUT_FOLDER, job_id)

        os.makedirs(job_upload, exist_ok=True)
        os.makedirs(job_output, exist_ok=True)

        input_path = os.path.join(job_upload, filename)
        output_path = os.path.join(
            job_output, "compressed_document.pdf"
        )

        try:
            file.save(input_path)

            result = subprocess.run(
                [
                    GHOSTSCRIPT,
                    "-sDEVICE=pdfwrite",
                    "-dCompatibilityLevel=1.4",
                    "-dPDFSETTINGS=/ebook",
                    "-dNOPAUSE",
                    "-dBATCH",
                    "-dQUIET",
                    f"-sOutputFile={output_path}",
                    input_path
                ],
                capture_output=True,
                text=True,
                timeout=120
            )

            if result.returncode != 0 or not os.path.isfile(output_path):
                raise RuntimeError("Compression failed")

            response = send_file(
                output_path,
                as_attachment=True,
                download_name="compressed_document.pdf",
                mimetype="application/pdf"
            )

            @response.call_on_close
            def cleanup():
                shutil.rmtree(job_upload, ignore_errors=True)
                shutil.rmtree(job_output, ignore_errors=True)

            return response

        except Exception as e:
            print("PDF compression error:", e)

            shutil.rmtree(job_upload, ignore_errors=True)
            shutil.rmtree(job_output, ignore_errors=True)

            return render_template(
                "compress_pdf.html",
                error="Unable to compress this PDF. Please try another file."
            )

    return render_template("compress_pdf.html")


# -------------------------
# PDF TO JPG
# -------------------------

@app.route("/pdf-to-jpg", methods=["GET", "POST"])
def pdf_to_jpg():

    if request.method == "POST":

        file = request.files.get("file")

        if not file or file.filename == "":
            return render_template(
                "pdf_to_jpg.html",
                error="Please select a PDF file."
            )

        filename = secure_filename(file.filename)

        if not filename.lower().endswith(".pdf"):
            return render_template(
                "pdf_to_jpg.html",
                error="Please upload a PDF file only."
            )

        job_id = str(uuid.uuid4())

        job_upload = os.path.join(UPLOAD_FOLDER, job_id)
        job_output = os.path.join(OUTPUT_FOLDER, job_id)

        os.makedirs(job_upload, exist_ok=True)
        os.makedirs(job_output, exist_ok=True)

        input_path = os.path.join(job_upload, filename)
        zip_path = os.path.join(job_output, "pdf_images.zip")

        try:
            file.save(input_path)

            pdf_document = fitz.open(input_path)

            if pdf_document.page_count == 0:
                raise ValueError("PDF has no pages.")

            with zipfile.ZipFile(
                zip_path, "w", zipfile.ZIP_DEFLATED
            ) as zip_file:

                for page_number, page in enumerate(pdf_document, start=1):

                    pix = page.get_pixmap(
                        matrix=fitz.Matrix(2, 2),
                        alpha=False
                    )

                    image_name = f"page_{page_number}.jpg"

                    image_path = os.path.join(
                        job_output, image_name
                    )

                    pix.save(image_path)

                    zip_file.write(
                        image_path,
                        arcname=image_name
                    )

            pdf_document.close()

            response = send_file(
                zip_path,
                as_attachment=True,
                download_name="pdf_images.zip",
                mimetype="application/zip"
            )

            @response.call_on_close
            def cleanup():
                shutil.rmtree(job_upload, ignore_errors=True)
                shutil.rmtree(job_output, ignore_errors=True)

            return response

        except Exception as e:
            print("PDF to JPG error:", e)

            shutil.rmtree(job_upload, ignore_errors=True)
            shutil.rmtree(job_output, ignore_errors=True)

            return render_template(
                "pdf_to_jpg.html",
                error="Unable to convert this PDF. Please try another file."
            )

    return render_template("pdf_to_jpg.html")


# -------------------------
# JPG TO PDF
# -------------------------

@app.route("/jpg-to-pdf", methods=["GET", "POST"])
def jpg_to_pdf():

    if request.method == "POST":

        files = request.files.getlist("files")

        if not files or all(file.filename == "" for file in files):
            return render_template(
                "jpg_to_pdf.html",
                error="Please select at least one JPG image."
            )

        files = [file for file in files if file.filename != ""]

        job_id = str(uuid.uuid4())

        job_upload = os.path.join(UPLOAD_FOLDER, job_id)
        job_output = os.path.join(OUTPUT_FOLDER, job_id)

        os.makedirs(job_upload, exist_ok=True)
        os.makedirs(job_output, exist_ok=True)

        output_path = os.path.join(job_output, "converted_document.pdf")

        images = []

        try:
            for file in files:

                filename = secure_filename(file.filename)
                extension = os.path.splitext(filename)[1].lower()

                if extension not in [".jpg", ".jpeg", ".png"]:
                    raise ValueError("Unsupported image format")

                image = Image.open(file.stream)
                image.verify()

                file.stream.seek(0)

                image = Image.open(file.stream).convert("RGB")
                images.append(image)

            if not images:
                raise ValueError("No valid images")

            images[0].save(
                output_path,
                save_all=True,
                append_images=images[1:]
            )

            response = send_file(
                output_path,
                as_attachment=True,
                download_name="converted_document.pdf",
                mimetype="application/pdf"
            )

            @response.call_on_close
            def cleanup():
                for image in images:
                    image.close()

                shutil.rmtree(job_upload, ignore_errors=True)
                shutil.rmtree(job_output, ignore_errors=True)

            return response

        except Exception as e:
            print("JPG to PDF error:", e)

            for image in images:
                image.close()

            shutil.rmtree(job_upload, ignore_errors=True)
            shutil.rmtree(job_output, ignore_errors=True)

            return render_template(
                "jpg_to_pdf.html",
                error="Unable to convert these images. Please try again."
            )

    return render_template("jpg_to_pdf.html")


# -------------------------
# ROTATE PDF
# -------------------------

@app.route("/rotate-pdf", methods=["GET", "POST"])
def rotate_pdf():

    if request.method == "POST":

        file = request.files.get("file")
        rotation = request.form.get("rotation", "90")

        if not file or file.filename == "":
            return render_template(
                "rotate_pdf.html",
                error="Please select a PDF file."
            )

        filename = secure_filename(file.filename)

        if not filename.lower().endswith(".pdf"):
            return render_template(
                "rotate_pdf.html",
                error="Please upload a PDF file only."
            )

        if rotation not in ["90", "180", "270"]:
            return render_template(
                "rotate_pdf.html",
                error="Please select a valid rotation angle."
            )

        job_id = str(uuid.uuid4())

        job_upload = os.path.join(UPLOAD_FOLDER, job_id)
        job_output = os.path.join(OUTPUT_FOLDER, job_id)

        os.makedirs(job_upload, exist_ok=True)
        os.makedirs(job_output, exist_ok=True)

        input_path = os.path.join(job_upload, filename)
        output_path = os.path.join(job_output, "rotated_document.pdf")

        try:
            file.save(input_path)

            reader = PdfReader(input_path)
            writer = PdfWriter()

            if len(reader.pages) == 0:
                raise ValueError("PDF has no pages.")

            for page in reader.pages:
                page.rotate(int(rotation))
                writer.add_page(page)

            with open(output_path, "wb") as output_file:
                writer.write(output_file)

            response = send_file(
                output_path,
                as_attachment=True,
                download_name="rotated_document.pdf",
                mimetype="application/pdf"
            )

            @response.call_on_close
            def cleanup():
                shutil.rmtree(job_upload, ignore_errors=True)
                shutil.rmtree(job_output, ignore_errors=True)

            return response

        except Exception as e:
            print("Rotate PDF error:", e)

            shutil.rmtree(job_upload, ignore_errors=True)
            shutil.rmtree(job_output, ignore_errors=True)

            return render_template(
                "rotate_pdf.html",
                error="Unable to rotate this PDF. Please try another file."
            )

    return render_template("rotate_pdf.html")


# -------------------------
# PDF TO WORD
# -------------------------

@app.route("/pdf-to-word", methods=["GET", "POST"])
def pdf_to_word():

    if request.method == "POST":

        file = request.files.get("file")

        if not file or file.filename == "":
            return render_template(
                "pdf_to_word.html",
                error="Please select a PDF file."
            )

        filename = secure_filename(file.filename)

        if not filename.lower().endswith(".pdf"):
            return render_template(
                "pdf_to_word.html",
                error="Please upload a PDF file only."
            )

        job_id = str(uuid.uuid4())

        job_upload = os.path.join(UPLOAD_FOLDER, job_id)
        job_output = os.path.join(OUTPUT_FOLDER, job_id)

        os.makedirs(job_upload, exist_ok=True)
        os.makedirs(job_output, exist_ok=True)

        input_path = os.path.join(job_upload, filename)
        output_path = os.path.join(
            job_output,
            os.path.splitext(filename)[0] + ".docx"
        )

        try:
            file.save(input_path)

            converter = Converter(input_path)

            try:
                converter.convert(output_path)
            finally:
                converter.close()

            if not os.path.isfile(output_path):
                raise RuntimeError("Word file was not created.")

            response = send_file(
                output_path,
                as_attachment=True,
                download_name="converted_document.docx",
                mimetype="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            )

            @response.call_on_close
            def cleanup():
                shutil.rmtree(job_upload, ignore_errors=True)
                shutil.rmtree(job_output, ignore_errors=True)

            return response

        except Exception as e:
            print("PDF to Word error:", repr(e))

            shutil.rmtree(job_upload, ignore_errors=True)
            shutil.rmtree(job_output, ignore_errors=True)

            return render_template(
                "pdf_to_word.html",
                error="Unable to convert this PDF. Please try another file."
            )

    return render_template("pdf_to_word.html")


# -------------------------
# ADD PAGE NUMBERS
# -------------------------

@app.route("/add-page-numbers", methods=["GET", "POST"])
def add_page_numbers():

    if request.method == "POST":

        file = request.files.get("file")
        position = request.form.get("position", "bottom")

        if not file or file.filename == "":
            return render_template(
                "add_page_numbers.html",
                error="Please select a PDF file."
            )

        filename = secure_filename(file.filename)

        if not filename.lower().endswith(".pdf"):
            return render_template(
                "add_page_numbers.html",
                error="Please upload a PDF file only."
            )

        if position not in ["top", "bottom"]:
            position = "bottom"

        job_id = str(uuid.uuid4())

        job_upload = os.path.join(UPLOAD_FOLDER, job_id)
        job_output = os.path.join(OUTPUT_FOLDER, job_id)

        os.makedirs(job_upload, exist_ok=True)
        os.makedirs(job_output, exist_ok=True)

        input_path = os.path.join(job_upload, filename)
        output_path = os.path.join(job_output, "numbered_document.pdf")

        try:
            file.save(input_path)

            pdf = fitz.open(input_path)

            for page_number, page in enumerate(pdf, start=1):
                page_width = page.rect.width
                text = str(page_number)

                text_width = fitz.get_text_length(
                    text, fontname="helv", fontsize=11
                )

                x = (page_width - text_width) / 2
                y = 25 if position == "top" else page.rect.height - 25

                page.insert_text(
                    (x, y),
                    text,
                    fontsize=11,
                    fontname="helv"
                )

            pdf.save(output_path)
            pdf.close()

            response = send_file(
                output_path,
                as_attachment=True,
                download_name="numbered_document.pdf",
                mimetype="application/pdf"
            )

            @response.call_on_close
            def cleanup():
                shutil.rmtree(job_upload, ignore_errors=True)
                shutil.rmtree(job_output, ignore_errors=True)

            return response

        except Exception as e:
            print("Add page numbers error:", repr(e))

            shutil.rmtree(job_upload, ignore_errors=True)
            shutil.rmtree(job_output, ignore_errors=True)

            return render_template(
                "add_page_numbers.html",
                error="Unable to add page numbers. Please try another PDF."
            )

    return render_template("add_page_numbers.html")


# -------------------------
# PROTECT PDF
# -------------------------

@app.route("/protect-pdf", methods=["GET", "POST"])
def protect_pdf():

    if request.method == "POST":

        file = request.files.get("file")
        password = request.form.get("password", "")

        if not file or file.filename == "":
            return render_template(
                "protect_pdf.html",
                error="Please select a PDF file."
            )

        filename = secure_filename(file.filename)

        if not filename.lower().endswith(".pdf"):
            return render_template(
                "protect_pdf.html",
                error="Please upload a PDF file only."
            )

        if len(password) < 4:
            return render_template(
                "protect_pdf.html",
                error="Password must contain at least 4 characters."
            )

        job_id = str(uuid.uuid4())

        job_upload = os.path.join(UPLOAD_FOLDER, job_id)
        job_output = os.path.join(OUTPUT_FOLDER, job_id)

        os.makedirs(job_upload, exist_ok=True)
        os.makedirs(job_output, exist_ok=True)

        input_path = os.path.join(job_upload, filename)
        output_path = os.path.join(job_output, "protected_document.pdf")

        try:
            file.save(input_path)

            reader = PdfReader(input_path)

            if reader.is_encrypted:
                raise ValueError("The uploaded PDF is already password protected.")

            writer = PdfWriter()
            writer.append_pages_from_reader(reader)

            writer.encrypt(password)

            with open(output_path, "wb") as output_file:
                writer.write(output_file)

            response = send_file(
                output_path,
                as_attachment=True,
                download_name="protected_document.pdf",
                mimetype="application/pdf"
            )

            @response.call_on_close
            def cleanup():
                shutil.rmtree(job_upload, ignore_errors=True)
                shutil.rmtree(job_output, ignore_errors=True)

            return response

        except Exception as e:
            print("Protect PDF error:", repr(e))

            shutil.rmtree(job_upload, ignore_errors=True)
            shutil.rmtree(job_output, ignore_errors=True)

            return render_template(
                "protect_pdf.html",
                error="Unable to protect this PDF. Please try another file."
            )

    return render_template("protect_pdf.html")


# -------------------------
# FILE SIZE ERROR HANDLER
# -------------------------

@app.errorhandler(413)
def file_too_large(error):

    return render_template(
        "word_to_pdf.html",
        error="File size exceeds the 20 MB limit."
    ), 413


# -------------------------
# RUN APPLICATION
# -------------------------

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
