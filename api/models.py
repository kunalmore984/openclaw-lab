
from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship
from datetime import datetime

from api.database import Base


class Review(Base):
    __tablename__ = "reviews"

    id = Column(Integer, primary_key=True, index=True)
    file_name = Column(String, nullable=False)
    source_file_path = Column(String, nullable=True)
    overall_assessment = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    findings = relationship(
        "Finding",
        back_populates="review",
        cascade="all, delete-orphan",
    )


class Finding(Base):
    __tablename__ = "findings"

    id = Column(Integer, primary_key=True, index=True)
    finding_id = Column(String, nullable=False)
    category = Column(String, nullable=False)
    severity = Column(String, nullable=False)
    claim = Column(Text, nullable=False)
    explanation = Column(Text, nullable=False)
    evidence = Column(Text, nullable=False)

    review_id = Column(
        Integer,
        ForeignKey("reviews.id"),
        nullable=False,
    )

    review = relationship("Review", back_populates="findings")
