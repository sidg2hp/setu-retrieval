from setu.splits import split_family, validate_splits


def test_split_is_stable_and_all_variants_stay_with_family():
    assert split_family("refund-time") == split_family("refund-time")
    values = {split_family(f"f{i}") for i in range(100)}
    assert values == {"train", "dev", "test"}


def test_cross_split_group_leakage_is_rejected():
    import pytest

    with pytest.raises(ValueError, match="leakage"):
        validate_splits([("same-template", "train"), ("same-template", "test")])
