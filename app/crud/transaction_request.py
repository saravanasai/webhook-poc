import uuid
from sqlalchemy.orm import Session
from app.models.transaction_request import TransactionRequest


def create_transaction_request(db: Session, payload: dict) -> TransactionRequest:
    request_id = payload.get("request_id") or str(uuid.uuid4())
    tr = TransactionRequest(request_id=request_id, payload=payload)
    db.add(tr)
    db.commit()
    db.refresh(tr)
    return tr
