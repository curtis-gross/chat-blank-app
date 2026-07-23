import unittest
import urllib.parse
import re

def extract_domain_slug(url_input):
    if not url_input:
        return ""

    # Ensure URL protocol for parsing
    if "://" not in url_input and "." in url_input:
        url_input = "https://" + url_input

    try:
        parsed = urllib.parse.urlparse(url_input)
        hostname = parsed.netloc or url_input
    except Exception:
        hostname = url_input

    # Remove protocol prefix if still there
    hostname = re.sub(r'^https?://', '', hostname)
    
    # Remove www.
    hostname = re.sub(r'^www\.', '', hostname)
    
    # Split by dots
    parts = hostname.split('.')
    
    # Remove TLD if more than 1 part
    if len(parts) > 1:
        parts.pop()
    
    # Join with hyphens
    return "-".join(parts)

class TestSlugUtils(unittest.TestCase):
    def test_extract_basic_domain(self):
        self.assertEqual(extract_domain_slug("google.com"), "google")

    def test_removes_www_prefix(self):
        self.assertEqual(extract_domain_slug("www.costco.com"), "costco")

    def test_handles_subdomains(self):
        self.assertEqual(extract_domain_slug("shop.lululemon.com"), "shop-lululemon")

    def test_handles_multiple_subdomains(self):
        self.assertEqual(extract_domain_slug("support.apple.com"), "support-apple")

    def test_handles_full_urls(self):
        self.assertEqual(extract_domain_slug("https://www.goodrx.com/search?q=test"), "goodrx")

    def test_handles_plain_hostnames(self):
        self.assertEqual(extract_domain_slug("localhost"), "localhost")

if __name__ == '__main__':
    unittest.main()
