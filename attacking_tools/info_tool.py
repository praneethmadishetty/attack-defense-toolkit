from flask import Blueprint, request, render_template
import whois
import socket
import json  # ✅ ADD THIS LINE

info_tool_bp = Blueprint('info_tool', __name__)

@info_tool_bp.route('/info_tool', methods=['GET', 'POST'])
def info_tool():
    result = ""
    domain = ""
    if request.method == 'POST':
        domain = request.form['domain']
        try:
            w = whois.whois(domain)
            ip = socket.gethostbyname(domain)

            # ✅ Format WHOIS output as nicely indented JSON string
            result += f"Domain: {domain}\n"
            result += f"IP Address: {ip}\n\n"
            result += f"DOMAIN Info:\n{json.dumps(w, indent=2, default=str)}"

        except Exception as e:
            result = f"Error fetching info: {str(e)}"

    return render_template('attacking tools/info_tool.html', result=result, domain=domain)
