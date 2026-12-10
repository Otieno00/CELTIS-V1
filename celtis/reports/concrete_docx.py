"""Word export for concrete cube reports. Pure function of data -> file."""
from datetime import datetime
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

_SECTION_ROWS = {0, 1, 4, 5, 6, 7, 8, 13, 20} 
_VALUE_SPAN_ROWS = {14, 15, 17} 


def export_concrete_cube_report(path, header, samples):
    header = header or {}
    samples = list(samples or [])
    n = len(samples)
    cols = max(n + 1, 2)  

    def g(s, k, default=""):
        return s.get(k, default) if s else default

    def row(label, values=None):
        if values is None:
            values = [""] * n
        values = (list(values) + [""] * (cols - 1))[:cols - 1]
        return [label] + values

    first = samples[0] if samples else {}

    rows = [ row(f"TEST RESULTS FOR CUBES {header.get('test_for', '')}"),
        row("Concrete Cube Making"),
        row("Design Concrete Class*", [g(s, "design_class") for s in samples]),
        row("Date Casted",            [g(s, "date_cast")    for s in samples]),
        row("Material Source"),
        row(f"Cement; {header.get('cement','')}"),
        row(f"SAND: {header.get('sand','')}"),
        row(f"Aggregates: {header.get('aggregates','')}"),
        row("TEST REQUIREMENTS/RESULTS"),
        row("Sample No.",              [g(s, "sample_no")   for s in samples]),
        row("Date tested",             [g(s, "date_tested") for s in samples]),
        row("Slump (mm)",              [g(s, "slump")       for s in samples]),
        row("Age at crushing Test (Days)", [g(s, "age_days") for s in samples]),
        row("Sample Dimensions"),
        row("Nominal (mm)",            [first.get("nominal_mm", "")]),
        row("Measured (mm)",           [first.get("measured_mm", "")]),
        row("Saturated Density (Kg/m³)", [g(s, "density", g(s, "sat_density", "")) for s in samples]),
        row("Loaded Area (mm²)",       [first.get("loaded_area", "")]),
        row("Maximum Load (KN)",       [g(s, "max_load")    for s in samples]),
        row("Compressive Strength (N/mm²)", [g(s, "comp_str") for s in samples]),
        row("Comments"),
    ]

    doc = Document()
    
    p_region = doc.add_paragraph()
    p_region.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run_region = p_region.add_run(header.get('region', 'PROJECT REGION'))
    run_region.bold = True
    run_region.font.size = Pt(20)
    run_region.font.color.rgb = RGBColor(0, 153, 51)
    
    p_proj = doc.add_paragraph()
    p_proj.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run_proj = p_proj.add_run(header.get('project_title', 'PROJECT TITLE AND CONTRACT NO.'))
    run_proj.bold = True
    run_proj.font.size = Pt(16)
    run_proj.font.color.rgb = RGBColor(0, 153, 51)
    
    report_date = header.get('report_date')
    if not report_date:
        report_date = datetime.now().strftime("%d/%m/%Y")

    p_date = doc.add_paragraph() 
    p_date.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run_date = p_date.add_run(f"Date: {report_date}")
    run_date.font.size = Pt(10)
    
    doc.add_paragraph()
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run_title = title.add_run("LABORATORY TEST REPORT")
    run_title.bold = True
    run_title.font.size = Pt(14)

    sub = doc.add_paragraph()
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run_sub = sub.add_run(header.get("test_for") or "TEST RESULTS")
    run_sub.bold = True
    run_sub.font.size = Pt(12)
    doc.add_paragraph()

    t = doc.add_table(rows=len(rows), cols=cols)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER

    for cell in t.columns[0].cells:
        cell.width = Inches(2.2)

    for i, r in enumerate(rows):
        for j, val in enumerate(r):
            c = t.cell(i, j)
            c.text = "" if val is None else str(val)
            c.paragraphs[0].alignment = (
                WD_ALIGN_PARAGRAPH.LEFT if j == 0
                else WD_ALIGN_PARAGRAPH.CENTER)

    if cols > 1:
        for i in _SECTION_ROWS:
            if i >= len(rows): continue
            a, b = t.cell(i, 0), t.cell(i, cols - 1)
            if a._tc is not b._tc:
                text = a.text
                merged_cell = a.merge(b)
                merged_cell.text = text
                merged_cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.LEFT
                
        for i in _VALUE_SPAN_ROWS:
            if i >= len(rows): continue
            a, b = t.cell(i, 1), t.cell(i, cols - 1)
            if a._tc is not b._tc:
                text = a.text
                merged_cell = a.merge(b)
                merged_cell.text = text
                merged_cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER

    for i in range(len(rows)):
        for j in range(cols):
            cell = t.cell(i, j)
            for p in cell.paragraphs:
                for run in p.runs:
                    run.font.size = Pt(9)
                    run.font.name = 'Times New Roman'
                    if j == 0 or i in _SECTION_ROWS:
                        run.bold = True
    doc.add_paragraph()
    p_names = doc.add_paragraph()
    p_names.paragraph_format.tab_stops.add_tab_stop(Inches(3.8)) 
    p_names.add_run(header.get("technologist") or "Project Material Technologist")
    p_names.add_run("\t")
    p_names.add_run(header.get("engineer") or "Resident Engineer")
    #doc.add_paragraph() 
    p_dots = doc.add_paragraph()
    p_dots.paragraph_format.tab_stops.add_tab_stop(Inches(3.8))
    p_dots.add_run("...............................................")
    p_dots.add_run("\t")
    p_dots.add_run("...............................................")
    
    # Line 3: Dates
    p_dates = doc.add_paragraph()
    p_dates.paragraph_format.tab_stops.add_tab_stop(Inches(3.8))
    p_dates.add_run("Date ....................................")
    p_dates.add_run("\t")
    p_dates.add_run("Date ....................................")

    doc.save(path)