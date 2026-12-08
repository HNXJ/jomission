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
from .theory import (
    ActiveProbeCase3Controller,
    analyze_closed_loop_stability,
    analyze_controllability_and_symmetry_breaking,
    analyze_eligibility_credit_assignment,
    critical_loop_delay_s,
    qualify_statistical_design,
)

__all__ = [
    "ActiveProbeCase3Controller",
    "Case2PDController",
    "FixationBoatConfig",
    "FixationBoatEnv",
    "ShuffledCase2Controller",
    "TrialState",
    "ZeroActionController",
    "analytic_passive_restoring_radius",
    "analyze_closed_loop_stability",
    "analyze_controllability_and_symmetry_breaking",
    "analyze_eligibility_credit_assignment",
    "critical_loop_delay_s",
    "dev_starts_2025",
    "encode_observation",
    "evaluate_paired_bootstrap_holm",
    "holm_step_down",
    "paired_bootstrap_contrast",
    "qualify_statistical_design",
    "verify_case1_case3_symmetry_null",
]
