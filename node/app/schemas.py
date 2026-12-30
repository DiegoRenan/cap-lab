from decimal import Decimal

from pydantic import BaseModel, Field

class Amount(BaseModel):
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)

    @property
    def amount_cents(self) -> int:
        return int(self.amount * 100)
