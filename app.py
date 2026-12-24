from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask import send_from_directory
from database import get_db_connection
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import os
import uuid
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY")
UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "uploads")

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]

        hashed_password = generate_password_hash(password)

        conn = get_db_connection()
        cursor = conn.cursor()

        try:
            cursor.execute(
                "INSERT INTO users (name, email, password) VALUES (%s, %s, %s)",
                (name, email, hashed_password)
            )

            conn.commit()
            flash("Registration successful! Please login.")

        except Exception:
            conn.rollback()
            flash("Email already exists or registration failed.")

        finally:
            cursor.close()
            conn.close()

        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            "SELECT * FROM users WHERE email = %s",
            (email,)
        )

        user = cursor.fetchone()

        cursor.close()
        conn.close()

        if user and check_password_hash(user["password"], password):

            session["user_id"] = user["id"]
            session["user_name"] = user["name"]

            return redirect(url_for("dashboard"))

        flash("Invalid email or password.")

    return render_template("login.html")


@app.route("/dashboard")
def dashboard():

    if "user_id" not in session:
        return redirect(url_for("login"))

    return render_template("dashboard.html")

@app.route("/upload", methods=["GET", "POST"])
def upload():

    if "user_id" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":

        if "file" not in request.files:
            flash("No file selected.")
            return redirect(url_for("upload"))

        file = request.files["file"]

        if file.filename == "":
            flash("Please select a file.")
            return redirect(url_for("upload"))

        original_filename = secure_filename(file.filename)

        if not original_filename:
            flash("Invalid file name.")
            return redirect(url_for("upload"))

        extension = os.path.splitext(original_filename)[1]
        storage_key = uuid.uuid4().hex + extension

        file_path = os.path.join(UPLOAD_FOLDER, storage_key)

        file.save(file_path)

        file_size = os.path.getsize(file_path)

        conn = get_db_connection()
        cursor = conn.cursor()

        try:
            cursor.execute(
                """
                INSERT INTO files (user_id, file_name, s3_key, file_size)
                VALUES (%s, %s, %s, %s)
                """,
                (
                    session["user_id"],
                    original_filename,
                    storage_key,
                    file_size
                )
            )

            conn.commit()
            flash("File uploaded successfully!")

        except Exception:
            conn.rollback()
            os.remove(file_path)
            flash("File upload failed.")

        finally:
            cursor.close()
            conn.close()

        return redirect(url_for("my_files"))

    return render_template("upload.html")

@app.route("/my-files")
def my_files():

    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        """
        SELECT id, file_name, s3_key, file_size, upload_date
        FROM files
        WHERE user_id = %s
        ORDER BY upload_date DESC
        """,
        (session["user_id"],)
    )

    files = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("my_files.html", files=files)

@app.route("/download/<int:file_id>")
def download_file(file_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        """
        SELECT file_name, s3_key
        FROM files
        WHERE id = %s AND user_id = %s
        """,
        (file_id, session["user_id"])
    )

    file = cursor.fetchone()

    cursor.close()
    conn.close()

    if not file:
        flash("File not found.")
        return redirect(url_for("my_files"))

    return send_from_directory(
        UPLOAD_FOLDER,
        file["s3_key"],
        as_attachment=True,
        download_name=file["file_name"]
    )

@app.route("/delete/<int:file_id>", methods=["POST"])
def delete_file(file_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        """
        SELECT s3_key
        FROM files
        WHERE id = %s AND user_id = %s
        """,
        (file_id, session["user_id"])
    )

    file = cursor.fetchone()

    if not file:
        cursor.close()
        conn.close()
        flash("File not found.")
        return redirect(url_for("my_files"))

    try:
        cursor.execute(
            "DELETE FROM files WHERE id = %s AND user_id = %s",
            (file_id, session["user_id"])
        )

        conn.commit()

        file_path = os.path.join(UPLOAD_FOLDER, file["s3_key"])

        if os.path.isfile(file_path):
            os.remove(file_path)

        flash("File deleted successfully!")

    except Exception:
        conn.rollback()
        flash("File deletion failed.")

    finally:
        cursor.close()
        conn.close()

    return redirect(url_for("my_files"))



@app.route("/logout")
def logout():

    session.clear()
    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(debug=True, port=5004)