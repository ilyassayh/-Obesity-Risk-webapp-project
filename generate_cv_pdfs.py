#!/usr/bin/env python3
"""
CV PDF Generator
Converts HTML CVs to PDF format using weasyprint
"""

import os
import sys

def generate_pdfs():
    """Generate PDF versions of the CVs"""
    try:
        from weasyprint import HTML
        
        # Define file paths
        html_files = {
            'cv_english.html': 'CV_Ilyas_Sayh_English.pdf',
            'cv_francais.html': 'CV_Ilyas_Sayh_Francais.pdf'
        }
        
        print("🚀 Starting PDF generation...\n")
        
        for html_file, pdf_file in html_files.items():
            if not os.path.exists(html_file):
                print(f"❌ Error: {html_file} not found!")
                continue
            
            print(f"📄 Converting {html_file} to {pdf_file}...")
            
            try:
                HTML(filename=html_file).write_pdf(pdf_file)
                print(f"✅ Successfully created {pdf_file}")
            except Exception as e:
                print(f"❌ Error creating {pdf_file}: {str(e)}")
        
        print("\n✨ PDF generation complete!")
        print("\n📁 Generated files:")
        print("   - CV_Ilyas_Sayh_English.pdf")
        print("   - CV_Ilyas_Sayh_Francais.pdf")
        print("\n💡 You can also open the HTML files directly in your browser:")
        print("   - cv_english.html")
        print("   - cv_francais.html")
        
    except ImportError:
        print("⚠️  weasyprint is not installed.")
        print("\n📝 To generate PDFs, you have two options:")
        print("\n1. Install weasyprint and run this script:")
        print("   pip install weasyprint")
        print("   python generate_cv_pdfs.py")
        print("\n2. Open the HTML files in your browser and use 'Print to PDF':")
        print("   - Open cv_english.html in your browser")
        print("   - Press Ctrl+P (or Cmd+P on Mac)")
        print("   - Select 'Save as PDF' as the destination")
        print("   - Click 'Save'")
        print("   - Repeat for cv_francais.html")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(generate_pdfs())
