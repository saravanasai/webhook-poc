from sqlalchemy import Column, Integer, String
from sqlalchemy.sql import func
from sqlalchemy import DateTime
from app.models.base import Base


class TransactionExecution(Base):
    __tablename__ = "transaction_executions"

    id = Column(Integer, primary_key=True, index=True)
    payment_id = Column(String(128), nullable=False, unique=True, index=True)
    status = Column(String(32), nullable=False, default="PENDING")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
