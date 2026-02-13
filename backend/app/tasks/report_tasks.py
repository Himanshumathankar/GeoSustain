"""
Background Tasks for Report Generation
"""

import asyncio
from datetime import datetime
from typing import Dict, Any, List
import logging
import os
from io import BytesIO

from app.tasks.celery_app import celery_app
from app.core.database import AsyncSessionLocal
from app.core.config import settings
from app.models.report import Report

logger = logging.getLogger(__name__)


def run_async(coro):
    """Helper to run async code in sync context."""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()


async def update_report_status(report_id: int, data: Dict[str, Any], status: str):
    """Update report status in database."""
    async with AsyncSessionLocal() as session:
        from sqlalchemy import select
        
        result = await session.execute(
            select(Report).where(Report.id == report_id)
        )
        report = result.scalar_one_or_none()
        
        if report:
            report.status = status
            
            if status == "completed":
                report.file_path = data.get("file_path")
                report.file_name = data.get("file_name")
                report.file_size = data.get("file_size")
                report.completed_at = datetime.utcnow()
            elif status == "failed":
                report.error_message = data.get("error_message")
            
            await session.commit()


async def gather_report_data(report_id: int) -> Dict[str, Any]:
    """Gather all data needed for report generation."""
    async with AsyncSessionLocal() as session:
        from sqlalchemy import select
        from sqlalchemy.orm import selectinload
        
        result = await session.execute(
            select(Report).where(Report.id == report_id)
        )
        report = result.scalar_one_or_none()
        
        if not report:
            return None
        
        report_data = {
            "title": report.title,
            "description": report.description,
            "report_type": report.report_type,
            "start_date": report.start_date,
            "end_date": report.end_date,
            "aoi_ids": report.aoi_ids,
            "sections": []
        }
        
        # Gather AOI data
        from app.models.aoi import AOI
        from app.models.analysis import NDVIResult, NDWIResult, DeforestationResult, LULCResult
        from app.models.ai_prediction import AIPrediction
        from app.models.alert import AlertLog
        import json
        
        aoi_data = []
        for aoi_id in (report.aoi_ids or []):
            aoi_result = await session.execute(
                select(AOI).where(AOI.id == aoi_id)
            )
            aoi = aoi_result.scalar_one_or_none()
            
            if aoi:
                aoi_info = {
                    "id": aoi.id,
                    "name": aoi.name,
                    "area_sqkm": aoi.area_sqkm,
                    "geojson": json.loads(aoi.geojson) if aoi.geojson else None
                }
                
                # NDVI data
                if report.include_ndvi:
                    ndvi_result = await session.execute(
                        select(NDVIResult)
                        .where(NDVIResult.aoi_id == aoi_id, NDVIResult.status == "completed")
                        .order_by(NDVIResult.created_at.desc())
                        .limit(5)
                    )
                    ndvi_results = ndvi_result.scalars().all()
                    aoi_info["ndvi"] = [{
                        "date": str(r.end_date),
                        "mean": r.mean_ndvi,
                        "min": r.min_ndvi,
                        "max": r.max_ndvi
                    } for r in ndvi_results]
                
                # NDWI data
                if report.include_ndwi:
                    ndwi_result = await session.execute(
                        select(NDWIResult)
                        .where(NDWIResult.aoi_id == aoi_id, NDWIResult.status == "completed")
                        .order_by(NDWIResult.created_at.desc())
                        .limit(5)
                    )
                    ndwi_results = ndwi_result.scalars().all()
                    aoi_info["ndwi"] = [{
                        "date": str(r.end_date),
                        "mean": r.mean_ndwi,
                        "water_area": r.water_area_sqkm
                    } for r in ndwi_results]
                
                # Deforestation data
                if report.include_deforestation:
                    def_result = await session.execute(
                        select(DeforestationResult)
                        .where(DeforestationResult.aoi_id == aoi_id, DeforestationResult.status == "completed")
                        .order_by(DeforestationResult.created_at.desc())
                        .limit(5)
                    )
                    def_results = def_result.scalars().all()
                    aoi_info["deforestation"] = [{
                        "baseline_date": str(r.baseline_date),
                        "analysis_date": str(r.analysis_date),
                        "deforested_area": r.deforested_area_sqkm,
                        "net_change": r.net_change_sqkm
                    } for r in def_results]
                
                # AI predictions
                if report.include_ai_predictions:
                    pred_result = await session.execute(
                        select(AIPrediction)
                        .where(AIPrediction.aoi_id == aoi_id, AIPrediction.status == "completed")
                        .order_by(AIPrediction.created_at.desc())
                        .limit(10)
                    )
                    pred_results = pred_result.scalars().all()
                    aoi_info["predictions"] = [{
                        "type": r.prediction_type,
                        "date": r.created_at.isoformat(),
                        "risk_score": r.drought_risk_score or r.deforestation_risk_score or r.crop_stress_score,
                        "confidence": r.confidence_score
                    } for r in pred_results]
                
                aoi_data.append(aoi_info)
        
        report_data["aoi_data"] = aoi_data
        return report_data


