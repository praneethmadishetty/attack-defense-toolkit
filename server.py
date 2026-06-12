import datetime
import io
from urllib import response
from flask import Flask, render_template, request, send_file
from attacking_tools import info_tool
from login_templ import handle_login
from signup_templ import handle_signup
from attacking_tools.info_tool import info_tool_bp
from attacking_tools.emailscraper_tool import email_scraper_bp
from attacking_tools.portscanner_tool import portscanner_tool_bp
from attacking_tools.httpheader_tool import http_header_tool_bp
from attacking_tools.bruteforcer_tool import bruteforcer_tool_bp
from attacking_tools.dirdiscovery_tool import dirdiscovery_tool_bp
from defensive_tools.ids_tool import ids_tool_bp
from defensive_tools.firewall_tool import firewall_tool_bp
from defensive_tools.logmonitor_tool import logmonitor_tool_bp
from defensive_tools.fileintegrity_tool import fileintegrity_tool_bp
from defensive_tools.securityscanner_tool import securityscanner_tool_bp
from defensive_tools.usermonitor_tool import usermonitor_tool_bp

app = Flask(__name__)
app.secret_key = 'praneeth_kumar_1234567890'  # Required for flashing messages

@app.route("/")
def visit_mainpage():
    return render_template('mainpage.html')

@app.route("/mainpage")
def visit_mainpage2():
    return render_template('mainpage.html')

@app.route("/login")
def visit_login():
    return render_template('login.html')

@app.route("/signup")
def visit_signup():
    return render_template('signup.html')

@app.route("/signup", methods=['POST'])
def signup_route():
    return handle_signup(request)

@app.route("/login", methods=['POST'])
def login_route():
    return handle_login(request)

@app.route("/service")
def visit_service():
    return render_template('service.html')

@app.route("/info_tool")
def visit_info_tool():
    return render_template('attacking tools/info_tool.html')

@app.route("/emailscraper_tool")
def visit_emailscraper_tool():
    
    return render_template('attacking tools/emailscraper_tool.html')

@app.route("/portscanner_tool")
def visit_portscanner_tool():
    return render_template('attacking tools/portscanner_tool.html')

@app.route("/backdoor_tool")
def visit_backdoor_tool():
    return render_template('attacking tools/backdoor_tool.html')

@app.route("/bruteforcer_tool")
def visit_bruteforcer_tool():
    return render_template('attacking tools/bruteforcer_tool.html')

@app.route("/dirdiscovery_tool")
def visit_dirdiscovery_tool():
    return render_template('attacking tools/dirdiscovery_tool.html')

@app.route("/createown_tool")
def visit_createown_tool():
    return render_template('attacking tools/createown_tool.html')

@app.route("/ids_tool")
def visit_ids_tool():
    return render_template('defensive tools/ids_tool.html')

@app.route("/firewall_tool")
def visit_firewall_tool():
    return render_template('defensive tools/firewall_tool.html')

@app.route("/logmonitor_tool")
def visit_logmonitor_tool():
    return render_template('defensive tools/logmonitor_tool.html')

@app.route("/fileintegrity_tool")
def visit_filemonitor_tool():
    return render_template('defensive tools/fileintegrity_tool.html')

@app.route("/secscanner_tool")
def visit_secscanner_tool():
    return render_template('defensive tools/secscanner_tool.html')

@app.route("/usermonitor_tool")
def visit_usermonitor_tool():
    return render_template('defensive tools/usermonitor_tool.html')

@app.route("/createnew_tool")
def visit_createnew_tool():
    return render_template('defensive tools/createnew_tool.html')

app.register_blueprint(info_tool_bp)

app.register_blueprint(email_scraper_bp)

app.register_blueprint(portscanner_tool_bp)

app.register_blueprint(http_header_tool_bp)

app.register_blueprint(bruteforcer_tool_bp)

app.register_blueprint(dirdiscovery_tool_bp)

app.register_blueprint(ids_tool_bp)

app.register_blueprint(firewall_tool_bp)

app.register_blueprint(logmonitor_tool_bp)

app.register_blueprint(fileintegrity_tool_bp)

app.register_blueprint(securityscanner_tool_bp)

app.register_blueprint(usermonitor_tool_bp)


@app.route('/download_info', methods=['POST'])
def download_info():
    domain = request.form.get('domain', 'unknown_domain')
    result = request.form.get('result', '')

    filename = f"{domain}_info_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    file_data = io.BytesIO()
    file_data.write(result.encode('utf-8'))
    file_data.seek(0)

    return send_file(
        file_data,
        as_attachment=True,
        download_name=filename,
        mimetype='text/plain'
    )

if __name__ == "__main__":
    app.run(debug=True)
app = app