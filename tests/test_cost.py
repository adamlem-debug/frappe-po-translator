from math import isclose

import pytest

from po_localizer.cost import estimate_cost, estimate_tokens


def test_estimate_tokens_has_minimum_one():
    assert estimate_tokens("") == 1
    assert estimate_tokens("12345678") == 2


def test_cost_breakdown_is_consistent():
    estimate = estimate_cost(["Hello", "World"], "gpt-5.5", 50)
    assert estimate.strings == 2
    assert estimate.batches == 1
    assert estimate.input_price_per_million == 1.25
    assert estimate.output_price_per_million == 10.0
    assert isclose(
        estimate.estimated_cost_usd,
        estimate.estimated_input_cost_usd + estimate.estimated_output_cost_usd,
    )
    assert isclose(estimate.estimated_cost_per_batch_usd, estimate.estimated_cost_usd)


def test_cost_rejects_invalid_batch_size():
    with pytest.raises(ValueError, match="batch_size"):
        estimate_cost(["Hello"], "gpt-5.5", 0)
