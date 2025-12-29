
from typing import List, Optional
from app.models import get_db_connection, current_utc_time


def insert_message(
    message_id: str,
    from_msisdn: str,
    to_msisdn: str,
    ts: str,
    text: Optional[str],
) -> bool:
    """
    Insert a message into DB.
    Returns:
        True  -> inserted (new message)
        False -> duplicate (already exists)
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO messages (
                message_id,
                from_msisdn,
                to_msisdn,
                ts,
                text,
                created_at
            ) VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                message_id,
                from_msisdn,
                to_msisdn,
                ts,
                text,
                current_utc_time(),
            ),
        )
        conn.commit()
        return True
    except Exception:
        # Most likely duplicate message_id (PRIMARY KEY violation)
        return False
    finally:
        conn.close()


def get_messages(
    limit: int,
    offset: int,
    from_filter: Optional[str],
    since: Optional[str],
    q: Optional[str],
):
    """
    Fetch messages with filters and pagination
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    query = "SELECT * FROM messages WHERE 1=1"
    params = []

    if from_filter:
        query += " AND from_msisdn = ?"
        params.append(from_filter)

    if since:
        query += " AND ts >= ?"
        params.append(since)

    if q:
        query += " AND LOWER(text) LIKE ?"
        params.append(f"%{q.lower()}%")

    query += " ORDER BY ts ASC, message_id ASC"
    query += " LIMIT ? OFFSET ?"
    params.extend([limit, offset])

    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()

    return [dict(row) for row in rows]


def count_messages(
    from_filter: Optional[str],
    since: Optional[str],
    q: Optional[str],
) -> int:
    """
    Count total messages matching filters (ignores limit/offset)
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    query = "SELECT COUNT(*) FROM messages WHERE 1=1"
    params = []

    if from_filter:
        query += " AND from_msisdn = ?"
        params.append(from_filter)

    if since:
        query += " AND ts >= ?"
        params.append(since)

    if q:
        query += " AND LOWER(text) LIKE ?"
        params.append(f"%{q.lower()}%")

    cursor.execute(query, params)
    total = cursor.fetchone()[0]
    conn.close()

    return total


def get_stats():
    """
    Compute stats for /stats endpoint
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    # Total messages
    cursor.execute("SELECT COUNT(*) FROM messages")
    total_messages = cursor.fetchone()[0]

    # Unique senders count
    cursor.execute("SELECT COUNT(DISTINCT from_msisdn) FROM messages")
    senders_count = cursor.fetchone()[0]

    # Messages per sender (top 10)
    cursor.execute(
        """
        SELECT from_msisdn, COUNT(*) as count
        FROM messages
        GROUP BY from_msisdn
        ORDER BY count DESC
        LIMIT 10
        """
    )
    messages_per_sender = [
        {"from": row["from_msisdn"], "count": row["count"]}
        for row in cursor.fetchall()
    ]

    # First and last message timestamps
    cursor.execute("SELECT MIN(ts), MAX(ts) FROM messages")
    first_ts, last_ts = cursor.fetchone()

    conn.close()

    return {
        "total_messages": total_messages,
        "senders_count": senders_count,
        "messages_per_sender": messages_per_sender,
        "first_message_ts": first_ts,
        "last_message_ts": last_ts,
    }
