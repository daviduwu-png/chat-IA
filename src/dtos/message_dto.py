from dataclasses import dataclass, field
from datetime import datetime

@dataclass
class MessageDTO:
    user_id: str
    text: str
    response_text: str = ""
    timestamp: datetime = field(default_factory=datetime.now)

@dataclass
class ResponseDTO:
    success: bool
    message: str
    data: dict = None