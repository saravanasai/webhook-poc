import enum
from sqlalchemy import Column, Integer, String, Numeric, ForeignKey, Enum
from sqlalchemy.sql import func
from sqlalchemy import DateTime
from app.models.base import Base


class WalletType(str, enum.Enum):
    GOLD = "gold"
    SILVER = "silver"


class Wallet(Base):
    __tablename__ = "wallets"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    wallet_type = Column(Enum(WalletType), nullable=False)
    qty = Column(Numeric(20, 8), nullable=False, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
