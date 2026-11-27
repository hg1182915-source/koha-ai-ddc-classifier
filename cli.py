"""
Koha AI DDC Classifier - Command Line Interface
Classify bibliographic files before importing into Koha ILS.

Usage examples:
  python cli.py input.mrc -o enriched.mrc
  python cli.py vendor_books.xlsx -o koha_ready.mrc --provider gemini --api-key YOUR_KEY
  python cli.py records.xml -o enriched.xml --provider ollama --ollama-model llama3.2
"""
import sys
import os
import argparse
from classifier.engine import DDCClassifierEngine
from classifier.marc_handler import MARCBatchProcessor, inject_ddc_into_marc

def main():
    parser = argparse.ArgumentParser(
        description="AI-powered DDC Classifier for Koha Pre-Import Records"
    )
    parser.add_argument("input_file", help="Path to input file (.mrc, .xml, .csv, .xlsx)")
    parser.add_argument("-o", "--output", help="Path to output file (.mrc, .xml, .xlsx). Defaults to enriched_<input>.mrc")
    parser.add_argument("--provider", choices=["auto", "gemini", "ollama", "openai", "offline"], default="auto", help="AI/Classification provider (default: auto)")
    parser.add_argument("--api-key", help="API key for Gemini or OpenAI (can also use GEMINI_API_KEY environment variable)")
    parser.add_argument("--ollama-url", default="http://localhost:11434", help="Ollama server URL (default: http://localhost:11434)")
    parser.add_argument("--ollama-model", default="llama3.2", help="Ollama model name (default: llama3.2)")
    parser.add_argument("--call-number-style", choices=["cutter", "three_letter"], default="cutter", help="Call number mark style")
    parser.add_argument("--overwrite-082", action="store_true", help="Overwrite existing 082 tags in MARC records")
    parser.add_argument("--no-koha-item", action="store_true", help="Do not inject Koha 952 item tag")
    parser.add_argument("--koha-branch", default="MAIN", help="Koha branch code for 952$a/$b (default: MAIN)")
    parser.add_argument("--koha-itype", default="BK", help="Koha item type for 952$y (default: BK)")

    args = parser.parse_args()

    if not os.path.exists(args.input_file):
        print(f"Error: Input file '{args.input_file}' not found.")
        sys.exit(1)

    # Determine output filename
    base, ext = os.path.splitext(args.input_file)
    output_path = args.output
    if not output_path:
        out_ext = ".mrc" if ext.lower() in [".mrc", ".csv", ".xlsx", ".xls"] else ext.lower()
        output_path = f"{base}_enriched{out_ext}"

    print("=" * 65)
    print("  Koha AI DDC Classifier (Pre-Import Pipeline)")
    print("=" * 65)
    print(f"Input file:  {args.input_file}")
    print(f"Output file: {output_path}")
    print(f"AI Provider: {args.provider}")
    print(f"Call style:  {args.call_number_style}")

    with open(args.input_file, 'rb') as f:
        content = f.read()

    print("\nReading input records...")
    processor = MARCBatchProcessor(os.path.basename(args.input_file), content)
    total = len(processor.records)
    print(f"Found {total} records.")

    engine = DDCClassifierEngine(
        provider=args.provider,
        api_key=args.api_key,
        ollama_url=args.ollama_url,
        ollama_model=args.ollama_model,
        call_number_style=args.call_number_style
    )

    classifications = []
    enriched_count = 0

    print("\nStarting classification...\n")
    for i, (rec, meta) in enumerate(zip(processor.records, processor.metadata_list), start=1):
        title = meta.get("title", "Untitled")
        existing_ddc = meta.get("existing_ddc", "")

        if existing_ddc and not args.overwrite_082:
            print(f"[{i}/{total}] SKIP: '{title[:40]}' (Already has DDC: {existing_ddc})")
            classifications.append({
                "ddc_code": existing_ddc,
                "category_name": "Existing Catalog DDC",
                "confidence": 1.0,
                "reasoning": "Retained existing 082 field",
                "source": "existing",
                "cutter": "",
                "call_number": existing_ddc
            })
            continue

        clf = engine.classify(meta)
        classifications.append(clf.to_dict())

        # Inject into MARC record
        inject_ddc_into_marc(
            record=rec,
            ddc_code=clf.ddc_code,
            cutter=clf.cutter,
            full_call_number=clf.call_number,
            edition="23",
            source=f"AI-{clf.source}",
            overwrite_082=args.overwrite_082,
            inject_koha_item=not args.no_koha_item,
            koha_branch=args.koha_branch,
            koha_itype=args.koha_itype
        )
        enriched_count += 1
        print(f"[{i}/{total}] OK: '{title[:35]}' -> DDC: {clf.ddc_code} | Call#: {clf.call_number} ({clf.category_name}) [{clf.source}]")

    print("\nSaving enriched file...")
    out_ext = os.path.splitext(output_path)[1].lower()
    if out_ext == ".mrc":
        data = processor.export_mrc_bytes()
    elif out_ext == ".xml":
        data = processor.export_xml_bytes()
    elif out_ext in [".xlsx", ".xls"]:
        data = processor.export_excel_report_bytes(classifications)
    else:
        data = processor.export_mrc_bytes()

    with open(output_path, 'wb') as f:
        f.write(data)

    print(f"\n[SUCCESS] Successfully enriched {enriched_count}/{total} records!")
    print(f"Ready for Koha import: {output_path}")
    print("\nKoha Import Instructions:")
    print(" 1. Open Koha Staff Client -> Tools -> 'Stage MARC records for import'")
    print(f" 2. Upload '{os.path.basename(output_path)}'")
    print(" 3. Choose 'MARC21' and 'UTF-8'")
    print(" 4. Review staged batch and click 'Import into catalog'")
    print("=" * 65)

if __name__ == "__main__":
    main()
