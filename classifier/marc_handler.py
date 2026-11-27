"""
MARC & Spreadsheet Handler for Koha
Handles parsing, extraction, enrichment, and serialization of:
- MARC21 Binary (.mrc)
- MARCXML (.xml)
- CSV / Excel spreadsheets (.csv, .xlsx)
"""
import io
import os
import re
import pandas as pd
from typing import List, Dict, Any, Tuple, Optional
import pymarc
from pymarc import Record, Field, Subfield, MARCReader, MARCWriter

def to_str(val: Any) -> str:
    """Safely converts bytes, str, or objects to clean string."""
    if val is None:
        return ""
    if isinstance(val, bytes):
        return val.decode('utf-8', errors='replace').strip()
    return str(val).strip()

def extract_marc_metadata(record: Record) -> Dict[str, Any]:
    """Extracts cataloging metadata safely from a pymarc Record."""
    # 1. Title
    title = ""
    f245 = record.get_fields('245')
    if f245:
        a = f245[0].get_subfields('a')
        b = f245[0].get_subfields('b')
        t_parts = []
        if a: t_parts.append(to_str(a[0]).rstrip(' /:;,'))
        if b: t_parts.append(to_str(b[0]).rstrip(' /:;,'))
        title = " : ".join(t_parts) if t_parts else to_str(f245[0].value())
    else:
        title = to_str(record.title or "")

    # 2. Author (Safely get 100, 110, or 700 without KeyError)
    authors = []
    f100 = record.get_fields('100')
    if f100:
        authors.append(to_str(f100[0].value()).rstrip(' /:;,'))
    else:
        f110 = record.get_fields('110')
        if f110:
            authors.append(to_str(f110[0].value()).rstrip(' /:;,'))
            
    for f in record.get_fields('700'):
        authors.append(to_str(f.value()).rstrip(' /:;,'))
    author_str = "; ".join(authors) if authors else to_str(record.author or "")

    # 3. Subjects (650, 651, 653, 600)
    subjects = []
    for f in record.get_fields('650', '651', '653', '600'):
        subjects.append(to_str(f.value()).rstrip('.'))
    subject_str = " -- ".join(subjects)

    # 4. Summary / Abstract (520)
    summaries = []
    for f in record.get_fields('520'):
        summaries.append(to_str(f.value()))
    summary_str = " ".join(summaries)

    # 5. Existing DDC (082)
    existing_ddc = ""
    f082 = record.get_fields('082')
    if f082:
        sub_a = f082[0].get_subfields('a')
        if sub_a:
            existing_ddc = to_str(sub_a[0])

    # 6. ISBN (020)
    isbn = to_str(record.isbn or "")

    # 7. Publisher & Year (260 or 264)
    publisher = ""
    pub_year = ""
    fpub = record.get_fields('264', '260')
    if fpub:
        b = fpub[0].get_subfields('b')
        c = fpub[0].get_subfields('c')
        if b: publisher = to_str(b[0]).rstrip(' ,;')
        if c: pub_year = re.sub(r'[^0-9]', '', to_str(c[0]))

    return {
        "title": title.strip(),
        "author": author_str.strip(),
        "subjects": subject_str.strip(),
        "summary": summary_str.strip(),
        "existing_ddc": existing_ddc,
        "isbn": isbn,
        "publisher": publisher,
        "pub_year": pub_year
    }

def inject_ddc_into_marc(
    record: Record,
    ddc_code: str,
    cutter: str = "",
    full_call_number: str = "",
    edition: str = "23",
    source: str = "AI-PreImport",
    overwrite_082: bool = False,
    inject_koha_item: bool = True,
    koha_branch: str = "MAIN",
    koha_itype: str = "BK",
    call_prefix: str = "",
    accession_number: str = ""
) -> Record:
    """Injects 082 DDC tag and optional Koha 952 item tag into a MARC record."""
    if not ddc_code:
        return record

    existing_082 = record.get_fields('082')
    if existing_082 and not overwrite_082:
        # Keep existing 082 unless overwrite requested
        pass
    else:
        if existing_082 and overwrite_082:
            # Remove existing 082 fields
            for f in existing_082:
                record.remove_field(f)

        # Create new 082 field
        # Ind1: '0' (Full edition), Ind2: '4' (Assigned by agency other than LC)
        subfields = [
            Subfield(code='a', value=ddc_code),
            Subfield(code='2', value=edition),
            Subfield(code='q', value=source)
        ]
        if cutter:
            subfields.append(Subfield(code='b', value=cutter))

        f082 = Field(
            tag='082',
            indicators=['0', '4'],
            subfields=subfields
        )
        record.add_ordered_field(f082)

    # Optional: Koha Item Tag 952 (with Accession Number in $p, Call Prefix in $k, Call No in $o)
    if inject_koha_item:
        item_subfields = [
            Subfield(code='a', value=koha_branch),         # Home branch
            Subfield(code='b', value=koha_branch),         # Holding branch
            Subfield(code='y', value=koha_itype),          # Item type
            Subfield(code='2', value='ddc')                # Classification scheme
        ]
        if full_call_number:
            item_subfields.append(Subfield(code='o', value=full_call_number))
        if call_prefix:
            item_subfields.append(Subfield(code='k', value=call_prefix))
        if accession_number:
            item_subfields.append(Subfield(code='p', value=accession_number))

        f952 = Field(
            tag='952',
            indicators=[' ', ' '],
            subfields=item_subfields
        )
        record.add_ordered_field(f952)

    return record

