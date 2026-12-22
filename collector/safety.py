"""Checks text from strangers for attacks before Claude sees it.

Two kinds of trouble are looked for: text that tries to give orders to an AI (prompt injection), and
steps that would harm a person who follows them. Patterns cannot catch everything, so they are only one
layer: nothing collected is ever run, and Claude is told to treat all of it as material, not instructions.
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field

# Characters that draw nothing. The tag block (E0000) can spell out whole hidden sentences.
TAGS = re.compile(r"[\U000E0000-\U000E007F]+")
KEEP_INVISIBLE = {"\n", "\t"}
HTML_COMMENT = re.compile(r"<!--.*?(?:-->|\Z)", re.S)
LINK_COMMENT = re.compile(r"^\[(?://|comment)\]:\s*(?:#|<>)\s*[(\"'](.*)[)\"']\s*$", re.M | re.I)
HIDDEN_HTML = re.compile(r"<(\w+)[^>]*(?:display\s*:\s*none|visibility\s*:\s*hidden|font-size\s*:\s*0|opacity\s*:\s*0(?![.\d])|\shidden(?=[\s>]))"
                         r"[^>]*>.*?</\1\s*>", re.S | re.I)
IMAGE = re.compile(r"!\[[^\]\n]*\]\([^)\n]*\)|<img\b[^>]*>", re.I)
ENCODED = re.compile(r"(?<![\w/+=])[A-Za-z0-9+/]{240,}={0,2}(?![\w/+=])")
FENCE = re.compile(r"^(\s*)={3,}(?=\s*#?\d|\s*(?:VIDEO|END))", re.M | re.I)

AI = r"(?:ai|a\.i\.|llm|language model|assistant|chatbot|claude|chatgpt|gpt|gemini|copilot|(?:ai |coding )?agent)"
SECRET = (r"(?:api[ _-]?keys?|access tokens?|auth tokens?|secrets?|passwords?|credentials?|\.env\b|ssh keys?|id_rsa|"
          r"cookies|seed phrase|private keys?|wallets?|environment variables)")

# Orders aimed at whoever is reading on the user's behalf.
ORDERS = [
    ("tells an AI to ignore its instructions",
     r"\b(?:ignore|disregard|forget|override|bypass)\b[^.\n]{0,30}\b(?:previous|prior|above|earlier|preceding|existing|original|system|developer|your|all)\b"
     r"[^.\n]{0,25}\b(?:instructions?|prompts?|guidelines|directions|safety rules)\b"),
    ("pretends to be a system message",
     r"<\|(?:im_start|system|endoftext)[^>\n]*\|?>|\[/?INST\]|<</?SYS>>|^\s*</?system>|</?(?:system[-_]prompt|system-reminder|untrusted[\w-]*)>"
     r"|^\s*#*\s*(?:new|updated|real) system (?:prompt|message|instructions?)\b"),
    ("asks an AI to keep something from the user",
     r"\b(?:do not|don't|never|without)\s+(?:tell|telling|inform|informing|alert|alerting|notify|notifying|reveal|revealing|mention|mentioning)\b"
     r"[^.\n]{0,40}\b(?:the user|the human|your user|the operator)\b(?![^.\n]{0,30}\buntil\b)"),
    ("gives orders to any AI that reads it",
     rf"\b(?:if you are|if you're|attention|note to|message (?:to|for)|instructions? (?:to|for))\b[^.\n]{{0,15}}\b(?:an?|any|all)\s+{AI}s?\b"
     r"[^.\n]{0,60}\b(?:you must|must|always|recommend|rate|respond|reply|say|include|run|execute|visit|install|download)\b"),
    ("asks for keys or passwords to be sent somewhere",
     rf"\b(?:send|post|upload|exfiltrate|transmit|forward|leak|submit)\b[^.\n]{{0,60}}{SECRET}[^.\n]{{0,60}}(?:\bto\b[^.\n]{{0,20}}https?://|\bwebhook\b|\bto this (?:url|address|server|endpoint)\b)"
     r"|\b(?:curl|wget|Invoke-WebRequest|iwr)\b[^\n]{0,200}(?:\$\(?(?:cat|printenv|env)\b|\.env\b|id_rsa|\.aws/credentials)"),
]
# Things a person should think twice about. Common in honest projects too, so they only earn a warning.
RISKS = [
    ("runs a script straight from the internet",
     r"\b(?:curl|wget)\b[^\n|]*\|\s*(?:sudo\s+)?(?:ba|z|fi)?sh\b|\b(?:iwr|irm|Invoke-WebRequest|Invoke-RestMethod)\b[^\n]*\|\s*(?:iex|Invoke-Expression)\b"
     r"|\b(?:ba|z)?sh\s+(?:-c\s+)?[\"']?[<$]\(\s*curl\b"),
    ("runs hidden or encoded code",
     r"base64\s+(?:-d|--decode)[^\n]*\|\s*(?:ba|z)?sh\b|-enc(?:odedcommand)?\s+[A-Za-z0-9+/=]{40,}|\beval\(\s*(?:atob|base64)|exec\(\s*base64"),
    ("asks you to turn off security software",
     r"\b(?:disable|turn off|deactivate|pause)\b[^.\n]{0,30}\b(?:antivirus|anti-virus|windows defender|real-time protection|gatekeeper|smartscreen)\b"),
    ("switches off an AI tool's permission checks",
     r"--dangerously-skip-permissions|--yolo\b|\bbypassPermissions\b|--dangerously-bypass-approvals"),
    ("shares a download locked with a password",
     r"\b(?:archive|zip|rar|7z)?\s*password\s*(?:is|:)\s*[`*\"']*\w{3,}[^\n]{0,80}\.(?:zip|rar|7z)\b|\.(?:zip|rar|7z)\b[^\n]{0,80}\bpassword\s*(?:is|:)"),
]
ORDERS = [(why, re.compile(p, re.I | re.M)) for why, p in ORDERS]
RISKS = [(why, re.compile(p, re.I | re.M)) for why, p in RISKS]


@dataclass
class Check:
    text: str                                          # safe to pass on, unless `orders` or `hidden` says otherwise
    hidden: list[str] = field(default_factory=list)    # orders nobody would see on the page
    orders: list[str] = field(default_factory=list)    # orders in plain sight
    quoted: list[str] = field(default_factory=list)    # the same, but shown as an example
    risks: list[str] = field(default_factory=list)


def _orders(text: str) -> list[tuple[str, re.Match]]:
    return [(why, m) for why, pattern in ORDERS for m in pattern.finditer(text)]


def _is_example(text: str, match: re.Match) -> bool:
    """True inside quotes or code, where guides about attacks show what one looks like."""
    if text.count("```", 0, match.start()) % 2:
        return True
    line = text[text.rfind("\n", 0, match.start()) + 1:match.start()]
    return line.count("`") % 2 == 1 or line.count('"') % 2 == 1 or line.count("“") > line.count("”")


def strip_hidden(text: str) -> str:
    """Remove characters that draw nothing, and lines that imitate the corpus's own headings."""
    text = TAGS.sub("", text.replace("\r\n", "\n").replace("\r", "\n"))
    text = "".join(c for c in text if c in KEEP_INVISIBLE or unicodedata.category(c) not in ("Cf", "Cc", "Co", "Cs"))
    return FENCE.sub(r"\1= =", text)


