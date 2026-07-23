import os
import psycopg2


def get_connection():
    return psycopg2.connect(
        host=os.environ.get("POSTGRES_HOST", "db"),
        dbname=os.environ["POSTGRES_DB"],
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
    )


def is_common_password(password, conn):
    with conn.cursor() as cur:
        cur.execute(
            "SELECT 1 FROM common_passwords WHERE password = %s LIMIT 1",
            (password,),
        )
        return cur.fetchone() is not None


def log_created_user(username, conn):
    with conn.cursor() as cur:
        cur.execute(
            'INSERT INTO "2402893" (username) VALUES (%s)',
            (username,),
        )
    conn.commit()
