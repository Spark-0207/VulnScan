#!/usr/bin/env python3
"""
Simple PDF Generator for VulnScan Documentation
Converts markdown documentation to PDF format using a simpler approach
"""

import os
import markdown
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.lib import colors
from datetime import datetime
import re

def clean_text_for_pdf(text):
    """Clean text for PDF generation"""
    # Remove markdown syntax
    text = re.sub(r'\*\*(.*?)\*\*', r'\1', text)  # Bold
    text = re.sub(r'\*(.*?)\*', r'\1', text)      # Italic
    text = re.sub(r'`(.*?)`', r'\1', text)        # Inline code
    text = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', text)  # Links
    text = re.sub(r'^#+\s*', '', text)            # Headers
    text = re.sub(r'^[-*]\s*', '• ', text)        # Lists
    
    # Clean up special characters
    text = text.replace('&', 'and')
    text = text.replace('<', '(')
    text = text.replace('>', ')')
    text = text.replace('#', '')
    
    return text.strip()

def markdown_to_pdf_simple(markdown_file, output_file):
    """Convert markdown to PDF with simple formatting"""
    print(f"📄 Converting {os.path.basename(markdown_file)} to PDF...")
    
    # Read markdown content
    try:
        with open(markdown_file, 'r', encoding='utf-8') as f:
            content = f.read()
    except FileNotFoundError:
        print(f"❌ File not found: {markdown_file}")
        return False
    
    # Create PDF document
    doc = SimpleDocTemplate(
        output_file,
        pagesize=A4,
        rightMargin=72,
        leftMargin=72,
        topMargin=72,
        bottomMargin=72
    )
    
    # Get styles
    styles = getSampleStyleSheet()
    story = []
    
    # Add title page
    story.append(Paragraph("VulnScan Project Documentation", styles['Title']))
    story.append(Spacer(1, 0.5*inch))
    
    project_info = f"""
    Project: VulnScan - Web Vulnerability Scanner
    Version: 1.0.0
    Developer: ladHarsh
    Repository: vulnscan-app
    Branch: wapiti
    Generated: {datetime.now().strftime("%B %d, %Y at %I:%M %p")}
    
    This document contains comprehensive technical documentation for the VulnScan 
    web vulnerability scanner application, including implementation details, 
    architecture overview, and deployment instructions.
    """
    
    story.append(Paragraph(project_info, styles['Normal']))
    story.append(PageBreak())
    
    # Process content line by line
    lines = content.split('\n')
    current_section = ""
    
    for line in lines:
        line = line.strip()
        
        if not line:
            if current_section:
                story.append(Spacer(1, 0.1*inch))
            continue
            
        # Main headers (# )
        if line.startswith('# '):
            title = clean_text_for_pdf(line[2:])
            if title and title not in ['Table of Contents', 'TOC']:
                story.append(PageBreak())
                story.append(Paragraph(title, styles['Heading1']))
                story.append(Spacer(1, 0.2*inch))
                current_section = title
        
        # Sub headers (## )
        elif line.startswith('## '):
            title = clean_text_for_pdf(line[3:])
            if title:
                story.append(Spacer(1, 0.1*inch))
                story.append(Paragraph(title, styles['Heading2']))
                story.append(Spacer(1, 0.1*inch))
        
        # Sub-sub headers (### )
        elif line.startswith('### '):
            title = clean_text_for_pdf(line[4:])
            if title:
                story.append(Paragraph(title, styles['Heading3']))
                story.append(Spacer(1, 0.05*inch))
        
        # Skip code blocks for now (too complex for simple PDF)
        elif line.startswith('```'):
            continue
            
        # Lists
        elif line.startswith('- ') or line.startswith('* '):
            item = clean_text_for_pdf(line[2:])
            if item:
                story.append(Paragraph(f"• {item}", styles['Normal']))
        
        # Numbered lists
        elif re.match(r'^\d+\.', line):
            item = clean_text_for_pdf(re.sub(r'^\d+\.\s*', '', line))
            if item:
                story.append(Paragraph(item, styles['Normal']))
        
        # Regular paragraphs
        elif line and not line.startswith('#') and not line.startswith('---'):
            text = clean_text_for_pdf(line)
            if text and len(text) > 3:  # Skip very short lines
                story.append(Paragraph(text, styles['Normal']))
                story.append(Spacer(1, 0.05*inch))
    
    # Build PDF
    try:
        doc.build(story)
        print(f"✅ Successfully generated: {os.path.basename(output_file)}")
        return True
    except Exception as e:
        print(f"❌ Error generating PDF: {str(e)}")
        return False

def main():
    """Main function"""
    print("🚀 VulnScan PDF Generator")
    print("=" * 40)
    
    base_path = os.path.dirname(os.path.abspath(__file__))
    
    # Files to convert
    files_to_convert = [
        {
            'input': 'VulnScan_Project_Report.md',
            'output': 'VulnScan_Project_Report.pdf'
        },
        {
            'input': 'VulnScan_Technical_Documentation.md', 
            'output': 'VulnScan_Technical_Documentation.pdf'
        }
    ]
    
    successful_conversions = 0
    
    for file_info in files_to_convert:
        input_path = os.path.join(base_path, file_info['input'])
        output_path = os.path.join(base_path, file_info['output'])
        
        if os.path.exists(input_path):
            if markdown_to_pdf_simple(input_path, output_path):
                successful_conversions += 1
                
                # Get file size
                if os.path.exists(output_path):
                    size_mb = os.path.getsize(output_path) / (1024 * 1024)
                    print(f"   📊 File size: {size_mb:.1f} MB")
        else:
            print(f"⚠️  Input file not found: {file_info['input']}")
    
    print("=" * 40)
    print(f"🎉 Conversion complete! {successful_conversions}/{len(files_to_convert)} files converted")
    
    # List all PDF files in directory
    pdf_files = [f for f in os.listdir(base_path) if f.endswith('.pdf')]
    if pdf_files:
        print(f"\n📁 PDF files in directory:")
        for pdf_file in sorted(pdf_files):
            pdf_path = os.path.join(base_path, pdf_file)
            size_mb = os.path.getsize(pdf_path) / (1024 * 1024)
            print(f"   • {pdf_file} ({size_mb:.1f} MB)")

if __name__ == "__main__":
    main()