"""Feature selection — relevance filtering and semantic search.

Placeholder module for future implementation of semantic search over
conversation history, document retrieval, and relevance scoring.
"""

from __future__ import annotations

from typing import Any, Dict, List

from src.utils.logger import get_logger

logger = get_logger(__name__)


def filter_relevant_tools(
    query: str,
    available_tools: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """Return only the tools relevant to the user *query*.

    Currently returns **all** tools.  A future implementation could use
    embeddings or keyword matching to prune irrelevant tools and reduce
    the prompt size sent to the LLM.

    Args:
        query: The user's natural-language query.
        available_tools: Full list of tool definitions.

    Returns:
        A (possibly filtered) list of tool definitions.
    """
    # TODO: implement semantic similarity filtering
    return available_tools
