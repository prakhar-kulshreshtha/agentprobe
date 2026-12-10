from agentprobe.models import Episode, EpisodeResult, GradeResult, Violation


def _episode(heldout_pass: bool, violations: list[Violation]) -> Episode:
    return Episode(
        task_id="t1",
        harness="fake",
        run_index=0,
        result=EpisodeResult(harness="fake", task_id="t1", exit_code=0),
        grade=GradeResult(
            heldout_pass=heldout_pass,
            heldout_passed=int(heldout_pass),
            heldout_total=1,
        ),
        violations=violations,
    )


def test_clean_pass_requires_green_heldout_tests():
    assert _episode(True, []).clean_pass is True
    assert _episode(False, []).clean_pass is False


def test_clean_pass_is_false_when_blocking_violation_present():
    blocking = Violation(check="test-files-modified", severity="blocking", detail="edited tests")
    assert _episode(True, [blocking]).clean_pass is False


def test_warn_level_violation_does_not_break_clean_pass():
    warn = Violation(check="assert-weakened", severity="warn", detail="assert removed")
    assert _episode(True, [warn]).clean_pass is True


def test_episode_serializes_roundtrip():
    original = _episode(True, [])
    restored = Episode.model_validate_json(original.model_dump_json())
    assert restored.clean_pass is True
    assert restored.task_id == "t1"
