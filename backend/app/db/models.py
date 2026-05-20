from sqlalchemy import Column, Integer, String, Boolean, Text, DateTime, JSON, ForeignKey
from sqlalchemy.orm import relationship
import datetime
from app.db.database import Base

class Interaction(Base):
    __tablename__ = "interactions"

    id = Column(Integer, primary_key=True, index=True)
    hcp_name = Column(String, index=True, nullable=True)
    hospital_clinic = Column(String, nullable=True)
    interaction_date = Column(String, nullable=True)
    product_discussed = Column(String, nullable=True)
    sentiment = Column(String, nullable=True)
    brochure_shared = Column(Boolean, default=False)
    follow_up_needed = Column(Boolean, default=False)
    notes = Column(Text, nullable=True)
    ai_summary = Column(Text, nullable=True)
    follow_up_recommendation = Column(Text, nullable=True)
    compliance_alerts = Column(JSON, default=list)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    messages = relationship("ChatMessage", back_populates="interaction", cascade="all, delete-orphan")


class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, index=True)
    interaction_id = Column(Integer, ForeignKey("interactions.id"), nullable=True)
    sender = Column(String)  # 'user' or 'assistant'
    content = Column(Text)
    tool_called = Column(String, nullable=True)  # Tool executed in this step (if any)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    interaction = relationship("Interaction", back_populates="messages")
