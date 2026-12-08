import logging
import os
import sys
from datetime import datetime

import pymysql
import requests


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)
logger = logging.getLogger(__name__)

RETRY_STATUS = {429, 500, 502, 503, 504}
PRODUCTS_URL = "https://dummyjson.com/products"
PAGE_LIMIT = 30
MAX_SKIP = 300
SOURCE_SYSTEM = "dummyjson"
WAREHOUSE_CODE = "DEFAULT"
CHANNEL_NAME = "inventory"

SOURCE_UPSERT_SQL = """
INSERT INTO source_inventory (
  source_system, warehouse_code, sku, product_id, product_name,
  batch_no, qty, source_updated_at
) VALUES (%s, %s, %s, %s, %s, %s, %s, %s) AS new
ON DUPLICATE KEY UPDATE
  product_id = new.product_id,
  product_name = new.product_name,
  batch_no = new.batch_no,
  qty = new.qty,
  source_updated_at = new.source_updated_at
"""

INVENTORY_UPSERT_SQL = SOURCE_UPSERT_SQL.replace(
    "INSERT INTO source_inventory",
    "INSERT INTO inventory",
    1,
)

CHECKPOINT_SELECT_SQL = """
SELECT watermark
FROM sync_checkpoint
WHERE channel_name = %s
"""

CHECKPOINT_UPSERT_SQL = """
INSERT INTO sync_checkpoint (channel_name, watermark)
VALUES (%s, %s) AS new
ON DUPLICATE KEY UPDATE
  watermark = new.watermark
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


def connect():
    logger.info(
        "MYSQL_USER: %s, MYSQL_PASSWORD: %s, MYSQL_DATABASE: %s, MYSQL_SOCKET: %s",
        os.environ["MYSQL_USER"],
        os.environ.get("MYSQL_PASSWORD", ""),
        os.environ["MYSQL_DATABASE"],
        os.environ["MYSQL_SOCKET"]
    )
    return pymysql.connect(
        user=os.environ["MYSQL_USER"],
        password=os.environ.get("MYSQL_PASSWORD", ""),
        database=os.environ["MYSQL_DATABASE"],
        unix_socket=os.environ["MYSQL_SOCKET"],
        charset="utf8mb4",
        autocommit=False,
    )


def require_mode(argv):
    if len(argv) != 2 or argv[1] not in ("full", "incremental"):
        raise ValueError("mode must be full or incremental")
    return argv[1]


def parse_updated_at(value):
    if not isinstance(value, str) or value == "":
        raise ValueError("missing meta.updatedAt")
    text = value[:-1] if value.endswith("Z") else value
    text = text.replace("T", " ", 1)
    parsed = datetime.fromisoformat(text)
    if parsed.tzinfo is not None:
        raise ValueError("meta.updatedAt must be UTC")
    return parsed


def row_from_product(product):
    if not isinstance(product, dict):
        logger.warning("skip product: response item is not an object")
        return None
    sku = product.get("sku")
    product_id = product.get("id")
    if not isinstance(sku, str) or sku == "":
        logger.warning("skip product id=%s: missing sku", product_id)
        return None
    stock = product.get("stock")
    if type(stock) is not int or stock < 0:
        logger.warning("skip sku=%s: stock is not an integer >= 0", sku)
        return None
    meta = product.get("meta")
    updated_raw = meta.get("updatedAt") if isinstance(meta, dict) else None
    if not isinstance(updated_raw, str) or updated_raw == "":
        logger.warning("skip sku=%s: missing meta.updatedAt", sku)
        return None
    try:
        updated_at = parse_updated_at(updated_raw)
    except ValueError:
        logger.warning("skip sku=%s: invalid meta.updatedAt", sku)
        return None
    title = product.get("title")
    if type(product_id) is not int or not isinstance(title, str) or title == "":
        logger.warning("skip sku=%s: missing id or title", sku)
        return None
    return (
        SOURCE_SYSTEM,
        WAREHOUSE_CODE,
        sku,
        product_id,
        title,
        None,
        stock,
        updated_at,
    )


def load_watermark(conn):
    with conn.cursor() as cursor:
        cursor.execute(CHECKPOINT_SELECT_SQL, (CHANNEL_NAME,))
        row = cursor.fetchone()
    if row is None:
        return None
    return row[0]


def save_watermark(conn, watermark):
    with conn.cursor() as cursor:
        cursor.execute(CHECKPOINT_UPSERT_SQL, (CHANNEL_NAME, watermark))
    conn.commit()


def write_rows(conn, sql, rows):
    with conn.cursor() as cursor:
        for row in rows:
            cursor.execute(sql, row)
    conn.commit()


def rows_for_page(products, mode, watermark):
    rows = []
    for product in products:
        row = row_from_product(product)
        if row is None:
            continue
        updated_at = row[7]
        if mode == "incremental" and watermark is not None and not updated_at > watermark:
            continue
        rows.append(row)
    return rows


def import_pages(conn, session, mode, watermark):
    skip = 0
    total = None
    written = 0
    max_updated = None
    while skip <= MAX_SKIP:
        if total is not None and skip >= total:
            logger.info("stop skip=%s total=%s", skip, total)
            break
        payload = fetch_json(
            session,
            PRODUCTS_URL,
            params={"limit": PAGE_LIMIT, "skip": skip},
            timeout=(3, 10),
            max_attempts=3,
        )
        products = payload.get("products")
        total = payload.get("total")
        if not isinstance(products, list):
            raise RuntimeError(f"skip {skip} products is not a list")
        if type(total) is not int:
            raise RuntimeError(f"skip {skip} total is not an integer")
        if not products or skip >= total:
            logger.info(
                "stop skip=%s total=%s products=%s",
                skip,
                total,
                len(products),
            )
            break
        rows = rows_for_page(products, mode, watermark)
        if rows:
            write_rows(conn, SOURCE_UPSERT_SQL, rows)
            write_rows(conn, INVENTORY_UPSERT_SQL, rows)
            written += len(rows)
            page_max = max(row[7] for row in rows)
            if max_updated is None or page_max > max_updated:
                max_updated = page_max
        logger.info(
            "page skip=%s fetched=%s written=%s",
            skip,
            len(products),
            len(rows),
        )
        skip += PAGE_LIMIT
    else:
        logger.info("stop skip exceeds %s", MAX_SKIP)
    return written, max_updated


def run(session, mode):
    conn = connect()
    try:
        active_mode = mode
        watermark = None
        if mode == "incremental":
            watermark = load_watermark(conn)
            if watermark is None:
                logger.info("no inventory watermark, run full")
                active_mode = "full"
        written, max_updated = import_pages(conn, session, active_mode, watermark)
        if max_updated is None:
            logger.info("mode=%s written=%s watermark unchanged", active_mode, written)
            return written
        save_watermark(conn, max_updated)
        logger.info(
            "mode=%s written=%s watermark=%s",
            active_mode,
            written,
            max_updated,
        )
        return written
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def main(argv=None):
    if argv is None:
        argv = sys.argv
    mode = require_mode(argv)
    with requests.Session() as session:
        run(session, mode)


if __name__ == "__main__":
    main()
