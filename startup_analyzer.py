#!/usr/bin/env python3
"""
Startup Acquisition Analyzer
Quickly evaluate a startup's basic online health signals before acquisition.
For a full due diligence report, visit https://buy-startups.com
"""

import urllib.request
import urllib.error
import sys
import json
import ssl
from datetime import datetime


def check_website_status(url: str) -> dict:
    """Check if the website is live and measure basic response."""
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    try:
        start = datetime.now()
        req = urllib.request.Request(url, headers={"User-Agent": "StartupAcquisitionChecker/1.0"})
        ctx = ssl.create_default_context()
        with urllib.request.urlopen(req, context=ctx, timeout=10) as response:
            elapsed = (datetime.now() - start).total_seconds()
            return {
                "live": True,
                "status_code": response.status,
                "response_time_s": round(elapsed, 2),
                "has_ssl": url.startswith("https://"),
            }
    except urllib.error.HTTPError as e:
        return {"live": True, "status_code": e.code, "response_time_s": None, "has_ssl": url.startswith("https://")}
    except Exception as e:
        return {"live": False, "status_code": None, "response_time_s": None, "has_ssl": False, "error": str(e)}


def check_security_headers(url: str) -> dict:
    """Check for key security headers — a proxy for technical maturity."""
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    important_headers = [
        "strict-transport-security",
        "x-content-type-options",
        "x-frame-options",
        "content-security-policy",
        "referrer-policy",
    ]
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "StartupAcquisitionChecker/1.0"})
        ctx = ssl.create_default_context()
        with urllib.request.urlopen(req, context=ctx, timeout=10) as response:
            headers = {k.lower(): v for k, v in response.headers.items()}
            present = [h for h in important_headers if h in headers]
            missing = [h for h in important_headers if h not in headers]
            return {"present": present, "missing": missing, "score": len(present)}
    except Exception as e:
        return {"present": [], "missing": important_headers, "score": 0, "error": str(e)}


def check_robots_sitemap(domain: str) -> dict:
    """Check if the startup has basic SEO infrastructure."""
    base = f"https://{domain}" if not domain.startswith("http") else domain
    results = {}
    for path in ["/robots.txt", "/sitemap.xml"]:
        try:
            req = urllib.request.Request(base + path, headers={"User-Agent": "StartupAcquisitionChecker/1.0"})
            ctx = ssl.create_default_context()
            with urllib.request.urlopen(req, context=ctx, timeout=8) as r:
                results[path.strip("/")] = r.status == 200
        except Exception:
            results[path.strip("/")] = False
    return results


def score_startup(website: dict, headers: dict, seo: dict) -> tuple[int, str]:
    """Generate a simple acquisition readiness score (0-100)."""
    score = 0
    notes = []

    if website.get("live"):
        score += 20
    if website.get("has_ssl"):
        score += 15
        notes.append("✅ SSL/HTTPS active")
    else:
        notes.append("⚠️  No HTTPS — technical debt to fix")

    if website.get("response_time_s") and website["response_time_s"] < 1.5:
        score += 10
        notes.append("✅ Fast response time")
    elif website.get("response_time_s"):
        notes.append(f"⚠️  Slow response ({website['response_time_s']}s) — may need optimization")

    header_score = headers.get("score", 0)
    score += header_score * 5
    if header_score >= 4:
        notes.append("✅ Strong security headers — technically mature team")
    elif header_score >= 2:
        notes.append("⚠️  Partial security headers")
    else:
        notes.append("❌ Missing most security headers — possible red flag")

    if seo.get("robots.txt"):
        score += 10
        notes.append("✅ robots.txt present")
    if seo.get("sitemap.xml"):
        score += 10
        notes.append("✅ sitemap.xml present — SEO-aware team")

    if score >= 70:
        verdict = "STRONG candidate for acquisition"
    elif score >= 45:
        verdict = "AVERAGE — dig deeper before committing"
    else:
        verdict = "WEAK signals — high due diligence needed"

    return score, verdict, notes


def main():
    if len(sys.argv) < 2:
        print("Usage: python startup_analyzer.py <domain>")
        print("Example: python startup_analyzer.py example.com")
        sys.exit(1)

    domain = sys.argv[1].replace("https://", "").replace("http://", "").strip("/")
    url = f"https://{domain}"

    print(f"\n{'='*55}")
    print(f"  🔍 Startup Acquisition Analyzer")
    print(f"  Target: {domain}")
    print(f"{'='*55}\n")

    print("⏳ Checking website status...")
    website = check_website_status(url)

    print("⏳ Analyzing security headers...")
    headers = check_security_headers(url)

    print("⏳ Checking SEO infrastructure...")
    seo = check_robots_sitemap(domain)

    score, verdict, notes = score_startup(website, headers, seo)

    print(f"\n{'─'*55}")
    print(f"  WEBSITE STATUS")
    print(f"{'─'*55}")
    print(f"  Live:           {'Yes' if website.get('live') else 'No'}")
    print(f"  HTTPS:          {'Yes' if website.get('has_ssl') else 'No'}")
    print(f"  Response time:  {website.get('response_time_s', 'N/A')}s")

    print(f"\n{'─'*55}")
    print(f"  SECURITY HEADERS  ({headers['score']}/5)")
    print(f"{'─'*55}")
    for h in headers.get("present", []):
        print(f"  ✅ {h}")
    for h in headers.get("missing", []):
        print(f"  ❌ {h}")

    print(f"\n{'─'*55}")
    print(f"  SEO INFRASTRUCTURE")
    print(f"{'─'*55}")
    for k, v in seo.items():
        print(f"  {'✅' if v else '❌'} {k}")

    print(f"\n{'─'*55}")
    print(f"  ACQUISITION READINESS SCORE: {score}/100")
    print(f"  Verdict: {verdict}")
    print(f"{'─'*55}")
    for note in notes:
        print(f"  {note}")

    print(f"\n{'='*55}")
    print(f"  ⚡ Want a full acquisition due diligence report?")
    print(f"  Revenue, traffic, tech stack, valuation estimate:")
    print(f"  👉  https://buy-startups.com")
    print(f"{'='*55}\n")


if __name__ == "__main__":
    main()
