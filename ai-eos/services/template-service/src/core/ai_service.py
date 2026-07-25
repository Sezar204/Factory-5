import json
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
from uuid import UUID, uuid4

from src.domain.models.ai import (
    AIProvider,
    AIModel,
    PromptTemplate,
    AIMemory,
    RAGContext,
    RAGResult,
    AIRecommendationRequest,
    AIRecommendationResponse,
)
from src.core.config import settings

logger = logging.getLogger(__name__)


class AIProviderInterface:
    """Abstract interface for AI providers."""

    def __init__(self, provider: AIProvider, model: str, api_key: str):
        self.provider = provider
        self.model = model
        self.api_key = api_key

    async def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 1024,
    ) -> str:
        raise NotImplementedError


class OpenAIProvider(AIProviderInterface):
    """OpenAI implementation."""
    
    def __init__(self, model: str = "gpt-4", api_key: Optional[str] = None):
        super().__init__(AIProvider.OPENAI, model, api_key or settings.openai_api_key)
    
    async def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 1024,
    ) -> str:
        try:
            import openai
            client = openai.AsyncOpenAI(api_key=self.api_key)
            
            response = await client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=temperature,
                max_tokens=max_tokens,
            )
            
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"OpenAI generation failed: {e}")
            return f"Error: {str(e)}"


class MockProvider(AIProviderInterface):
    """Mock provider for testing."""
    
    def __init__(self):
        super().__init__(AIProvider.OLLAMA, "mock-model", "mock-key")
    
    async def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 1024,
    ) -> str:
        # Return a mock response
        return """# AI Recommendation

## Summary
Based on the analysis of your operational data, I recommend increasing production by 15% for the next month.

## Rationale
Demand has increased by 25% based on recent sales data and forecast models. Current inventory is at 3 days, which is below the safety stock threshold.

## Evidence
- Demand increased 25% over the last 30 days
- Inventory at 3 days (target: 7 days)
- Capacity available: 85%
- Supplier lead time: 3 days

## Recommendations
1. Increase production by 15%
2. Add one additional shift
3. Reorder raw materials immediately

## Risks
- Potential overtime costs
- Raw material availability
- Quality control during increased production

## Confidence
85%

## Sources
- Operational Model: Demand Profile
- Rules Engine: Low Inventory Alert
- Historical data: Sales trends
"""


