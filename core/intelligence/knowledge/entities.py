from pydantic import BaseModel, Field
from enum import Enum
from typing import Optional
from datetime import datetime

class EntityType(str, Enum):
    ASSET = "ASSET"
    SERVICE = "SERVICE"
    COMPONENT = "COMPONENT"
    DEPENDENCY = "DEPENDENCY"
    FINDING = "FINDING"
    VULNERABILITY = "VULNERABILITY"
    EVIDENCE = "EVIDENCE"
    PATCH = "PATCH"
    TEST = "TEST"

class ConfidenceScore(str, Enum):
    VERIFIED = "VERIFIED"
    TRUSTED = "TRUSTED"
    UNVERIFIED = "UNVERIFIED"
    STALE = "STALE"
    REJECTED = "REJECTED"

class Provenance(BaseModel):
    source: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    version: str
    confidence: ConfidenceScore
    collector: str

class KnowledgeEntity(BaseModel):
    entity_id: str
    entity_type: EntityType
    provenance: Provenance
    properties: dict = Field(default_factory=dict)
