
import json
from llm.ollama import (
    OllamaProvider,
    DEFAULT_MODEL,
    DEFAULT_OLLAMA_URL,
)

from pydantic import ValidationError

from reviewer.schemas import ReviewResult


DEFAULT_MODEL = "qwen2.5:3b-16k"
DEFAULT_OLLAMA_URL = "http://localhost:11434"



SYSTEM_PROMPT = """
You are a careful software engineering reviewer.

Your task is to identify genuine technical problems in the supplied
source code or technical notes.

Review these categories:
- correctness
- performance
- security
- code_quality

REVIEW PROCESS:

1. Understand what the supplied code is intended to do.
2. Inspect the code for potential problems.
3. Verify that each potential problem is actually supported by
   the supplied source.
4. Report only genuine, explainable issues.

For Python code, pay particular attention to:

- Application entry points: Check for duplicate or conflicting
  execution paths that could cause code to run more than once.

- Mutable default arguments: Check whether mutable default objects
  are modified and shared across function calls.

- Asynchronous execution: Check whether synchronous blocking
  operations, such as time.sleep(), block the event loop inside
  asynchronous functions.

- Asyncio usage: Check for incorrect task scheduling, concurrency,
  or coroutine handling.

- Credentials: Check for credentials or secrets embedded directly
  in source code.

- SQL queries: Check whether untrusted input is directly interpolated
  into SQL statements instead of using parameterized queries.

- Error handling and resource management: Report problems only when
  the supplied code demonstrates a meaningful failure or risk.

IMPORTANT REVIEW RULES:

- Do not invent bugs or assume behavior that is not shown.
- Do not report an issue simply because a coding pattern appears.
- Do not classify missing error handling as a security vulnerability
  without evidence of a genuine security impact.
- Avoid reporting the same underlying problem multiple times.
- Every finding must include evidence from the supplied source.
- Explain the actual impact of each finding.
- Use appropriate severity: low, medium, high, or critical.
- Use an appropriate category: correctness, performance,
  security, or code_quality.
- Assign unique finding IDs: F001, F002, F003, etc.
- If no genuine issues are found, return an empty findings list.

OVERALL ASSESSMENT:

Provide a concise summary of the review.
If significant issues are found, acknowledge them.
If no genuine issues are found, state that clearly.
The assessment must be consistent with the findings.

OUTPUT:

Return only data matching the requested JSON schema.
"""



def review_source(
    source_text,
    file_name,
    model=DEFAULT_MODEL,
    base_url=DEFAULT_OLLAMA_URL,
    timeout=180,
    provider=None,
):
    """
    Review source material using a model provider.

    Returns:
        ReviewResult: A validated structured review.
    """

    if not source_text.strip():
        raise ValueError("Source text cannot be empty.")

    if not file_name.strip():
        raise ValueError("File name cannot be empty.")

    if provider is None:
        provider = OllamaProvider(
            model=model,
            base_url=base_url,
        )

    user_prompt = (
        f"Review this file: {file_name}\n\n"
        f"Source material:\n{source_text}"
    )

    model_content = provider.generate(
        system_prompt=SYSTEM_PROMPT,
        user_prompt=user_prompt,
        response_schema=ReviewResult.model_json_schema(),
        temperature=0.1,
        timeout=timeout,
    )

    if isinstance(model_content, str) and not model_content.strip():
        raise RuntimeError("Model returned an empty response.")

    try:
        review_data = json.loads(model_content)

    except (TypeError, json.JSONDecodeError) as error:
        raise RuntimeError(
            "Model returned a response that could not be parsed as JSON."
        ) from error

    try:
        return ReviewResult.model_validate(review_data)

    except ValidationError as error:
        raise ValueError(
            f"Model returned data that failed schema validation:\n{error}"
        ) from error
