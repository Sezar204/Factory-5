from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from uuid import UUID, uuid4
from enum import Enum  # ✅ هذا هو السطر المفقود


class AIProvider(str, Enum):
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GEMINI = "gemini"
    OLLAMA = "ollama"
    AZURE = "azure"


class AIModel(BaseModel):
    """AI model information."""
    id: UUID = Field(default_factory=uuid4)
    name: str
    provider: AIProvider
    version: str
    max_tokens: int = 4096
    temperature: float = 0.7
    top_p: float = 0.9
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)


class PromptTemplate(BaseModel):
    """Prompt template for AI generation."""
    id: UUID = Field(default_factory=uuid4)
    name: str
    description: str
    system_prompt: str
    user_prompt_template: str
    version: int = 1
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)


class AIMemory(BaseModel):
    """AI memory for storing user preferences and past interactions."""
    id: UUID = Field(default_factory=uuid4)
    factory_id: UUID
    user_id: Optional[str] = None
    key: str
    value: Any
    confidence: float = 1.0
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    expires_at: Optional[datetime] = None


class RAGContext(BaseModel):
    """Context for RAG retrieval."""
    query: str
    factory_id: UUID
    limit: int = 5
    min_score: float = 0.5
    include_metadata: bool = True


class RAGResult(BaseModel):
    """Result from RAG retrieval."""
    id: UUID = Field(default_factory=uuid4)
    content: str
    score: float
    source: str  # insight, rule, policy, decision, etc.
    source_id: str
    metadata: Dict[str, Any] = {}
    created_at: datetime = Field(default_factory=datetime.utcnow)


class AIRecommendationRequest(BaseModel):
    """Request for AI recommendation."""
    factory_id: Optional[UUID] = None  # ✅ اجعلها اختيارية
    context: Dict[str, Any] = {}
    prompt_template_id: Optional[UUID] = None
    max_tokens: int = 1024
    temperature: float = 0.7


class AIRecommendationResponse(BaseModel):
    """Response from AI recommendation."""
    id: UUID = Field(default_factory=uuid4)
    recommendation: str
    explanation: str
    confidence: float
    evidence: List[str] = []
    sources: List[str] = []
    model_id: UUID
    prompt_version: int
    generated_at: datetime = Field(default_factory=datetime.utcnow)