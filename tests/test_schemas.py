from reviewer.schemas import ReviewResult

review = ReviewResult(
    file="notes/asyncio.md",
    overall_assessment="Needs improvement",
    findings=[
        {
            "id": "F001",
            "category": "correctness",
            "severity": "high",
            "claim": "Duplicate asyncio.run() calls",
            "explanation": "The main function is invoked twice.",
            "evidence": "Two separate main guards invoke asyncio.run(main())."
        }
    ]
)

print(review.model_dump_json(indent=2))