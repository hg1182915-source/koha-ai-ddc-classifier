"""
Unified AI DDC Classification Engine
Supports:
1. Google Gemini (REST API)
2. Local Ollama (e.g. Llama 3, Mistral, Gemma 2)
3. OpenAI-Compatible API
4. Embedded Offline DDC Knowledge Base & Heuristic Rules (Zero-config fallback)
"""
import os
import re
import json
import logging
import requests
from typing import Dict, Any, Optional

from .ddc_data import DDC_CLASSES, DDC_DIVISIONS, DDC_SECTIONS, KEYWORD_TO_DDC, lookup_ddc_name
from .cutter import generate_cutter_sanborn, make_call_number

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are a senior library cataloger and Dewey Decimal Classification (DDC) specialist.
Classify the given bibliographic item into the Dewey Decimal Classification (DDC) 23rd Edition.
Assign the most specific and accurate DDC number (include decimal points for sub-disciplines, e.g., 005.133, 616.994, 823.914).
You MUST respond with pure JSON only, without any markdown formatting or extra text.
JSON structure:
{
  "ddc_code": "005.133",
  "category_name": "Specific programming languages",
  "confidence": 0.95,
  "reasoning": "Book discusses Python programming syntax and data structures."
}
"""

class DDCResult:
    def __init__(
        self,
        ddc_code: str,
        category_name: str,
        confidence: float,
        reasoning: str,
        source: str = "offline",
        author: str = "",
        title: str = "",
        call_number_style: str = "cutter",
        call_prefix: str = "",
        pub_year: str = ""
    ):
        self.ddc_code = ddc_code.strip()
        self.category_name = category_name.strip()
        self.confidence = round(float(confidence), 2)
        self.reasoning = reasoning.strip()
        self.source = source
        self.call_prefix = call_prefix.strip()
        self.cutter = generate_cutter_sanborn(author, title, style=call_number_style)
        self.call_number = make_call_number(
            self.ddc_code,
            author,
            title,
            style=call_number_style,
            prefix=self.call_prefix,
            pub_year=pub_year
        )

    def to_dict(self) -> Dict[str, Any]:
        return {
            "ddc_code": self.ddc_code,
            "category_name": self.category_name,
            "confidence": self.confidence,
            "reasoning": self.reasoning,
            "source": self.source,
            "call_prefix": self.call_prefix,
            "cutter": self.cutter,
            "call_number": self.call_number
        }

class DDCClassifierEngine:
    def __init__(
        self,
        provider: str = "auto",
        api_key: Optional[str] = None,
        ollama_url: str = "http://localhost:11434",
        ollama_model: str = "llama3.2",
        openai_url: str = "https://api.openai.com/v1",
        openai_model: str = "gpt-4o-mini",
        call_number_style: str = "cutter",
        call_prefix: str = "",
        include_year: bool = False
    ):
        self.provider = provider
        self.api_key = api_key or os.environ.get("GEMINI_API_KEY") or os.environ.get("OPENAI_API_KEY")
        self.ollama_url = ollama_url.rstrip("/")
        self.ollama_model = ollama_model
        self.openai_url = openai_url.rstrip("/")
        self.openai_model = openai_model
        self.call_number_style = call_number_style
        self.call_prefix = call_prefix.strip()
        self.include_year = include_year
        
        # Availability caches to prevent slow retries on offline/unreachable servers
        self.ollama_available: Optional[bool] = None
        self.gemini_available: Optional[bool] = None
        self.openai_available: Optional[bool] = None
        self.status_message: str = ""

        self._probe_connectivity()

    def _probe_connectivity(self):
        """Pre-flight check to avoid hangs if external server is offline."""
        prov = self.provider.lower()
        if prov == "ollama":
            try:
                # Fast 0.6s probe to check if local Ollama daemon is actively running
                r = requests.get(f"{self.ollama_url}/api/tags", timeout=0.6)
                if r.status_code == 200:
                    self.ollama_available = True
                else:
                    self.ollama_available = False
                    self.status_message = f"Local Ollama returned HTTP {r.status_code}. Automatically classified using embedded DDC 23rd Ed. offline engine."
            except Exception:
                self.ollama_available = False
                self.status_message = "Local Ollama daemon is not running on localhost:11434. Automatically classified using embedded DDC 23rd Ed. rules."
                logger.info(self.status_message)
        elif prov in ("gemini", "auto"):
            if not self.api_key:
                self.gemini_available = False
                if prov == "gemini":
                    self.status_message = "No Gemini API key provided. Classified using embedded DDC 23rd Ed. rules."
            else:
                self.gemini_available = True
        elif prov == "openai":
            if not self.api_key:
                self.openai_available = False
                self.status_message = "No OpenAI API key provided. Classified using embedded DDC 23rd Ed. rules."
            else:
                self.openai_available = True

    def _get_year(self, metadata: Dict[str, str]) -> str:
        return str(metadata.get("pub_year", "")).strip() if self.include_year else ""

    def classify_offline(self, metadata: Dict[str, str]) -> DDCResult:
        """Rule-based and keyword heuristic matching against DDC taxonomy."""
        title = metadata.get("title", "").lower()
        subjects = metadata.get("subjects", "").lower()
        summary = metadata.get("summary", "").lower()
        combined_text = f"{title} {subjects} {summary}"

        matched_ddc = None
        matched_name = None
        best_kw = None
        max_len = 0
        
        for kw, (code, name) in KEYWORD_TO_DDC.items():
            pattern = r'\b' + re.escape(kw) + r'\b'
            if re.search(pattern, combined_text):
                if len(kw) > max_len:
                    matched_ddc = code
                    matched_name = name
                    best_kw = kw
                    max_len = len(kw)

        if matched_ddc:
            return DDCResult(
                ddc_code=matched_ddc,
                category_name=matched_name,
                confidence=0.82,
                reasoning=f"Matched subject keyword '{best_kw}' against DDC taxonomy",
                source="offline_rules",
                author=metadata.get("author", ""),
                title=metadata.get("title", ""),
                call_number_style=self.call_number_style,
                call_prefix=self.call_prefix,
                pub_year=self._get_year(metadata)
            )

        for code, name in DDC_DIVISIONS.items():
            words = [w.lower() for w in re.findall(r'[A-Za-z]{4,}', name)]
            for w in words:
                if re.search(r'\b' + re.escape(w) + r'\b', title):
                    return DDCResult(
                        ddc_code=code,
                        category_name=name,
                        confidence=0.65,
                        reasoning=f"Matched title word '{w}' to DDC division {code}",
                        source="offline_rules",
                        author=metadata.get("author", ""),
                        title=metadata.get("title", ""),
                        call_number_style=self.call_number_style,
                        call_prefix=self.call_prefix,
                        pub_year=self._get_year(metadata)
                    )

        return DDCResult(
            ddc_code="000",
            category_name="General works & computer science",
            confidence=0.30,
            reasoning="No strong keyword match found. Assigned to General Works.",
            source="offline_default",
            author=metadata.get("author", ""),
            title=metadata.get("title", ""),
            call_number_style=self.call_number_style,
            call_prefix=self.call_prefix,
            pub_year=self._get_year(metadata)
        )

    def classify_gemini(self, metadata: Dict[str, str], api_key: str) -> DDCResult:
        """Calls Google Gemini API with fast failover."""
        if self.gemini_available is False:
            return self.classify_offline(metadata)

        user_text = f"""Title: {metadata.get('title', '')}
