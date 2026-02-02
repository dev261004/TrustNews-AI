from sqlalchemy import Column, Integer, String, Float, DateTime
from app.core.database import Base
from datetime import datetime,UTC

class AgentExecutionLog(Base):
    __tablename__ = "agent_execution_log"

    log_id = Column(Integer, primary_key=True)

    agent_name = Column(String, nullable=False)
    input_reference = Column(String, nullable=True)
    output_reference = Column(String, nullable=True)

    decision_summary = Column(String, nullable=True)
    execution_time = Column(Float, nullable=True)

    timestamp = Column(DateTime, default=datetime.now(UTC))
