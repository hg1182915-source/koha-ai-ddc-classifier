"""
Koha AI DDC Classifier - Web Dashboard & REST API
Built with FastAPI
"""
import os
import io
import json
import uuid
from typing import Dict, Any, List, Optional
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, StreamingResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from classifier.engine import DDCClassifierEngine
from classifier.marc_handler import MARCBatchProcessor, inject_ddc_into_marc
from classifier.ddc_data import DDC_CLASSES, DDC_DIVISIONS, DDC_SECTIONS, lookup_ddc_name
from classifier.cutter import generate_cutter_sanborn, make_call_number

app = FastAPI(title="Koha AI DDC Classifier", version="1.0.0")

# In-memory storage for active sessions / batches
SESSION_STORE: Dict[str, Dict[str, Any]] = {}

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATES_DIR = os.path.join(BASE_DIR, "templates")
templates = Jinja2Templates(directory=TEMPLATES_DIR)

class SingleClassifyRequest(BaseModel):
    title: str
    author: Optional[str] = ""
    subjects: Optional[str] = ""
    summary: Optional[str] = ""
    isbn: Optional[str] = ""
    publisher: Optional[str] = ""
    pub_year: Optional[str] = ""
    provider: Optional[str] = "auto"
    api_key: Optional[str] = None
    ollama_url: Optional[str] = "http://localhost:11434"
    ollama_model: Optional[str] = "llama3.2"
    call_number_style: Optional[str] = "cutter"
    call_prefix: Optional[str] = ""
    include_year: Optional[bool] = False
    accession_prefix: Optional[str] = ""
    accession_start: Optional[int] = None

class BatchClassifyRequest(BaseModel):
    session_id: str
    provider: str = "auto"
    api_key: Optional[str] = None
    ollama_url: Optional[str] = "http://localhost:11434"
    ollama_model: Optional[str] = "llama3.2"
    call_number_style: str = "cutter"
    call_prefix: Optional[str] = ""
    include_year: bool = False
    accession_prefix: Optional[str] = ""
    accession_start: Optional[int] = None
    accession_padding: int = 0
    overwrite_082: bool = False
    koha_branch: str = "MAIN"
    koha_itype: str = "BK"

class UpdateRecordRequest(BaseModel):
    session_id: str
    record_index: int
    ddc_code: str
    cutter: str
    call_number: str
    accession_number: Optional[str] = ""

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """Serves the main cataloger dashboard."""
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "default_gemini_key": os.environ.get("GEMINI_API_KEY", ""),
            "total_ddc_sections": len(DDC_SECTIONS),
            "ddc_classes": DDC_CLASSES
        }
    )

@app.get("/api/load-sample")
async def load_sample():
    """Loads pre-built sample library books directly from test_data."""
    sample_path = os.path.join(BASE_DIR, "test_data", "sample_books.csv")
    with open(sample_path, "rb") as f:
        content = f.read()

    processor = MARCBatchProcessor("sample_books.csv", content)
    session_id = str(uuid.uuid4())
    SESSION_STORE[session_id] = {
        "filename": "sample_books.csv",
        "processor": processor,
        "classifications": [None] * len(processor.records),
        "total_records": len(processor.records)
    }

    preview_records = []
    for i, meta in enumerate(processor.metadata_list):
        preview_records.append({
            "index": i,
            "title": meta.get("title", "Untitled"),
            "author": meta.get("author", ""),
            "subjects": meta.get("subjects", ""),
            "existing_ddc": meta.get("existing_ddc", ""),
            "isbn": meta.get("isbn", ""),
            "summary": meta.get("summary", ""),
            "classified": False
        })

    return JSONResponse({
        "status": "success",
        "session_id": session_id,
        "filename": "sample_books.csv",
        "total_records": len(processor.records),
        "records": preview_records
    })

@app.post("/api/upload")
async def upload_file(file: UploadFile = File(...)):
    """Uploads a MARC (.mrc, .xml) or Spreadsheet (.csv, .xlsx) file for staging."""
    try:
        content = await file.read()
        processor = MARCBatchProcessor(file.filename, content)
        
        session_id = str(uuid.uuid4())
        SESSION_STORE[session_id] = {
            "filename": file.filename,
            "processor": processor,
            "classifications": [None] * len(processor.records),
            "total_records": len(processor.records)
        }

        # Return metadata preview of records
        preview_records = []
        for i, meta in enumerate(processor.metadata_list):
            preview_records.append({
                "index": i,
                "title": meta.get("title", "Untitled"),
                "author": meta.get("author", ""),
                "subjects": meta.get("subjects", ""),
                "existing_ddc": meta.get("existing_ddc", ""),
                "isbn": meta.get("isbn", ""),
                "summary": meta.get("summary", ""),
                "classified": False
            })

        return JSONResponse({
            "status": "success",
            "session_id": session_id,
            "filename": file.filename,
            "total_records": len(processor.records),
            "records": preview_records
        })
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=400, detail=f"Failed to process file: {str(e)}")