def generate_pdf_report(report_data: Dict[str, Any], output_path: str) -> int:
    """
    Generate PDF report from data.
    
    Returns file size in bytes.
    """
    try:
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import letter, A4
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import inch
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
        from reportlab.graphics.shapes import Drawing
        from reportlab.graphics.charts.linecharts import HorizontalLineChart
        from reportlab.graphics.charts.barcharts import VerticalBarChart
        
        doc = SimpleDocTemplate(output_path, pagesize=A4)
        styles = getSampleStyleSheet()
        story = []
        
        # Title
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            textColor=colors.HexColor('#1a365d')
        )
        story.append(Paragraph(report_data.get('title', 'GeoSustain Report'), title_style))
        
        # Description
        if report_data.get('description'):
            story.append(Paragraph(report_data['description'], styles['Normal']))
            story.append(Spacer(1, 12))
        
        # Report info
        info_text = f"""
        <b>Report Type:</b> {report_data.get('report_type', 'Analysis')}<br/>
        <b>Generated:</b> {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}<br/>
        """
        if report_data.get('start_date'):
            info_text += f"<b>Period:</b> {report_data['start_date']} to {report_data.get('end_date', 'Present')}<br/>"
        
        story.append(Paragraph(info_text, styles['Normal']))
        story.append(Spacer(1, 20))
        
        # AOI Sections
        for aoi in report_data.get('aoi_data', []):
            # AOI Header
            story.append(Paragraph(f"Area of Interest: {aoi.get('name', 'Unknown')}", styles['Heading2']))
            story.append(Paragraph(f"Area: {aoi.get('area_sqkm', 0):.2f} km²", styles['Normal']))
            story.append(Spacer(1, 12))
            
            # NDVI Data
            if aoi.get('ndvi'):
                story.append(Paragraph("NDVI Analysis", styles['Heading3']))
                ndvi_data = [['Date', 'Mean NDVI', 'Min', 'Max']]
                for ndvi in aoi['ndvi']:
                    ndvi_data.append([
                        ndvi.get('date', ''),
                        f"{ndvi.get('mean', 0):.3f}",
                        f"{ndvi.get('min', 0):.3f}",
                        f"{ndvi.get('max', 0):.3f}"
                    ])
                
                table = Table(ndvi_data, colWidths=[1.5*inch, 1.2*inch, 1*inch, 1*inch])
                table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2d5016')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 10),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#f0f9e8')),
                    ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#2d5016'))
                ]))
                story.append(table)
                story.append(Spacer(1, 12))
            
            # NDWI Data
            if aoi.get('ndwi'):
                story.append(Paragraph("Water Body Analysis (NDWI)", styles['Heading3']))
                ndwi_data = [['Date', 'Mean NDWI', 'Water Area (km²)']]
                for ndwi in aoi['ndwi']:
                    ndwi_data.append([
                        ndwi.get('date', ''),
                        f"{ndwi.get('mean', 0):.3f}",
                        f"{ndwi.get('water_area', 0):.2f}"
                    ])
                
                table = Table(ndwi_data, colWidths=[1.5*inch, 1.5*inch, 1.5*inch])
                table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1e4d8c')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#e8f4fc')),
                    ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#1e4d8c'))
                ]))
                story.append(table)
                story.append(Spacer(1, 12))
            
            # Deforestation Data
            if aoi.get('deforestation'):
                story.append(Paragraph("Deforestation Analysis", styles['Heading3']))
                def_data = [['Period', 'Deforested Area (km²)', 'Net Change (km²)']]
                for d in aoi['deforestation']:
                    def_data.append([
                        f"{d.get('baseline_date', '')} to {d.get('analysis_date', '')}",
                        f"{d.get('deforested_area', 0):.3f}",
                        f"{d.get('net_change', 0):.3f}"
                    ])
                
                table = Table(def_data, colWidths=[2.5*inch, 1.5*inch, 1.5*inch])
                table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#8b4513')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#fdf5e6')),
                    ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#8b4513'))
                ]))
                story.append(table)
                story.append(Spacer(1, 12))
            
            # AI Predictions
            if aoi.get('predictions'):
                story.append(Paragraph("AI Predictions", styles['Heading3']))
                pred_data = [['Type', 'Date', 'Risk Score', 'Confidence']]
                for p in aoi['predictions']:
                    pred_data.append([
                        p.get('type', '').replace('_', ' ').title(),
                        p.get('date', '')[:10],
                        f"{p.get('risk_score', 0):.1f}",
                        f"{(p.get('confidence', 0) * 100):.1f}%"
                    ])
                
                table = Table(pred_data, colWidths=[1.5*inch, 1.2*inch, 1*inch, 1*inch])
                table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#6b21a8')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#f3e8ff')),
                    ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#6b21a8'))
                ]))
                story.append(table)
                story.append(Spacer(1, 20))
        
        # Footer
        story.append(Spacer(1, 30))
        footer_style = ParagraphStyle(
            'Footer',
            parent=styles['Normal'],
            fontSize=8,
            textColor=colors.grey
        )
        story.append(Paragraph(
            "Generated by GeoSustain - AI Powered Natural Resource Management System",
            footer_style
        ))
        
        # Build PDF
        doc.build(story)
        
        return os.path.getsize(output_path)
        
    except ImportError:
        # Fallback if reportlab not available
        logger.warning("ReportLab not available, generating simple text report")
        
        with open(output_path, 'w') as f:
            f.write(f"GeoSustain Report: {report_data.get('title', 'Report')}\n")
            f.write("=" * 50 + "\n\n")
            f.write(f"Generated: {datetime.utcnow().isoformat()}\n")
            f.write(f"Type: {report_data.get('report_type', 'Analysis')}\n\n")
            
            for aoi in report_data.get('aoi_data', []):
                f.write(f"\nAOI: {aoi.get('name', 'Unknown')}\n")
                f.write("-" * 30 + "\n")
                f.write(f"Area: {aoi.get('area_sqkm', 0):.2f} km²\n")
                
                if aoi.get('ndvi'):
                    f.write("\nNDVI Results:\n")
                    for ndvi in aoi['ndvi']:
                        f.write(f"  {ndvi.get('date')}: Mean={ndvi.get('mean', 0):.3f}\n")
                
                if aoi.get('predictions'):
                    f.write("\nAI Predictions:\n")
                    for p in aoi['predictions']:
                        f.write(f"  {p.get('type')}: Score={p.get('risk_score', 0):.1f}\n")
        
        return os.path.getsize(output_path)


