from sqlalchemy import Column, ForeignKey, Integer, String, Text

from app.core.database import Base


class ChatMessage(Base):
    __tablename__ = "messages"
    id = Column(Integer, primary_key=True)
    conversation_id = Column(String, nullable=False)
    question = Column(Text)
    answer = Column(Text)
    user_id = Column(Integer, ForeignKey("users.id"))