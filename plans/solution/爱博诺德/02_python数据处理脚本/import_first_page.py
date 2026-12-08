import logging
import os

import requests
import pymysql


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)
logger = logging.getLogger(__name__)

FIELD_MAP = (
    ("id", "id"),
    ("userId", "uid"),
    ("title", "title"),
    ("body", "body"),
)


def row_from_post(post):
    return tuple(post[source] for source, _ in FIELD_MAP)


def main():
    response = requests.get(
        "https://jsonplaceholder.typicode.com/posts",
        params={"_page": 1, "_limit": 10},
        timeout=5,
    )
    response.raise_for_status()
    rows = [row_from_post(post) for post in response.json()]
    sql = """
        INSERT INTO api_post (id, user_id, title, body)
        VALUES (%s, %s, %s, %s) AS new
        ON DUPLICATE KEY UPDATE
            user_id = new.user_id,
            title = new.title,
            body = new.body
    """

    conn = pymysql.connect(
        user=os.environ["MYSQL_USER"],
        password=os.environ.get("MYSQL_PASSWORD", ""),
        database=os.environ["MYSQL_DATABASE"],
        unix_socket=os.environ["MYSQL_SOCKET"],
        charset="utf8mb4",
        autocommit=False,
    )
    try:
        with conn.cursor() as cursor:
            for row in rows:
                cursor.execute(sql, row)
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
    logger.info("wrote %s rows", len(rows))


if __name__ == "__main__":
    main()
