"""Offline command understanding for English, Hindi and Marathi (Devanagari or typed in English letters).
Only the person's own words are parsed here - never text produced by an AI model."""
from __future__ import annotations
import re
from dataclasses import dataclass, field

_DEV_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")
_PUNCT = re.compile(r"[^\w\sऀ-ॿ:]", re.UNICODE)


@dataclass(frozen=True)
class Intent:
    name: str
    args: dict = field(default_factory=dict)


def normalize(text: str) -> str:
    return " ".join(_PUNCT.sub(" ", str(text).lower().translate(_DEV_DIGITS)).split())


def strip_wake(text: str, wake_words) -> tuple[bool, str]:
    """Returns (wake word heard, remaining words). The wake word may come with 'hey/hi/ok/अरे/ए'."""
    words = normalize(text).split()
    wake = {normalize(w) for w in wake_words}
    for i, w in enumerate(words[:4]):
        if w in wake:
            return True, " ".join(words[i + 1:])
        if w not in {"hey", "hi", "ok", "okay", "अरे", "ए"}:
            break
    return False, " ".join(words)


# (intent, words/phrases). Checked in order; STOP is first so it always wins.
_RULES = [
    ("stop", ["stop", "halt", "freeze", "ruk", "ruko", "ruk ja", "bas", "thamb", "thamba", "रुक", "रुको", "रुक जा", "बस", "थांब", "थांबा"]),
    ("cancel_reminders", ["cancel reminders", "cancel timers", "cancel all reminders", "cancel all timers",
                          "सब रिमाइंडर रद्द", "सगळ्या आठवणी रद्द"]),
    ("cancel_one", ["cancel reminder", "cancel timer", "रिमाइंडर रद्द", "आठवण रद्द"]),
    ("remind", ["remind", "reminder", "yaad dila", "yaad dilana", "aathvan", "athavan", "याद दिला", "याद दिलाना", "आठवण"]),
    ("timer", ["timer", "टाइमर", "टायमर"]),
    ("forget_hint", ["forget everything", "erase memory", "सब भूल जा", "सगळं विसर"]),
    ("recall", ["what do you remember", "what did i tell you", "kya yaad hai", "kay athavte", "क्या याद है", "काय आठवते", "काय लक्षात आहे"]),
    ("remember", ["remember that", "remember", "yaad rakh", "yaad rakhna", "lakshat thev", "याद रख", "याद रखना", "लक्षात ठेव"]),
    ("turn_left", ["turn left", "go left", "baye mud", "baen mud", "davikade val", "बाएं मुड़", "बाएँ मुड़", "डावीकडे वळ"]),
    ("turn_right", ["turn right", "go right", "daye mud", "daen mud", "ujvikade val", "दाएं मुड़", "दाएँ मुड़", "उजवीकडे वळ"]),
    ("forward", ["go forward", "move forward", "come forward", "forward", "come here", "aage", "aage chal", "aage aa", "pudhe", "pudhe ye",
                 "pudhe ja", "आगे", "आगे चल", "आगे आ", "पुढे", "पुढे ये", "पुढे जा", "इधर आ", "इकडे ये"]),
    ("look_left", ["look left", "baye dekh", "davikade bagh", "बाएं देख", "बाएँ देख", "डावीकडे बघ"]),
    ("look_right", ["look right", "daye dekh", "ujvikade bagh", "दाएं देख", "दाएँ देख", "उजवीकडे बघ"]),
    ("look_up", ["look up", "upar dekh", "var bagh", "ऊपर देख", "वर बघ"]),
    ("look_down", ["look down", "niche dekh", "khali bagh", "नीचे देख", "खाली बघ"]),
    ("look_center", ["look at me", "look straight", "look center", "look centre", "saamne dekh", "samor bagh", "सामने देख", "समोर बघ", "मेरी तरफ देख", "माझ्याकडे बघ"]),
    ("sleep", ["go to sleep", "sleep", "so ja", "zop", "zopa", "सो जा", "झोप", "झोपा"]),
    ("wake", ["wake up", "uth", "uth ja", "utha", "उठ", "उठ जा", "उठा", "जाग"]),
    ("time", ["what time", "time", "kitne baje", "samay", "kiti vajle", "vel kay", "कितने बजे", "समय", "किती वाजले", "वेळ"]),
    ("date", ["what date", "what day", "date", "today", "aaj kya", "tarikh", "aaj kay", "आज क्या", "तारीख", "आज काय", "आज कोणता"]),
    ("joke", ["joke", "chutkula", "vinod", "चुटकुला", "जोक", "विनोद"]),
    ("story", ["story", "kahani", "goshta", "gosht", "कहानी", "गोष्ट"]),
    ("who", ["who are you", "your name", "tum kaun", "tumhara naam", "tu kon", "tuza nav", "तुम कौन", "तुम्हारा नाम", "तू कोण", "तुझं नाव", "तुझे नाव"]),
    ("how", ["how are you", "kaise ho", "kaisi ho", "kasa ahes", "kashi ahes", "कैसे हो", "कैसी हो", "कसा आहेस", "कशी आहेस"]),
    ("status", ["are you ok", "status", "battery", "sab theek", "sagla thik", "सब ठीक", "बैटरी", "सगळं ठीक"]),
    ("thanks", ["thank you", "thanks", "dhanyavad", "shukriya", "धन्यवाद", "शुक्रिया", "आभारी"]),
    ("bye", ["bye", "good night", "alvida", "shubh ratri", "अलविदा", "शुभ रात्रि", "शुभ रात्री", "टाटा"]),
    ("greet", ["hello", "hi", "hey", "namaste", "namaskar", "good morning", "नमस्ते", "नमस्कार", "हेलो", "हाय"]),
]
_UNITS = [(3600, r"hours?|hrs?|ghante|ghanta|taas|tasa|घंटे|घंटा|तास"),
          (60, r"minutes?|mins?|minat|minit|मिनट|मिनिट|मिनिटे|मिनिटांनी|मिनिटं"),
          (1, r"seconds?|secs?|sekand|सेकंड|सेकंद")]
