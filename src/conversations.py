import os

from psycopg import Connection, connect


def open_database() -> Connection:
    password = os.environ.get("POSTGRES_PASSWORD")
    if not password:
        raise RuntimeError("Define POSTGRES_PASSWORD en .env")

    return connect(
        host="127.0.0.1", port=5433, dbname="football_agent", user="football_agent",
        password=password, connect_timeout=5, autocommit=True,
    )


def load_turns(db: Connection, conversation_id: int) -> list[tuple[str, str]]:
    exists = db.execute("SELECT 1 FROM conversations WHERE id = %s", (conversation_id,)).fetchone()
    if exists is None:
        raise RuntimeError(f"No existe la conversación {conversation_id}")

    return db.execute(
        "SELECT user_message, assistant_message FROM conversation_turns "
        "WHERE conversation_id = %s ORDER BY id",
        (conversation_id,),
    ).fetchall()


def save_turn(db: Connection, conversation_id: int | None, question: str, answer: str) -> int:
    with db.transaction():
        if conversation_id is None:
            row = db.execute("INSERT INTO conversations DEFAULT VALUES RETURNING id").fetchone()
            (conversation_id,) = row
        db.execute(
            "INSERT INTO conversation_turns (conversation_id, user_message, assistant_message) "
            "VALUES (%s, %s, %s)",
            (conversation_id, question, answer),
        )
    return conversation_id
