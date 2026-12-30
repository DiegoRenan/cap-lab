from typing import Annotated
from uuid import UUID, uuid4

from fastapi import Depends, Header

def get_op_id(idempotency_key: Annotated[UUID | None, Header()] = None) -> UUID:
    return idempotency_key or uuid4()

OpId = Annotated[UUID, Depends(get_op_id)]