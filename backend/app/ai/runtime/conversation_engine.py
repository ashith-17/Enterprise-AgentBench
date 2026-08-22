from sqlalchemy.orm import Session

from app.ai.bootstrap import register_providers
from app.ai.registry import ProviderRegistry
from app.ai.runtime.agent_loop import AgentLoop
from app.ai.runtime.agent_state import AgentState
from app.ai.runtime.final_prompt_builder import (
    FinalPromptBuilder,
)
from app.ai.runtime.history_loader import HistoryLoader
from app.ai.tools.bootstrap import register_tools
from app.ai.tools.registry import ToolRegistry
from app.ai.tools.tool_context import ToolContext
from app.ai.types import ChatRequest, ChatResponse

from app.common.enums import RunStatus

from app.database.models.agent_run import AgentRun

from app.evaluation.evidence_judge import (
    EvidenceSufficiencyJudge,
)

from app.rag.engine import RAGEngine
from app.rag.schemas import RAGQuery

from app.repositories.agent_config_repository import (
    AgentConfigRepository,
)
from app.repositories.agent_repository import (
    AgentRepository,
)
from app.repositories.agent_run_repository import (
    AgentRunRepository,
)
from app.repositories.conversation_repository import (
    ConversationRepository,
)
from app.repositories.message_repository import (
    MessageRepository,
)


