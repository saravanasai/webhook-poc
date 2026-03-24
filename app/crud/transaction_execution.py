from sqlalchemy.orm import Session
from app.models.transaction_execution import TransactionExecution


def create_transaction_execution(db: Session, payment_id: str, status: str = "PENDING") -> TransactionExecution:
    exec = TransactionExecution(payment_id=payment_id, status=status)
    db.add(exec)
    db.commit()
    db.refresh(exec)
    return exec
