from uuid import UUID

from fastapi import HTTPException

from .config import NODE_ID
from .database import connect

def balance_of(conn, account_id: str) -> int:
    row  = conn.execute(
        """
            SELECT coalesce(sum(CASE WHEN type = 'deposit' THEN amount_cents ELSE -amount_cents END), 0)::bigint AS balance
            FROM ledger
            WHERE account_id = %s AND status = 'committed'
        """, (account_id,),
    ).fetchone()

    return row["balance"]

def apply(account_id: str, type_: str, amount: int, op_id: UUID) -> DICT:
    with connect as conn:
        conn.execute("SELECT pg_advisory_xact_lock(hashtext(%s))", (account_id,))

        previous = conn.execute(
            "SELECT account_id, type, amount_cents FROM ledger WHERE op_id = %s", (op_id,),
        ).fetchone()

        if previous:
            request = {"account_id": account_id, "type": type_, "amount_cents": amount}
            if previous != request:
                raise HTTPException(409, "Idempotency already used")
        else:
            if type_ == "withdraw" and balance_of(conn, account_id) < amount:
                raise HTTPException(409, "Insufficient balance")

            conn.execute(
                """
                    INSERT INTO ledger (op_id, account_id, type, amount_cents, origin_mode)
                        VALUES (%s, %s, %s, %s, %s)
                """, (op_id, account_id, type_, amount, NODE_ID),
            )

        return {"op_id": op_id, "balance_cents": balance_of(conn, account_id)}