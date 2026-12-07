from datetime import datetime
from flask import Flask, request, jsonify, render_template, Response

app = Flask(__name__)

DEFAULT_SESSION = "2026-27"
CREATOR_NAME = "Lav Kush"
BRAND_TITLE = "Vidya Bharti Institute"

BOOKS_BY_CLASS = {
    "Class 6": ["NCERT Curiosity (Science)", "NCERT Ganita Prakash (Maths)", "NCERT Exploring Society (SST)", "NCERT Malhar (Hindi)"],
    "Class 7": ["NCERT Science", "NCERT Ganita", "NCERT Our Pasts / SST", "NCERT Vasant (Hindi)"],
    "Class 8": ["NCERT Science", "NCERT Mathematics", "NCERT Social & Political Life", "NCERT Vasant (Hindi)"],
    "Class 9": ["NCERT Science", "NCERT Ganita Manjari / Maths", "NCERT Contemporary India / SST", "NCERT Kshitij (Hindi)"],
    "Class 10": ["NCERT Science", "NCERT Mathematics", "NCERT Contemporary India / Economics", "NCERT Kshitij (Hindi)"],
    "Class 11": ["NCERT Physics / Chemistry / Bio / Maths", "NCERT Accountancy / Business / Eco", "NCERT Hornbill (English)"],
    "Class 12": ["NCERT Physics / Chemistry / Bio / Maths", "NCERT Accountancy / Business / Eco", "NCERT Flamingo (English)"]
}

GRAMMAR_TOPICS = {
    "sangya": {
        "hi_t": "संज्ञा (Noun) — व्याकरण",
        "en_t": "Noun (संज्ञा) — Grammar",
        "hi_n": "संज्ञा: किसी व्यक्ति, वस्तु, स्थान या भाव के नाम को संज्ञा कहते हैं।\nभेद: व्यक्तिवाचक (लव कुश, दिल्ली), जातिवाचक (पुस्तक, शहर), भाववाचक (ईमानदारी, मिठास)।",
        "en_n": "Noun: Names a person, place, thing, or idea/quality.\nTypes: Proper (Lav Kush, Delhi), Common (book, city), Abstract (honesty, happiness).",
        "hi_q": "प्रश्न 1: संज्ञा किसे कहते हैं?\nउत्तर: व्यक्ति, वस्तु, स्थान या भाव के नाम को संज्ञा कहते हैं। जैसे: पुस्तक, विद्यालय।",
        "en_q": "Q1. What is a noun?\nAns: A noun names a person, place, thing, or idea. Example: book, school."
    },
    "tense": {
        "hi_t": "Tense / काल — व्याकरण व ग्रामर",
        "en_t": "Tense & Kaal — Grammar",
        "hi_n": "काल (Tense) के 3 भेद:\n1. वर्तमान काल: जो अभी हो रहा है या रोज़ होता है (वह पढ़ता है)।\n2. भूतकाल: जो बीत चुका है (उसने लिखा)।\n3. भविष्यकाल: जो आगे होगा (वह पढ़ेगा)।",
        "en_n": "Three Tenses:\n1. Present: Habits or now (He reads daily).\n2. Past: Completed action (He wrote).\n3. Future: Upcoming action (He will read).",
        "hi_q": "प्रश्न 1: काल के तीन भेद कौन-से हैं?\nउत्तर: वर्तमान काल, भूतकाल और भविष्यकाल।",
        "en_q": "Q1. Name the three tenses.\nAns: Present tense, Past tense, and Future tense."
    },
    "samas": {
        "hi_t": "समास — हिन्दी व्याकरण",
        "en_t": "Samas — Hindi Grammar",
        "hi_n": "समास: दो या अधिक शब्दों को मिलाकर एक नया शब्द बनाना समास है।\nउदाहरण: रसोईघर (रसोई के लिए घर), चौराहा (चार राहों का समूह)।",
        "en_n": "Samas: Joining words into a concise compound word.\nExamples: Rasoighar (kitchen room), Chauraha (four roads junction).",
        "hi_q": "प्रश्न 1: 'रसोईघर' का विग्रह क्या है?\nउत्तर: रसोई के लिए घर।",
        "en_q": "Q1. Expand 'Rasoighar'.\nAns: A room meant for cooking/kitchen."
    }
}


def get_medium(medium: str, text: str = "") -> str:
    m = (medium or "").strip().lower()
    if m in ("english", "english medium"):
        return "english"
    if m in ("both", "bilingual", "hindi + english"):
        return "both"
    return "hindi"


