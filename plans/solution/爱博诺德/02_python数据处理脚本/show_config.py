import os


def load_config():
    return {
        "user": os.environ["MYSQL_USER"],
        "password": os.environ.get("MYSQL_PASSWORD", ""),
        "database": os.environ["MYSQL_DATABASE"],
        "unix_socket": os.environ["MYSQL_SOCKET"],
    }


def main():
    config = load_config()
    print("user", config["user"])
    print("database", config["database"])
    print("socket", config["unix_socket"])
    print("password_length", len(config["password"]))


if __name__ == "__main__":
    main()
