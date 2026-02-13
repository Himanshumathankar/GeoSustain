"""
Reports Endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query, BackgroundTasks
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import Optional
from datetime import datetime, timedelta
import os

from app.core.database import get_db
from app.core.security import get_current_user
from app.core.config import settings
from app.models.user import User
from app.models.aoi import AOI
from app.models.report import Report
from app.schemas.report import (
    ReportCreate, ReportUpdate, ReportResponse,
    ReportListResponse, ReportDownloadResponse
)
from app.tasks.report_tasks import generate_report_task

router = APIRouter()


@router.post("/generate", response_model=ReportResponse, status_code=status.HTTP_202_ACCEPTED)
async def generate_report(
    report_data: ReportCreate,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Generate a comprehensive PDF report.
    
    Includes:
    - Maps with analysis overlays
    - Analytics graphs and charts
    - Statistics and tables
    - AI predictions summary
    - Alert history
    """
    # Verify all AOIs exist and belong to user
    for aoi_id in report_data.aoi_ids:
        result = await db.execute(
            select(AOI).where(AOI.id == aoi_id, AOI.user_id == current_user.id)
        )
        if not result.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"AOI with id {aoi_id} not found"
            )
    
    # Create report record
    report = Report(
        user_id=current_user.id,
        title=report_data.title,
        description=report_data.description,
        report_type=report_data.report_type,
        aoi_ids=report_data.aoi_ids,
        start_date=report_data.start_date,
        end_date=report_data.end_date,
        include_ndvi=report_data.include_ndvi,
        include_ndwi=report_data.include_ndwi,
        include_deforestation=report_data.include_deforestation,
        include_lulc=report_data.include_lulc,
        include_ai_predictions=report_data.include_ai_predictions,
        include_alerts=report_data.include_alerts,
        status="pending",
        expires_at=datetime.utcnow() + timedelta(days=7)  # Reports expire after 7 days
    )
    
    db.add(report)
    await db.flush()
    await db.refresh(report)
    
    # Queue background task
    task_id = f"report_{report.id}_{datetime.utcnow().timestamp()}"
    report.task_id = task_id
    await db.flush()
    
    # Start background processing
    background_tasks.add_task(
        generate_report_task,
        report.id,
        current_user.id
    )
    
    return ReportResponse.model_validate(report)


@router.get("", response_model=ReportListResponse)
async def list_reports(
    status_filter: Optional[str] = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    List all reports for the current user.
    """
    query = select(Report).where(Report.user_id == current_user.id)
    
    if status_filter:
        query = query.where(Report.status == status_filter)
    
    # Count total
    count_query = select(func.count()).select_from(query.subquery())
    count_result = await db.execute(count_query)
    total = count_result.scalar()
    
    # Get paginated results
    offset = (page - 1) * page_size
    query = query.order_by(Report.created_at.desc()).offset(offset).limit(page_size)
    
    result = await db.execute(query)
    reports = result.scalars().all()
    
    return ReportListResponse(
        items=[ReportResponse.model_validate(r) for r in reports],
        total=total,
        page=page,
        page_size=page_size
    )


@router.get("/{report_id}", response_model=ReportResponse)
async def get_report(
    report_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get a specific report by ID.
    """
    result = await db.execute(
        select(Report).where(Report.id == report_id, Report.user_id == current_user.id)
    )
    report = result.scalar_one_or_none()
    
    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report not found"
        )
    
    return ReportResponse.model_validate(report)


@router.get("/{report_id}/download")
async def download_report(
    report_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Download a generated report PDF.
    """
    result = await db.execute(
        select(Report).where(Report.id == report_id, Report.user_id == current_user.id)
    )
    report = result.scalar_one_or_none()
    
    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report not found"
        )
    
    if report.status != "completed":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Report is not ready. Status: {report.status}"
        )
    
    if not report.file_path or not os.path.exists(report.file_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report file not found"
        )
    
    # Check expiration
    if report.expires_at and report.expires_at < datetime.utcnow():
        raise HTTPException(
            status_code=status.HTTP_410_GONE,
            detail="Report has expired"
        )
    
    # Update download stats
    report.download_count += 1
    report.last_downloaded_at = datetime.utcnow()
    await db.flush()
    
    return FileResponse(
        path=report.file_path,
        filename=report.file_name or f"report_{report_id}.pdf",
        media_type="application/pdf"
    )


@router.delete("/{report_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_report(
    report_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Delete a report.
    """
    result = await db.execute(
        select(Report).where(Report.id == report_id, Report.user_id == current_user.id)
    )
    report = result.scalar_one_or_none()
    
    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report not found"
        )
    
    # Delete file if exists
    if report.file_path and os.path.exists(report.file_path):
        os.remove(report.file_path)
    
    await db.delete(report)
    await db.flush()
    
    return None
