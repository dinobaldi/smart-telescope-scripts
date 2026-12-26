"""
Download from the internet, with an understandable message when it fails.

Author: Dino Baldi - MIT license
"""
import os
import ssl
import urllib.error
import urllib.request


def _certificates():
    """The list of trusted sites.

    Python installed from python.org on a Mac does not find the certificates of
    the system, and every https address fails. The package "certifi" brings its
    own list; without it I look for the one that macOS and Linux keep on disk.
    I never switch the check off: it is there for a reason.
    """
    try:
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except ImportError:
        context = ssl.create_default_context()
        if not context.cert_store_stats()["x509_ca"] and os.path.exists("/etc/ssl/cert.pem"):
            context.load_verify_locations("/etc/ssl/cert.pem")
        return context


def open_url(url, timeout=120, headers=None, data=None):
    request = urllib.request.Request(url, data=data, headers={"User-Agent": "smart-telescope-scripts",
                                                              **(headers or {})})
    try:
        return urllib.request.urlopen(request, timeout=timeout, context=_certificates())
    except urllib.error.HTTPError:
        raise
    except urllib.error.URLError as e:
        if isinstance(e.reason, ssl.SSLCertVerificationError):
            raise SystemExit("Python cannot check the security certificates. Run: pip install certifi")
        raise


def read_url(url, timeout=120, data=None):
    with open_url(url, timeout, data=data) as answer:
        return answer.read()