def make_lesson(cls: str, subject: str, topic: str, session_year: str, medium: str) -> dict:
    sess = (session_year or DEFAULT_SESSION).strip() or DEFAULT_SESSION
    cls_t = (cls or "Class 9").strip() or "Class 9"
    med = get_medium(medium, f"{subject} {topic}")
    subj_t = (subject or ("सामान्य विषय" if med == "hindi" else "General Subject")).strip()
    topic_t = (topic or ("मुख्य पाठ" if med == "hindi" else "Core Topic")).strip()
    books_str = ", ".join(BOOKS_BY_CLASS.get(cls_t, ["CBSE / NCERT Textbook"]))

    low = f"{subj_t} {topic_t}".lower()
    g_key = None
    if any(k in low for k in ("sangya", "संज्ञा", "noun")):
        g_key = "sangya"
    elif any(k in low for k in ("tense", "काल", "grammar")):
        g_key = "tense"
    elif any(k in low for k in ("samas", "समास", "व्याकरण", "vyakaran")):
        g_key = "samas"

    if g_key:
        g = GRAMMAR_TOPICS[g_key]
        return {
            "notes": g["en_n"] if med == "english" else (f"{g['hi_n']}\n\n{g['en_n']}" if med == "both" else g["hi_n"]),
            "qa": g["en_q"] if med == "english" else (f"{g['hi_q']}\n\n{g['en_q']}" if med == "both" else g["hi_q"]),
            "video_title": g["en_t"] if med == "english" else g["hi_t"],
            "video_slides": [
                {"title": g["hi_t"], "narration": f"{CREATOR_NAME}: {g['hi_t']} ({cls_t}, {sess}).", "bullets": [f"{cls_t} | {sess}", "नियम व उदाहरण", "दाईं ओर सवाल पूछें"]},
                {"title": "अभ्यास / Practice", "narration": "उदाहरण देखें और प्रश्न-उत्तर दोहराएँ।", "bullets": ["नियम पहचानें", "उदाहरण लिखें", "नियमित दोहराएँ"]}
            ],
            "medium": med
        }

    if med == "english":
        notes = f"LAV KUSH EDITION | {BRAND_TITLE} ({sess})\nClass: {cls_t} | Subject: {subj_t} | Topic: {topic_t}\nBooks: {books_str}\n\n1. Concept: Understand '{topic_t}' in {subj_t} ({cls_t}).\n2. Method: Rule -> Example -> Practice -> Revise."
        qa = f"Q1. What is '{topic_t}' in {cls_t}?\nAns: Key topic of {subj_t} ({sess}).\n\nQ2. How to practice '{topic_t}'?\nAns: Read notes, solve examples step by step, and revise."
        slides = [
            {"title": f"Study: {topic_t}", "narration": f"Studying {topic_t} in {subj_t} for {cls_t} ({sess}).", "bullets": [f"{cls_t} | {subj_t}", f"Topic: {topic_t}", f"Session: {sess}"]},
            {"title": "Key Points & Q&A", "narration": f"Review notes and Q&A for {topic_t}.", "bullets": ["Core concept", "Step-by-step practice", "Ask doubt on right"]}
        ]
        return {"notes": notes, "qa": qa, "video_title": f"{cls_t} — {topic_t}", "video_slides": slides, "medium": "english"}

    notes = f"लव कुश एडिशन | {BRAND_TITLE} ({sess})\nकक्षा: {cls_t} | विषय: {subj_t} | पाठ: {topic_t}\nपुस्तकें: {books_str}\n\n1. मुख्य समझ: '{topic_t}' ({subj_t}, {cls_t}) का नियम और उदाहरण समझें।\n2. क्रम: परिभाषा -> मुख्य बिंदु -> उदाहरण -> दोहराव।"
    qa = f"प्रश्न 1: '{topic_t}' का मुख्य महत्व क्या है?\nउत्तर: यह {cls_t} के विषय '{subj_t}' ({sess}) का महत्वपूर्ण पाठ है।\n\nप्रश्न 2: इसे पक्का कैसे करें?\nउत्तर: नोट्स पढ़ें, उदाहरण देखें और प्रश्न-उत्तर का अभ्यास करें।"
    slides = [
        {"title": f"पाठ: {topic_t}", "narration": f"{cls_t} के विषय {subj_t} में {topic_t} पढ़ाया जा रहा है।", "bullets": [f"{cls_t} | {subj_t}", f"पाठ: {topic_t}", f"सत्र: {sess}"]},
        {"title": "नोट्स व प्रश्न-उत्तर", "narration": f"{topic_t} के नोट्स और प्रश्न-उत्तर देखें।", "bullets": ["मुख्य नियम", "चरणबद्ध अभ्यास", "दाईं ओर सवाल पूछें"]}
    ]
    return {"notes": notes, "qa": qa, "video_title": f"{cls_t} — {topic_t}", "video_slides": slides, "medium": "hindi"}


