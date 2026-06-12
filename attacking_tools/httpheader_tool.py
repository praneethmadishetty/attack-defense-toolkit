from flask import Blueprint, render_template, request, make_response
import requests

http_header_tool_bp = Blueprint('http_header_tool', __name__)

@http_header_tool_bp.route('/httpheader_tool', methods=['GET', 'POST'])
def http_header_tool():
    headers_text = None
    error = None

    if request.method == 'POST':
        url = request.form.get('url', '').strip()
        if not url:
            error = "Please enter a valid URL."
        else:
            if not (url.startswith('http://') or url.startswith('https://')):
                url = 'http://' + url  # default to http if no scheme provided
            try:
                resp = requests.get(url, timeout=5)
                headers = resp.headers
                # Format headers nicely
                headers_text = "\n".join(f"{k}: {v}" for k, v in headers.items())
            except Exception as e:
                error = f"Failed to fetch headers: {str(e)}"

    return render_template("attacking tools/httpheader_tool.html", headers=headers_text, error=error)


@http_header_tool_bp.route('/download_headers', methods=['POST'])
def download_headers():
    headers_data = request.form.get('headers_data', '')
    response = make_response(headers_data)
    response.headers['Content-Disposition'] = 'attachment; filename=http_headers.txt'
    response.mimetype = 'text/plain'
    return response
