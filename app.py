from flask import Flask, request, jsonify, send_from_directory, abort
from flask_cors import CORS
from werkzeug.utils import secure_filename
import mysql.connector
import os

app = Flask(__name__)
CORS(app)

# ==== Upload folder (absolute path) ====
APP_ROOT = app.root_path
UPLOAD_FOLDER = os.path.join(APP_ROOT, "uploads")
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ==== DB ====
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="8265",
    database="digikraft"
)
cursor = db.cursor(dictionary=True)

# -------------------------
# Register
# -------------------------
@app.route('/register', methods=['POST'])
def register():
    data = request.json
    try:
        cursor.execute(
            "INSERT INTO users (fullname, email, phone, dob, password) VALUES (%s, %s, %s, %s, %s)",
            (data['fullname'], data['email'], data['phone'], data['dob'], data['password'])
        )
        db.commit()
        return jsonify({"message": "User registered successfully"})
    except mysql.connector.IntegrityError:
        return jsonify({"message": "Email already exists"}), 400
    except Exception as e:
        return jsonify({"message": str(e)}), 500

# -------------------------
# Login
# -------------------------
@app.route('/login', methods=['POST'])
def login():
    data = request.json
    email = data.get("email")
    password = data.get("password")
    cursor.execute("SELECT * FROM users WHERE email=%s AND password=%s", (email, password))
    user = cursor.fetchone()
    if user:
        return jsonify({"message": "Login Successful", "user": user})
    return jsonify({"message": "Invalid Email or Password"}), 401

# -------------------------
# Verify user
# -------------------------
@app.route('/verify_user', methods=['POST'])
def verify_user():
    data = request.json
    email = data.get('email')
    dob = data.get('dob')
    cursor.execute("SELECT * FROM users WHERE email=%s AND dob=%s", (email, dob))
    user = cursor.fetchone()
    return jsonify({"status": "success" if user else "fail"})

# -------------------------
# Reset password
# -------------------------
@app.route('/reset_password', methods=['POST'])
def reset_password():
    data = request.json
    email = data.get('email')
    password = data.get('password')
    cursor.execute("UPDATE users SET password=%s WHERE email=%s", (password, email))
    db.commit()
    return jsonify({"status": "success"})

# -------------------------
# Upload document
# -------------------------
@app.route("/upload", methods=["POST"])
def upload():
    email = request.form.get("email")
    uploaded_files = request.files.getlist("file")

    if not email:
        return jsonify({"message": "Email is required"}), 400
    if not uploaded_files:
        return jsonify({"message": "No files received"}), 400

    for f in uploaded_files:
        if not f or f.filename == "":
            continue
        filename = secure_filename(f.filename)
        save_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        f.save(save_path)

        # 👉 DB मध्ये filename + filepath दोन्ही सेव्ह कर
        rel_path = f"uploads/{filename}"
        cursor.execute(
            "INSERT INTO documents (user_email, filename, filepath) VALUES (%s, %s, %s)",
            (email, filename, rel_path)
        )
    db.commit()
    return jsonify({"message": "Files uploaded successfully!"})

# -------------------------
# Fetch User Files
# -------------------------
@app.route('/get_files', methods=['POST'])
def get_files():
    data = request.json
    email = data.get('email')
    cursor.execute(
        "SELECT id, filename, filepath, uploaded_at FROM documents WHERE user_email=%s ORDER BY uploaded_at DESC",
        (email,)
    )
    files = cursor.fetchall()

    # frontend ला URL द्या
    for f in files:
        # जर filepath NULL असेल तर fallback द्या
        if not f["filepath"]:
            f["filepath"] = f"uploads/{f['filename']}"
        f["url"] = f"/{f['filepath']}"
    return jsonify({"files": files})
# -------------------------
# Serve uploads (VIEW in browser)
# -------------------------
@app.route('/uploads/<path:filename>', methods=['GET'])
def serve_upload(filename):
    # सुरक्षा: path traversal टाळा
    safe_name = secure_filename(filename)
    full_path = os.path.join(app.config['UPLOAD_FOLDER'], safe_name)
    if not os.path.exists(full_path):
        abort(404)
    return send_from_directory(app.config['UPLOAD_FOLDER'], safe_name)

# -------------------------
# Download by id (optional but nice)
# -------------------------
@app.route('/download/<int:file_id>', methods=['GET'])
def download_by_id(file_id):
    cursor.execute("SELECT filename FROM documents WHERE id=%s", (file_id,))
    row = cursor.fetchone()
    if not row:
        abort(404)
    safe_name = secure_filename(row["filename"])
    return send_from_directory(app.config['UPLOAD_FOLDER'], safe_name, as_attachment=True)

# -------------------------
# Delete file
# -------------------------

@app.route('/delete_file/<int:file_id>', methods=['DELETE'])
def delete_file(file_id):
    cursor.execute("SELECT filename, filepath FROM documents WHERE id=%s", (file_id,))
    row = cursor.fetchone()
    if not row:
        return jsonify({"message": "File not found"}), 404

    safe_name = secure_filename(row['filename'])
    # जर DB मध्ये filepath असेल तर वापर, नसेल तर fallback
    file_path = os.path.join(APP_ROOT, row['filepath']) if row['filepath'] else os.path.join(app.config['UPLOAD_FOLDER'], safe_name)

    try:
        if os.path.exists(file_path):
            os.remove(file_path)
        cursor.execute("DELETE FROM documents WHERE id=%s", (file_id,))
        db.commit()
        return jsonify({"message": "File deleted successfully"})
    except Exception as e:
        return jsonify({"message": str(e)}), 500
# -------------------------
if __name__ == "__main__":
    app.run(debug=True)
