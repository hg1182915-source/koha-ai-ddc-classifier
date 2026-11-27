"""
Dewey Decimal Classification (DDC) 23rd Edition Knowledge Base
Includes:
- 10 Main Classes (Hundreds)
- 100 Divisions (Tens)
- 1000 Sections (Units) and common granular decimal classifications
- Keyword associations for offline heuristic classification
"""

DDC_CLASSES = {
    "000": "Computer science, information & general works",
    "100": "Philosophy & psychology",
    "200": "Religion",
    "300": "Social sciences",
    "400": "Language",
    "500": "Science",
    "600": "Technology (Applied sciences)",
    "700": "Arts & recreation",
    "800": "Literature",
    "900": "History & geography"
}

DDC_DIVISIONS = {
    # 000 Computer science, information & general works
    "000": "Computer science, knowledge & systems",
    "010": "Bibliographies",
    "020": "Library & information sciences",
    "030": "General encyclopedic works",
    "040": "Unassigned",
    "050": "General serial publications",
    "060": "General organizations & museum science",
    "070": "News media, journalism & publishing",
    "080": "General collections",
    "090": "Manuscripts & rare books",

    # 100 Philosophy & psychology
    "100": "Philosophy",
    "110": "Metaphysics",
    "120": "Epistemology, causation & humankind",
    "130": "Parapsychology & occultism",
    "140": "Specific philosophical schools & viewpoints",
    "150": "Psychology",
    "160": "Philosophical logic",
    "170": "Ethics (Moral philosophy)",
    "180": "Ancient, medieval & eastern philosophy",
    "190": "Modern western & other noneastern philosophy",

    # 200 Religion
    "200": "Religion",
    "210": "Philosophy & theory of religion",
    "220": "The Bible",
    "230": "Christianity & Christian theology",
    "240": "Christian practice & moral theology",
    "250": "Christian pastoral practice & religious orders",
    "260": "Christian organization, social work & worship",
    "270": "History of Christianity & Christian church",
    "280": "Christian denominations & sects",
    "290": "Other religions (Hinduism, Buddhism, Islam, Judaism, Sikhism, Jainism)",

    # 300 Social sciences
    "300": "Social sciences, sociology & anthropology",
    "310": "Collections of general statistics",
    "320": "Political science (Politics & government)",
    "330": "Economics",
    "340": "Law",
    "350": "Public administration & military science",
    "360": "Social problems & services; associations",
    "370": "Education",
    "380": "Commerce, communications & transportation",
    "390": "Customs, etiquette & folklore",

    # 400 Language
    "400": "Language & linguistics",
    "410": "Linguistics",
    "420": "English & Old English languages",
    "430": "German & related languages",
    "440": "French & related languages",
    "450": "Italian, Romanian & related languages",
    "460": "Spanish, Portuguese & Galician languages",
    "470": "Latin & related Italic languages",
    "480": "Classical Greek & related Hellenic languages",
    "490": "Other languages (Sanskrit, Hindi, Arabic, Chinese, etc.)",

    # 500 Science
    "500": "Science",
    "510": "Mathematics",
    "520": "Astronomy & allied sciences",
    "530": "Physics",
    "540": "Chemistry & allied sciences",
    "550": "Earth sciences & geology",
    "560": "Paleontology & paleozoology",
    "570": "Biology & life sciences",
    "580": "Plants (Botany)",
    "590": "Animals (Zoology)",

    # 600 Technology (Applied sciences)
    "600": "Technology",
    "610": "Medicine & health",
    "620": "Engineering & applied operations",
    "630": "Agriculture & related technologies",
    "640": "Home & family management (Hospitality, cooking, hotel management)",
    "650": "Management & auxiliary services (Business, accounting, marketing)",
    "660": "Chemical engineering & related technologies",
    "670": "Manufacturing",
    "680": "Manufacture for specific uses",
    "690": "Construction of buildings",

    # 700 Arts & recreation
    "700": "The arts; fine & decorative arts",
    "710": "Area planning & landscape architecture",
    "720": "Architecture",
    "730": "Sculpture & related arts",
    "740": "Graphic arts & decorative arts",
    "750": "Painting & paintings",
    "760": "Printmaking & prints",
    "770": "Photography, computer art, film, video",
    "780": "Music",
    "790": "Recreational & performing arts (Sports, theater, games)",

    # 800 Literature
    "800": "Literature, rhetoric & criticism",
    "810": "American literature in English",
    "820": "English & Old English literatures",
    "830": "German & related literatures",
    "840": "French & related literatures",
    "850": "Italian, Romanian & related literatures",
    "860": "Spanish, Portuguese & Galician literatures",
    "870": "Latin & related Italic literatures",
    "880": "Classical Greek & related Hellenic literatures",
    "890": "Other literatures (Hindi, Sanskrit, Urdu, Arabic, Chinese literature)",

    # 900 History & geography
    "900": "History, geography & auxiliary disciplines",
    "910": "Geography & travel",
    "920": "Biography, genealogy & insignia",
    "930": "History of ancient world to ca. 499",
    "940": "History of Europe",
    "950": "History of Asia (including India, China, Japan)",
    "960": "History of Africa",
    "970": "History of North America",
    "980": "History of South America",
    "990": "History of other areas (Australasia, Pacific Ocean islands, etc.)"
}

