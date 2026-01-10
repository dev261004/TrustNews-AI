import time
from loguru import logger
from sqlalchemy.orm import Session
from app.models.agent_log import AgentExecutionLog

class AgentLogger:
    @staticmethod
    def log_agent_execution(
        db: Session,
        agent_name: str,
        input_ref: str | None,
        output_ref: str | None,
        decision: str,
        start_time: float,
    ):
        execution_time = round(time.time() - start_time, 4)

        # Runtime log
        logger.info(
            f"[AGENT] {agent_name} | decision={decision} | time={execution_time}s"
        )

        # Persistent audit log
        log_entry = AgentExecutionLog(
            agent_name=agent_name,
            input_reference=input_ref,
            output_reference=output_ref,
            decision_summary=decision,
            execution_time=execution_time,
        )

        db.add(log_entry)
        db.commit()
