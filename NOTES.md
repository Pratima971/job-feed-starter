1. What broke:
  - normalize_city checked CITY_ALIASES without lowercasing, so "Bangalore" wasn't mapped to "Bengaluru".
  - min_years picked nums[-1] instead of min(nums), wrongly excluding "0-2 yrs" and "1-3 years" posts.
  - dedupe was case-sensitive and treated URLs with tracking params (?utm_source=feed) as new jobs.
2. What changed:
  - Fixed normalize_city, min_years, and dedupe in jobfeed/feed.py; added search() sorted newest-first.
  - Added FastAPI GET /jobs endpoint in app.py, mobile-first UI in streamlit_app.py, and requirements.txt.
3. Thrown away:
 - Duplicate postings (by normalized company/title/city or canonical URL without utm_*/ref/fbclid/gclid) and non-fresher roles (min_years > 1).