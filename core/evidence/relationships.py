import datetime
import uuid
from enum import Enum

from pydantic import BaseModel, Field


class RelationshipType(str, Enum):
    DUPLICATE_OF = "DUPLICATE_OF"
    CORROBORATES = "CORROBORATES"
    RELATED_TO = "RELATED_TO"
    SAME_ATTACK_SURFACE = "SAME_ATTACK_SURFACE"
    SAME_ROOT_CAUSE = "SAME_ROOT_CAUSE"
    CONFLICTS_WITH = "CONFLICTS_WITH"


class EvidenceRelationship(BaseModel):
    relationship_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    source_finding_id: str
    target_finding_id: str
    relationship_type: RelationshipType
    confidence: float = Field(ge=0.0, le=1.0)
    reason: str
    created_at: datetime.datetime = Field(default_factory=lambda: datetime.datetime.now(datetime.UTC))