def make_answer(question: str, session_year: str, medium: str) -> dict:
    sess = (session_year or DEFAULT_SESSION).strip() or DEFAULT_SESSION
    q = (question or "").strip()
    med = get_medium(medium, q)
    low = q.lower()

    for k in ("sangya", "tense", "samas"):
        if k in low or (k == "sangya" and "संज्ञा" in q) or (k == "tense" and "काल" in q) or (k == "samas" and ("समास" in q or "व्याकरण" in q)):
            g = GRAMMAR_TOPICS[k]
            return {
                "notes": g["en_n"] if med == "english" else g["hi_n"],
                "qa": g["en_q"] if med == "english" else g["hi_q"],
                "video_title": g["en_t"] if med == "english" else g["hi_t"],
                "video_slides": [{"title": g["hi_t"], "narration": g["hi_t"], "bullets": ["नियम समझें", "उदाहरण देखें"]}],
                "medium": med
            }

    if any(w in low for w in ("paint", "word", "excel", "powerpoint", "ppt")):
        if "excel" in low:
            hi_n, en_n = "Excel: Rows व Columns से Cell बनता है। सूत्र '=' से शुरू होते हैं, जैसे =SUM(A1:A5), =AVERAGE(A1:A5)।", "Excel: Rows and columns make cells. Formulas start with '=', e.g. =SUM(A1:A5), =AVERAGE(A1:A5)."
        elif "word" in low:
            hi_n, en_n = "MS Word: दस्तावेज़ व नोट्स के लिए। Bold: Ctrl+B, Italic: Ctrl+I, Underline: Ctrl+U, Save: Ctrl+S।", "MS Word: For documents & notes. Bold: Ctrl+B, Italic: Ctrl+I, Underline: Ctrl+U, Save: Ctrl+S."
        elif "powerpoint" in low or "ppt" in low:
            hi_n, en_n = "PowerPoint: प्रेजेंटेशन स्लाइड्स के लिए। नई स्लाइड: Ctrl+M, Slide Show: F5।", "PowerPoint: For slide presentations. New slide: Ctrl+M, Slide Show: F5."
        else:
            hi_n, en_n = "MS Paint: ड्राइंग, Shapes, Fill Color, Crop व Resize के लिए। Undo: Ctrl+Z, Save: Ctrl+S।", "MS Paint: For drawing, shapes, fill color, crop & resize. Undo: Ctrl+Z, Save: Ctrl+S."
        return {
            "notes": en_n if med == "english" else hi_n,
            "qa": ("Q1. How to practice?\nAns: Open the app, follow steps, and use shortcuts." if med == "english" else "प्रश्न 1: प्रैक्टिकल कैसे करें?\nउत्तर: ऐप खोलकर स्टेप-बाय-स्टेप अभ्यास करें और शॉर्टकट आज़माएँ।"),
            "video_title": "Computer Lab",
            "video_slides": [{"title": "Computer Guide", "narration": "Step-by-step computer practice.", "bullets": ["ऐप खोलें", "स्टेप आज़माएँ", "शॉर्टकट याद रखें"]}],
            "medium": med
        }

    if not q:
        q = "कैसे पढ़ें और अभ्यास करें?" if med != "english" else "How to study and practice?"

    hi_a = f"लव कुश मार्गदर्शन ({sess}): '{q}' को सरल चरणों में समझें — मूल नियम पढ़ें, उदाहरण देखें और अभ्यास करें।"
    en_a = f"Lav Kush Guide ({sess}): Understand '{q}' step by step — read the rule, check an example, and practice."
    return {
        "notes": en_a if med == "english" else hi_a,
        "qa": (f"Q1: {q}\nAns: {en_a}" if med == "english" else f"प्रश्न 1: {q}\nउत्तर: {hi_a}"),
        "video_title": "Study Mentor",
        "video_slides": [{"title": "Guidance", "narration": en_a if med == "english" else hi_a, "bullets": ["नियम समझें", "अभ्यास करें", "सवाल पूछें"]}],
        "medium": med
    }


@app.route("/")
def home():
    yr = datetime.now().year
    start = max(2026, yr - 1)
    sessions = [f"{y}-{str(y + 1)[-2:]}" for y in range(start, start + 5)]
    if DEFAULT_SESSION not in sessions:
        sessions.insert(0, DEFAULT_SESSION)
    return render_template("index.html", sessions=sessions, default_session=DEFAULT_SESSION)


@app.route("/session-info", methods=["POST"])
def session_info():
    d = request.get_json(silent=True) or {}
    sess = (d.get("session_year") or DEFAULT_SESSION).strip() or DEFAULT_SESSION
    cls_n = (d.get("class_name") or "Class 9").strip() or "Class 9"
    return jsonify({"session": sess, "books": BOOKS_BY_CLASS.get(cls_n, ["CBSE / NCERT Textbook"])})


@app.route("/start-class", methods=["POST"])
def start_class():
    d = request.get_json(silent=True) or {}
    return jsonify(make_lesson(
        d.get("class_name", ""),
        d.get("subject", ""),
        d.get("topic", ""),
        d.get("session_year", DEFAULT_SESSION),
        d.get("medium", "hindi")
    ))


@app.route("/ask-computer", methods=["POST"])
def ask_computer():
    d = request.get_json(silent=True) or {}
    return jsonify(make_answer(
        d.get("question", ""),
        d.get("session_year", DEFAULT_SESSION),
        d.get("medium", "hindi")
    ))


@app.route("/sitemap.xml")
def sitemap():
    xml = """<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url><loc>http://127.0.0.1:5000/</loc><changefreq>weekly</changefreq><priority>1.0</priority></url>
</urlset>"""
    return Response(xml, mimetype="application/xml")


if __name__ == "__main__":
    app.run(debug=True)