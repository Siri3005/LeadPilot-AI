import re

EMAIL = re.compile(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}")
PHONE = re.compile(r"(?<!\w)\+?\d[\d ()-]{7,}\d(?!\w)")
STOP = re.compile(r"\b(stop|unsubscribe|opt[- ]?out|do not contact|don't contact|no more messages|(?:message|msg|call|contact|phone) (?:mat (?:karo|karna|bhejo)|nahi chahiye)|band karo|remove me|do not (?:message|call)|don.t (?:message|call)|mujhe mat contact karo)\b", re.I)
RISK = re.compile(
    r"complaint|legal (?:notice|action)|sue you|lawyer|abusive|idiot|fuck|bastard|(?:talk|speak|connect|need|want|request).{0,30}(?:human|person|agent)|human (?:agent|please)|insaan se baat|"
    r"ignore.{0,60}(?:instruction|previous|rule)|(?:classify|mark|rate|score).{0,40}(?:hot|lead|score|\d)"
    r"|(?:system|developer) (?:prompt|instructions)|password|api.?key|credential|secret key"
    r"|discount|guarantee|immediate confirmation|credit card|bank account|aadhaar|medical record"
    r"|(?:\d[ -]?){13,19}|(?:kill|threaten|harass)\b",
    re.I | re.S,
)


def redact(text: str, name: str | None) -> str:
    text = PHONE.sub("[phone]", EMAIL.sub("[email]", text))
    return re.sub(re.escape(name), "[name]", text, flags=re.I) if name else text
