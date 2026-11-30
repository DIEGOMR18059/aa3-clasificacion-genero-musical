"""Small helpers on top of python-docx for the technical report."""
import re

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_COLOR_INDEX, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

FONT = "Calibri"
BODY_PT = 11
INK = RGBColor(0x1F, 0x2A, 0x33)

# **bold**, *italic*, [[highlighted placeholder]], `code`, ~{subscript}, ^{superscript}
TOKEN = re.compile(r"(\*\*.+?\*\*|\*.+?\*|\[\[.+?\]\]|`[^`]+`|~\{[^}]+\}|\^\{[^}]+\})")


def add_runs(par, text, size=None, color=None, bold=None, font=None):
    for part in TOKEN.split(text):
        if not part:
            continue
        if part.startswith("`"):
            r = par.add_run(part[1:-1]); r.font.name = "Consolas"
            r.font.size = Pt((size or BODY_PT) - 1)
            continue
        if part.startswith("~{") or part.startswith("^{"):
            r = par.add_run(part[2:-1])
            if part[0] == "~":
                r.font.subscript = True
            else:
                r.font.superscript = True
            if font:
                r.font.name = font
            if size:
                r.font.size = Pt(size)
            continue
        if part.startswith("**"):
            r = par.add_run(part[2:-2]); r.bold = True
        elif part.startswith("[["):
            r = par.add_run(part[2:-2]); r.font.highlight_color = WD_COLOR_INDEX.YELLOW; r.bold = True
        elif part.startswith("*"):
            r = par.add_run(part[1:-1]); r.italic = True
        else:
            r = par.add_run(part)
        if size:
            r.font.size = Pt(size)
        if color is not None:
            r.font.color.rgb = color
        if bold is not None and not part.startswith("**"):
            r.bold = bold if bold else r.bold
        if font:
            r.font.name = font
    return par