@app.post("/api/batch-classify")
async def batch_classify(req: BatchClassifyRequest):
    """Runs AI classification across all records in the uploaded session."""
    session = SESSION_STORE.get(req.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session expired or not found. Please re-upload.")

    processor: MARCBatchProcessor = session["processor"]
    engine = DDCClassifierEngine(
        provider=req.provider,
        api_key=req.api_key,
        ollama_url=req.ollama_url,
        ollama_model=req.ollama_model,
        call_number_style=req.call_number_style,
        call_prefix=req.call_prefix or "",
        include_year=req.include_year
    )

    results = []
    for i, (rec, meta) in enumerate(zip(processor.records, processor.metadata_list)):
        # Calculate accession number if configured
        acc_num = ""
        if req.accession_start is not None:
            seq_val = req.accession_start + i
            num_str = str(seq_val).zfill(req.accession_padding) if req.accession_padding > 0 else str(seq_val)
            acc_num = f"{req.accession_prefix or ''}{num_str}"
        elif req.accession_prefix and req.accession_prefix.strip():
            acc_num = f"{req.accession_prefix.strip()}{i + 1}"

        existing_ddc = meta.get("existing_ddc", "")
        pub_yr = meta.get("pub_year", "") if req.include_year else ""

        if existing_ddc and not req.overwrite_082:
            cutter_val = generate_cutter_sanborn(meta.get("author", ""), meta.get("title", ""), style=req.call_number_style)
            call_no_val = make_call_number(
                existing_ddc,
                meta.get("author", ""),
                meta.get("title", ""),
                style=req.call_number_style,
                prefix=req.call_prefix or "",
                pub_year=pub_yr
            )
            res_dict = {
                "index": i,
                "title": meta.get("title", "Untitled"),
                "author": meta.get("author", ""),
                "subjects": meta.get("subjects", ""),
                "ddc_code": existing_ddc,
                "category_name": "Existing Record DDC",
                "confidence": 1.0,
                "reasoning": "Retained existing 082 field",
                "source": "existing",
                "call_prefix": req.call_prefix or "",
                "cutter": cutter_val,
                "call_number": call_no_val,
                "accession_number": acc_num
            }
            inject_ddc_into_marc(
                record=rec,
                ddc_code=existing_ddc,
                cutter=cutter_val,
                full_call_number=call_no_val,
                edition="23",
                source="Existing",
                overwrite_082=False,
                inject_koha_item=True,
                koha_branch=req.koha_branch,
                koha_itype=req.koha_itype,
                call_prefix=req.call_prefix or "",
                accession_number=acc_num
            )
        else:
            clf = engine.classify(meta)
            res_dict = clf.to_dict()
            res_dict["index"] = i
            res_dict["title"] = meta.get("title", "Untitled")
            res_dict["author"] = meta.get("author", "")
            res_dict["subjects"] = meta.get("subjects", "")
            res_dict["accession_number"] = acc_num

            inject_ddc_into_marc(
                record=rec,
                ddc_code=clf.ddc_code,
                cutter=clf.cutter,
                full_call_number=clf.call_number,
                edition="23",
                source=f"AI-{clf.source}",
                overwrite_082=req.overwrite_082,
                inject_koha_item=True,
                koha_branch=req.koha_branch,
                koha_itype=req.koha_itype,
                call_prefix=req.call_prefix or "",
                accession_number=acc_num
            )

        results.append(res_dict)

    session["classifications"] = results

    return JSONResponse({
        "status": "success",
        "total_classified": len(results),
        "results": results,
        "notice": engine.status_message
    })

@app.post("/api/update-record")
async def update_record(req: UpdateRecordRequest):
    """Allows manual librarian override/edit of predicted DDC, Cutter, and Accession."""
    session = SESSION_STORE.get(req.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found.")

    processor: MARCBatchProcessor = session["processor"]
    idx = req.record_index
    if idx < 0 or idx >= len(processor.records):
        raise HTTPException(status_code=400, detail="Invalid record index.")

    rec = processor.records[idx]
    inject_ddc_into_marc(
        record=rec,
        ddc_code=req.ddc_code,
        cutter=req.cutter,
        full_call_number=req.call_number,
        edition="23",
        source="Cataloger-Override",
        overwrite_082=True,
        inject_koha_item=True,
        accession_number=req.accession_number or ""
    )

    # Update classification entry
    meta = processor.metadata_list[idx]
    session["classifications"][idx] = {
        "index": idx,
        "title": meta.get("title", "Untitled"),
        "author": meta.get("author", ""),
        "subjects": meta.get("subjects", ""),
        "ddc_code": req.ddc_code,
        "category_name": lookup_ddc_name(req.ddc_code),
        "confidence": 1.0,
        "reasoning": "Manually verified by cataloger",
        "source": "manual_override",
        "cutter": req.cutter,
        "call_number": req.call_number,
        "accession_number": req.accession_number or ""
    }

    return JSONResponse({"status": "success", "record": session["classifications"][idx]})

@app.get("/api/export/{session_id}/{format}")
async def export_file(session_id: str, format: str):
    """Exports enriched file ready for Koha staging (.mrc, .xml, .xlsx)."""
    session = SESSION_STORE.get(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found.")

    processor: MARCBatchProcessor = session["processor"]
    classifications = session["classifications"]
    orig_name = os.path.splitext(session["filename"])[0]

    fmt = format.lower()
    if fmt == "mrc":
        content = processor.export_mrc_bytes()
        media_type = "application/marc"
        filename = f"{orig_name}_koha_enriched.mrc"
    elif fmt == "xml":
        content = processor.export_xml_bytes()
        media_type = "application/xml"
        filename = f"{orig_name}_koha_enriched.xml"
    elif fmt in ["xlsx", "excel"]:
        content = processor.export_excel_report_bytes(classifications)
        media_type = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        filename = f"{orig_name}_ddc_audit.xlsx"
    else:
        raise HTTPException(status_code=400, detail="Unsupported export format.")

    return StreamingResponse(
        io.BytesIO(content),
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'}
    )

@app.post("/api/classify-single")
async def classify_single(req: SingleClassifyRequest):
    """Instant single book classification sandbox."""
    engine = DDCClassifierEngine(
        provider=req.provider,
        api_key=req.api_key,
        ollama_url=req.ollama_url,
        ollama_model=req.ollama_model,
        call_number_style=req.call_number_style or "cutter",
        call_prefix=req.call_prefix or "",
        include_year=req.include_year or False
    )

    metadata = {
        "title": req.title,
        "author": req.author or "",
        "subjects": req.subjects or "",
        "summary": req.summary or "",
        "isbn": req.isbn or "",
        "publisher": req.publisher or "",
        "pub_year": req.pub_year or ""
    }

    clf = engine.classify(metadata)
    
    # Calculate accession number for single preview
    acc_num = ""
    if req.accession_start is not None:
        acc_num = f"{req.accession_prefix or ''}{req.accession_start}"
    elif req.accession_prefix and req.accession_prefix.strip():
        acc_num = f"{req.accession_prefix.strip()}1001"

    # Generate MARC sample tags for demonstration
    m21_082 = f"=082  04$a{clf.ddc_code}$223$qAI-{clf.source}"
    if clf.cutter:
        m21_082 += f"$b{clf.cutter}"
        
    m21_952 = f"=952    $aMAIN$bMAIN$yBK"
    if req.call_prefix:
        m21_952 += f"$k{req.call_prefix}"
    m21_952 += f"$o{clf.call_number}"
    if acc_num:
        m21_952 += f"$p{acc_num}"
    m21_952 += f"$2ddc"

    res_dict = clf.to_dict()
    res_dict["accession_number"] = acc_num

    return JSONResponse({
        "status": "success",
        "result": res_dict,
        "marc_sample": {
            "tag_082": m21_082,
            "tag_952": m21_952
        }
    })

@app.get("/api/ddc-lookup/{code}")
async def ddc_lookup(code: str):
    """Looks up category name for any DDC number."""
    name = lookup_ddc_name(code)
    return JSONResponse({"code": code, "name": name})

@app.get("/api/health")
async def health():
    return {"status": "ok", "app": "Koha AI DDC Classifier", "version": "1.0.0"}

if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8080))
    uvicorn.run("app:app", host="0.0.0.0", port=port, reload=True)
