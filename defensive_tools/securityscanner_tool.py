from flask import Blueprint, render_template, request, send_file
import os

securityscanner_tool_bp = Blueprint('securityscanner_tool', __name__)

UPLOAD_FOLDER = '/tmp/security_scanner'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# Define suspicious patterns (basic examples)
SUSPICIOUS_PATTERNS = [
    "eval(",
    "exec(",
    "os.system(",
    "subprocess.Popen(",
    "subprocess.call(",
    "import base64",
    "base64.b64decode(",
    "pickle.loads(",
    "yaml.load(",
    "input(",
    "password",
    "DROP TABLE",
    "UNION SELECT",
    "INSERT INTO",
    "DELETE FROM",
    "xp_cmdshell"
]

@securityscanner_tool_bp.route('/securityscanner_tool', methods=['GET'])
def securityscanner_tool_form():
    return render_template('defensive tools/securityscanner_tool.html')

@securityscanner_tool_bp.route('/run_securityscanner', methods=['POST'])
def run_securityscanner():
    uploaded_file = request.files.get('file')

    if not uploaded_file:
        return render_template('defensive tools/securityscanner_tool.html', error="Please upload a file.")

    file_path = os.path.join(UPLOAD_FOLDER, uploaded_file.filename)
    uploaded_file.save(file_path)

    matches = []
    with open(file_path, 'r', errors='ignore') as f:
        for line_num, line in enumerate(f, start=1):
            for pattern in SUSPICIOUS_PATTERNS:
                if pattern.lower() in line.lower():
                    matches.append(f"[Line {line_num}] Suspicious pattern '{pattern}' found: {line.strip()}")

    if matches:
        result_text = "⚠️ Potential Security Issues Found:\n\n" + "\n".join(matches)
    else:
        result_text = "✅ No suspicious patterns detected. File seems clean."

    # Save result
    result_file = os.path.join(UPLOAD_FOLDER, 'security_scan_result.txt')
    with open(result_file, 'w', encoding='utf-8') as f:
        f.write(result_text)

    return render_template('defensive tools/securityscanner_tool.html', result=result_text)

@securityscanner_tool_bp.route('/download_security_report', methods=['POST'])
def download_security_report():
    result_text = request.form['result']
    download_path = os.path.join(UPLOAD_FOLDER, 'security_scan_result.txt')
    with open(download_path, 'w', encoding='utf-8') as f:
        f.write(result_text)
    return send_file(download_path, as_attachment=True)
