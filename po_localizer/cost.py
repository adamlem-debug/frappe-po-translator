from dataclasses import dataclass


@dataclass(frozen=True)
class CostEstimate:
    strings: int
    batches: int
    estimated_input_tokens: int
    estimated_output_tokens: int
    input_price_per_million: float
    output_price_per_million: float
    estimated_input_cost_usd: float
    estimated_output_cost_usd: float
    estimated_cost_usd: float

    @property
    def estimated_cost_per_batch_usd(self) -> float:
        if self.batches == 0:
            return 0.0

        return self.estimated_cost_usd / self.batches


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
    # Rough but useful estimate: approximately 4 characters per token.
    return max(1, len(text) // 4)


def estimate_cost(
    strings: list[str],
    model: str,
    batch_size: int,
) -> CostEstimate:
    if batch_size <= 0:
        raise ValueError("batch_size must be greater than zero")

    batches = (len(strings) + batch_size - 1) // batch_size
    source_tokens = sum(estimate_tokens(string) for string in strings)

    # Prompt and glossary overhead per API request.
    overhead_tokens = batches * 1200
    estimated_input_tokens = source_tokens + overhead_tokens

    # Czech output is usually similar to or slightly longer than English.
    estimated_output_tokens = int(source_tokens * 1.25)

    prices = MODEL_PRICES.get(
        model,
        MODEL_PRICES["gpt-4.1-mini"],
    )

    input_price = prices["input"]
    output_price = prices["output"]

    input_cost = (
        estimated_input_tokens
        / 1_000_000
        * input_price
    )
    output_cost = (
        estimated_output_tokens
        / 1_000_000
        * output_price
    )

    return CostEstimate(
        strings=len(strings),
        batches=batches,
        estimated_input_tokens=estimated_input_tokens,
        estimated_output_tokens=estimated_output_tokens,
        input_price_per_million=input_price,
        output_price_per_million=output_price,
        estimated_input_cost_usd=input_cost,
        estimated_output_cost_usd=output_cost,
        estimated_cost_usd=input_cost + output_cost,
    )