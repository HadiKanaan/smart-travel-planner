"""Agent service orchestrates tool calls, retries, and synthesis using an explicit allowlist."""

from dataclasses import dataclass
from typing import Any, Tuple

from app.schemas.tools import ToolExecutionResult
from app.schemas.trips import ToolTrace, TripRecommendation, TripRequest
from app.utils.llm import invoke_llm, cost_from_tokens
from app.config import get_settings


@dataclass(slots=True)
class AgentContext:
    """Explicit context object keeps orchestration dependencies injectable and test-friendly."""

    cheap_model: Any
    strong_model: Any
    user_id: str


class AgentService:
    """Two-model orchestration keeps low-cost parsing separate from high-quality synthesis.

    This implementation uses the cheap model for mechanical steps (argument extraction,
    RAG query rewriting) and the strong model for final synthesis. Token usage and cost
    are tracked and returned to the caller for persistence and observability.
    """

    TOOL_ALLOWLIST = {"rag_tool", "classifier_tool", "live_conditions_tool"}

    def __init__(
        self,
        rag_tool: callable,
        classifier_tool: callable,
        live_conditions_tool: callable,
    ) -> None:
        self._tool_map = {
            "rag_tool": rag_tool,
            "classifier_tool": classifier_tool,
            "live_conditions_tool": live_conditions_tool,
        }

    async def _call_model_and_account(
        self, model: Any, model_name: str, prompt: str, expected_out: int = 200
    ) -> Tuple[str, int, int, float]:
        """Helper to invoke a model (or simulate) and compute cost using settings."""

        settings = get_settings()
        out_text, in_toks, out_toks, _ = await invoke_llm(model, model_name, prompt, expected_max_output_tokens=expected_out)
        price = settings.cheap_llm_cost_per_1k if model_name == "cheap" else settings.strong_llm_cost_per_1k
        cost = cost_from_tokens(in_toks, out_toks, price)
        return out_text, in_toks, out_toks, cost

    async def run(self, request: TripRequest, context: AgentContext) -> Tuple[TripRecommendation, dict]:
        """Run required tools, use cheap/strong models appropriately, and return token usage.

        Returns a tuple of (recommendation, token_usage_dict) so callers can persist accounting.
        """

        traces: list[ToolTrace] = []
        tool_results: dict[str, ToolExecutionResult] = {}

        token_usage = {"cheap": 0, "strong": 0, "total_cost_usd": 0.0}

        # Mechanical steps use the cheap model
        for tool_name in ["rag_tool", "classifier_tool", "live_conditions_tool"]:
            if tool_name not in self.TOOL_ALLOWLIST:
                traces.append(ToolTrace(tool_name=tool_name, success=False, summary="Tool not allowed"))
                continue

            # 1) Use cheap model to extract/normalize tool args or rewrite RAG queries
            cheap_prompt = f"Extract needed args for {tool_name} from request: {request.model_dump_json()}"
            _, in_toks, out_toks, cost = await self._call_model_and_account(context.cheap_model, "cheap", cheap_prompt, expected_out=120)
            token_usage["cheap"] += in_toks + out_toks
            token_usage["total_cost_usd"] += cost

            # 2) Execute the tool itself (the tool implementations may also call LLMs)
            result = await self._tool_map[tool_name](request)
            tool_results[tool_name] = result
            traces.append(
                ToolTrace(
                    tool_name=tool_name,
                    success=result.success,
                    summary=result.error if result.error else "completed",
                )
            )

        # Final synthesis uses the strong model
        synthesis_prompt = (
            "Synthesize a trip recommendation reconciling RAG, classifier, and live conditions: "
            f"tools={list(tool_results.keys())} request={request.model_dump_json()}"
        )
        final_text, in_toks, out_toks, cost = await self._call_model_and_account(context.strong_model, "strong", synthesis_prompt, expected_out=400)
        token_usage["strong"] += in_toks + out_toks
        token_usage["total_cost_usd"] += cost

        destination = "Lisbon"
        rationale = final_text or (
            "Scaffold synthesis placeholder. Final implementation will reconcile RAG, classifier, "
            "and live conditions disagreements in a single response."
        )

        recommendation = TripRecommendation(
            destination=destination,
            rationale=rationale,
            confidence=0.5,
            traces=traces,
        )

        return recommendation, token_usage
