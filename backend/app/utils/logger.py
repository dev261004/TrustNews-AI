import sys
import structlog
from loguru import logger

def configure_logging(env: str = "development"):
    """
    Configure logging for the entire application.
    """

    # Remove default Loguru handler
    logger.remove()

    # Console logging
    logger.add(
        sys.stdout,
        level="INFO" if env == "production" else "DEBUG",
        format="<green>{time}</green> | <level>{level}</level> | <cyan>{message}</cyan>",
        enqueue=True,
    )

    # File logging (production safe)
    logger.add(
        "logs/app.log",
        rotation="10 MB",
        retention="7 days",
        compression="zip",
        level="INFO",
        enqueue=True,
    )

    # Structlog for structured logs
    structlog.configure(
        processors=[
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.add_log_level,
            structlog.processors.JSONRenderer(),
        ],
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )
