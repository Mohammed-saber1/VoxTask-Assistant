"""Model fine-tuning logic.

Placeholder module for LoRA / full fine-tune workflows.  The actual
training loop would be implemented here once training data is
available.

Usage::

    from src.models.train import fine_tune

    fine_tune(dataset_path="data/processed/train.jsonl")
"""

from __future__ import annotations

from src.utils.logger import get_logger

logger = get_logger(__name__)


def fine_tune(dataset_path: str, **kwargs) -> None:
    """Run a fine-tuning job on the specified dataset.

    Args:
        dataset_path: Path to the training dataset (JSONL format).
        **kwargs: Additional hyperparameters (overrides values from
            ``configs/training_config.yaml``).

    Raises:
        NotImplementedError: Always — this is a placeholder.
    """
    logger.info(
        "Fine-tune requested on {path} with overrides: {kw}",
        path=dataset_path,
        kw=kwargs,
    )
    raise NotImplementedError(
        "Fine-tuning is not yet implemented. "
        "See configs/training_config.yaml for planned hyperparameters."
    )
