import re

from config import ALLOWED_CPU_MODELS, MOBO_CHIPSETS

RAM_EXCLUDE = ("sodimm", "so-dimm", "ecc", "registered", "laptop")


def classify_ram(name: str) -> bool:
    n = name.lower()
    if "ddr5" not in n:
        return False
    if any(x in n for x in RAM_EXCLUDE):
        return False
    collapsed = re.sub(r"\s+", "", n)
    if "64gb" in collapsed or "2x32gb" in collapsed:
        return False
    if re.search(r"2x16gb", collapsed):
        return True
    if re.search(r"(?<!x)32gb", collapsed):
        return True
    return False


def classify_cpu(name: str) -> str | None:
    n = name.upper().replace(" ", "")
    if "CONFIG" in n:
        return None
    for model in ALLOWED_CPU_MODELS:
        if model.replace(" ", "") in n:
            return model
    return None


def classify_motherboard(name: str) -> str | None:
    n = name.upper()
    if "CONFIG" in n:
        return None
    for chip in MOBO_CHIPSETS:
        if re.search(rf"\b{chip}\b", n):
            return chip
    return None


def classify(name: str) -> str | None:
    if not name:
        return None
    if classify_ram(name):
        return "ram"
    if classify_cpu(name):
        return "cpu"
    if classify_motherboard(name):
        return "motherboard"
    return None
