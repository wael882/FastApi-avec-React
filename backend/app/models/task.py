from sqlalchemy import Column, Integer, String, Boolean, ForeignKey
from app.database import Base



class Task(Base):
    __tablename__ = "tasks"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String)
    description = Column(String, nullable=True)
    done = Column(Boolean, default=False)