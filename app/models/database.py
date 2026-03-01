from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.db import Base

class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    targets = relationship("Target", back_populates="project")


class Target(Base):
    __tablename__ = "targets"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"))
    identifier = Column(String, index=True)
    type = Column(String) # domain, ip, url
    created_at = Column(DateTime, default=datetime.utcnow)

    project = relationship("Project", back_populates="targets")
    scans = relationship("Scan", back_populates="target")


class Scan(Base):
    __tablename__ = "scans"

    id = Column(Integer, primary_key=True, index=True)
    target_id = Column(Integer, ForeignKey("targets.id"))
    tool_name = Column(String)
    status = Column(String)
    scanned_at = Column(DateTime, default=datetime.utcnow)

    target = relationship("Target", back_populates="scans")
    findings = relationship("Finding", back_populates="scan")


class Finding(Base):
    __tablename__ = "findings"

    id = Column(Integer, primary_key=True, index=True)
    scan_id = Column(Integer, ForeignKey("scans.id"))
    title = Column(String, index=True)
    description = Column(Text)
    severity = Column(String)
    type = Column(String)
    raw_data = Column(JSON)
    llm_analysis = Column(Text, nullable=True)
    validation_steps = Column(JSON, nullable=True)
    status = Column(String, default="open") # open, validated, false_positive
    bounty_value_estimate = Column(String, nullable=True)
    researcher_feedback = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    scan = relationship("Scan", back_populates="findings")
