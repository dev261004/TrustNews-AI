import time
from loguru import logger
from sqlalchemy.orm import Session

from app.models.notification_queue import NotificationQueue
from app.models.delivery_log import DeliveryLog
from app.utils.agent_logger import AgentLogger
from app.agents.base_channel_agent import BaseChannelAgent


class EmailDeliveryAgent(BaseChannelAgent):
    """
    Sends email notifications.
    """

    CHANNEL = "email"

    def process(self, db: Session) -> int:
        start = time.time()
        sent = 0

        notifications = (
            db.query(NotificationQueue)
            .filter_by(channel=self.CHANNEL, status="pending")
            .all()
        )

        for notification in notifications:
            self._send_email(notification)

            notification.status = "sent"
            db.add(
                DeliveryLog(notification_id=notification.notification_id)
            )
            sent += 1

        db.commit()

        AgentLogger.log_agent_execution(
            db=db,
            agent_name="EmailDeliveryAgent",
            input_ref=self.CHANNEL,
            output_ref=str(sent),
            decision="Emails sent",
            start_time=start,
        )

        logger.info(f"[EMAIL] Sent {sent} emails")
        return sent

    def _send_email(self, notification: NotificationQueue):
        """
        Placeholder email logic.
        Replace with SMTP / SES / SendGrid later.
        """
        logger.debug(
            f"[EMAIL] Sending article {notification.article_id} "
            f"to user {notification.user_id}"
        )
