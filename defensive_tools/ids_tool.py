from flask import Blueprint, render_template, request
from scapy.all import sniff, TCP, IP
import threading
import time

ids_tool_bp = Blueprint('ids_tool', __name__, template_folder='templates/defensive_tools')

alerts = []

@ids_tool_bp.route('/ids_tool', methods=['GET', 'POST'])
def ids_tool():
    global alerts
    alerts = []  # reset alerts on every new request

    if request.method == 'POST':
        interface = request.form.get('interface')
        threshold = int(request.form.get('threshold'))
        detection_type = request.form.get('detection_type')
        logfile = request.form.get('logfile')  # currently not writing to file
        duration = int(request.form.get('duration'))

        # Define the packet handler function with enhanced detection logic
        def packet_callback(pkt):
            if pkt.haslayer(TCP) and pkt.haslayer(IP):
                tcp = pkt[TCP]
                flags = tcp.flags

                alert = None
                # SYN scan: SYN flag only (0x02)
                if flags == 0x02:
                    alert = f"SYN scan detected from {pkt[IP].src} to {pkt[IP].dst}:{tcp.dport}"

                # NULL scan: no flags (0x00)
                elif flags == 0x00:
                    alert = f"NULL scan detected from {pkt[IP].src} to {pkt[IP].dst}:{tcp.dport}"

                # Xmas scan: FIN, PSH, URG flags set (0x29)
                elif flags == 0x29:
                    alert = f"Xmas scan detected from {pkt[IP].src} to {pkt[IP].dst}:{tcp.dport}"

                if alert:
                    alerts.append(alert)

        # Run sniffing in a separate thread to avoid blocking Flask
        def run_sniffer():
            sniff(iface=interface, prn=packet_callback, store=0, timeout=duration)

        thread = threading.Thread(target=run_sniffer)
        thread.start()
        thread.join()  # wait for sniffing to finish

        # Limit alerts to threshold count
        alert_count = len(alerts)
        if alert_count > threshold:
            displayed_alerts = alerts[:threshold]
        else:
            displayed_alerts = alerts

        return render_template('defensive tools/ids_tool.html',
                               interface=interface,
                               threshold=threshold,
                               detection_type=detection_type,
                               logfile=logfile,
                               duration=duration,
                               alerts=displayed_alerts,
                               alert_count=alert_count)
    
    # GET request: just render empty form
    return render_template('defensive tools/ids_tool.html')