DDC_SECTIONS = {
    # 000
    "001": "Knowledge",
    "002": "The book",
    "003": "Systems",
    "004": "Data processing & computer science",
    "005": "Computer programming, programs & data",
    "005.1": "Programming (Software engineering)",
    "005.13": "Programming languages",
    "005.133": "Specific programming languages (Python, Java, C++, etc.)",
    "005.7": "Data in computer systems",
    "005.74": "Databases & database management",
    "005.756": "Relational databases (SQL)",
    "005.8": "Data security (Cybersecurity)",
    "006": "Special computer methods",
    "006.3": "Artificial intelligence & machine learning",
    "006.31": "Machine learning",
    "006.7": "Multimedia systems (Web design)",
    "020": "Library & information sciences",
    "025": "Library operations (Cataloging, classification, circulation)",
    "025.3": "Bibliographic analysis & control (Cataloging)",
    "025.4": "Subject analysis & indexing (Classification, DDC)",
    "025.04": "Information storage & retrieval systems",
    "070.5": "Publishing",

    # 100
    "150": "Psychology",
    "152": "Sensory perception, movement, emotions",
    "153": "Mental processes & intelligence (Cognition, memory)",
    "155": "Differential & developmental psychology",
    "158": "Applied psychology (Personal improvement, self-help)",
    "170": "Ethics (Moral philosophy)",
    "174": "Occupational ethics (Business ethics, medical ethics)",

    # 200
    "294.5": "Hinduism",
    "294.3": "Buddhism",
    "294.6": "Sikhism",
    "294.4": "Jainism",
    "297": "Islam",

    # 300
    "301": "Sociology & anthropology",
    "302": "Social interaction & social psychology",
    "305": "Groups of people (Gender, age, social classes)",
    "306": "Culture & institutions",
    "320": "Political science",
    "327": "International relations",
    "330": "Economics",
    "332": "Financial economics (Banking, money, investments)",
    "338": "Production (Industry & agriculture economics)",
    "340": "Law",
    "341": "Law of nations (International law)",
    "342": "Constitutional & administrative law",
    "346": "Private law (Civil law, commercial law)",
    "370": "Education",
    "371": "Schools & their activities; special education",
    "378": "Higher education (Colleges & universities)",

    # 500
    "510": "Mathematics",
    "511": "General principles of mathematics",
    "512": "Algebra",
    "515": "Analysis (Calculus, differential equations)",
    "519": "Probabilities & applied mathematics (Statistics)",
    "520": "Astronomy",
    "530": "Physics",
    "540": "Chemistry",
    "551": "Geology, hydrology, meteorology",
    "570": "Biology & life sciences",
    "572": "Biochemistry",
    "576": "Genetics & evolution",

    # 600
    "610": "Medicine & health",
    "611": "Human anatomy",
    "612": "Human physiology",
    "615": "Pharmacology & therapeutics",
    "616": "Diseases (Pathology & internal medicine)",
    "617": "Surgery",
    "618": "Gynecology, obstetrics, pediatrics, geriatrics",
    "620": "Engineering",
    "621": "Applied physics (Mechanical & electrical engineering)",
    "621.3": "Electrical, electronic, electromagnetic, communication engineering",
    "621.382": "Communications engineering (Telecommunications)",
    "621.39": "Computer engineering (Hardware)",
    "624": "Civil engineering",
    "629.2": "Motor land vehicles (Automotive engineering)",
    "630": "Agriculture",
    "641": "Food & drink (Cooking, culinary arts)",
    "647": "Management of public households (Hotel management, hospitality)",
    "647.94": "Multiple dwellings for transients (Hotels, motels, resorts)",
    "647.95": "Eating & drinking places (Restaurants, catering)",
    "650": "Management & auxiliary services",
    "657": "Accounting & bookkeeping",
    "658": "General management",
    "658.1": "Organization & finance",
    "658.3": "Personnel management (Human resources, HR)",
    "658.4": "Executive management (Leadership, strategic planning)",
    "658.8": "Management of marketing (Sales, advertising, consumer behavior)",

    # 700
    "700": "The arts",
    "720": "Architecture",
    "750": "Painting",
    "770": "Photography & computer art",
    "780": "Music",
    "791": "Public performances (Cinema, television, radio)",
    "796": "Athletic & outdoor sports & games",

    # 800
    "808": "Rhetoric & collection of literature",
    "813": "American fiction",
    "821": "English poetry",
    "822": "English drama (Shakespeare)",
    "823": "English fiction (Novels, short stories)",
    "891.43": "Hindi literature",
    "891.2": "Sanskrit literature",

    # 900
    "910": "Geography & travel",
    "915.4": "Geography & travel in India",
    "920": "Biography, genealogy",
    "940.53": "World War II (1939-1945)",
    "954": "History of India & South Asia"
}

