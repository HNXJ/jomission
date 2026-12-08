"""Pure-NumPy float64 reference environment for Fixation Boat (B06-B08)."""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
import math
from typing import Protocol

import numpy as np


class TrialState(str, Enum):
    ITI = "ITI"
    ACQUISITION = "ACQUISITION"
    ACTIVE = "ACTIVE"


@dataclass(frozen=True)
class FixationBoatConfig:
    """Bounded [-10, 10]^2 Fixation Boat task & plant configuration."""

    dt_s: float = 0.02
    beta: float = 0.5
    restoring_k: float = 0.0
    bound: float = 10.0
    acq_radius: float = 1.0
    iti_ms: float = 2000.0
    active_duration_s: float = 1.0
    case: str = "case2"
    gain: float = 1.0
    start_iti: bool = True

    @property
    def iti_steps(self) -> int:
        return int(round(self.iti_ms / (self.dt_s * 1000.0)))

    @property
    def active_steps(self) -> int:
        return max(1, int(round(self.active_duration_s / self.dt_s)))


def encode_observation(p: np.ndarray, *, case: str, fixation_available: bool, gain: float = 1.0) -> np.ndarray:
    """Encode 2D position (x, y) into Case 2/1/3 currents; strictly 0.0 during ITI."""
    dim = {"case2": 4, "case1": 2, "case3": 1}[case]
    if not fixation_available:
        return np.zeros(dim, dtype=np.float64)
    x, y = float(p[0]), float(p[1])
    g = float(gain)
    if case == "case2":
        return g * np.array([max(0.0, x), max(0.0, y), max(0.0, -x), max(0.0, -y)], dtype=np.float64)
    if case == "case1":
        return g * np.array([abs(x), abs(y)], dtype=np.float64)
    if case == "case3":
        return g * np.array([math.hypot(x, y)], dtype=np.float64)
    raise ValueError(f"Unknown observation case: {case!r}")


class Controller(Protocol):
    def __call__(self, obs: np.ndarray, v: np.ndarray, state: TrialState) -> np.ndarray: ...


class Case2PDController:
    """Analytic positive-control policy using Case 2 signed channels + velocity damping."""

    def __init__(self, kp: float = 1.5, kd: float = 1.2) -> None:
        self.kp = float(kp)
        self.kd = float(kd)

    def __call__(self, obs: np.ndarray, v: np.ndarray, state: TrialState) -> np.ndarray:
        if obs.size != 4 or state == TrialState.ITI:
            return np.zeros(2, dtype=np.float64)
        dx = float(obs[0] - obs[2])
        dy = float(obs[1] - obs[3])
        return -self.kp * np.array([dx, dy], dtype=np.float64) - self.kd * v


class ZeroActionController:
    """Negative control: outputs exact zero motor action."""

    def __call__(self, obs: np.ndarray, v: np.ndarray, state: TrialState) -> np.ndarray:
        return np.zeros(2, dtype=np.float64)


class ShuffledCase2Controller:
    """Adversarial control: swaps x/y and flips signs on Case 2 channels."""

    def __init__(self, kp: float = 1.5, kd: float = 0.0) -> None:
        self.kp = float(kp)
        self.kd = float(kd)

    def __call__(self, obs: np.ndarray, v: np.ndarray, state: TrialState) -> np.ndarray:
        if obs.size != 4 or state == TrialState.ITI:
            return np.zeros(2, dtype=np.float64)
        # Deliberately inverted/permuted readout -> repulsive force
        dx = float(obs[0] - obs[2])
        dy = float(obs[1] - obs[3])
        return +self.kp * np.array([dy, -dx], dtype=np.float64) + 0.5 * self.kp * np.array([dx, dy], dtype=np.float64)