class ConversationEngine:
    """
    Coordinates execution of an AI conversation.

    Responsibilities:

    1. Load the conversation.
    2. Persist the user message.
    3. Load the agent and its published configuration.
    4. Run RAG retrieval when enabled.
    5. Evaluate evidence sufficiency.
    6. Abstain when evidence is insufficient.
    7. Run the agent runtime when appropriate.
    8. Build the final grounded prompt.
    9. Generate the assistant response.
    10. Attach retrieved sources.
    11. Persist the assistant message.
    12. Record agent-run metrics.
    """

    ABSTENTION_MESSAGE = (
        "I don't have enough reliable information in "
        "the retrieved context to answer this question."
    )

    def __init__(
        self,
        db: Session,
    ):
        self.db = db

        self.agent_repository = AgentRepository(
            db,
        )

        self.agent_config_repository = (
            AgentConfigRepository(
                db,
            )
        )

        self.conversation_repository = (
            ConversationRepository(
                db,
            )
        )

        self.message_repository = (
            MessageRepository(
                db,
            )
        )

        self.agent_run_repository = (
            AgentRunRepository(
                db,
            )
        )

        self.history_loader = HistoryLoader(
            self.message_repository,
        )

        # --------------------------------------------------
        # RAG
        # --------------------------------------------------

        self.rag_engine = RAGEngine()

        # --------------------------------------------------
        # Evidence sufficiency
        # --------------------------------------------------

        self.evidence_judge = (
            EvidenceSufficiencyJudge()
        )

        # --------------------------------------------------
        # Providers / tools
        # --------------------------------------------------

        if not ProviderRegistry.providers():
            register_providers()

        if not ToolRegistry.list_names():
            register_tools()

    def run(
        self,
        *,
        conversation_id: int,
        user_message: str,
        use_rag: bool = False,
        rag_top_k: int = 5,
        rag_rerank_top_k: int = 3,
    ) -> ChatResponse:
        """
        Execute a non-streaming AI conversation.

        RAG flow:

            user question
                ↓
            retrieval + reranking
                ↓
            evidence sufficiency
                ↓
            ┌───────────────┐
            │               │
         insufficient    sufficient
            │               │
         abstain        agent runtime
                            ↓
                     grounded generation
        """

        # ==================================================
        # Load conversation
        # ==================================================

        conversation = (
            self.conversation_repository.get_by_id(
                conversation_id,
            )
        )

        if conversation is None:
            raise LookupError(
                "Conversation not found.",
            )

        # ==================================================
        # Save user message
        # ==================================================

        self.message_repository.create_user_message(
            conversation_id=conversation.id,
            content=user_message,
        )

        # ==================================================
        # Load agent
        # ==================================================

        agent = self.agent_repository.get_by_id(
            conversation.agent_id,
        )

        if agent is None:
            raise LookupError(
                "Agent not found.",
            )

        # ==================================================
        # Load published configuration
        # ==================================================

        config = (
            self.agent_config_repository.get_published_config(
                agent.id,
            )
        )

        if config is None:
            raise LookupError(
                "Published agent configuration not found.",
            )

        # ==================================================
        # Create agent run
        # ==================================================

        run = AgentRun(
            conversation_id=conversation.id,
            agent_id=agent.id,
            agent_config_id=config.id,
            provider=config.provider,
            model_name=config.model_name,
            status=RunStatus.PENDING.value,
        )

        run = self.agent_run_repository.create(
            run,
        )

        self.agent_run_repository.mark_running(
            run,
        )

        # ==================================================
        # Effective RAG configuration
        #
        # Retrieval is only allowed when BOTH:
        #
        # 1. caller requested RAG
        # 2. published agent config enables RAG
        # ==================================================

        rag_enabled = (
            use_rag
            and config.rag_enabled
        )

        # ==================================================
        # Tool context
        # ==================================================

        tool_context = ToolContext(
            db=self.db,
            provider=config.provider,
            model=config.model_name,
            tools_enabled=config.tools_enabled,
        )

        # ==================================================
        # Load conversation history
        # ==================================================

        messages = self.history_loader.load(
            conversation.id,
        )

        # ==================================================
        # RAG retrieval
        # ==================================================

        rag_result = None

        try:

            if rag_enabled:

                project = (
                    conversation.project
                )

                if project is None:
                    raise LookupError(
                        "Project not found for conversation.",
                    )

                rag_result = (
                    self.rag_engine.retrieve_context(
                        RAGQuery(
                            query=user_message,
                            top_k=rag_top_k,
                            rerank_top_k=rag_rerank_top_k,
                            project_id=(
                                conversation.project_id
                            ),
                            organization_id=(
                                project.organization_id
                            ),
                        ),
                    )
                )

                # ==================================================
                # Evidence sufficiency
                # ==================================================

                evidence = rag_result.metadata.get(
                    "reranked_evidence",
                    [],
                )

                evidence_sections = [
                    (
                        f"[Source {index + 1}]\n"
                        f"{item['text']}"
                    )
                    for index, item
                    in enumerate(evidence)
                    if isinstance(item, dict)
                    and item.get("text")
                ]

                full_evidence = (
                    "\n\n".join(
                        evidence_sections,
                    )
                )

                evidence_result = (
                    self.evidence_judge.evaluate(
                        question=user_message,
                        context=full_evidence,
                        provider=config.provider,
                        model=config.model_name,
                    )
                )

                # Store diagnostic information
                rag_result.metadata[
                    "evidence_sufficiency"
                ] = {
                    "sufficient": (
                        evidence_result.sufficient
                    ),
                    "confidence": (
                        evidence_result.confidence
                    ),
                    "explanation": (
                        evidence_result.explanation
                    ),
                }

                # ==================================================
                # ABSTENTION
                # ==================================================

                if not evidence_result.sufficient:

                    response = ChatResponse(
                        content=self.ABSTENTION_MESSAGE,
                        model=config.model_name,
                        prompt_tokens=0,
                        completion_tokens=0,
                        total_tokens=0,
                        latency=0.0,
                        sources=[
                            {
                                "id": source.id,
                                "text": source.text,
                                "score": source.score,
                                "metadata": dict(
                                    source.metadata,
                                ),
                            }
                            for source
                            in rag_result.context.sources
                        ],
                    )

                    # Persist abstention response
                    self.message_repository.create_assistant_message(
                        conversation_id=conversation.id,
                        content=response.content,
                    )

                    # Mark run complete
                    self.agent_run_repository.update_metrics(
                        run,
                        latency_ms=0.0,
                        prompt_tokens=0,
                        completion_tokens=0,
                        total_tokens=0,
                        estimated_cost=0.0,
                    )

                    self.agent_run_repository.mark_completed(
                        run,
                    )

                    self.db.commit()

                    return response

            # ==================================================
            # Build agent state
            # ==================================================

            state = AgentState(
                messages=messages,
                rag_context=(
                    rag_result.context
                    if rag_result is not None
                    else None
                ),
            )

            # ==================================================
            # Agent runtime
            #
            # The runtime still handles tool-enabled agents.
            # tools_enabled is enforced by ToolContext/AgentLoop.
            # ==================================================

            state = AgentLoop.run(
                state=state,
                context=tool_context,
                provider=config.provider,
                model=config.model_name,
                temperature=config.temperature,
            )

            # ==================================================
            # Build final grounded prompt
            # ==================================================

            prompt = FinalPromptBuilder.build(
                state,
            )

            # ==================================================
            # Build chat request
            # ==================================================

            chat_request = ChatRequest(
                messages=prompt,
                model=config.model_name,
                temperature=config.temperature,
            )

            # ==================================================
            # Select provider
            # ==================================================

            provider = ProviderRegistry.get(
                config.provider,
            )

            # ==================================================
            # Generate final response
            # ==================================================

            response = provider.generate(
                chat_request,
            )

            # ==================================================
            # Attach retrieved sources
            # ==================================================

            if rag_result is not None:

                response.sources = [
                    {
                        "id": source.id,
                        "text": source.text,
                        "score": source.score,
                        "metadata": dict(
                            source.metadata,
                        ),
                    }
                    for source
                    in rag_result.context.sources
                ]

            # ==================================================
            # Save assistant message
            # ==================================================

            self.message_repository.create_assistant_message(
                conversation_id=conversation.id,
                content=response.content,
            )

            # ==================================================
            # Update agent-run metrics
            # ==================================================

            self.agent_run_repository.update_metrics(
                run,
                latency_ms=(
                    response.latency * 1000
                ),
                prompt_tokens=(
                    response.prompt_tokens
                ),
                completion_tokens=(
                    response.completion_tokens
                ),
                total_tokens=(
                    response.total_tokens
                ),
                estimated_cost=0.0,
            )

            self.agent_run_repository.mark_completed(
                run,
            )

            self.db.commit()

            return response

        except Exception as exc:

            # --------------------------------------------------
            # Roll the agent run into FAILED state
            # --------------------------------------------------

            self.agent_run_repository.mark_failed(
                run,
                str(exc),
            )

            self.db.commit()

            raise

    def stream(
        self,
        *,
        conversation_id: int,
        user_message: str,
    ):
        """
        Stream an AI conversation.

        The streaming path currently preserves the existing
        runtime behavior. Non-streaming /chat should be used
        for the full RAG + evidence-gate path.
        """

        # ==================================================
        # Load conversation
        # ==================================================

        conversation = (
            self.conversation_repository.get_by_id(
                conversation_id,
            )
        )

        if conversation is None:
            raise LookupError(
                "Conversation not found.",
            )

        # ==================================================
        # Save user message
        # ==================================================

        self.message_repository.create_user_message(
            conversation_id=conversation.id,
            content=user_message,
        )

        # ==================================================
        # Load agent
        # ==================================================

        agent = self.agent_repository.get_by_id(
            conversation.agent_id,
        )

        if agent is None:
            raise LookupError(
                "Agent not found.",
            )

        # ==================================================
        # Load published configuration
        # ==================================================

        config = (
            self.agent_config_repository.get_published_config(
                agent.id,
            )
        )

        if config is None:
            raise LookupError(
                "Published agent configuration not found.",
            )

        # ==================================================
        # Tool context
        # ==================================================

        tool_context = ToolContext(
            db=self.db,
            provider=config.provider,
            model=config.model_name,
            tools_enabled=config.tools_enabled,
        )

        # ==================================================
        # Load history
        # ==================================================

        messages = self.history_loader.load(
            conversation.id,
        )

        # ==================================================
        # Agent runtime
        # ==================================================

        state = AgentState(
            messages=messages,
        )

        state = AgentLoop.run(
            state=state,
            context=tool_context,
            provider=config.provider,
            model=config.model_name,
            temperature=config.temperature,
        )

        # ==================================================
        # Final prompt
        # ==================================================

        prompt = FinalPromptBuilder.build(
            state,
        )

        # ==================================================
        # Chat request
        # ==================================================

        chat_request = ChatRequest(
            messages=prompt,
            model=config.model_name,
            temperature=config.temperature,
        )

        # ==================================================
        # Provider
        # ==================================================

        provider = ProviderRegistry.get(
            config.provider,
        )

        # ==================================================
        # Stream
        # ==================================================

        return provider.stream_generate(
            chat_request,
        )