from flask import Blueprint, request, render_template
import subprocess
import os

dirdiscovery_tool_bp = Blueprint('dirdiscovery_tool', __name__)

# Update this path according to where you extracted SecLists wordlists
SECLISTS_WORDLIST = r"C:\tools\SecLists\Discovery\Web-Content\common.txt"

# Update this to your Gobuster executable path
GOBUSTER_PATH = r"C:\gobuster\gobuster.exe"

@dirdiscovery_tool_bp.route('/dirdiscovery_tool', methods=['GET', 'POST'])
def dirdiscovery_tool():
    result = ""
    url = ""

    if request.method == 'POST':
        url = request.form.get('url')

        if not url:
            result = "Please provide a target URL."
            return render_template('attacking tools/dirdiscovery_tool.html', result=result, url=url)

        # Make sure Gobuster and wordlist exist
        if not os.path.isfile(GOBUSTER_PATH):
            result = f"Gobuster not found at {GOBUSTER_PATH}. Please check the path."
            return render_template('attacking tools/dirdiscovery_tool.html', result=result, url=url)
        if not os.path.isfile(SECLISTS_WORDLIST):
            result = f"Wordlist not found at {SECLISTS_WORDLIST}. Please download SecLists and update the path."
            return render_template('attacking tools/dirdiscovery_tool.html', result=result, url=url)

        try:
            # Run gobuster with fixed wordlist
            command = [
                GOBUSTER_PATH,
                'dir',
                '-u', url,
                '-w', SECLISTS_WORDLIST,
                '-q',  # quiet mode to reduce noise
                '-t', '20'  # threads
            ]

            proc = subprocess.run(command, capture_output=True, text=True, timeout=300)

            if proc.returncode == 0:
                result = proc.stdout
            else:
                result = f"Error running gobuster:\n{proc.stderr}"

            # Save output to a file (optional)
            with open('dirdiscovery_output.txt', 'w', encoding='utf-8') as f:
                f.write(result)

        except subprocess.TimeoutExpired:
            result = "Gobuster timed out (exceeded 5 minutes)."
        except Exception as e:
            result = f"An error occurred: {str(e)}"

    return render_template('attacking tools/dirdiscovery_tool.html', result=result, url=url)
