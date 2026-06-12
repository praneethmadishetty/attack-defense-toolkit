from flask import Blueprint, request, render_template, send_file
import os

firewall_tool_bp = Blueprint('firewall_tool', __name__, template_folder='templates')

@firewall_tool_bp.route('/firewall_tool')
def firewall_page():
    return render_template('defensive tools/firewall_tool.html')

@firewall_tool_bp.route('/generate_firewall_rules', methods=['POST'])
def generate_firewall_rules():
    platform = request.form['platform'].strip().lower()
    port = request.form['port'].strip()
    protocol = request.form['protocol'].strip().lower()
    action = request.form['action'].strip().lower()

    if platform == 'windows':
        cmd = f'netsh advfirewall firewall add rule name="CustomRule" dir=in action={action} protocol={protocol} localport={port}'
    elif platform == 'linux':
        cmd = f'sudo iptables -A INPUT -p {protocol} --dport {port} -j {"ACCEPT" if action=="allow" else "DROP"}'
    elif platform == 'mac':
        cmd = f'echo "macOS does not support port-level rules via pf easily. Use pfctl manually."'
    else:
        return "Unsupported platform", 400

    filepath = "generated_firewall_rule.sh"
    with open(filepath, 'w') as f:
        f.write(cmd + "\n")

    return send_file(filepath, as_attachment=True)