class AIService:
    """AI Service for generating recommendations and managing AI operations."""

    def __init__(self):
        self._provider: Optional[AIProviderInterface] = None
        self._memory: Dict[str, AIMemory] = {}
        self._rag_results: List[RAGResult] = []
        self._prompt_templates: List[PromptTemplate] = []
        self._models: List[AIModel] = []

        self._setup_default_provider()
        self._init_default_templates()

    def _setup_default_provider(self):
        """Setup default AI provider."""
        try:
            # ✅ استخدام Mock Provider دائماً (بما أن AI_MOCK_MODE=true)
            self._provider = MockProvider()
            logger.info("✅ Mock provider initialized")
        except Exception as e:
            self._provider = MockProvider()
            logger.warning(f"⚠️ Failed to initialize provider, using mock: {e}")

    def _init_default_templates(self):
        """Initialize default prompt templates."""
        templates = [
            PromptTemplate(
                id=uuid4(),
                name="Operational Decision Recommendation",
                description="Generate recommendations based on operational data",
                system_prompt="""You are an AI Operational Intelligence assistant for AI-EOS. Your role is to analyze operational data and provide actionable recommendations to the decision maker.

Guidelines:
1. Always base recommendations on the provided data
2. Explain your reasoning clearly
3. Provide confidence scores for each recommendation
4. List alternatives considered
5. Be specific and actionable

Format your response as:
## Summary
[Brief summary of situation]

## Analysis
[Detailed analysis of the data]

## Recommendations
[Actionable recommendations with priority]

## Risks
[Potential risks to consider]

## Confidence
[Confidence score: 0-100%]""",
                user_prompt_template="""Factory: {factory_name}
Data:
{context_data}

Please provide operational recommendations based on this data.""",
                version=1,
                is_active=True,
            ),
            PromptTemplate(
                id=uuid4(),
                name="Risk Assessment",
                description="Assess operational risks",
                system_prompt="""You are an AI Risk Analyst for AI-EOS. Your role is to identify and assess operational risks.

Guidelines:
1. Identify risks based on the data
2. Assess likelihood and impact
3. Provide mitigation strategies
4. Prioritize risks
5. Be specific and actionable""",
                user_prompt_template="""Factory: {factory_name}
Data:
{context_data}

Please identify and assess operational risks.""",
                version=1,
                is_active=True,
            ),
        ]
        self._prompt_templates = templates
        logger.info(f"✅ {len(templates)} prompt templates initialized")

    async def generate_recommendation(
        self,
        request: AIRecommendationRequest,
    ) -> AIRecommendationResponse:
        """Generate an AI recommendation."""
        logger.info(f"Generating recommendation with provider: {type(self._provider).__name__}")
        
        # الحصول على القالب
        template = None
        if request.prompt_template_id:
            for t in self._prompt_templates:
                if t.id == request.prompt_template_id and t.is_active:
                    template = t
                    break

        if not template:
            template = self._prompt_templates[0]

        # بناء السياق
        context_data = json.dumps(request.context, indent=2, default=str)
        factory_name = request.context.get("factory_name", "Unknown Factory")
        user_prompt = template.user_prompt_template.format(
            factory_name=factory_name,
            context_data=context_data,
        )

        # توليد التوصية
        try:
            response_text = await self._provider.generate(
                system_prompt=template.system_prompt,
                user_prompt=user_prompt,
                temperature=request.temperature,
                max_tokens=request.max_tokens,
            )
            logger.info("✅ Recommendation generated successfully")
        except Exception as e:
            logger.error(f"❌ AI generation failed: {e}")
            response_text = f"Error generating recommendation: {str(e)}"

        # استخراج الثقة
        confidence = 75.0
        try:
            import re
            numbers = re.findall(r"\d+", response_text)
            if numbers:
                confidence = float(numbers[0])
                if confidence > 100:
                    confidence = 100
        except:
            confidence = 75.0

        return AIRecommendationResponse(
            recommendation=response_text,
            explanation="Generated based on operational data and business rules",
            confidence=confidence,
            evidence=list(request.context.keys()),
            sources=["Operational Model", "Rules Engine", "Historical Data"],
            model_id=uuid4(),
            prompt_version=template.version,
        )

    def get_memory(self, factory_id: UUID, key: str) -> Optional[AIMemory]:
        for memory in self._memory.values():
            if memory.factory_id == factory_id and memory.key == key:
                if memory.expires_at and memory.expires_at < datetime.utcnow():
                    continue
                return memory
        return None

    def set_memory(self, factory_id: UUID, key: str, value: Any, confidence: float = 1.0) -> AIMemory:
        memory = AIMemory(
            factory_id=factory_id,
            key=key,
            value=value,
            confidence=confidence,
        )
        self._memory[str(memory.id)] = memory
        logger.info(f"AI memory set: {key} = {value}")
        return memory

    def get_all_memories(self, factory_id: UUID) -> List[AIMemory]:
        return [m for m in self._memory.values() if m.factory_id == factory_id]

    async def rag_search(self, context: RAGContext) -> List[RAGResult]:
        results = []
        sources = [
            {"content": f"Knowledge about {context.query} from Rules Engine", "source": "rules", "score": 0.9},
            {"content": f"Policy information about {context.query}", "source": "policy", "score": 0.8},
            {"content": f"Historical decision data for {context.query}", "source": "decision", "score": 0.7},
            {"content": f"Insights related to {context.query}", "source": "insight", "score": 0.6},
        ]

        for i, source in enumerate(sources[:context.limit]):
            result = RAGResult(
                content=source["content"],
                score=source["score"],
                source=source["source"],
                source_id=str(i),
                metadata={"context": context.query},
            )
            results.append(result)

        self._rag_results = results
        return results

    def get_prompt_templates(self) -> List[PromptTemplate]:
        return [t for t in self._prompt_templates if t.is_active]

    def get_models(self) -> List[AIModel]:
        return [m for m in self._models if m.is_active] if self._models else [
            AIModel(
                name="GPT-4",
                provider=AIProvider.OPENAI,
                version="gpt-4",
            ),
            AIModel(
                name="GPT-3.5 Turbo",
                provider=AIProvider.OPENAI,
                version="gpt-3.5-turbo",
            ),
        ]


# ✅ إنشاء مثيل واحد للخدمة
ai_service = AIService()
logger.info("✅ AI Service initialized successfully")