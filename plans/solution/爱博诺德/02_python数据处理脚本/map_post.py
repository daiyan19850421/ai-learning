FIELD_MAP = (
    ("id", "id"),
    ("userId", "userId"),
    ("title", "title"),
    ("body", "body"),
)

COLUMNS = tuple(column for _, column in FIELD_MAP)


def row_from_post(post):
    return tuple(post[source] for source, _ in FIELD_MAP)


def main():
    post = {
        "userId": 1,
        "id": 1,
        "title": "hello",
        "body": "text"
    }
    print(COLUMNS)
    print(row_from_post(post))
    row_from_post({"id": 2})


if __name__ == "__main__":
    main()
