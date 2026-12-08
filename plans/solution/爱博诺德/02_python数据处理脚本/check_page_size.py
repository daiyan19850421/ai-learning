import logging


logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s %(levelname)s %(message)s',
)
logger = logging.getLogger(__name__)


def require_page_size(value):
    if type(value) is not int or value < 1 or value > 100:
        raise ValueError(f"page_size must be an integer between 1 and 100, get {value!r}")
    return value


def main():
    size = require_page_size(10)
    logger.info("page_size=%s", size)
    try:
        require_page_size(0)
    except ValueError:
        logger.exception("rejected page_size")


if __name__ == "__main__":
    main()
