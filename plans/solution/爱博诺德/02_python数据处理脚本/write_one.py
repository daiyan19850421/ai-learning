from itertools import count
import logging
import os

import pymysql

from map_post import COLUMNS, row_from_post


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)
logger = logging.getLogger(__name__)

INSERT_SQL = """
INSERT INTO api_post (id, user_id, title, body)
VALUES (%s, %s, %s, %s) AS new
ON DUPLICATE KEY UPDATE
  user_id = new.user_id,
  title = new.title,
  body = new.body
"""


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


def main():
    post = {
        "userId": 1,
        "id": 1,
        "title": "hello",
        "body": "text"
    }
    row = row_from_post(post)
    if len(row) != len(COLUMNS):
        raise RuntimeError("column count does not match values")
    with connect() as conn:
        try:
            with conn.cursor() as cursor:
                cursor.execute(INSERT_SQL, row)
            conn.commit()
        except Exception:
            print(INSERT_SQL)
            print(row)
            conn.rollback()
            raise
        logger.info("api_post rows=%s", count_rows(conn))


if __name__ == "__main__":
    main()
