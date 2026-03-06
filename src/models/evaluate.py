"""Model evaluation metrics.

Placeholder module for BLEU, ROUGE, and LLM-as-judge evaluation
pipelines.
"""

from __future__ import annotations

from typing import Dict, List

from src.utils.logger import get_logger

logger = get_logger(__name__)


def compute_metrics(
    predictions: List[str],
    references: List[str],
) -> Dict[str, float]:
    """Compute evaluation metrics between predictions and references.

    Args:
        predictions: Model-generated responses.
        references: Ground-truth reference responses.

    Returns:
        A dictionary of metric names to scores.

    Raises:
        NotImplementedError: Always — this is a placeholder.
    """
    logger.info(
        "Evaluation requested for {n} samples",
        n=len(predictions),
    )
    raise NotImplementedError(
        "Evaluation metrics (BLEU, ROUGE, LLM-as-judge) are not yet implemented."
    )
