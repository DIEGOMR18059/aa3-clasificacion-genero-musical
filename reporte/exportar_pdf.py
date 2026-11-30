"""Update the table of contents with Word and export the report to PDF (Windows + Word).

Usage: python reporte/exportar_pdf.py <file.docx> [<output.pdf>]
"""
import os
import sys

import win32com.client as win32

src = os.path.abspath(sys.argv[1])
pdf = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.splitext(src)[0] + ".pdf"

word = win32.DispatchEx("Word.Application")
word.Visible = False
word.DisplayAlerts = 0
try:
    doc = word.Documents.Open(src, ReadOnly=False, AddToRecentFiles=False)
    for toc in doc.TablesOfContents:
        toc.Update()
    doc.Fields.Update()
    for toc in doc.TablesOfContents:  # page numbers can shift after the first update
        toc.Update()
    doc.Save()
    doc.ExportAsFixedFormat(pdf, 17)  # 17 = wdExportFormatPDF
    pages = doc.ComputeStatistics(2)  # 2 = wdStatisticPages
    doc.Close(False)
    print("pages", pages, "->", pdf)
finally:
    word.Quit()