# Offline Heuristics Keywords
KEYWORD_TO_DDC = {
    # Computer Science & IT
    "python": ("005.133", "Specific programming languages - Python"),
    "java": ("005.133", "Specific programming languages - Java"),
    "c++": ("005.133", "Specific programming languages - C++"),
    "javascript": ("005.133", "Specific programming languages - JavaScript"),
    "programming": ("005.1", "Programming (Software engineering)"),
    "software engineering": ("005.1", "Programming (Software engineering)"),
    "database": ("005.74", "Databases & database management"),
    "sql": ("005.756", "Relational databases (SQL)"),
    "cybersecurity": ("005.8", "Data security (Cybersecurity)"),
    "computer security": ("005.8", "Data security (Cybersecurity)"),
    "machine learning": ("006.31", "Machine learning"),
    "artificial intelligence": ("006.3", "Artificial intelligence"),
    "deep learning": ("006.31", "Machine learning"),
    "neural network": ("006.31", "Machine learning"),
    "data science": ("005.7", "Data in computer systems"),
    "web development": ("006.7", "Multimedia systems (Web design)"),
    "html": ("006.7", "Multimedia systems (Web design)"),
    "computer science": ("004", "Data processing & computer science"),
    "operating system": ("005.43", "Systems programming - Operating systems"),
    "linux": ("005.432", "Specific operating systems - Linux/Unix"),
    "cloud computing": ("004.6782", "Cloud computing"),

    # Library Science
    "library science": ("020", "Library & information sciences"),
    "cataloging": ("025.3", "Bibliographic analysis & control"),
    "classification": ("025.4", "Subject analysis & indexing"),
    "dewey decimal": ("025.431", "Dewey Decimal Classification"),
    "information retrieval": ("025.04", "Information storage & retrieval systems"),
    "digital library": ("025.00285", "Libraries - Automation & digital applications"),
    "koha": ("025.00285", "Integrated Library Systems - Koha"),

    # Psychology & Philosophy
    "psychology": ("150", "Psychology"),
    "mental health": ("616.89", "Mental disorders / Psychiatry"),
    "self-help": ("158.1", "Personal improvement & analysis"),
    "mindfulness": ("158.13", "Meditation & mindfulness"),
    "philosophy": ("100", "Philosophy"),
    "ethics": ("170", "Ethics (Moral philosophy)"),

    # Religion
    "hinduism": ("294.5", "Hinduism"),
    "gita": ("294.5924", "Bhagavad Gita"),
    "buddhism": ("294.3", "Buddhism"),
    "islam": ("297", "Islam"),
    "quran": ("297.122", "Koran / Quran"),
    "bible": ("220", "The Bible"),
    "christianity": ("230", "Christianity"),
    "sikhism": ("294.6", "Sikhism"),

    # Social Sciences, Politics, Law, Economics
    "sociology": ("301", "Sociology & anthropology"),
    "political science": ("320", "Political science"),
    "politics": ("320", "Political science"),
    "constitution": ("342", "Constitutional law"),
    "economics": ("330", "Economics"),
    "macroeconomics": ("339", "Macroeconomics"),
    "microeconomics": ("338.5", "Microeconomics"),
    "finance": ("332", "Financial economics"),
    "banking": ("332.1", "Banks & banking"),
    "law": ("340", "Law"),
    "education": ("370", "Education"),
    "pedagogy": ("371.102", "Teaching & teachers"),

    # Science & Mathematics
    "mathematics": ("510", "Mathematics"),
    "calculus": ("515", "Analysis (Calculus)"),
    "algebra": ("512", "Algebra"),
    "statistics": ("519.5", "Statistical mathematics"),
    "physics": ("530", "Physics"),
    "quantum": ("530.12", "Quantum mechanics"),
    "chemistry": ("540", "Chemistry"),
    "organic chemistry": ("547", "Organic chemistry"),
    "astronomy": ("520", "Astronomy"),
    "biology": ("570", "Biology & life sciences"),
    "genetics": ("576.5", "Genetics"),
    "botany": ("580", "Plants (Botany)"),
    "zoology": ("590", "Animals (Zoology)"),

    # Technology, Engineering, Medicine, Management
    "medicine": ("610", "Medicine & health"),
    "nursing": ("610.73", "Nursing & medical technicians"),
    "pharmacology": ("615.1", "Drugs & pharmacology"),
    "pathology": ("616.07", "Pathology"),
    "cardiology": ("616.12", "Diseases of the heart"),
    "engineering": ("620", "Engineering"),
    "mechanical engineering": ("621", "Mechanical engineering"),
    "electrical engineering": ("621.3", "Electrical engineering"),
    "electronics": ("621.381", "Electronic engineering"),
    "civil engineering": ("624", "Civil engineering"),
    "agriculture": ("630", "Agriculture"),
    "hospitality": ("647.94", "Hotel management & hospitality"),
    "hotel management": ("647.94", "Hotels, motels, resorts"),
    "culinary": ("641.5", "Cooking"),
    "cooking": ("641.5", "Cooking"),
    "management": ("658", "General management"),
    "human resource": ("658.3", "Human resource management (HRM)"),
    "hr": ("658.3", "Human resource management"),
    "marketing": ("658.8", "Marketing management"),
    "accounting": ("657", "Accounting"),
    "business management": ("658", "General management"),

    # Literature & History
    "poetry": ("808.81", "Poetry collections"),
    "fiction": ("823", "English fiction"),
    "novel": ("823", "English fiction"),
    "drama": ("822", "English drama"),
    "hindi literature": ("891.43", "Hindi literature"),
    "history": ("900", "History & geography"),
    "indian history": ("954", "History of India"),
    "world war": ("940.53", "World War II"),
    "geography": ("910", "Geography & travel"),
}

def lookup_ddc_name(code: str) -> str:
    """Finds the most specific human-readable title for a DDC code."""
    code = code.strip()
    if code in DDC_SECTIONS:
        return DDC_SECTIONS[code]
    
    # Try truncated forms (e.g. 005.133 -> 005.13 -> 005.1 -> 005 -> 000)
    if "." in code:
        parts = code.split(".")
        prefix = parts[0]
        decimals = parts[1]
        for i in range(len(decimals), 0, -1):
            sub = f"{prefix}.{decimals[:i]}"
            if sub in DDC_SECTIONS:
                return DDC_SECTIONS[sub]
        if prefix in DDC_SECTIONS:
            return DDC_SECTIONS[prefix]
        if prefix in DDC_DIVISIONS:
            return DDC_DIVISIONS[prefix]
        main_class = prefix[0] + "00"
        return DDC_CLASSES.get(main_class, "General Schedule")
        
    if code in DDC_DIVISIONS:
        return DDC_DIVISIONS[code]
    main = code[0] + "00" if len(code) >= 1 else "000"
    return DDC_CLASSES.get(main, "General Works")
