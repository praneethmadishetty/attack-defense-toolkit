from flask import Blueprint, render_template, request, make_response
from bs4 import BeautifulSoup
import requests
import urllib.parse
import re
from collections import deque

email_scraper_bp = Blueprint('email_scraper', __name__)

@email_scraper_bp.route('/emailscraper_tool', methods=['GET', 'POST'])
def email_scraper():
    result = ""
    url = ""
    if request.method == 'POST':
        url = request.form.get('url')  # Match the name="url" from HTML
        urls = deque([url])
        scraped_urls = set()
        emails = set()
        result_logs = []

        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                "(KHTML, like Gecko) Chrome/113.0.0.0 Safari/537.36"
            )
        }

        try:
            count = 0
            while urls:
                count += 1
                if count > 100:  # To avoid endless loops
                    break

                current_url = urls.popleft()
                scraped_urls.add(current_url)

                result_logs.append(f"[{count}] Processing {current_url}")
                try:
                    response = requests.get(current_url, headers=headers, timeout=5)
                except (requests.exceptions.RequestException, requests.exceptions.ConnectionError):
                    continue

                # Extract new emails
                new_emails = set(re.findall(
                    r"[a-z0-9.\-+_]+@[a-z0-9.\-+_]+\.[a-z]+",
                    response.text,
                    re.I
                ))
                emails.update(new_emails)

                # Find more links to follow
                soup = BeautifulSoup(response.text, "html-parser")
                for anchor in soup.find_all("a"):
                    link = anchor.attrs.get('href', '')
                    if link.startswith('/'):
                        parts = urllib.parse.urlsplit(current_url)
                        base_url = f"{parts.scheme}://{parts.netloc}"
                        link = urllib.parse.urljoin(base_url, link)
                    elif not link.startswith('http'):
                        link = urllib.parse.urljoin(current_url, link)

                    if link not in urls and link not in scraped_urls:
                        urls.append(link)

        except Exception as e:
            result = f"Error occurred: {str(e)}"
            return render_template("attacking tools/emailscraper_tool.html", result=result, url=url)

        result_logs.append(f"\nTotal emails found: {len(emails)}")
        if emails:
            result_logs.append("\n" + "\n".join(sorted(emails)))
        else:
            result_logs.append("\nNo emails found.")
        result = "\n".join(result_logs)

    return render_template("attacking tools/emailscraper_tool.html", result=result, url=url)


@email_scraper_bp.route('/download_email_output', methods=['POST'])
def download_email_output():
    data = request.form.get('result', '')
    response = make_response(data)
    response.headers['Content-Disposition'] = 'attachment; filename=emails.txt'
    response.mimetype = 'text/plain'
    return response
