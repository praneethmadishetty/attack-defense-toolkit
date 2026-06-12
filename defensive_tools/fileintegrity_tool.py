from flask import Blueprint, render_template, request, send_file
import os
import hashlib
import json
import time

fileintegrity_tool_bp = Blueprint('fileintegrity_tool', __name__)

UPLOAD_FOLDER = '/tmp/file_integrity'
HASH_DB_FILE = os.path.join(UPLOAD_FOLDER, 'hashes.json')

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# Initialize hash database if not exists
if not os.path.exists(HASH_DB_FILE):
    with open(HASH_DB_FILE, 'w') as f:
        json.dump({}, f)

def calculate_hash(file_path, algorithm="sha256"):
    """Calculate cryptographic hash of a file."""
    h = hashlib.new(algorithm)
    with open(file_path, 'rb') as f:
        for chunk in iter(lambda: f.read(4096), b''):
            h.update(chunk)
    return h.hexdigest()

@fileintegrity_tool_bp.route('/fileintegrity_tool', methods=['GET'])
def fileintegrity_tool_form():
    return render_template('defensive tools/fileintegrity_tool.html')

@fileintegrity_tool_bp.route('/run_fileintegrity', methods=['POST'])
def run_fileintegrity():
    uploaded_file = request.files.get('file')
    algorithm = request.form.get('algorithm', 'sha256')

    if not uploaded_file:
        return render_template('defensive tools/fileintegrity_tool.html', error="Please upload a file.")

    # Save uploaded file
    file_path = os.path.join(UPLOAD_FOLDER, uploaded_file.filename)
    uploaded_file.save(file_path)

    # Calculate hash
    file_hash = calculate_hash(file_path, algorithm)

    # Load hash database
    with open(HASH_DB_FILE, 'r') as f:
        hash_db = json.load(f)

    status = ""
    if uploaded_file.filename in hash_db:
        if hash_db[uploaded_file.filename] == file_hash:
            status = f"File '{uploaded_file.filename}' is intact. No changes detected."
        else:
            status = f"File '{uploaded_file.filename}' has been modified! Hash mismatch detected."
    else:
        status = f"File '{uploaded_file.filename}' registered for integrity monitoring."

    # Update database
    hash_db[uploaded_file.filename] = file_hash
    with open(HASH_DB_FILE, 'w') as f:
        json.dump(hash_db, f, indent=4)

    # Save result to file
    result_text = f"File: {uploaded_file.filename}\nHash ({algorithm}): {file_hash}\nStatus: {status}"
    result_file = os.path.join(UPLOAD_FOLDER, 'integrity_result.txt')
    with open(result_file, 'w') as f:
        f.write(result_text)

    return render_template('defensive tools/fileintegrity_tool.html', result=result_text)

@fileintegrity_tool_bp.route('/download_integrity_report', methods=['POST'])
def download_integrity_report():
    result_text = request.form['result']
    download_path = os.path.join(UPLOAD_FOLDER, 'integrity_result.txt')
    with open(download_path, 'w') as f:
        f.write(result_text)
    return send_file(download_path, as_attachment=True)