_FILLER = re.compile(r"^(?:me |mujhe |mala |मुझे |मला )?(?:in |after |to |that |ki |ke |baad |bad |nantar |kar |kara |de |dena |बाद |नंतर |की |कि |के |कर |करा |दे |देना )*")
_EXACT_RULES = {"forward", "turn_left", "turn_right", "look_left", "look_right", "look_up", "look_down",
                "look_center", "sleep", "wake", "cancel_reminders", "cancel_one", "recall"}

# -- clock-time reminders: "at 6 pm", "रोज सुबह 8 बजे", "उद्या संध्याकाळी 6 वाजता" ----------
_TOMORROW = ("tomorrow", "कल", "उद्या", "kal", "udya")
_DAY = (r"every day|everyday|daily|every(?= (?:morning|afternoon|evening|night))|हर दिन|हर रोज़|हर रोज|दररोज|रोज़|रोज"
        r"|har din|dararoj|roz|roj|" + "|".join(_TOMORROW))
_PERIODS = {
    "morning": ("morning", "सुबह", "सवेरे", "सकाळी", "subah", "sakali"),
    "afternoon": ("afternoon", "noon", "दोपहर", "दुपारी", "dopahar", "dupari"),
    "evening": ("evening", "शाम", "संध्याकाळी", "shaam", "sham", "sandhyakali"),
    "night": ("tonight", "night", "रात्री", "रात", "raat", "ratri"),
}
_PERIOD = "|".join(word for words in _PERIODS.values() for word in words)
_END = r"(?![\wऀ-ॿ])"
_CLOCK = re.compile(
    r"(?<![\wऀ-ॿ:])"
    rf"(?:(?P<day1>{_DAY}) )?(?:(?:in the )?(?P<p1>{_PERIOD})(?: को)? )?"
    r"(?:(?:at )?(?P<h1>\d{1,2})(?:[: ](?P<m1>\d{2}))? ?(?P<ap>[ap] ?m)" + _END +
    r"|at (?P<h2>\d{1,2})(?:[: ](?P<m2>\d{2}))?(?: o clock)?(?![\wऀ-ॿ:])(?! (?:minutes?|mins?|hours?|seconds?))"
    r"|(?P<h3>\d{1,2})(?:[: ](?P<m3>\d{2}))? ?(?:बजे|वाजता|baje|vajta)" + _END +
    r"|(?P<h4>\d{1,2}):(?P<m4>\d{2})(?![\wऀ-ॿ:]))"
    rf"(?: (?:in the |at )?(?P<p2>{_PERIOD}){_END})?(?: (?P<day2>{_DAY}){_END})?")


def _has(text: str, phrase: str) -> bool:
    return re.search(rf"(?<![\wऀ-ॿ]){re.escape(phrase)}(?![\wऀ-ॿ])", text) is not None


_UNIT_ANY = "|".join(f"(?P<u{scale}>{unit})" for scale, unit in _UNITS)
_PART = re.compile(rf"(\d{{1,4}})\s*(?:{_UNIT_ANY})(?![\wऀ-ॿ])")
_JOIN = re.compile(r"\s*(?:(?:and|और|आणि|aur|ani)\s+)?")


def _find_duration(text: str):
    """-> (seconds, start, end) of the first duration, adding up parts such as '1 hour and 30 minutes'."""
    first = _PART.search(text)
    if not first:
        return None
    total, end, smallest, match = 0, first.start(), None, first
    while match:
        scale = next(scale for scale, _ in _UNITS if match[f"u{scale}"] is not None)
        if smallest is not None and scale >= smallest:
            break                                       # parts must go from larger to smaller units
        total, end, smallest = total + int(match[1]) * scale, match.end(), scale
        match = _PART.match(text, _JOIN.match(text, end).end())
    return total, first.start(), end


def _duration(text: str):
    """-> (seconds, text without the duration)."""
    found = _find_duration(text)
    if not found:
        return None, text
    seconds, start, end = found
    return seconds, " ".join((text[:start] + " " + text[end:]).split())


