"""Training pipeline orchestration.

Placeholder module that would wire together data loading,
preprocessing, feature engineering, model training, and evaluation
into a single reproducible pipeline.
"""

from __future__ import annotations

from src.utils.logger import get_logger

logger = get_logger(__name__)


def run_training_pipeline(config_path: str = "configs/training_config.yaml") -> None:
    """Execute the full training pipeline.

    Args:
        config_path: Path to the training configuration YAML.

    Raises:
        NotImplementedError: Always — this is a placeholder.
    """
    logger.info("Training pipeline invoked with config: {cfg}", cfg=config_path)
    raise NotImplementedError(
        "Training pipeline is not yet implemented. "
        "Configure parameters in configs/training_config.yaml."
    )
