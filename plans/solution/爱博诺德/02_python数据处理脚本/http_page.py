import logging


import requests


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s"
)
logger = logging.getLogger(__name__)

RETRY_STATUS = {429, 500, 502, 503, 504}


def fetch_json(session, url, params, timeout, max_attempts):
    last_error = None
    for attempt in range(1, max_attempts + 1):
        try:
            response = session.get(url, params=params, timeout=timeout)
        except (requests.Timeout, requests.ConnectionError) as exc:
            logger.warning("attempt %s connection failed: %s", attempt, exc)
            last_error = exc
            continue
        if response.status_code in RETRY_STATUS:
            logger.warning("attempt %s status %s", attempt, response.status_code)
            last_error = RuntimeError(f"HTTP {response.status_code}")
            continue
        if response.status_code != 200:
            raise RuntimeError(f"HTTP {response.status_code}: {response.text[:200]}")
        return response.json()
    raise RuntimeError(f"gave up after {max_attempts} attempts") from last_error


def fetch_all_posts(session):
    url = "https://jsonplaceholder.typicode.com/posts"
    page_size = 10
    max_pages = 20
    rows = []
    for page in range(1, max_pages + 1):
        payload = fetch_json(
            session=session,
            url=url,
            params={
                "_page": page,
                "_limit": page_size,
            },
            timeout=(3, 10),
            max_attempts=3,
        )
        if not isinstance(payload, list):
            raise RuntimeError(f"page {page} is not a list")
        if not payload:
            logger.info("empty page %s", page)
            return rows
        rows.extend(payload)
    raise RuntimeError(f"stopped at max_pages={max_pages}")


def test_1():
    url_404 = "https://httpbin.org/status/404"
    url_500 = "https://httpbin.org/status/500"

    with requests.Session() as session:
        fetch_json(
            session=session,
            url=url_500,
            params=None,
            timeout=(3, 10),
            max_attempts=10,
        )


if __name__ == "__main__":
    with requests.Session() as session:
        result = fetch_all_posts(session)
        print(result)
        print(len(result))