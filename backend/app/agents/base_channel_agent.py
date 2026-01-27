from abc import ABC, abstractmethod
from sqlalchemy.orm import Session

class BaseChannelAgent(ABC):
    @abstractmethod
    def process(self, db: Session) -> int:
        """
        Process pending notifications for this channel.
        Returns number of notifications sent.
        """
        pass
