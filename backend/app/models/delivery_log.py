from sqlalchemy import Column, Integer, Boolean, DateTime, ForeignKey
from app.core.database import Base
from datetime import datetime

class DeliveryLog(Base):
    __tablename__ = "delivery_log"

    delivery_id = Column(Integer, primary_key=True)
    notification_id = Column(Integer, ForeignKey("notification_queue.notification_id"))

    delivered_at = Column(DateTime, default=datetime.utcnow)
    opened = Column(Boolean, default=False)