Author: {metadata.get('author', '')}
Subjects: {metadata.get('subjects', '')}
Summary/Abstract: {metadata.get('summary', '')}
ISBN: {metadata.get('isbn', '')}
Publisher: {metadata.get('publisher', '')}"""

        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
        payload = {
            "contents": [
                {
                    "parts": [
                        {"text": f"{SYSTEM_PROMPT}\n\nItem to classify:\n{user_text}"}
                    ]
                }
            ],
            "generationConfig": {
                "responseMimeType": "application/json",
                "temperature": 0.1
            }
        }

        try:
            resp = requests.post(url, json=payload, timeout=8)
            if resp.status_code != 200:
                logger.warning(f"Gemini API returned {resp.status_code}. Switching entire batch to offline rules.")
                self.gemini_available = False
                return self.classify_offline(metadata)

            data = resp.json()
            candidates = data.get("candidates", [])
            if not candidates:
                self.gemini_available = False
                return self.classify_offline(metadata)

            text = candidates[0]["content"]["parts"][0]["text"]
            parsed = json.loads(text)

            code = str(parsed.get("ddc_code", "000")).strip()
            cat_name = parsed.get("category_name") or lookup_ddc_name(code)
            conf = float(parsed.get("confidence", 0.90))
            reason = parsed.get("reasoning", "Classified via Gemini AI")

            self.gemini_available = True
            return DDCResult(
                ddc_code=code,
                category_name=cat_name,
                confidence=conf,
                reasoning=reason,
                source="gemini_ai",
                author=metadata.get("author", ""),
                title=metadata.get("title", ""),
                call_number_style=self.call_number_style,
                call_prefix=self.call_prefix,
                pub_year=self._get_year(metadata)
            )
        except Exception as e:
            logger.warning(f"Gemini connection failed ({e}). Switching entire batch to offline rules.")
            self.gemini_available = False
            return self.classify_offline(metadata)

    def classify_ollama(self, metadata: Dict[str, str]) -> DDCResult:
        """Calls local Ollama server with fast failover."""
        if self.ollama_available is False:
            return self.classify_offline(metadata)

        user_text = f"""Title: {metadata.get('title', '')}