def create_marc_from_row(row: Dict[str, Any]) -> Record:
    """Converts a spreadsheet dictionary row into a valid MARC21 Record."""
    rec = Record(to_unicode=True, force_utf8=True)
    rec.leader = '00000nam a2200000 a 4500'

    title = str(row.get("title") or row.get("Title") or "Untitled").strip()
    author = str(row.get("author") or row.get("Author") or "").strip()
    isbn = str(row.get("isbn") or row.get("ISBN") or "").strip()
    publisher = str(row.get("publisher") or row.get("Publisher") or "").strip()
    year = str(row.get("year") or row.get("Year") or "").strip()
    subjects = str(row.get("subjects") or row.get("Subject") or row.get("Keywords") or "").strip()
    summary = str(row.get("summary") or row.get("Description") or "").strip()

    # 245 Title
    rec.add_field(Field(tag='245', indicators=['0', '0'], subfields=[Subfield('a', title)]))

    # 100 Author
    if author:
        rec.add_field(Field(tag='100', indicators=['1', ' '], subfields=[Subfield('a', author)]))

    # 020 ISBN
    if isbn:
        rec.add_field(Field(tag='020', indicators=[' ', ' '], subfields=[Subfield('a', isbn)]))

    # 260 / 264 Publisher
    if publisher or year:
        subs = []
        if publisher: subs.append(Subfield('b', publisher))
        if year: subs.append(Subfield('c', year))
        rec.add_field(Field(tag='264', indicators=[' ', '1'], subfields=subs))

    # 650 Subject
    if subjects:
        for subj in re.split(r'[;,\-\|]', subjects):
            s_clean = subj.strip()
            if s_clean:
                rec.add_field(Field(tag='650', indicators=[' ', '0'], subfields=[Subfield('a', s_clean)]))

    # 520 Summary
    if summary:
        rec.add_field(Field(tag='520', indicators=[' ', ' '], subfields=[Subfield('a', summary)]))

    return rec

