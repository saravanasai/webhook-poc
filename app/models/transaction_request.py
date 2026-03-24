from sqlalchemy import Column, Integer, String, JSON
from sqlalchemy.sql import func
from sqlalchemy import DateTime
from app.models.base import Base


class TransactionRequest(Base):
    __tablename__ = "transaction_requests"

    id = Column(Integer, primary_key=True, index=True)
    request_id = Column(String(128), nullable=False, unique=True, index=True)
    payload = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
