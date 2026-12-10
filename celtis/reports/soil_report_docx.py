"""DOCX export for the soil lab report matching the KERRA format."""
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_ORIENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

def set_paragraph_border(paragraph, edge='bottom', sz=6, color='000000'):
    pPr = paragraph._p.get_or_add_pPr()
    pBdr = OxmlElement('w:pBdr')
    pPr.append(pBdr)
    bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'), 'single')
    bottom.set(qn('w:sz'), str(sz))
    bottom.set(qn('w:space'), '1')
    bottom.set(qn('w:color'), color)
    pBdr.append(bottom)

def set_table_fixed(table):
    """Forces Word to respect the column widths instead of auto-shrinking."""
    tblPr = table._tbl.tblPr
    layout = OxmlElement('w:tblLayout')
    layout.set(qn('w:type'), 'fixed')
    tblPr.append(layout)

def export_soil_report_docx(path, header, rows):
    doc = Document()
    section = doc.sections[-1]
    section.orientation = WD_ORIENT.PORTRAIT
    new_width, new_height = section.page_width, section.page_height
    section.page_width = new_width
    section.page_height = new_height
    section.left_margin = Cm(1.0)
    section.right_margin = Cm(1.0)
    section.top_margin = Cm(1.0)
    section.bottom_margin = Cm(1.0)
    t1_text = header.get("rpt_region", "PROJECT REGION.").upper() or "PROJECT REGION."
    title1 = doc.add_paragraph(t1_text)
    title1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if title1.runs:
        title1.runs[0].bold = True
        title1.runs[0].font.size = Pt(12)

    t2_text = header.get("rpt_project", "TYPE OF UPGRADE ").upper()
    title2 = doc.add_paragraph(t2_text)
    title2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if title2.runs:
        title2.runs[0].bold = True
        title2.runs[0].font.size = Pt(11)

    t3_text = header.get("rpt_contract", "CONTRACT NO. ....").upper()
    title3 = doc.add_paragraph(t3_text)
    title3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if title3.runs:
        title3.runs[0].bold = True
        title3.runs[0].font.size = Pt(10)

    # 3. REF NO & DATE
    p_ref_date = doc.add_paragraph()
    p_ref_date.paragraph_format.tab_stops.add_tab_stop(Cm(19.0), WD_TAB_ALIGNMENT.RIGHT)
    p_ref_date.add_run("Ref No........................................................").font.size = Pt(9)
    p_ref_date.add_run("\t")
    p_ref_date.add_run(f"Date: {header.get('rpt_date', '')}").font.size = Pt(9)
    set_paragraph_border(p_ref_date, edge='bottom', sz=6)

    lab_title = doc.add_paragraph("Laboratory Test Report")
    lab_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if lab_title.runs:
        lab_title.runs[0].underline = True
        lab_title.runs[0].font.size = Pt(11)
    set_paragraph_border(lab_title, edge='bottom', sz=6)

    # 4. INFO BLOCK
    info_data = [
        ("1.", "Customer's Address:", header.get("rpt_client", "")),
        ("2.", "Sample Description:", header.get("rpt_sample_desc", "")),
        ("3.", "Sampled by:", header.get("rpt_tech", "")),
        ("4.", "Date of Sampled:", header.get("rpt_date_sampled", "")),
        ("5.", "Additional Information:", header.get("rpt_location", "")),
    ]
    for num, label, val in info_data:
        p_info = doc.add_paragraph()
        p_info.paragraph_format.tab_stops.add_tab_stop(Cm(0.8))
        p_info.paragraph_format.tab_stops.add_tab_stop(Cm(5.0))
        
        r1 = p_info.add_run(num); r1.bold = True; r1.font.size = Pt(9)
        p_info.add_run("\t")
        r2 = p_info.add_run(label); r2.bold = True; r2.font.size = Pt(9)
        p_info.add_run("\t")
        r3 = p_info.add_run(val.upper() if val else ""); r3.bold = True; r3.font.size = Pt(9)

    doc.add_paragraph()

    # 5. SUB-HEADERS
    sub1_text = header.get("rpt_sub1", "MATERIAL SOURCE.").upper() or "MATERIAL SOURCE."
    sub1 = doc.add_paragraph(sub1_text)
    sub1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if sub1.runs:
        sub1.runs[0].bold = True
        sub1.runs[0].font.size = Pt(10)
    
    sub2_text = header.get("rpt_sub2", "").strip()
    if sub2_text:
        sub2 = doc.add_paragraph(sub2_text.upper())
        sub2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        if sub2.runs:
            sub2.runs[0].font.size = Pt(9)
            sub2.runs[0].bold = True
    else:
        doc.add_paragraph()

    # 6. MAIN DATA TABLE
    num_cols = 17
    table_rows = []
    for r in rows:
        vals = [ r.get("ref", ""), header.get("rpt_depth", "1.5"), 
            r.get("p20", ""), r.get("p10", ""), r.get("p5", ""), r.get("p2", ""), r.get("p0425", ""), r.get("p0075", ""),
            r.get("ll", ""), r.get("pl", ""), r.get("pi", ""), r.get("ls", ""), r.get("pm", ""),
            r.get("mdd", ""), r.get("omc", ""), r.get("cbr", ""), r.get("swell", "") ]
        table_rows.append(vals)
        if r.get("comp"):
            comp_row = [""] * num_cols
            comp_row[0] = "SOIL COMPOSITION"
            comp_row[2] = r["comp"]
            table_rows.append(comp_row)

    table = doc.add_table(rows=5 + len(table_rows), cols=num_cols)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    table.allow_autofit = False
    set_table_fixed(table)
    widths = [2.8, 0.8, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.1, 1.1, 1.0, 0.8]
    for row in table.rows:
        for i, w in enumerate(widths):
            row.cells[i].width = Cm(w)
    for i, w in enumerate(widths):
        table.columns[i].width = Cm(w)

    r0, r1, r2, r3, r4 = table.rows[0], table.rows[1], table.rows[2], table.rows[3], table.rows[4]

    r0.cells[0].merge(r0.cells[1]).text = "TEST RESULTS"
    t_title = header.get("rpt_table_title", "MATERIAL SOURCE").upper() or "MATERIAL SOURCE"
    r0.cells[2].merge(r0.cells[16]).text = t_title
    r1.cells[0].merge(table.rows[4].cells[0]).text = "CHAINAGE"
    r1.cells[1].merge(table.rows[4].cells[1]).text = "DEPTH\n(M)"
    r1.cells[2].merge(r1.cells[7]).text = "Grading"
    r1.cells[8].merge(r1.cells[12]).text = "Atterberg\nLimits"
    r1.cells[13].merge(r1.cells[14]).text = "Compaction\nT99 OR T180"
    r1.cells[15].merge(table.rows[4].cells[15]).text = "CBR\n4 DAYS\nSOAK"
    r1.cells[16].merge(table.rows[4].cells[16]).text = "Swell"
    r2.cells[2].merge(r2.cells[7]).text = "% Passing BS Sieve Size (mm)"
    for i, sieve in enumerate(["20", "10", "5", "2", "0.425", "0.075"]):
        r3.cells[2 + i].text = sieve
    for i, att in enumerate(["LL", "PL", "PI", "LS", "PM"]):
        r3.cells[8 + i].text = att
    for i, comp in enumerate(["MDD", "OMC"]):
        r3.cells[13 + i].text = comp
    for i in range(2, 8): r4.cells[i].text = "%"
    for i in range(8, 13): r4.cells[i].text = "%"
    r4.cells[13].text = "Kg/m³"
    r4.cells[14].text = "(%)"
    r4.cells[15].text = "CBR\n4 DAYS\nSOAK\n(%)"
    r4.cells[16].text = "(Swell\n%)"
    for row in table.rows[:5]:
        for cell in row.cells:
            cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
            for p in cell.paragraphs:
                p.paragraph_format.space_before = Pt(1)
                p.paragraph_format.space_after = Pt(1)
                for run in p.runs:
                    run.bold = True
                    run.font.size = Pt(7)

    # 9. POPULATE DATA
    for i, row_vals in enumerate(table_rows):
        row = table.rows[5 + i]
        for j, v in enumerate(row_vals):
            if v:
                row.cells[j].text = str(v)
            
            row.cells[j].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in row.cells[j].paragraphs[0].runs:
                run.font.size = Pt(8)
                if j == 0:
                    run.bold = True
        
        if row_vals[0] == "SOIL COMPOSITION":
            row.cells[0].text = ""
            c = row.cells[1]
            for j in range(2, 17):
                c = c.merge(row.cells[j])
            c.text = f"SOIL COMPOSITION   |   {row_vals[2]}"
            c.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
            if c.paragraphs[0].runs:
                c.paragraphs[0].runs[0].italic = True
                c.paragraphs[0].runs[0].font.size = Pt(8)

    # 10. SIGNATURES
    doc.add_paragraph()
    doc.add_paragraph()
    
    p_sig = doc.add_paragraph()
    p_sig.paragraph_format.tab_stops.add_tab_stop(Cm(19.0), WD_TAB_ALIGNMENT.RIGHT)
    run_sig1 = p_sig.add_run("MATERIAL TECHNICIAN...................................")
    p_sig.add_run("\t")
    run_sig2 = p_sig.add_run("RESIDENT ENGINEER...................................")
    run_sig1.bold = True
    run_sig2.bold = True
    run_sig1.font.size = Pt(9)
    run_sig2.font.size = Pt(9)

    doc.save(path)