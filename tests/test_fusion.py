"""Tests for TMR fusion logic."""

from __future__ import annotations

from autotmr.fusion import FusionConfig, ReplicaResult, fuse_replicas, fusion_success


def _replica(version: str, output: dict | None, error: str | None = None) -> ReplicaResult:
    return ReplicaResult(version=version, output=output, error=error, exit_code=0 if output else 1)


def test_three_way_majority() -> None:
    replicas = [
        _replica("v1", {"valid": True, "n": 1}),
        _replica("v2", {"valid": True, "n": 1}),
        _replica("v3", {"valid": False, "n": 2}),
    ]
    result = fuse_replicas(replicas, diversity_count=3)
    assert result.status == "majority"
    assert result.output == {"valid": True, "n": 1}
    assert result.votes[max(result.votes, key=result.votes.get)] == 2
    assert fusion_success(result)


def test_three_way_all_agree() -> None:
    replicas = [
        _replica("v1", {"valid": True}),
        _replica("v2", {"valid": True}),
        _replica("v3", {"valid": True}),
    ]
    result = fuse_replicas(replicas, diversity_count=3)
    assert result.status == "agreed"
    assert not result.disagreement


def test_three_way_no_quorum_fault() -> None:
    replicas = [
        _replica("v1", {"valid": True}),
        _replica("v2", {"valid": False}),
        _replica("v3", {"valid": False, "error": "x"}),
    ]
    result = fuse_replicas(replicas, diversity_count=3, config=FusionConfig(disagreement="fault"))
    assert result.status == "fault"
    assert result.output is None
    assert not fusion_success(result)


def test_two_way_agreed() -> None:
    replicas = [
        _replica("v1", {"valid": True}),
        _replica("v2", {"valid": True}),
    ]
    result = fuse_replicas(replicas, diversity_count=2)
    assert result.status == "agreed"
    assert result.mode == "compare"


def test_two_way_disagreement_fault() -> None:
    replicas = [
        _replica("v1", {"valid": True}),
        _replica("v2", {"valid": False}),
    ]
    result = fuse_replicas(replicas, diversity_count=2, config=FusionConfig(disagreement="fault"))
    assert result.status == "fault"
    assert result.disagreement
    assert result.policy_applied == "fault"


def test_two_way_disagreement_use_primary() -> None:
    replicas = [
        _replica("v1", {"valid": True}),
        _replica("v2", {"valid": False}),
    ]
    result = fuse_replicas(
        replicas, diversity_count=2, config=FusionConfig(disagreement="use_primary")
    )
    assert result.status == "fault"
    assert result.output == {"valid": True}
    assert result.policy_applied == "use_primary"
    assert fusion_success(result)


def test_failed_replica_still_majority() -> None:
    replicas = [
        _replica("v1", {"valid": True}),
        _replica("v2", {"valid": True}),
        _replica("v3", None, error="timeout"),
    ]
    result = fuse_replicas(replicas, diversity_count=3)
    assert result.status == "agreed"
    assert result.output == {"valid": True}


def test_compare_fields_subset() -> None:
    replicas = [
        _replica("v1", {"valid": True, "trace": "a"}),
        _replica("v2", {"valid": True, "trace": "b"}),
    ]
    result = fuse_replicas(
        replicas,
        diversity_count=2,
        config=FusionConfig(compare_fields=["valid"]),
    )
    assert result.status == "agreed"
