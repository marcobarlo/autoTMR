"""TMR fusion: majority vote (N>=3) and pairwise compare (N==2)."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from math import ceil
from typing import Any, Literal

from autotmr.compare import canonicalize, extract_compare_subset, outputs_equal

FusionStatus = Literal["agreed", "majority", "fault"]
DisagreementPolicy = Literal["fault", "use_primary"]


@dataclass
class ReplicaResult:
    """Result from a single replica invocation."""

    version: str
    output: dict[str, Any] | None
    error: str | None
    exit_code: int


@dataclass
class FusionConfig:
    """Effective fusion settings for a component."""

    disagreement: DisagreementPolicy = "fault"
    timeout_seconds: int = 30
    compare_fields: list[str] | None = None


@dataclass
class FusionResult:
    """Outcome of fusing replica outputs."""

    status: FusionStatus
    output: dict[str, Any] | None
    votes: dict[str, int]
    replicas: list[ReplicaResult]
    disagreement: bool
    policy_applied: str | None = None
    mode: Literal["compare", "vote"] = "vote"
    quorum: int = 0
    winning_hash: str | None = None
    fusion_meta: dict[str, Any] = field(default_factory=dict)


def _hash_canonical(canonical: str) -> str:
    return hashlib.sha256(canonical.encode()).hexdigest()[:16]


def _successful_replicas(replicas: list[ReplicaResult]) -> list[ReplicaResult]:
    return [r for r in replicas if r.output is not None and r.error is None]


def _group_votes(
    replicas: list[ReplicaResult],
    compare_fields: list[str] | None,
) -> tuple[dict[str, int], dict[str, dict[str, Any]], dict[str, list[str]]]:
    """Group successful replicas by canonical output hash."""
    votes: dict[str, int] = {}
    hash_to_output: dict[str, dict[str, Any]] = {}
    hash_to_versions: dict[str, list[str]] = {}

    for replica in _successful_replicas(replicas):
        subset = extract_compare_subset(replica.output or {}, compare_fields)
        canonical = canonicalize(subset)
        key = _hash_canonical(canonical)
        votes[key] = votes.get(key, 0) + 1
        hash_to_output[key] = replica.output or {}
        hash_to_versions.setdefault(key, []).append(replica.version)

    return votes, hash_to_output, hash_to_versions


def _apply_policy(
    replicas: list[ReplicaResult],
    policy: DisagreementPolicy,
    had_disagreement: bool,
) -> tuple[dict[str, Any] | None, str | None, dict[str, Any]]:
    """Apply disagreement policy when fusion cannot reach consensus."""
    meta: dict[str, Any] = {}
    if policy == "use_primary":
        primary = next((r for r in replicas if r.version == "v1"), None)
        if primary and primary.output is not None:
            meta = {"warning": "disagreement", "policy": "use_primary"}
            return primary.output, "use_primary", meta
    return None, "fault" if had_disagreement else None, meta


def fuse_replicas(
    replicas: list[ReplicaResult],
    *,
    diversity_count: int,
    config: FusionConfig | None = None,
) -> FusionResult:
    """Fuse replica outputs via compare (N==2) or vote (N>=3).

    Args:
        replicas: Results from each version invocation.
        diversity_count: Expected replica count from manifest.
        config: Fusion configuration (disagreement policy, compare fields).

    Returns:
        FusionResult with status, fused output, and vote breakdown.
    """
    cfg = config or FusionConfig()
    quorum = ceil(diversity_count / 2)
    mode: Literal["compare", "vote"] = "compare" if diversity_count == 2 else "vote"

    votes, hash_to_output, hash_to_versions = _group_votes(replicas, cfg.compare_fields)
    successful_count = len(_successful_replicas(replicas))

    if successful_count == 0:
        return FusionResult(
            status="fault",
            output=None,
            votes=votes,
            replicas=replicas,
            disagreement=True,
            policy_applied="fault",
            mode=mode,
            quorum=quorum,
        )

    if diversity_count == 2:
        return _fuse_pair(replicas, cfg, votes, hash_to_output, hash_to_versions, quorum, mode)

    return _fuse_majority(
        replicas, cfg, votes, hash_to_output, hash_to_versions, quorum, mode, diversity_count
    )


def _fuse_pair(
    replicas: list[ReplicaResult],
    cfg: FusionConfig,
    votes: dict[str, int],
    hash_to_output: dict[str, dict[str, Any]],
    hash_to_versions: dict[str, list[str]],
    quorum: int,
    mode: Literal["compare", "vote"],
) -> FusionResult:
    successful = _successful_replicas(replicas)
    if len(successful) < 2:
        output, policy, meta = _apply_policy(replicas, cfg.disagreement, had_disagreement=True)
        return FusionResult(
            status="fault",
            output=output,
            votes=votes,
            replicas=replicas,
            disagreement=True,
            policy_applied=policy,
            mode=mode,
            quorum=quorum,
            fusion_meta=meta,
        )

    a, b = successful[0], successful[1]
    subset_a = extract_compare_subset(a.output or {}, cfg.compare_fields)
    subset_b = extract_compare_subset(b.output or {}, cfg.compare_fields)

    if outputs_equal(subset_a, subset_b):
        winning = _hash_canonical(canonicalize(subset_a))
        return FusionResult(
            status="agreed",
            output=a.output,
            votes=votes,
            replicas=replicas,
            disagreement=False,
            mode=mode,
            quorum=quorum,
            winning_hash=winning,
        )

    output, policy, meta = _apply_policy(replicas, cfg.disagreement, had_disagreement=True)
    return FusionResult(
        status="fault",
        output=output,
        votes=votes,
        replicas=replicas,
        disagreement=True,
        policy_applied=policy,
        mode=mode,
        quorum=quorum,
        fusion_meta=meta,
    )


def _fuse_majority(
    replicas: list[ReplicaResult],
    cfg: FusionConfig,
    votes: dict[str, int],
    hash_to_output: dict[str, dict[str, Any]],
    hash_to_versions: dict[str, list[str]],
    quorum: int,
    mode: Literal["compare", "vote"],
    diversity_count: int,
) -> FusionResult:
    if not votes:
        output, policy, meta = _apply_policy(replicas, cfg.disagreement, had_disagreement=True)
        return FusionResult(
            status="fault",
            output=output,
            votes=votes,
            replicas=replicas,
            disagreement=True,
            policy_applied=policy,
            mode=mode,
            quorum=quorum,
            fusion_meta=meta,
        )

    winning_hash = max(votes, key=lambda h: votes[h])
    winning_count = votes[winning_hash]

    if winning_count >= quorum:
        all_agree = len(votes) == 1 and winning_count == len(_successful_replicas(replicas))
        status: FusionStatus = "agreed" if all_agree else "majority"
        return FusionResult(
            status=status,
            output=hash_to_output[winning_hash],
            votes=votes,
            replicas=replicas,
            disagreement=not all_agree and len(votes) > 1,
            mode=mode,
            quorum=quorum,
            winning_hash=winning_hash,
        )

    output, policy, meta = _apply_policy(replicas, cfg.disagreement, had_disagreement=True)
    return FusionResult(
        status="fault",
        output=output,
        votes=votes,
        replicas=replicas,
        disagreement=True,
        policy_applied=policy,
        mode=mode,
        quorum=quorum,
        fusion_meta=meta,
    )


def fusion_success(result: FusionResult) -> bool:
    """Return True when fusion produced a usable consensus output."""
    return result.status in ("agreed", "majority") or (
        result.policy_applied == "use_primary" and result.output is not None
    )
