"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re
from urllib.parse import urlsplit, parse_qsl, urlencode, urlunsplit

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

def load(path="data/jobs.json"):
    with open(path) as f:
        return json.load(f)

def normalize_city(city):
    c = city.strip()
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(int(n) for n in nums) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city)."""
    seen_keys, seen_urls = set(), []
    out = []

    for j in jobs:
        # Normalizing the job URL(removing tracking parameters)
        url = j.get("url", "").strip()
        parts = urlsplit(url)
        clean_qs = urlencode([(k, v) for k, v in parse_qsl(parts.query) if not k.lower().startswith("utm_") and k.lower() not in ("ref", "fbclid", "gclid")])

        canonical_url = urlunsplit((parts.scheme.lower(), parts.netloc.lower(), parts.path, clean_qs, ""))
        k = (j["company"].strip().lower(), j["title"].strip().lower(), normalize_city(j["city"]))
        if k in seen_keys or (canonical_url and canonical_url in seen_urls):
            continue
        seen_keys.add(k)
        if canonical_url:
            seen_urls.append(canonical_url)
        out.append(j)
    return out

def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs) if is_fresher(j)]

def search(jobs, city=None, role_contains=None, fresher_only=True):
    results = [
    dict(j, city=normalize_city(j["city"]))
    for j in dedupe(jobs)
    if not fresher_only or is_fresher(j)]

    if city and city.strip():
        target_city = normalize_city(city).lower()
        results = [j for j in results if j["city"].lower() == target_city]

    if role_contains and role_contains.strip():
        needle = role_contains.strip().lower()
        results = [j for j in results if needle in j["title"].lower()]

    return sorted(results, key=lambda j: j.get("posted_on") or "", reverse=True)