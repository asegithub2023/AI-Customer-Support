from sqlalchemy import Column, Integer, ForeignKey
from app.core.database import Base

class APIUsage(Base):
    __tablename__ = "api_usage"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    tokens_used = Column(Integer, default=0)