from pydantic import BaseModel, Field
from typing import Optional


class InitiateTransactionRequest(BaseModel):
    txn_id: str = Field(..., description="Unique transaction id")
    user_phone: str = Field(..., description="User phone number")
    amount: float
    product_name: Optional[str]
    txn_type: str


class InitiateTransactionResponse(BaseModel):
    request_id: str


class AutopayExecutionRequest(BaseModel):
    payment_id: str
    txn_id: Optional[str]
    metadata: Optional[dict] = None


class AutopayExecutionResponse(BaseModel):
    payment_id: str
    enqueued: bool = False
