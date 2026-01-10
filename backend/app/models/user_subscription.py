from sqlalchemy import Column, Integer, String, Boolean, ForeignKey
from app.core.database import Base

class UserSubscription(Base):
    __tablename__ = "user_subscriptions"

    subscription_id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    channel = Column(String, nullable=False)   # email / whatsapp
    category = Column(String, nullable=True)

    frequency = Column(String, nullable=False) # instant / daily / weekly
    emergency_enabled = Column(Boolean, default=True)
    active = Column(Boolean, default=True)