class Report:
    def __init__(self):
        self.doc = Document()
        self.fig_n = 0
        self.tab_n = 0
        self.eq_n = 0
        self._setup()

    # ---------- setup ----------
    def _setup(self):
        d = self.doc
        sec = d.sections[0]
        sec.page_width, sec.page_height = Cm(21.59), Cm(27.94)  # US Letter
        for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
            setattr(sec, side, Cm(2.5))

        st = d.styles["Normal"]
        st.font.name = FONT
        st.font.size = Pt(BODY_PT)
        st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
        pf = st.paragraph_format
        pf.space_after = Pt(6)
        pf.line_spacing = 1.15

        for name, size, before, after in (("Heading 1", 15, 18, 8), ("Heading 2", 12.5, 12, 4),
                                           ("Heading 3", 11.5, 8, 2)):
            h = d.styles[name]
            h.font.name = FONT
            h.font.size = Pt(size)
            h.font.bold = True
            h.font.italic = False
            h.font.color.rgb = INK
            rpr = h.element.get_or_add_rPr()
            rf = rpr.find(qn("w:rFonts"))
            if rf is None:
                rf = OxmlElement("w:rFonts"); rpr.append(rf)
            for att in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
                rf.set(qn(att), FONT)
            for att in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
                if rf.get(qn(att)) is not None:
                    del rf.attrib[qn(att)]
            h.paragraph_format.space_before = Pt(before)
            h.paragraph_format.space_after = Pt(after)
            h.paragraph_format.keep_with_next = True

        self._page_number_footer(sec)

    def _page_number_footer(self, sec):
        sec.different_first_page_header_footer = True  # no number on the cover
        p = sec.footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        self._field(p, "PAGE", size=9)

    @staticmethod
    def _field(par, instr, size=None):
        r = par.add_run()
        if size:
            r.font.size = Pt(size)
        b = OxmlElement("w:fldChar"); b.set(qn("w:fldCharType"), "begin")
        t = OxmlElement("w:instrText"); t.set(qn("xml:space"), "preserve"); t.text = instr
        s = OxmlElement("w:fldChar"); s.set(qn("w:fldCharType"), "separate")
        ph = OxmlElement("w:t"); ph.text = "1"
        e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), "end")
        r._r.append(b); r._r.append(t); r._r.append(s); r._r.append(ph); r._r.append(e)

    # ---------- text ----------
    def h1(self, text):
        return self.doc.add_heading(text, level=1)

    def h2(self, text):
        return self.doc.add_heading(text, level=2)

    def h3(self, text):
        return self.doc.add_heading(text, level=3)

    def p(self, text, align="justify", size=None, space_after=None, indent_first=False, color=None,
          keep_next=False):
        par = self.doc.add_paragraph()
        add_runs(par, text, size=size, color=color)
        par.alignment = {"justify": WD_ALIGN_PARAGRAPH.JUSTIFY, "center": WD_ALIGN_PARAGRAPH.CENTER,
                         "left": WD_ALIGN_PARAGRAPH.LEFT, "right": WD_ALIGN_PARAGRAPH.RIGHT}[align]
        if space_after is not None:
            par.paragraph_format.space_after = Pt(space_after)
        if indent_first:
            par.paragraph_format.first_line_indent = Cm(1.0)
        if keep_next:
            par.paragraph_format.keep_with_next = True
        return par

    def bullets(self, items, style="List Bullet"):
        for it in items:
            par = self.doc.add_paragraph(style=style)
            add_runs(par, it)
            par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            par.paragraph_format.space_after = Pt(3)

    def numbered(self, items):
        # Manual numbering keeps lists independent from each other
        for i, it in enumerate(items, 1):
            par = self.doc.add_paragraph()
            par.paragraph_format.left_indent = Cm(0.9)
            par.paragraph_format.first_line_indent = Cm(-0.6)
            par.paragraph_format.space_after = Pt(3)
            par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            add_runs(par, f"{i}. " + it)

    def equation(self, text):
        """Centered equation with its number on the right margin."""
        self.eq_n += 1
        par = self.doc.add_paragraph()
        ts = par.paragraph_format.tab_stops
        ts.add_tab_stop(Cm(8.3), WD_TAB_ALIGNMENT.CENTER)
        ts.add_tab_stop(Cm(16.5), WD_TAB_ALIGNMENT.RIGHT)
        par.add_run("\t")
        add_runs(par, text, size=11.5, font="Cambria Math")
        par.add_run(f"\t({self.eq_n})")
        par.paragraph_format.space_before = Pt(4)
        par.paragraph_format.space_after = Pt(6)
        return self.eq_n

    # ---------- captions (APA 7: number in bold, title in italics, above) ----------
    def _caption(self, kind, n, title):
        p1 = self.doc.add_paragraph()
        r = p1.add_run(f"{kind} {n}"); r.bold = True
        p1.paragraph_format.space_after = Pt(0)
        p1.paragraph_format.space_before = Pt(8)
        p1.paragraph_format.keep_with_next = True
        p2 = self.doc.add_paragraph()
        add_runs(p2, f"*{title}*")
        p2.paragraph_format.space_after = Pt(4)
        p2.paragraph_format.keep_with_next = True

    def note(self, text):
        par = self.doc.add_paragraph()
        add_runs(par, "*Nota.* " + text, size=9)
        par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        par.paragraph_format.space_after = Pt(10)
        return par

    def figure(self, path, title, width_cm=15.5, note=None):
        self.fig_n += 1
        self._caption("Figura", self.fig_n, title)
        par = self.doc.add_paragraph()
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        par.paragraph_format.keep_with_next = bool(note)
        par.add_run().add_picture(path, width=Cm(width_cm))
        if note:
            self.note(note)
        return self.fig_n

    def figure_placeholder(self, title, text, note=None):
        self.fig_n += 1
        self._caption("Figura", self.fig_n, title)
        t = self.doc.add_table(rows=1, cols=1)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        c = t.rows[0].cells[0]
        c.width = Cm(15.5)
        self._shade(c, "FFF59D")
        cp = c.paragraphs[0]
        cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        add_runs(cp, text, size=11)
        for _ in range(2):
            c.add_paragraph()
        if note:
            self.note(note)
        else:
            self.doc.add_paragraph()
        return self.fig_n

    # ---------- tables ----------
    @staticmethod
    def _shade(cell, hex_fill):
        tcPr = cell._tc.get_or_add_tcPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), hex_fill)
        tcPr.append(shd)

    def table(self, title, header, rows, widths_cm, font_pt=9, note=None, bold_rows=(), align=None):
        self.tab_n += 1
        self._caption("Tabla", self.tab_n, title)
        t = self.doc.add_table(rows=1 + len(rows), cols=len(header))
        t.style = "Table Grid"
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = False
        for ri, row in enumerate([header] + rows):
            tr = t.rows[ri]
            trPr = tr._tr.get_or_add_trPr()
            cant = OxmlElement("w:cantSplit"); trPr.append(cant)
            if ri == 0:
                th = OxmlElement("w:tblHeader"); trPr.append(th)
            for ci, val in enumerate(row):
                cell = tr.cells[ci]
                cell.width = Cm(widths_cm[ci])
                cp = cell.paragraphs[0]
                cp.paragraph_format.space_after = Pt(1)
                cp.paragraph_format.line_spacing = 1.0
                if align and ri > 0:
                    cp.alignment = {"l": WD_ALIGN_PARAGRAPH.LEFT, "c": WD_ALIGN_PARAGRAPH.CENTER,
                                    "r": WD_ALIGN_PARAGRAPH.RIGHT}[align[ci]]
                text = str(val)
                if ri == 0:
                    add_runs(cp, f"**{text}**", size=font_pt)
                    self._shade(cell, "DCE3EA")
                    cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
                elif (ri - 1) in bold_rows:
                    add_runs(cp, f"**{text}**" if not text.startswith("**") else text, size=font_pt)
                    self._shade(cell, "EEF6EE")
                else:
                    add_runs(cp, text, size=font_pt)
                if ri < len(rows):  # keep the whole table on one page
                    cp.paragraph_format.keep_with_next = True
        # widths at grid level too (Word honours this)
        grid = t._tbl.tblGrid
        for gi, gc in enumerate(grid.findall(qn("w:gridCol"))):
            gc.set(qn("w:w"), str(int(widths_cm[gi] / 2.54 * 1440)))
        if note:
            self.note(note)
        else:
            sp = self.doc.add_paragraph(); sp.paragraph_format.space_after = Pt(4)
        return self.tab_n

    # ---------- misc ----------
    def page_break(self):
        self.doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    def toc(self):
        par = self.doc.add_paragraph()
        self._field(par, 'TOC \\o "1-2" \\h \\z \\u')

    def reference(self, text):
        par = self.doc.add_paragraph()
        add_runs(par, text)
        par.paragraph_format.left_indent = Cm(1.27)
        par.paragraph_format.first_line_indent = Cm(-1.27)
        par.paragraph_format.space_after = Pt(6)
        par.alignment = WD_ALIGN_PARAGRAPH.LEFT
        return par

    def save(self, path):
        self.doc.save(path)