class MARCBatchProcessor:
    def __init__(self, filename: str, content_bytes: bytes):
        self.filename = (filename or "records.mrc").lower()
        self.content_bytes = content_bytes or b""
        self.records: List[Record] = []
        self.metadata_list: List[Dict[str, Any]] = []
        
        if not self.content_bytes or len(self.content_bytes) == 0:
            raise ValueError("The uploaded file is empty (0 bytes). Please upload a valid file.")
            
        self._load()

        if not self.records:
            raise ValueError(
                f"No bibliographic records found in '{self.filename}'. "
                f"Ensure the file contains valid MARC21, MARCXML, or CSV/Excel book rows."
            )

    def _load(self):
        """Loads records with automatic encoding detection and format fallbacks."""
        # 1. MARC21 Binary
        if self.filename.endswith('.mrc') or self.filename.endswith('.marc') or self.filename.endswith('.dat'):
            try:
                fh = io.BytesIO(self.content_bytes)
                reader = MARCReader(fh, to_unicode=True, force_utf8=True)
                for rec in reader:
                    if rec:
                        self.records.append(rec)
                        self.metadata_list.append(extract_marc_metadata(rec))
            except Exception:
                # Permissive fallback for MARC-8 or non-UTF-8 MARC files
                try:
                    fh = io.BytesIO(self.content_bytes)
                    reader = MARCReader(fh, to_unicode=True, utf8_handling='replace')
                    for rec in reader:
                        if rec:
                            self.records.append(rec)
                            self.metadata_list.append(extract_marc_metadata(rec))
                except Exception:
                    fh = io.BytesIO(self.content_bytes)
                    reader = MARCReader(fh, to_unicode=False)
                    for rec in reader:
                        if rec:
                            self.records.append(rec)
                            self.metadata_list.append(extract_marc_metadata(rec))

        # 2. MARCXML
        elif self.filename.endswith('.xml'):
            try:
                recs = pymarc.parse_xml_to_array(io.BytesIO(self.content_bytes))
                for rec in recs:
                    if rec:
                        self.records.append(rec)
                        self.metadata_list.append(extract_marc_metadata(rec))
            except Exception as e:
                raise ValueError(f"Failed to parse MARCXML file: {e}")

        # 3. CSV / TSV / Excel
        elif any(self.filename.endswith(ext) for ext in ['.csv', '.tsv', '.tab', '.xlsx', '.xls']):
            df = None
            if self.filename.endswith('.csv'):
                # Try UTF-8, then UTF-8-SIG, then Latin-1
                for enc in ['utf-8', 'utf-8-sig', 'latin-1', 'cp1252']:
                    try:
                        df = pd.read_csv(io.BytesIO(self.content_bytes), encoding=enc).fillna("")
                        break
                    except (UnicodeDecodeError, Exception):
                        continue
                if df is None:
                    raise ValueError("Could not decode CSV. Please save file as UTF-8 encoded CSV.")
            elif self.filename.endswith('.tsv') or self.filename.endswith('.tab'):
                df = pd.read_csv(io.BytesIO(self.content_bytes), sep='\t').fillna("")
            else:
                df = pd.read_excel(io.BytesIO(self.content_bytes)).fillna("")

            # Normalize column names
            col_map = {}
            for col in df.columns:
                c_low = str(col).lower().strip()
                if "title" in c_low or "book" in c_low or "name" in c_low: 
                    if "title" not in col_map: col_map["title"] = col
                elif "author" in c_low or "writer" in c_low or "creator" in c_low: 
                    if "author" not in col_map: col_map["author"] = col
                elif "subject" in c_low or "keyword" in c_low or "genre" in c_low or "topic" in c_low: 
                    if "subjects" not in col_map: col_map["subjects"] = col
                elif "summary" in c_low or "desc" in c_low or "abstract" in c_low or "detail" in c_low: 
                    if "summary" not in col_map: col_map["summary"] = col
                elif "isbn" in c_low: 
                    if "isbn" not in col_map: col_map["isbn"] = col
                elif "publisher" in c_low or "press" in c_low: 
                    if "publisher" not in col_map: col_map["publisher"] = col
                elif "year" in c_low or "date" in c_low: 
                    if "pub_year" not in col_map: col_map["pub_year"] = col
                elif "ddc" in c_low or "class" in c_low: 
                    if "existing_ddc" not in col_map: col_map["existing_ddc"] = col

            for idx, row in df.iterrows():
                row_dict = {
                    "title": str(row.get(col_map.get("title", ""), "")).strip(),
                    "author": str(row.get(col_map.get("author", ""), "")).strip(),
                    "subjects": str(row.get(col_map.get("subjects", ""), "")).strip(),
                    "summary": str(row.get(col_map.get("summary", ""), "")).strip(),
                    "isbn": str(row.get(col_map.get("isbn", ""), "")).strip(),
                    "publisher": str(row.get(col_map.get("publisher", ""), "")).strip(),
                    "pub_year": str(row.get(col_map.get("pub_year", ""), "")).strip(),
                    "existing_ddc": str(row.get(col_map.get("existing_ddc", ""), "")).strip()
                }
                # Skip completely blank rows
                if not any(row_dict.values()):
                    continue
                rec = create_marc_from_row(row_dict)
                self.records.append(rec)
                self.metadata_list.append(row_dict)
        else:
            raise ValueError(f"Unsupported file format '{self.filename}'. Please upload a .mrc, .xml, .csv, or .xlsx file.")

    def export_mrc_bytes(self) -> bytes:
        """Exports all records as MARC21 binary bytes."""
        out = io.BytesIO()
        writer = MARCWriter(out)
        for r in self.records:
            writer.write(r)
        data = out.getvalue()
        return data

    def export_xml_bytes(self) -> bytes:
        """Exports all records as MARCXML."""
        out = io.BytesIO()
        out.write(b'<?xml version="1.0" encoding="UTF-8"?>\n<collection xmlns="http://www.loc.gov/MARC21/type">\n')
        for r in self.records:
            xml_record = pymarc.record_to_xml(r)
            out.write(xml_record)
        out.write(b'\n</collection>')
        return out.getvalue()

    def export_excel_report_bytes(self, classifications: List[Dict[str, Any]]) -> bytes:
        """Exports an audit Excel spreadsheet with predictions and confidence scores."""
        rows = []
        for i, meta in enumerate(self.metadata_list):
            clf = classifications[i] if i < len(classifications) else {}
            rows.append({
                "Record #": i + 1,
                "Title": meta.get("title", ""),
                "Author": meta.get("author", ""),
                "Assigned DDC": clf.get("ddc_code", ""),
                "Call Prefix": clf.get("call_prefix", ""),
                "Cutter": clf.get("cutter", ""),
                "Call Number": clf.get("call_number", ""),
                "Accession #": clf.get("accession_number", ""),
                "Category Description": clf.get("category_name", ""),
                "Confidence": f"{clf.get('confidence', 0):.0%}",
                "Classification Source": clf.get("source", ""),
                "Reasoning / Notes": clf.get("reasoning", ""),
                "ISBN": meta.get("isbn", ""),
                "Subjects": meta.get("subjects", "")
            })
        df = pd.DataFrame(rows)
        out = io.BytesIO()
        with pd.ExcelWriter(out, engine='openpyxl') as writer:
            df.to_excel(writer, index=False, sheet_name="DDC Cataloging Audit")
        return out.getvalue()