def _after(text: str, phrases) -> str:
    for phrase in sorted(phrases, key=len, reverse=True):
        m = re.search(rf"(?<![\wऀ-ॿ]){re.escape(phrase)}(?![\wऀ-ॿ])", text)
        if m:
            before, after = text[:m.start()].strip(), text[m.end():].strip()
            strip = lambda part: _FILLER.sub("", part + " ").strip()
            return strip(after) or strip(before)        # Hindi/Marathi put the verb last
    return text


def _clock_reminder(text: str, match, phrases, name: str) -> Intent:
    raw = next(match[k] for k in ("h1", "h2", "h3", "h4") if match[k] is not None)
    hour = int(raw)
    minute = int(match["m1"] or match["m2"] or match["m3"] or match["m4"] or 0)
    half = (match["ap"] or "").replace(" ", "")
    word = match["p1"] or match["p2"]
    period = next((key for key, words in _PERIODS.items() if word in words), None)
    if hour > 23 or minute > 59 or (half and not 1 <= hour <= 12):
        return Intent("remind_unclear")
    either = False
    if half:
        hour = hour % 12 + (12 if half == "pm" else 0)
    elif period == "morning":
        hour = 0 if hour == 12 else hour
    elif period == "afternoon":
        hour = hour + 12 if 1 <= hour <= 6 else hour
    elif period == "evening":
        hour = hour + 12 if 1 <= hour <= 11 else hour
    elif period == "night":
        hour = 0 if hour == 12 else hour + 12 if 6 <= hour <= 11 else hour
    else:
        either = 1 <= hour <= 12 and not raw.startswith("0")
    day = match["day1"] or match["day2"]
    daily = day is not None and day not in _TOMORROW
    tomorrow = day in _TOMORROW
    rest = " ".join((text[:match.start()] + " " + text[match.end():]).split())
    tail = re.search(r"(?:^| )(?:every day|everyday)$", rest)
    if tail:
        daily, rest = True, rest[:tail.start()]
    lead = re.match(r"(?:please )?(?:remind me )?(tomorrow|कल|उद्या)(?![\wऀ-ॿ])", rest)
    if lead:
        tomorrow = True
        rest = " ".join((rest[:lead.start(1)] + rest[lead.end(1):]).split())
    what = _after(rest, phrases) if name == "remind" else ""
    return Intent("remind_at", {"hour": hour, "minute": minute, "either": either, "daily": daily,
                                "tomorrow": tomorrow and not daily,
                                "text": what or ("timer" if name == "timer" else "reminder")})


def _reminder(text: str, phrases, name: str) -> Intent:
    if re.search(r"(?<![\wऀ-ॿ])every \d", text):
        return Intent("remind_unclear")                 # repeats other than daily are not supported
    clock = _CLOCK.search(text)
    duration = _find_duration(text)
    if clock and (not duration or clock.start() < duration[1]):
        return _clock_reminder(text, clock, phrases, name)
    seconds, rest = _duration(text)
    if seconds is None:
        return Intent("remind_unclear")
    what = _after(rest, phrases) if name == "remind" else ""
    return Intent("remind", {"seconds": seconds, "text": what or "timer"})


def _phrases(name: str) -> list[str]:
    return next(phrases for rule, phrases in _RULES if rule == name)


def _request(command: str) -> Intent | None:
    """A reminder or note whose own words contain a stop word ("remind me to stop the stove",
    "remember the bus stop") is still a reminder or note. A sentence that opens with a stop word stops."""
    if any(command == p or command.startswith(p + " ") for p in _phrases("stop")):
        return None
    opens = lambda phrase: re.match(rf"(?:set (?:a |an )?)?{re.escape(phrase)}(?![\wऀ-ॿ])", command)
    for name in ("remind", "timer"):
        phrases = _phrases(name)
        if any(_has(command, p) for p in phrases):
            timed = _find_duration(command) or _CLOCK.search(command)
            if not timed and any(command.endswith(" " + p) for p in _phrases("stop")):
                return None                             # "timer stop" is a stop
            if timed or any(opens(p) or command.endswith(" " + p) for p in phrases):
                return _reminder(command, phrases, name)
    if any(command.startswith(p + " ") for p in _phrases("remember")):
        what = _after(command, _phrases("remember"))
        return Intent("remember", {"text": what}) if what else Intent("remember_unclear")
    return None


def parse(text: str) -> Intent | None:
    t = normalize(text)
    if not t:
        return None
    command = t.removeprefix("please ").removesuffix(" please")
    if command not in _phrases("cancel_reminders") and command not in _phrases("cancel_one"):
        request = _request(command)
        if request:
            return request
    for name, phrases in _RULES:
        if name in _EXACT_RULES:
            if command in phrases:
                return Intent(name)
            continue
        if name == "remember" and not any(command == p or command.startswith(p + " ") for p in phrases):
            continue
        if not any(_has(t, p) for p in phrases):
            continue
        if name in ("remind", "timer"):
            return _reminder(t, phrases, name)
        if name == "remember":
            what = _after(t, phrases)
            return Intent("remember", {"text": what}) if what else Intent("remember_unclear")
        return Intent(name)
    return None
