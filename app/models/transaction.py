import enum
from sqlalchemy import Column, Integer, String, Numeric, ForeignKey, Enum
from sqlalchemy.sql import func
from sqlalchemy import DateTime
from sqlalchemy.orm import relationship
from app.models.base import Base


class TxnType(str, enum.Enum):
    AUTOPAY = "AUTOPAY"
    BUY = "BUY"
    SELL = "SELL"


class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    txn_id = Column(String(128), nullable=False, unique=True, index=True)
    status = Column(String(32), nullable=False, default="PENDING")
    amount = Column(Numeric(12, 2), nullable=False)
    product_name = Column(String(255), nullable=True)
    txn_type = Column(Enum(TxnType), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    payment_id = Column(String(128), ForeignKey("transaction_executions.payment_id"), nullable=True, unique=True)
    execution = relationship("TransactionExecution", primaryjoin="Transaction.payment_id==TransactionExecution.payment_id", foreign_keys=[payment_id])
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
