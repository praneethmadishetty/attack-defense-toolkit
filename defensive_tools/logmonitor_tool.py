from flask import Blueprint, render_template, request, send_file
import os
import time
import smtplib
from email.message import EmailMessage

logmonitor_tool_bp = Blueprint('logmonitor_tool', __name__)

UPLOAD_FOLDER = '/tmp'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

def send_email_alert(to_email, pattern, matches):
    msg = EmailMessage()
    msg.set_content(f"The following entries matched your pattern '{pattern}':\n\n{matches}")
    msg['Subject'] = f"Log Monitor Alert - Pattern: {pattern}"
    msg['From'] = 'your_email@example.com'
    msg['To'] = to_email

    # ⚠️ Make sure to configure this before deploying
    try:
        with smtplib.SMTP('smtp.example.com', 587) as smtp:
            smtp.starttls()
            smtp.login('your_email@example.com', 'your_password')
            smtp.send_message(msg)
    except Exception as e:
        print(f"Email sending failed: {e}")

@logmonitor_tool_bp.route('/logmonitor_tool', methods=['GET'])
def logmonitor_tool_form():
    return render_template('defensive tools/logmonitor_tool.html')

@logmonitor_tool_bp.route('/run_logmonitor', methods=['POST'])
def run_logmonitor():
    pattern = request.form['pattern'].strip()
    email = request.form.get('email', '').strip()
    interval = int(request.form.get('interval', '0'))
    uploaded_file = request.files.get('logfile')

    if not uploaded_file or not uploaded_file.filename.endswith('.log'):
        return render_template('defensive tools/logmonitor_tool.html', error="Only .log files are allowed.")

    file_path = os.path.join(UPLOAD_FOLDER, uploaded_file.filename)
    uploaded_file.save(file_path)

    matches = []

    def scan_file():
        with open(file_path, 'r', errors='ignore') as f:
            return [line for line in f if pattern in line]

    if interval > 0:
        for _ in range(3):  # scan 3 times as example
            matches = scan_file()
            if matches:
                break
            time.sleep(interval)
    else:
        matches = scan_file()

    if matches:
        result_text = ''.join(matches)
        if email:
            send_email_alert(email, pattern, result_text)
    else:
        result_text = "No entries found matching the pattern. Please try a different keyword or check your log file."

    # Save result to file
    result_file = os.path.join(UPLOAD_FOLDER, 'matched_logs.txt')
    with open(result_file, 'w') as f:
        f.write(result_text)

    return render_template('defensive tools/logmonitor_tool.html', result=result_text, pattern=pattern)

@logmonitor_tool_bp.route('/download_log', methods=['POST'])
def download_log():
    result_text = request.form['result']
    download_path = os.path.join(UPLOAD_FOLDER, 'matched_logs.txt')
    with open(download_path, 'w') as f:
        f.write(result_text)
    return send_file(download_path, as_attachment=True)
