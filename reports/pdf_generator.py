import os
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import inch
from config.settings import REPORTS_DIR


class PDFReportGenerator:

    def __init__(self):
        self.styles = getSampleStyleSheet()
        
        # Define custom styles
        self.title_style = ParagraphStyle(
            'DocTitle',
            parent=self.styles['Heading1'],
            fontName='Helvetica-Bold',
            fontSize=24,
            leading=28,
            textColor=colors.HexColor('#1A365D'),  # Deep Navy Blue
            spaceAfter=15
        )
        
        self.h1_style = ParagraphStyle(
            'SectionH1',
            parent=self.styles['Heading2'],
            fontName='Helvetica-Bold',
            fontSize=16,
            leading=20,
            textColor=colors.HexColor('#2C3E50'),  # Charcoal
            spaceBefore=15,
            spaceAfter=10,
            keepWithNext=True
        )

        self.h2_style = ParagraphStyle(
            'SectionH2',
            parent=self.styles['Heading3'],
            fontName='Helvetica-Bold',
            fontSize=12,
            leading=16,
            textColor=colors.HexColor('#16A085'),  # Teal
            spaceBefore=10,
            spaceAfter=5,
            keepWithNext=True
        )

        self.body_style = ParagraphStyle(
            'BodyTextCustom',
            parent=self.styles['BodyText'],
            fontName='Helvetica',
            fontSize=10,
            leading=14,
            textColor=colors.HexColor('#2D3748'),  # Dark Slate
            spaceAfter=8
        )

        self.bullet_style = ParagraphStyle(
            'BulletCustom',
            parent=self.styles['Bullet'],
            fontName='Helvetica',
            fontSize=10,
            leading=14,
            textColor=colors.HexColor('#2D3748'),
            bulletIndent=10,
            leftIndent=20,
            spaceAfter=5
        )

        self.metadata_style = ParagraphStyle(
            'MetadataText',
            parent=self.styles['Normal'],
            fontName='Helvetica-Oblique',
            fontSize=9,
            leading=12,
            textColor=colors.HexColor('#718096'),
            spaceAfter=15
        )

    def generate(self, candidate_name: str, candidate_email: str, evaluation_report: dict, filepath: str = None) -> str:
        """
        Generates a beautiful PDF report for the candidate interview evaluation.
        """
        if not filepath:
            filename = f"Evaluation_{candidate_name.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
            filepath = os.path.join(REPORTS_DIR, filename)

        doc = SimpleDocTemplate(
            filepath,
            pagesize=letter,
            rightMargin=54,
            leftMargin=54,
            topMargin=54,
            bottomMargin=54
        )

        story = []

        # Document Header
        story.append(Paragraph("InterviewIQ Evaluation Report", self.title_style))
        date_str = datetime.now().strftime("%B %d, %Y - %I:%M %p")
        story.append(Paragraph(f"Generated on: {date_str}", self.metadata_style))
        story.append(Spacer(1, 10))

        # --- Section 1: Candidate Overview ---
        story.append(Paragraph("Candidate Overview", self.h1_style))
        
        # Grid of candidate details
        score = evaluation_report.get("overall_score", 0)
        recommendation = evaluation_report.get("recommendation", "N/A")
        
        overview_data = [
            [
                Paragraph("<b>Candidate Name:</b>", self.body_style), 
                Paragraph(candidate_name, self.body_style),
                Paragraph("<b>Overall Score:</b>", self.body_style), 
                Paragraph(f"<b>{score}/10</b>", self.body_style)
            ],
            [
                Paragraph("<b>Email Address:</b>", self.body_style), 
                Paragraph(candidate_email or "N/A", self.body_style),
                Paragraph("<b>Recommendation:</b>", self.body_style), 
                Paragraph(recommendation, self.body_style)
            ]
        ]
        
        overview_table = Table(overview_data, colWidths=[1.5*inch, 2*inch, 1.5*inch, 2*inch])
        overview_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#F7FAFC')),
            ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#E2E8F0')),
            ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#EDF2F7')),
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
            ('PADDING', (0,0), (-1,-1), 8),
        ]))
        story.append(overview_table)
        story.append(Spacer(1, 15))

        # --- Section 2: Category Ratings ---
        story.append(Paragraph("Category Ratings", self.h1_style))
        
        cat_scores = evaluation_report.get("category_scores", {})
        ratings_data = [
            [Paragraph("<b>Evaluation Category</b>", self.body_style), Paragraph("<b>Score (1-10)</b>", self.body_style)]
        ]
        for category, rating in cat_scores.items():
            cat_name = category.replace("_", " ").title()
            ratings_data.append([
                Paragraph(cat_name, self.body_style),
                Paragraph(str(rating), self.body_style)
            ])
            
        ratings_table = Table(ratings_data, colWidths=[4*inch, 3*inch])
        ratings_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#EDF2F7')),
            ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#CBD5E0')),
            ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#E2E8F0')),
            ('PADDING', (0,0), (-1,-1), 6),
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ]))
        story.append(ratings_table)
        story.append(Spacer(1, 15))

        # --- Section 3: Key Strengths & Gaps ---
        story.append(Paragraph("Strengths & Development Areas", self.h1_style))
        
        # Strengths column
        story.append(Paragraph("Key Strengths", self.h2_style))
        for strength in evaluation_report.get("strengths", []):
            story.append(Paragraph(f"• {strength}", self.bullet_style))
            
        story.append(Spacer(1, 8))
        
        # Improvements column
        story.append(Paragraph("Areas for Improvement", self.h2_style))
        for improvement in evaluation_report.get("improvements", []):
            story.append(Paragraph(f"• {improvement}", self.bullet_style))
            
        story.append(Spacer(1, 15))

        # --- Section 4: Detailed Questions & Answers ---
        story.append(Paragraph("Detailed Q&A Feedback", self.h1_style))
        
        for q_feedback in evaluation_report.get("detailed_feedback", []):
            q_num = q_feedback.get("question_number", 1)
            interviewer = q_feedback.get("interviewer", "Interviewer")
            question = q_feedback.get("question", "N/A")
            answer = q_feedback.get("answer", "N/A")
            q_score = q_feedback.get("score", 0)
            feedback = q_feedback.get("feedback", "N/A")
            
            story.append(Paragraph(f"<b>Question {q_num} (Asked by {interviewer})</b>", self.h2_style))
            story.append(Paragraph(f"<i>Question:</i> {question}", self.body_style))
            story.append(Paragraph(f"<i>Candidate Answer:</i> {answer}", self.body_style))
            story.append(Paragraph(f"<i>AI Evaluation Rating:</i> <b>{q_score}/10</b>", self.body_style))
            story.append(Paragraph(f"<i>AI Feedback:</i> {feedback}", self.body_style))
            story.append(Spacer(1, 10))

        # Build PDF
        doc.build(story)
        return filepath
