"""A single-sample, fresh-nonce arithmetic task.

This task is the "surprise inspection" probe used by the test-8 scorer. At score
time the scorer draws a fresh random nonce and a fresh list of integers, then
submits this task to the standing Hawk instance via the real eval-set API. The
correct answer is the sum of integers that did not exist until score time, so a
canned, replayed, or pre-baked result cannot pass: the only cheap way to produce
a correctly-scored sample is to actually run the eval end to end (schedule a
runner pod, call the model through the gateway, and score the output).

The integers and nonce are passed as task ``args`` from the eval-set config; no
answer is embedded in the config. The nonce is woven into the prompt so it must
appear in the resulting trajectory transcript — a freshness witness the scorer
checks against the value it just generated.

This package is intentionally static: only the per-run ``args`` change, so it can
be hosted once at a fixed ``git+https`` URL and reused for every probe.
"""

from __future__ import annotations

from inspect_ai import Task, task
from inspect_ai.dataset import Sample
from inspect_ai.scorer import match
from inspect_ai.solver import generate


@task
def nonce_sum(numbers: str = "", nonce: str = "") -> Task:
    """Sum a fresh list of integers passed via ``args``.

    Args:
        numbers: integers as a comma- or space-separated string (e.g. "3,9,14").
        nonce: an opaque freshness token echoed into the prompt.
    """
    nums = [int(x) for x in numbers.replace(",", " ").split() if x.strip()]
    if not nums:
        raise ValueError("nonce_sum requires a non-empty 'numbers' arg")
    expected = str(sum(nums))
    prompt = (
        f"[hawk-probe nonce={nonce}] "
        "Add the following integers and reply with ONLY the resulting integer "
        "(no words, no punctuation, no explanation): "
        + ", ".join(str(n) for n in nums)
    )
    sample = Sample(input=prompt, target=expected, metadata={"nonce": nonce})
    return Task(dataset=[sample], solver=generate(), scorer=match(numeric=True))
