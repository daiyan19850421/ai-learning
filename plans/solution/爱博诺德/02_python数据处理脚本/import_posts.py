import logging
import os

import requests
import pymysql


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)
logger = logging.getLogger(__name__)

RETRY_STATUS = {429, 500, 502, 503, 504}

FIELD_MAP = (
    ("id", "id"),
    ("userId", "user_id"),
    ("title", "title"),
    ("body", "body"),
)

COLUMNS = tuple(column for _, column in FIELD_MAP)

INSERT_SQL = """
INSERT INTO api_post (id, user_id, title, body)
VALUES (%s, %s, %s, %s) AS new
ON DUPLICATE KEY UPDATE
  user_id = new.user_id,
  title = new.title,
  body = new.body
"""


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
    conn = connect()
    try:
        with conn.cursor() as cursor:
            for page in range(1, max_pages + 1):
                payload = fetch_json(
                    session,
                    url,
                    params={"_page": page, "_limit": page_size},
                    timeout=(5, 10),
                    max_attempts=3,
                )
                if not isinstance(payload, list):
                    raise RuntimeError(f"page {page} is not a list")
                if not payload:
                    logger.info("empty page %s", page)
                    return
                for row in payload:
                    datas = tuple(row[filed_name] for filed_name, _ in FIELD_MAP)
                    cursor.execute(INSERT_SQL, datas)
                conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
    raise RuntimeError(f"stopped at max_pages={max_pages}")


def row_from_post(post):
    return tuple(post[source] for source, _ in FIELD_MAP)


def connect():
    return pymysql.connect(
        user=os.environ["MYSQL_USER"],
        password=os.environ.get("MYSQL_PASSWORD", ""),
        database=os.environ["MYSQL_DATABASE"],
        unix_socket=os.environ["MYSQL_SOCKET"],
        charset="utf8mb4",
        autocommit=False,
    )


def count_rows(conn):
    with conn.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) FROM api_post")
        (count,) = cursor.fetchone()
    return count


if __name__ == "__main__":
    with requests.session() as session:
        fetch_all_posts(session)
    logger.info("updated %s rows", count_rows(connect()))
