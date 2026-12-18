from api.database import engine, Base
from api import models
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from fastapi.middleware.cors import CORSMiddleware
from reviewer.llm_reviewer import review_source
from reviewer.schemas import ReviewResult
from api.schemas import (
    ReviewHistory,
    ReviewComparison,
    FindingComparison,
)
from fastapi import Depends
from sqlalchemy.orm import Session

from api.database import get_db

from api.source_storage import save_source, load_source

app = FastAPI(
    title="Developer Assistant API",
    description="AI-powered code review service",
    version="1.0.0",
)
Base.metadata.create_all(bind=engine)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ReviewRequest(BaseModel):
    file_name: str = Field(min_length=1)
    source_text: str = Field(min_length=1)


@app.get("/health")
def health_check():
    return {"status": "healthy"}



@app.post("/review", response_model=ReviewResult)
def create_review(
    request: ReviewRequest,
    db: Session = Depends(get_db),
):
    try:
        # Generate the AI review
        review = review_source(
            source_text=request.source_text,
            file_name=request.file_name,
        )

        # Create the parent review record
        db_review = models.Review(
            file_name=review.file,
            overall_assessment=review.overall_assessment,
        )

        # Create database records for each finding
        for finding in review.findings:
            db_finding = models.Finding(
                finding_id=finding.id,
                category=finding.category,
                severity=finding.severity,
                claim=finding.claim,
                explanation=finding.explanation,
                evidence=finding.evidence,
            )

            db_review.findings.append(db_finding)

        # Add the review and its findings to the database session
        db.add(db_review)

        # Generate the review ID without committing the transaction
        db.flush()

        # Save the original source code as a separate file
        source_path = save_source(
            review_id=db_review.id,
            source_text=request.source_text,
        )

        # Store the source file path in the review record
        db_review.source_file_path = source_path

        # Commit the review, findings, and source path together
        db.commit()

        return review

    except ValueError as error:
        db.rollback()
        raise HTTPException(
            status_code=422,
            detail=str(error),
        ) from error

    except RuntimeError as error:
        db.rollback()
        raise HTTPException(
            status_code=502,
            detail=str(error),
        ) from error


@app.get("/reviews", response_model=list[ReviewHistory])
def get_reviews(db: Session = Depends(get_db)):
    reviews = (
        db.query(models.Review)
        .order_by(models.Review.created_at.desc())
        .all()
    )

    return reviews

@app.get(
    "/reviews/{newer_review_id}/compare/{older_review_id}",
    response_model=ReviewComparison,
)
def compare_reviews(
    newer_review_id: int,
    older_review_id: int,
    db: Session = Depends(get_db),
):
    # Retrieve both reviews
    newer_review = (
        db.query(models.Review)
        .filter(models.Review.id == newer_review_id)
        .first()
    )

    older_review = (
        db.query(models.Review)
        .filter(models.Review.id == older_review_id)
        .first()
    )

    # Validate that both reviews exist
    if newer_review is None or older_review is None:
        raise HTTPException(
            status_code=404,
            detail="One or both reviews were not found",
        )

    # Index findings by their finding IDs
    newer_findings = {
        finding.finding_id: finding
        for finding in newer_review.findings
    }

    older_findings = {
        finding.finding_id: finding
        for finding in older_review.findings
    }

    comparison_findings = []

    # Identify resolved and unchanged findings
    for finding_id, older_finding in older_findings.items():
        if finding_id not in newer_findings:
            status = "resolved"
            finding = older_finding
        else:
            status = "unchanged"
            finding = newer_findings[finding_id]

        comparison_findings.append(
            FindingComparison(
                finding_id=finding_id,
                status=status,
                category=finding.category,
                severity=finding.severity,
                claim=finding.claim,
                explanation=finding.explanation,
                evidence=finding.evidence,
            )
        )

    # Identify newly introduced findings
    for finding_id, newer_finding in newer_findings.items():
        if finding_id not in older_findings:
            comparison_findings.append(
                FindingComparison(
                    finding_id=finding_id,
                    status="new",
                    category=newer_finding.category,
                    severity=newer_finding.severity,
                    claim=newer_finding.claim,
                    explanation=newer_finding.explanation,
                    evidence=newer_finding.evidence,
                )
            )

    # Calculate comparison totals
    resolved_count = sum(
        finding.status == "resolved"
        for finding in comparison_findings
    )

    new_count = sum(
        finding.status == "new"
        for finding in comparison_findings
    )

    unchanged_count = sum(
        finding.status == "unchanged"
        for finding in comparison_findings
    )

    return ReviewComparison(
        older_review_id=older_review_id,
        newer_review_id=newer_review_id,
        resolved_count=resolved_count,
        new_count=new_count,
        unchanged_count=unchanged_count,
        findings=comparison_findings,
    )

@app.get("/reviews/{review_id}/source")
def get_review_source(
    review_id: int,
    db: Session = Depends(get_db),
):
    # Find the requested review in the database
    db_review = (
        db.query(models.Review)
        .filter(models.Review.id == review_id)
        .first()
    )

    # Handle an invalid review ID
    if db_review is None:
        raise HTTPException(
            status_code=404,
            detail="Review not found",
        )

    # Handle older reviews without stored source files
    if not db_review.source_file_path:
        raise HTTPException(
            status_code=404,
            detail="Source code is not available for this review",
        )

    # Read the original source code
    try:
        source_text = load_source(db_review.source_file_path)

    except FileNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Stored source file was not found",
        )

    # Return the source code and review details
    return {
        "review_id": db_review.id,
        "file_name": db_review.file_name,
        "source_text": source_text,
    }
