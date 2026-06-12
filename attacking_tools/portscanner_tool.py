# portscanner_tool.py
from flask import Blueprint, render_template, request, make_response
import socket

portscanner_tool_bp = Blueprint('portscanner', __name__)

@portscanner_tool_bp.route('/portscanner_tool', methods=['GET', 'POST'])
def portscanner_tool():
    result = ""
    if request.method == 'POST':
        targets_input = request.form.get('targets')
        port_count_input = request.form.get('port_count')
        specific_ports_input = request.form.get('specific_ports')

        if not targets_input:
            return render_template("attacking tools/portscanner_tool.html", result="Please provide at least one target IP.")

        targets = [target.strip() for target in targets_input.split(',') if target.strip()]
        ports_to_scan = set()

        if port_count_input:
            try:
                port_count = int(port_count_input)
                ports_to_scan.update(range(1, port_count + 1))
            except ValueError:
                return render_template("attacking tools/portscanner_tool.html", result="Invalid number of ports.")

        if specific_ports_input:
            try:
                specific_ports = [int(p.strip()) for p in specific_ports_input.split(',') if p.strip()]
                ports_to_scan.update(specific_ports)
            except ValueError:
                return render_template("attacking tools/portscanner_tool.html", result="Invalid specific ports list.")

        if not ports_to_scan:
            return render_template("attacking tools/portscanner_tool.html", result="Please provide at least one port to scan.")

        final_result = []
        for target in targets:
            final_result.append(f"\n--- Scanning {target} ---")
            open_ports = []
            for port in sorted(ports_to_scan):
                try:
                    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    sock.settimeout(1)
                    result_code = sock.connect_ex((target, port))
                    if result_code == 0:
                        try:
                            banner = sock.recv(1024).decode(errors="ignore").strip()
                        except:
                            banner = "No banner"
                        open_ports.append(f"[+] Open: Port {port} | Banner: {banner}")
                    sock.close()
                except:
                    pass
            if open_ports:
                final_result.extend(open_ports)
            else:
                final_result.append(f"All scanned ports are closed for {target}.")

        result = "\n".join(final_result)

    return render_template("attacking tools/portscanner_tool.html", result=result)


@portscanner_tool_bp.route('/download_portscan_output', methods=['POST'])
def download_portscan_output():
    data = request.form.get('result')
    response = make_response(data)
    response.headers['Content-Disposition'] = 'attachment; filename=portscan_result.txt'
    response.mimetype = 'text/plain'
    return response
