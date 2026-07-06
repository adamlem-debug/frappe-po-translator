from dataclasses import dataclass


@dataclass
class CostEstimate:
    strings: int
    batches: int
    estimated_input_tokens: int
    estimated_output_tokens: int
    estimated_cost_usd: float


# Conservative editable defaults, USD per 1M tokens.
MODEL_PRICES = {
    "gpt-5.5": {
        "input": 1.25,
        "output": 10.00,
    },
    "gpt-4.1-mini": {
        "input": 0.40,
        "output": 1.60,
    },
}


def estimate_tokens(text: str) -> int:
    # Rough but useful estimate: ~4 characters per token.
    return max(1, len(text) // 4)


def estimate_cost(strings: list[str], model: str, batch_size: int) -> CostEstimate:
    batches = (len(strings) + batch_size - 1) // batch_size

    source_tokens = sum(estimate_tokens(s) for s in strings)

    # Prompt/glossary overhead per batch.
    overhead_tokens = batches * 1200

    estimated_input_tokens = source_tokens + overhead_tokens

    # Czech output usually similar or slightly longer than English.
    estimated_output_tokens = int(source_tokens * 1.25)

    prices = MODEL_PRICES.get(model, MODEL_PRICES["gpt-4.1-mini"])

    input_cost = estimated_input_tokens / 1_000_000 * prices["input"]
    output_cost = estimated_output_tokens / 1_000_000 * prices["output"]

    return CostEstimate(
        strings=len(strings),
        batches=batches,
        estimated_input_tokens=estimated_input_tokens,
        estimated_output_tokens=estimated_output_tokens,
        estimated_cost_usd=input_cost + output_cost,
    )