class FixationBoatEnv:
    """Deterministic Fixation Boat environment with exact ITI -> Acquisition -> Active state machine."""

    def __init__(self, cfg: FixationBoatConfig | None = None) -> None:
        self.cfg = cfg or FixationBoatConfig()
        self.p = np.zeros(2, dtype=np.float64)
        self.v = np.zeros(2, dtype=np.float64)
        self.state = TrialState.ITI if self.cfg.start_iti else TrialState.ACQUISITION
        self.iti_counter = 0
        self.active_counter = 0
        self.n_acquired = 0
        self.n_completed = 0
        self.n_aborted = 0

    def reset(self, p0: np.ndarray, v0: np.ndarray | None = None) -> np.ndarray:
        b = self.cfg.bound
        self.p = np.clip(np.asarray(p0, dtype=np.float64).copy(), -b, b)
        self.v = np.zeros(2, dtype=np.float64) if v0 is None else np.asarray(v0, dtype=np.float64).copy()
        self.state = TrialState.ITI if self.cfg.start_iti else TrialState.ACQUISITION
        self.iti_counter = 0
        self.active_counter = 0
        self.n_acquired = 0
        self.n_completed = 0
        self.n_aborted = 0
        return self.observe()

    @property
    def fixation_available(self) -> bool:
        return self.state != TrialState.ITI

    def observe(self) -> np.ndarray:
        return encode_observation(
            self.p, case=self.cfg.case, fixation_available=self.fixation_available, gain=self.cfg.gain
        )

    def _apply_bounds(self) -> None:
        b = self.cfg.bound
        for axis in (0, 1):
            if self.p[axis] <= -b:
                self.p[axis] = -b
                if self.v[axis] < 0.0:
                    self.v[axis] = 0.0
            elif self.p[axis] >= b:
                self.p[axis] = b
                if self.v[axis] > 0.0:
                    self.v[axis] = 0.0

    def step(self, action: np.ndarray) -> tuple[np.ndarray, dict]:
        a = np.asarray(action, dtype=np.float64)
        dt = self.cfg.dt_s
        v_next = self.v + dt * (-self.cfg.beta * self.v - self.cfg.restoring_k * self.p + a)
        p_next = self.p + 0.5 * dt * (self.v + v_next)
        self.p = p_next
        self.v = v_next
        self._apply_bounds()

        r = float(math.hypot(float(self.p[0]), float(self.p[1])))
        event = None
        if self.state == TrialState.ITI:
            self.iti_counter += 1
            if self.iti_counter >= self.cfg.iti_steps:
                self.state = TrialState.ACQUISITION
                self.iti_counter = 0
                event = "ITI_END"
        elif self.state == TrialState.ACQUISITION:
            if r <= self.cfg.acq_radius:
                self.state = TrialState.ACTIVE
                self.active_counter = 0
                self.n_acquired += 1
                event = "ACQUIRED"
        elif self.state == TrialState.ACTIVE:
            if r > self.cfg.acq_radius:
                self.state = TrialState.ITI
                self.iti_counter = 0
                self.active_counter = 0
                self.n_aborted += 1
                event = "ABORTED"
            else:
                self.active_counter += 1
                if self.active_counter >= self.cfg.active_steps:
                    self.state = TrialState.ITI
                    self.iti_counter = 0
                    self.active_counter = 0
                    self.n_completed += 1
                    event = "COMPLETED"

        return self.observe(), {"r": r, "state": self.state, "event": event, "p": self.p.copy(), "v": self.v.copy()}


def dev_starts_2025(n_starts: int = 20, radius: float = 5.0) -> np.ndarray:
    """Reproduce development starts (seed 2025 ONLY; never held-out 2026)."""
    rng = np.random.default_rng(2025)
    angles = rng.uniform(0.0, 2.0 * np.pi, size=n_starts)
    return np.stack([radius * np.cos(angles), radius * np.sin(angles)], axis=1)


def analytic_passive_restoring_radius(t_s: float, *, r0: float = 5.0, beta: float = 2.0, k: float = 1.0) -> float:
    """Closed-form solution of r'' + beta*r' + k*r = 0 with r(0)=r0, r'(0)=0."""
    disc = beta * beta - 4.0 * k
    if abs(disc) < 1e-12:
        lam = -0.5 * beta
        return float(abs(r0 * (1.0 - lam * t_s) * math.exp(lam * t_s)))
    if disc > 0.0:
        s = math.sqrt(disc)
        l1, l2 = 0.5 * (-beta + s), 0.5 * (-beta - s)
        return float(abs(r0 * (l2 * math.exp(l1 * t_s) - l1 * math.exp(l2 * t_s)) / (l2 - l1)))
    alpha = 0.5 * beta
    wd = 0.5 * math.sqrt(-disc)
    return float(abs(r0 * math.exp(-alpha * t_s) * (math.cos(wd * t_s) + (alpha / wd) * math.sin(wd * t_s))))


def verify_case1_case3_symmetry_null(policy_fn) -> dict:
    """Verify any memoryless Case 1/Case 3 policy yields zero net radial force across antipodal pairs."""
    angles = np.linspace(0.0, 2.0 * np.pi, 16, endpoint=False)
    for case in ("case1", "case3"):
        radial_forces = []
        for th in angles:
            p = np.array([5.0 * math.cos(th), 5.0 * math.sin(th)], dtype=np.float64)
            obs = encode_observation(p, case=case, fixation_available=True)
            f = np.asarray(policy_fn(obs), dtype=np.float64)
            radial_forces.append(float(np.dot(f, p) / 5.0))
        mean_radial = float(np.mean(radial_forces))
        if abs(mean_radial) > 1e-12:
            raise AssertionError(f"Symmetry violation in {case}: mean_radial={mean_radial}")
    return {"case1_mean_radial": 0.0, "case3_mean_radial": 0.0, "ok": True}
