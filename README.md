# Koha AI DDC Classifier & Pre-Import MARC Enrichment Pipeline

An intelligent, pre-import classification and metadata enrichment toolkit designed for **Koha Integrated Library System (ILS)**.

It automatically classifies raw bibliographic records (MARC `.mrc`, MARCXML `.xml`, or vendor spreadsheets `.csv`, `.xlsx`) into the **Dewey Decimal Classification (DDC) 23rd Edition**, computes **C.A. Cutter / Cutter-Sanborn author numbers**, and generates full Koha shelf-ready call numbers before importing into your Koha catalog.

---

## 🌟 Key Features

1. **Pre-Import Safety**: Enriches records *before* they are staged into Koha, preventing messy catalog cleanups.
2. **Multi-Format Input**:
   - MARC21 Binary (`.mrc`)
   - MARCXML (`.xml`)
   - Vendor spreadsheets (`.csv`, `.xlsx`, `.xls`)
3. **Dual AI / Offline Engine**:
   - **Google Gemini Cloud AI**: Uses Gemini 2.5/1.5 Flash for deep semantic understanding of titles, abstracts, and subjects down to specific decimal subdivisions (e.g. `005.133`, `616.994`).
   - **Local Private LLM (Ollama)**: Runs completely offline using local models (e.g., Llama 3, Mistral) for privacy-sensitive institutions.
   - **Embedded DDC Knowledge Base**: Built-in 1,000 DDC section schedules and heuristic rules for zero-config, 100% offline usage without any API keys.
4. **C.A. Cutter / Cutter-Sanborn Calculation**:
   - Automatically generates author call number marks (e.g., `L98l` for Mark Lutz's *Learning Python*) plus optional 3-letter author code (`LUTl`).
5. **Direct Koha Tag Integration**:
   - **Tag 082** (MARC21 DDC): `$a` Class number, `$b` Cutter number, `$2` Edition (`23`), `$q` Attribution note.
   - **Tag 952** (Koha Item Call Number): `$o` Full call number, `$a` Home branch, `$b` Holding branch, `$y` Item type, `$2` Classification source (`ddc`).
6. **Human-in-the-Loop Review Dashboard**:
   - Modern, responsive web interface to preview records, review confidence scores, click-to-edit any prediction, and export in 1 click.
7. **Command-Line Interface (CLI)**:
   - For automated shell scripts, cron jobs, and bulk batch processing.

---

## 🚀 Quick Start

### 1. Launch the Web Dashboard
Double-click `start_server.bat` or run in terminal:
```bash
cd koha_ai_ddc_classifier
python -m uvicorn app:app --host 127.0.0.1 --port 8080 --reload
```
Open your browser at **http://127.0.0.1:8080**.

### 2. Using the Command Line (CLI)
```bash
cd koha_ai_ddc_classifier

# Basic classification using offline DDC knowledge base
python cli.py test_data/sample_books.csv -o ready_for_koha.mrc

# Classification with Google Gemini API
python cli.py test_data/sample_records.mrc -o enriched.mrc --provider gemini --api-key YOUR_GEMINI_KEY

# Classification with Local Ollama
python cli.py records.mrc -o enriched.mrc --provider ollama --ollama-model llama3.2
```

---

## 🌐 Making It Public (Access from Anywhere)

You have 4 easy options to make this application accessible to the public, your library staff, or on the cloud:

### Method 1: Instant Free Public Link (Zero Installation / Cloudflare / localhost.run)
While running `start_server.bat` on your PC, simply double-click `share_public.bat` or run:
```cmd
ssh -R 80:localhost:8080 nokey@localhost.run
```
This generates a live public HTTPS link (e.g. `https://xxxx.lhr.life`) that anyone in the world can open on their laptop, tablet, or phone immediately.

### Method 2: Share on Your Library Wi-Fi / Local Network (LAN)
The server now listens on `0.0.0.0:8080`. Anyone connected to the same Wi-Fi or office network can open:
```
http://<YOUR_PC_IP>:8080
```
*(Your current Wi-Fi IP is shown in the terminal when running `start_server.bat`)*.

### Method 3: 24/7 Free Cloud Hosting on Render.com (No PC required)
1. Push this folder to a GitHub repository.
2. Sign in to [Render.com](https://render.com) (free account).
3. Click **New +** > **Web Service**.
4. Connect your GitHub repository.
5. Set:
   - **Environment**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn app:app --host 0.0.0.0 --port $PORT`
6. Click **Deploy Web Service**. You will receive a permanent free URL like `https://koha-ai-ddc.onrender.com`.

### Method 4: Deploy Directly on Your Koha Linux Server (Ubuntu/Debian)
If you already run Koha on a dedicated VPS or local server:
```bash
git clone <repo-url> /opt/koha_ai_ddc_classifier
cd /opt/koha_ai_ddc_classifier
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app:app --host 0.0.0.0 --port 8080
```
You can also reverse-proxy it behind Nginx with SSL (Certbot) on a subdomain like `cataloging.yourlibrary.org`.


1. Open your **Koha Staff Client**.
2. Go to **Tools** > **Stage MARC records for import**.
3. Click **Choose File** and select your enriched `.mrc` file (e.g., `ready_for_koha.mrc`).
4. Configure stage settings:
   - **Record type**: `Bibliographic`
   - **Character encoding**: `UTF-8`
   - **Format**: `MARC21`
5. Click **Stage for import**.
6. On the staging summary page, review matching rules (e.g. match on ISBN `020$a`).
7. Click **Manage staged records** to preview the records. Notice that the **082** and **952** fields are already populated.
8. Click **Import into catalog**. All items will now have complete DDC classification and shelf call numbers!

---

## 📂 Project Structure

```
koha_ai_ddc_classifier/
├── app.py                     # FastAPI web server and REST API
├── cli.py                     # Command-line tool for bulk processing
├── start_server.bat           # 1-click Windows launcher
├── requirements.txt           # Python dependencies
├── classifier/
│   ├── __init__.py
│   ├── ddc_data.py            # DDC 23rd Edition 1,000 sections & keyword schedules
│   ├── cutter.py              # C.A. Cutter / Cutter-Sanborn author number generator
│   ├── engine.py              # Unified classification engine (Gemini, Ollama, Offline)
│   └── marc_handler.py        # MARC21, MARCXML, and CSV/Excel loader & tag injector
├── templates/
│   └── index.html             # Sleek cataloger web interface (Tailwind CSS)
└── test_data/
    ├── sample_books.csv       # 8 sample books across multiple academic disciplines
    └── sample_records.mrc     # Valid binary MARC21 test file
```
