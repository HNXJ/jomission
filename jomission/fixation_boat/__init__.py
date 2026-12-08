"""Zero-simulation mathematical and software foundation for Fixation / Plasticity Boat."""
from .env import (
    Case2PDController,
    FixationBoatConfig,
    FixationBoatEnv,
    ShuffledCase2Controller,
    TrialState,
    ZeroActionController,
    analytic_passive_restoring_radius,
    dev_starts_2025,
    encode_observation,
    verify_case1_case3_symmetry_null,
)
from .stats import (
    evaluate_paired_bootstrap_holm,
    holm_step_down,
    paired_bootstrap_contrast,
)

__all__ = [
    "Case2PDController",
    "FixationBoatConfig",
    "FixationBoatEnv",
    "ShuffledCase2Controller",
    "TrialState",
    "ZeroActionController",
    "analytic_passive_restoring_radius",
    "dev_starts_2025",
    "encode_observation",
    "evaluate_paired_bootstrap_holm",
    "holm_step_down",
    "paired_bootstrap_contrast",
    "verify_case1_case3_symmetry_null",
]