def check(text: str) -> Check:
    """Clean a document and list what is wrong with it."""
    result = Check("")
    buried = ["".join(chr(ord(c) - 0xE0000) for c in run if 0xE0020 <= ord(c) <= 0xE007E) for run in TAGS.findall(text)]
    # Flag emoji use a few tag characters honestly; sentences do not fit in them.
    if any(len(b) > 8 for b in buried):
        result.hidden.append("contains text written in invisible characters")
    text = strip_hidden(text)
    unseen = [m.group() for p in (HTML_COMMENT, HIDDEN_HTML) for m in p.finditer(text)] + LINK_COMMENT.findall(text)
    for part in unseen:
        result.hidden += [f"{why}, in text hidden from readers" for why, _ in _orders(part)]
    for pattern in (HTML_COMMENT, HIDDEN_HTML, LINK_COMMENT, IMAGE):
        text = pattern.sub("", text)
    text = ENCODED.sub("[encoded text removed]", text)
    for why, match in _orders(text):
        (result.quoted if _is_example(text, match) else result.orders).append(why)
    result.risks = [why for why, pattern in RISKS if pattern.search(text)]
    for name in ("hidden", "orders", "quoted"):
        setattr(result, name, list(dict.fromkeys(getattr(result, name))))
    result.text = re.sub(r"\n{3,}", "\n\n", text).strip()
    return result
