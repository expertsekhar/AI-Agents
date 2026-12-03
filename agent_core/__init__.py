"""Core building blocks for the AI Agents practical guide."""

from .agent import Agent, AgentResult, Message
from .memory import ConversationMemory
from .tools import ToolRegistry, ToolSpec

__all__ = ["Agent", "AgentResult", "Message", "ConversationMemory", "ToolRegistry", "ToolSpec"]

from .approval import ApprovalDecision, ApprovalRequest, ApprovalResult, ToolApprovalGate
from .evaluation import EvaluationCase, EvaluationReport, evaluate
from .observability import AgentEvent, InMemoryEventSink, record_event

__all__ += [
    "ApprovalDecision",
    "ApprovalRequest",
    "ApprovalResult",
    "ToolApprovalGate",
    "EvaluationCase",
    "EvaluationReport",
    "evaluate",
    "AgentEvent",
    "InMemoryEventSink",
    "record_event",
]

from .semantic_retrieval import (
    FunctionEmbedder,
    InMemoryVectorStore,
    OpenAIEmbedder,
    SQLiteVectorStore,
    SemanticRetriever,
    SemanticSearchResult,
    VectorRecord,
    cosine_similarity,
)

__all__ += [
    "FunctionEmbedder",
    "InMemoryVectorStore",
    "OpenAIEmbedder",
    "SQLiteVectorStore",
    "SemanticRetriever",
    "SemanticSearchResult",
    "VectorRecord",
    "cosine_similarity",
]

from .collaboration import (
    CollaborationResult,
    LLMTextSpecialist,
    LLMSupervisorTeam,
    SpecialistResult,
    SpecialistTask,
    SupervisorPlanner,
)

__all__ += [
    "CollaborationResult",
    "LLMTextSpecialist",
    "LLMSupervisorTeam",
    "SpecialistResult",
    "SpecialistTask",
    "SupervisorPlanner",
]

from .runtime import ParallelSpecialistRuntime, WorkItem, WorkResult, WorkflowResult

__all__ += [
    "ParallelSpecialistRuntime",
    "WorkItem",
    "WorkResult",
    "WorkflowResult",
]

from .persistent_memory import PersistentMemoryEntry, SQLiteMemoryStore

__all__ += ["PersistentMemoryEntry", "SQLiteMemoryStore"]

from .knowledge import (
    HybridKnowledgeBase,
    KnowledgeChunk,
    KnowledgeDocument,
    KnowledgeHit,
    build_grounded_prompt,
    chunk_text,
    ingest_documents,
)

__all__ += [
    "HybridKnowledgeBase",
    "KnowledgeChunk",
    "KnowledgeDocument",
    "KnowledgeHit",
    "build_grounded_prompt",
    "chunk_text",
    "ingest_documents",
]

from .document_ingestion import (
    DocumentIngestionIndex,
    ExtractedSection,
    IngestionResult,
    OCRAdapter,
    extract_sections,
)

__all__ += [
    "DocumentIngestionIndex",
    "ExtractedSection",
    "IngestionResult",
    "OCRAdapter",
    "extract_sections",
]
