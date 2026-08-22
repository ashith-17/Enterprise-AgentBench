from sqlalchemy.orm import Session

from app.ai.bootstrap import register_providers
from app.ai.registry import ProviderRegistry
from app.ai.runtime.history_loader import HistoryLoader
from app.ai.types import ChatRequest

from app.common.enums import RunStatus

from app.database.models.agent_run import AgentRun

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
from app.ai.tools.bootstrap import register_tools
from app.ai.tools.registry import ToolRegistry
from app.ai.runtime.agent_loop import AgentLoop
from app.ai.runtime.agent_state import AgentState
from app.ai.runtime.final_prompt_builder import (
    FinalPromptBuilder,
)
from app.ai.tools.tool_context import ToolContext
from app.rag.engine import RAGEngine
from app.rag.schemas import RAGQuery

class ConversationEngine:
    """
    Coordinates the execution
    of an AI conversation.
    """

    def __init__(
        self,
        db: Session,
    ):
        self.db = db

        self.agent_repository = AgentRepository(db)

        self.agent_config_repository = (
            AgentConfigRepository(db)
        )

        self.conversation_repository = (
            ConversationRepository(db)
        )

        self.message_repository = (
            MessageRepository(db)
        )

        self.agent_run_repository = (
            AgentRunRepository(db)
        )

        self.history_loader = HistoryLoader(
            self.message_repository,
        )
        self.rag_engine = RAGEngine()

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
    ):
        """
        Execute a conversation.
        """

        # --------------------------------------------------
        # Load Conversation
        # --------------------------------------------------

        conversation = (
            self.conversation_repository.get_by_id(
                conversation_id,
            )
        )

        if conversation is None:
            raise LookupError(
                "Conversation not found."
            )

        # --------------------------------------------------
        # Save User Message
        # --------------------------------------------------

        self.message_repository.create_user_message(
            conversation_id=conversation.id,
            content=user_message,
        )

        # --------------------------------------------------
        # Load Agent
        # --------------------------------------------------

        agent = self.agent_repository.get_by_id(
            conversation.agent_id,
        )

        if agent is None:
            raise LookupError(
                "Agent not found."
            )

        # --------------------------------------------------
        # Load Published Configuration
        # --------------------------------------------------

        config = (
            self.agent_config_repository.get_published_config(
                agent.id,
            )
        )

        if config is None:
            raise LookupError(
                "Published agent configuration not found."
            )
        
        tool_context = ToolContext(
            db=self.db,
            provider=config.provider,
            model=config.model_name,
        ) 

        # --------------------------------------------------
        # Load Conversation History
        # --------------------------------------------------

        messages = self.history_loader.load(
            conversation.id,
        )

        # --------------------------------------------------
        # Agent Runtime
        # --------------------------------------------------

        state = AgentState(
            messages=messages,
        )

        rag_result = None

        if use_rag:
           project = conversation.project

           if project is None:
              raise LookupError(
              "Project not found for conversation."
             )

           rag_result = self.rag_engine.retrieve_context(
               RAGQuery(
                   query=user_message,
                   top_k=rag_top_k,
                   rerank_top_k=rag_rerank_top_k,
                   project_id=conversation.project_id,
                   organization_id=project.organization_id,
               )
           )
        
        state = AgentState(
            messages=messages,
            rag_context=(
                rag_result.context
                if rag_result is not None
                else None
            ),
        )

        state = AgentLoop.run(
                 state=state,
                 context=tool_context,
                 provider=config.provider,
                 model=config.model_name,
                 temperature=config.temperature,
        )

        # --------------------------------------------------
        # Build Prompt
        # --------------------------------------------------

        prompt = FinalPromptBuilder.build(
            state,
        )

        # --------------------------------------------------
        # Build Chat Request
        # --------------------------------------------------

        chat_request = ChatRequest(
            messages=prompt,
            model=config.model_name,
            temperature=config.temperature,
        )
        # --------------------------------------------------
        # Select Provider
        # --------------------------------------------------

        provider = ProviderRegistry.get(
            config.provider,
        )

        # --------------------------------------------------
        # Create Agent Run
        # --------------------------------------------------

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

        # --------------------------------------------------
        # Execute LLM
        # --------------------------------------------------

        try:

            response = provider.generate(
                chat_request,
            )

            if rag_result is not None:
                response.sources = [
                    {
                       "id": source.id,
                       "text": source.text,
                       "score": source.score,
                       "metadata": source.metadata,
                    }
                    for source in rag_result.context.sources
                ]

        except Exception as exc:

            self.agent_run_repository.mark_failed(
                run,
                str(exc),
            )

            self.db.commit()

            raise

        # --------------------------------------------------
        # Save Assistant Message
        # --------------------------------------------------

        self.message_repository.create_assistant_message(
            conversation_id=conversation.id,
            content=response.content,
        )

        # --------------------------------------------------
        # Update Metrics
        # --------------------------------------------------

        self.agent_run_repository.update_metrics(
            run,
            latency_ms=response.latency * 1000,
            prompt_tokens=response.prompt_tokens,
            completion_tokens=response.completion_tokens,
            total_tokens=response.total_tokens,
            estimated_cost=0.0,
        )

        self.agent_run_repository.mark_completed(
            run,
        )

        self.db.commit()

        return response
        
    def stream(
        self,
        *,
        conversation_id: int,
        user_message: str,
    ):
        """
        Stream an AI conversation.
        """

        # --------------------------------------------------
        # Load Conversation
        # --------------------------------------------------

        conversation = self.conversation_repository.get_by_id(
            conversation_id,
        )

        if conversation is None:
            raise LookupError(
                "Conversation not found."
            )

        # --------------------------------------------------
        # Save User Message
        # --------------------------------------------------

        self.message_repository.create_user_message(
            conversation_id=conversation.id,
            content=user_message,
        )

        # --------------------------------------------------
        # Load Agent
        # --------------------------------------------------

        agent = self.agent_repository.get_by_id(
            conversation.agent_id,
        )

        if agent is None:
            raise LookupError(
                "Agent not found."
            )

        # --------------------------------------------------
        # Load Published Configuration
        # --------------------------------------------------

        config = self.agent_config_repository.get_published_config(
            agent.id,
        )

        if config is None:
            raise LookupError(
                "Published agent configuration not found."
            )

        # --------------------------------------------------
        # Load History
        # --------------------------------------------------

        messages = self.history_loader.load(
            conversation.id,
        )
        
        # --------------------------------------------------
        # Agent Runtime
        # --------------------------------------------------

        tool_context = ToolContext(
            db=self.db,
            provider=config.provider,
            model=config.model_name,
        )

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

        # --------------------------------------------------
        # Build Prompt
        # --------------------------------------------------

        prompt = FinalPromptBuilder.build(
            state,
        )
    
        # --------------------------------------------------
        # Build Chat Request
        # --------------------------------------------------

        chat_request = ChatRequest(
            messages=prompt,
            model=config.model_name,
            temperature=config.temperature,
        )

        # --------------------------------------------------
        # Select Provider
        # --------------------------------------------------

        provider = ProviderRegistry.get(
            config.provider,
        )

        # --------------------------------------------------
        # Stream Response
        # --------------------------------------------------

        return provider.stream_generate(
            chat_request,
        )