def process_report_generation(report_id: int):
    """Process report generation task."""
    logger.info(f"Starting report generation for {report_id}")
    
    try:
        run_async(update_report_status(report_id, {}, "generating"))
        
        # Gather data
        report_data = run_async(gather_report_data(report_id))
        
        if not report_data:
            raise ValueError("Report not found")
        
        # Generate filename
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        filename = f"geosustain_report_{report_id}_{timestamp}.pdf"
        filepath = os.path.join(settings.REPORTS_STORAGE_PATH, filename)
        
        # Ensure directory exists
        os.makedirs(settings.REPORTS_STORAGE_PATH, exist_ok=True)
        
        # Generate PDF
        file_size = generate_pdf_report(report_data, filepath)
        
        # Update status
        run_async(update_report_status(report_id, {
            "file_path": filepath,
            "file_name": filename,
            "file_size": file_size
        }, "completed"))
        
        logger.info(f"Report generation completed for {report_id}")
        return {"filepath": filepath, "filename": filename, "size": file_size}
        
    except Exception as e:
        logger.error(f"Report generation failed for {report_id}: {str(e)}")
        run_async(update_report_status(report_id, {"error_message": str(e)}, "failed"))
        raise


@celery_app.task(bind=True, max_retries=2)
def celery_generate_report(self, report_id: int):
    """Celery task for report generation."""
    try:
        return process_report_generation(report_id)
    except Exception as exc:
        self.retry(exc=exc, countdown=120)
