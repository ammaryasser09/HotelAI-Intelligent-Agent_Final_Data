import time
from app.api.services.sign_tickets import create_ticket

AR = {"HELLO": "مرحبا", "ROOM": "أوضة", "PRICE": "سعر", "BREAKFAST": "فطار", "TIME": "ميعاد", "WHERE": "فين",
      "INTERNET": "إنترنت", "CLEAN": "نضافة", "TOWEL": "فوطة", "HELP": "مساعدة", "DOCTOR": "دكتور", "THANK YOU": "شكرًا"}

RAW = {
    ("BREAKFAST", "TIME"): ("ميعاد الفطار", "الفطار بيتقدم كل يوم من 7:00 الصبح لحد 10:30 في مطعم النيل بالدور الأرضي.", None, False),
    ("BREAKFAST", "WHERE"): ("مكان الفطار", "الفطار في مطعم النيل بالدور الأرضي، جنب الاستقبال.", None, False),
    ("ROOM", "PRICE"): ("سعر الأوضة", "سعر الأوضة المزدوجة 2,800 جنيه في الليلة شامل الفطار.", None, False),
    ("INTERNET",): ("الإنترنت", "الواي فاي مجاني في الفندق كله. اسم الشبكة NilePearl-Guest، والباسورد على كارت الأوضة.", None, False),
    ("TOWEL",): ("طلب فوط", "فتحت طلب فوط إضافية لأوضتك. خدمة الغرف هتوصلك خلال 15 دقيقة.", "housekeeping", False),
    ("CLEAN",): ("طلب تنضيف", "فتحت طلب تنضيف للأوضة. فريق الغرف هيجيلك قريب.", "housekeeping", False),
    ("HELP",): ("طلب مساعدة", "فتحت تذكرة طوارئ بأعلى أولوية. فريق الاستقبال والأمن في الطريق ليك. الطوارئ الداخلي: 100.", "emergency", True),
    ("DOCTOR",): ("طلب دكتور", "طلبت دكتور الفندق بأعلى أولوية، وهيوصلك في أقرب وقت. الإسعاف: 123.", "medical", True),
    ("HELLO",): ("تحية", "أهلاً بيك في Nile Pearl Hotel! أقدر أساعدك في إيه؟", None, False),
    ("THANK YOU",): ("شكر", "العفو! لو احتجت أي حاجة تانية أنا هنا.", None, False),
}

INTENTS = {
    frozenset(k): {"gloss": list(k), "question": v[0], "reply": v[1], "dept": v[2], "emergency": v[3]}
    for k, v in RAW.items()
}

TIMEOUT = 20
_state = {"pending": [], "last": 0.0}


def _result(status, message=None, gloss=None):
    return {"status": status, "question": "", "reply": "", "gloss": gloss or [],
            "ticket": None, "emergency": False, "message": message}


def handle_word(word):
    now = time.time()
    if now - _state["last"] > TIMEOUT:
        _state["pending"].clear()
    _state["last"] = now

    pending = _state["pending"]
    pending.append(word)

    intent = INTENTS.get(frozenset(pending))
    if intent is None and len(pending) > 1 and frozenset([word]) in INTENTS:
        pending[:] = [word]
        intent = INTENTS[frozenset([word])]

    if intent:
        pending.clear()
        res = _result("answered", gloss=intent["gloss"])
        res["question"] = intent["question"]
        res["reply"] = intent["reply"]
        res["emergency"] = intent["emergency"]
        if intent["dept"]:
            res["ticket"] = create_ticket(intent["dept"], intent["emergency"])
        return res

    if len(pending) >= 2:
        pending.clear()
        return _result("error", "مفهمتش السؤال. ابدأ من الأول بإشارة جديدة")

    return _result("waiting", f"فهمت: {AR.get(word, word)}. أكمل بإشارة تانية")