Author: {metadata.get('author', '')}
Subjects: {metadata.get('subjects', '')}
Summary: {metadata.get('summary', '')}"""

        url = f"{self.ollama_url}/api/generate"
        payload = {
            "model": self.ollama_model,
            "system": SYSTEM_PROMPT,
            "prompt": f"Classify this book in DDC 23rd edition and return JSON:\n{user_text}",
            "format": "json",
            "stream": False,
            "options": {"temperature": 0.1}
        }

        try:
            resp = requests.post(url, json=payload, timeout=3)
            if resp.status_code != 200:
                logger.warning(f"Ollama returned {resp.status_code}. Switching entire batch to offline rules.")
                self.ollama_available = False
                return self.classify_offline(metadata)

            res_data = resp.json()
            parsed = json.loads(res_data.get("response", "{}"))

            code = str(parsed.get("ddc_code", "000")).strip()
            cat_name = parsed.get("category_name") or lookup_ddc_name(code)
            conf = float(parsed.get("confidence", 0.85))
            reason = parsed.get("reasoning", f"Classified via local Ollama ({self.ollama_model})")

            self.ollama_available = True
            return DDCResult(
                ddc_code=code,
                category_name=cat_name,
                confidence=conf,
                reasoning=reason,
                source=f"ollama_{self.ollama_model}",
                author=metadata.get("author", ""),
                title=metadata.get("title", ""),
                call_number_style=self.call_number_style,
                call_prefix=self.call_prefix,
                pub_year=self._get_year(metadata)
            )
        except Exception as e:
            logger.warning(f"Ollama server unavailable at {self.ollama_url}. Switching entire batch to offline rules.")
            self.ollama_available = False
            return self.classify_offline(metadata)

    def classify_openai(self, metadata: Dict[str, str], api_key: str) -> DDCResult:
        """Calls OpenAI-compatible /v1/chat/completions with fast failover."""
        if self.openai_available is False:
            return self.classify_offline(metadata)

        user_text = f"""Title: {metadata.get('title', '')}
Author: {metadata.get('author', '')}
Subjects: {metadata.get('subjects', '')}
Summary: {metadata.get('summary', '')}"""

        url = f"{self.openai_url}/chat/completions"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": self.openai_model,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_text}
            ],
            "response_format": {"type": "json_object"},
            "temperature": 0.1
        }

        try:
            resp = requests.post(url, headers=headers, json=payload, timeout=8)
            if resp.status_code != 200:
                self.openai_available = False
                return self.classify_offline(metadata)

            res_data = resp.json()
            raw_content = res_data["choices"][0]["message"]["content"]
            parsed = json.loads(raw_content)

            code = str(parsed.get("ddc_code", "000")).strip()
            cat_name = parsed.get("category_name") or lookup_ddc_name(code)
            conf = float(parsed.get("confidence", 0.90))
            reason = parsed.get("reasoning", "Classified via OpenAI")

            self.openai_available = True
            return DDCResult(
                ddc_code=code,
                category_name=cat_name,
                confidence=conf,
                reasoning=reason,
                source="openai",
                author=metadata.get("author", ""),
                title=metadata.get("title", ""),
                call_number_style=self.call_number_style,
                call_prefix=self.call_prefix,
                pub_year=self._get_year(metadata)
            )
        except Exception as e:
            self.openai_available = False
            return self.classify_offline(metadata)

    def classify(self, metadata: Dict[str, str]) -> DDCResult:
        """Main classification dispatcher with automatic graceful and fast fallback."""
        provider = self.provider.lower()

        if (provider == "gemini" or (provider == "auto" and self.api_key)) and self.gemini_available is not False:
            try:
                return self.classify_gemini(metadata, self.api_key)
            except Exception as e:
                logger.warning(f"Gemini API error ({e}). Switching to offline rules.")
                self.gemini_available = False

        if provider == "ollama" and self.ollama_available is not False:
            try:
                return self.classify_ollama(metadata)
            except Exception as e:
                logger.warning(f"Ollama error ({e}). Switching to offline rules.")
                self.ollama_available = False

        if provider == "openai" and self.api_key and self.openai_available is not False:
            try:
                return self.classify_openai(metadata, self.api_key)
            except Exception as e:
                logger.warning(f"OpenAI error ({e}). Switching to offline rules.")
                self.openai_available = False

        return self.classify_offline(metadata)
