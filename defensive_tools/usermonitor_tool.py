from flask import Blueprint, render_template, request, send_file
import os
import re
from datetime import datetime

usermonitor_tool_bp = Blueprint('usermonitor_tool', __name__)

UPLOAD_FOLDER = '/tmp/usermonitor'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# Basic log matcher (works with lines like:
# "2025-08-25 02:15:12 | user=alice | action=login_failed | ip=192.168.1.10"
LOG_PATTERN = re.compile(
    r"(?P<ts>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}).*?\buser=(?P<user>[\w\.\-\@]+).*?\baction=(?P<action>[A-Za-z0-9_\- ]+).*?\bip=(?P<ip>[\d\.]+)",
    re.IGNORECASE
)

def analyze_user_behavior(file_path, failed_threshold=3, quiet_start=0, quiet_end=5):
    issues = []
    failed_counts = {}
    minute_ip_buckets = {}  # {user: {minute: set(ips)}}
    parsed = 0
    total = 0

    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        for raw in f:
            total += 1
            line = raw.strip()
            m = LOG_PATTERN.search(line)

            # Fallback: also catch simple phrases if format is different
            if not m:
                # Generic detections
                low = line.lower()
                if "failed login" in low:
                    issues.append(f"⚠️ Failed login: {line}")
                if "escalated privileges" in low or "privilege escalation" in low:
                    issues.append(f"⚠️ Privilege escalation: {line}")
                if "unauthorized access" in low or "access sensitive" in low or "access_secret" in low:
                    issues.append(f"⚠️ Sensitive/unauthorized access: {line}")
                continue

            parsed += 1
            ts_str = m.group('ts')
            user = m.group('user')
            action = m.group('action').strip().lower()
            ip = m.group('ip')

            # Parse time
            try:
                ts = datetime.strptime(ts_str, "%Y-%m-%d %H:%M:%S")
            except ValueError:
                ts = None

            # Failed login counting
            if 'login_failed' in action or 'failed' in action:
                failed_counts[user] = failed_counts.get(user, 0) + 1
                if failed_counts[user] > failed_threshold:
                    issues.append(
                        f"⚠️ Excessive failed logins: user='{user}' exceeded {failed_threshold} (latest {ts_str} from {ip})"
                    )

            # Unusual login hours (quiet hours)
            if ('login_success' in action or action == 'login') and ts:
                hour = ts.hour
                if quiet_start <= quiet_end:
                    in_quiet = quiet_start <= hour < quiet_end
                else:  # range crosses midnight (e.g., 23–5)
                    in_quiet = (hour >= quiet_start) or (hour < quiet_end)
                if in_quiet:
                    issues.append(
                        f"⚠️ Unusual login time: user='{user}' at {ts_str} from {ip} (quiet hours {quiet_start:02d}:00–{quiet_end:02d}:00)"
                    )

            # Sensitive access heuristics
            if action.startswith('access_') and any(k in action for k in ['secret', 'sensitive', 'confidential', 'priv']):
                issues.append(
                    f"⚠️ Sensitive access: user='{user}' action='{action}' from {ip} at {ts_str}"
                )

            # Multiple IPs per minute for same user
            if ts:
                minute = ts.strftime("%Y-%m-%d %H:%M")
                minute_ip_buckets.setdefault(user, {}).setdefault(minute, set()).add(ip)

    # Check minute-IP buckets
    for user, buckets in minute_ip_buckets.items():
        for minute, ips in buckets.items():
            if len(ips) >= 3:
                issues.append(
                    f"⚠️ Multiple IPs observed: user='{user}' from {len(ips)} IPs within {minute}"
                )

    summary = [
        "",
        f"Total lines read: {total}",
        f"Events parsed (matched structured pattern): {parsed}",
        f"Failed login threshold: {failed_threshold}",
        "Note: Also scanned unstructured lines for common suspicious phrases."
    ]

    if issues:
        return "⚠️ Suspicious Behavior Detected:\n\n" + "\n".join(issues) + "\n" + "\n".join(summary)
    else:
        return "✅ No suspicious behavior detected.\n" + "\n".join(summary)


@usermonitor_tool_bp.route('/usermonitor_tool', methods=['GET'])
def usermonitor_tool_form():
    return render_template('defensive tools/usermonitor_tool.html')


@usermonitor_tool_bp.route('/run_usermonitor', methods=['POST'])
def run_usermonitor():
    uploaded_file = request.files.get('logfile')
    if not uploaded_file:
        return render_template('defensive tools/usermonitor_tool.html', error="Please upload a log file.")

    # Optional thresholds (hidden or future use—kept simple for parity with other tools)
    try:
        failed_threshold = int(request.form.get('failed_threshold', '3'))
    except ValueError:
        failed_threshold = 3

    try:
        quiet_start = int(request.form.get('quiet_start', '0'))
        quiet_end = int(request.form.get('quiet_end', '5'))
        quiet_start = max(0, min(23, quiet_start))
        quiet_end = max(0, min(23, quiet_end))
    except ValueError:
        quiet_start, quiet_end = 0, 5

    file_path = os.path.join(UPLOAD_FOLDER, uploaded_file.filename)
    uploaded_file.save(file_path)

    result_text = analyze_user_behavior(
        file_path,
        failed_threshold=failed_threshold,
        quiet_start=quiet_start,
        quiet_end=quiet_end
    )

    # Save result for download (UTF-8 to support emojis)
    result_file = os.path.join(UPLOAD_FOLDER, 'usermonitor_result.txt')
    with open(result_file, 'w', encoding='utf-8') as f:
        f.write(result_text)

    return render_template('defensive tools/usermonitor_tool.html', result=result_text)


@usermonitor_tool_bp.route('/download_usermonitor_report', methods=['POST'])
def download_usermonitor_report():
    # Re-write current result so the file always reflects what the user sees
    result_text = request.form['result']
    download_path = os.path.join(UPLOAD_FOLDER, 'usermonitor_result.txt')
    with open(download_path, 'w', encoding='utf-8') as f:
        f.write(result_text)
    return send_file(download_path, as_attachment=True)
