#!/usr/bin/env python3
"""
Fetch English DBE past-paper & memo view URLs (LinkClick.aspx) from a DBE index
page or a specific year/term exam page, without downloading PDFs to disk.
"""

import argparse
import html
import json
import re
import urllib.parse
import urllib.request

BASE_URL = "https://www.education.gov.za"
DEFAULT_INDEX_URL = (
    "https://www.education.gov.za/Curriculum/"
    "NationalSeniorCertificate(NSC)Examinations/NSCPastExaminationpapers.aspx"
)

AFRIKAANS_RE = re.compile(r"\b(afrikaans|afr)\b", re.IGNORECASE)


def fetch_html(url: str) -> str:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 (compatible; DBEPaperFetcher/1.0)"},
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read().decode("utf-8", errors="ignore")


def extract_term_pages(index_html: str, base_url: str = BASE_URL) -> list[dict]:
    """Extract year/term exam page links from the main DBE index page."""
    pattern = re.compile(
        r'<a[^>]+href=["\']([^"\']*Exam[a-zA-Z0-9_-]*\.aspx)["\'][^>]*>(.*?)</a>',
        re.IGNORECASE | re.DOTALL,
    )
    seen = set()
    pages = []
    for href, raw_text in pattern.findall(index_html):
        full_url = urllib.parse.urljoin(base_url, html.unescape(href.strip()))
        if full_url in seen:
            continue
        seen.add(full_url)
        label = re.sub(r"<[^>]+>", " ", raw_text)
        label = re.sub(r"\s+", " ", html.unescape(label)).strip() or full_url.rsplit("/", 1)[-1]
        pages.append({"label": label, "url": full_url})
    return pages


def extract_english_papers(exam_html: str, subject_filter: str = "") -> list[dict]:
    """Extract English paper and memo LinkClick.aspx view URLs from an exam page."""
    pattern = re.compile(
        r'<a[^>]+href=["\']([^"\']*LinkClick\.aspx[^"\']*)["\'][^>]*>(.*?)</a>',
        re.IGNORECASE | re.DOTALL,
    )
    seen_urls = set()
    results = []
    subj_lower = subject_filter.lower().strip()

    for href, raw_text in pattern.findall(exam_html):
        title = re.sub(r"<[^>]+>", " ", raw_text)
        title = re.sub(r"\s+", " ", html.unescape(title)).strip()

        if not title or title.lower() == "download":
            continue
        if AFRIKAANS_RE.search(title):
            continue
        if subj_lower and subj_lower not in title.lower():
            continue

        full_url = urllib.parse.urljoin(BASE_URL, html.unescape(href.strip()))
        if full_url in seen_urls:
            continue
        seen_urls.add(full_url)

        is_memo = "memo" in title.lower() or "mg" in title.lower().split()
        results.append({
            "title": title,
            "type": "memo" if is_memo else "question_paper",
            "url": full_url,
        })
    return results


def main():
    parser = argparse.ArgumentParser(description="Fetch English DBE past-paper view URLs.")
    parser.add_argument("--index-url", default=DEFAULT_INDEX_URL, help="Main DBE index URL")
    parser.add_argument("--exam-url", default="", help="Direct year/term exam page URL")
    parser.add_argument("--list-terms", action="store_true", help="List year/term pages from index")
    parser.add_argument("--term", default="", help="Substring to match year/term URL or label")
    parser.add_argument("--subject", default="", help="Optional subject filter (e.g. Mathematics)")
    parser.add_argument("--out", default="", help="Optional output JSON file path")
    args = parser.parse_args()

    if args.exam_url:
        exam_html = fetch_html(args.exam_url)
        papers = extract_english_papers(exam_html, args.subject)
        payload = {"exam_url": args.exam_url, "count": len(papers), "papers": papers}
    else:
        index_html = fetch_html(args.index_url)
        terms = extract_term_pages(index_html)
        if args.list_terms:
            payload = {"index_url": args.index_url, "count": len(terms), "terms": terms}
        else:
            if args.term:
                terms = [
                    t for t in terms
                    if args.term.lower() in t["label"].lower() or args.term.lower() in t["url"].lower()
                ]
            all_results = []
            for t in terms:
                exam_html = fetch_html(t["url"])
                papers = extract_english_papers(exam_html, args.subject)
                all_results.append({
                    "term": t["label"],
                    "exam_url": t["url"],
                    "count": len(papers),
                    "papers": papers,
                })
            payload = {"index_url": args.index_url, "terms": all_results}

    output = json.dumps(payload, indent=2, ensure_ascii=False)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(output)
        print(f"Wrote output to {args.out}")
    else:
        print(output)


if __name__ == "__main__":
    main()
