# Search terms sent to each retailer. Edit these to widen/narrow what gets checked.
SEARCH_TERMS = {
    "ram": [
        "DDR5 32GB",
        "DDR5 2x16GB",
    ],
    "cpu": [
        "9800X3D",
        "7900X3D",
        "9900X3D",
        "9950X3D",
    ],
    "motherboard": [
        "AM5 moderkort B650",
        "AM5 moderkort X670",
        "AM5 moderkort X870",
        "AM5 moderkort B850",
    ],
}

# Minimum CPU tier you're willing to buy (chosen to pair with an RX 9070 XT).
# Add/remove model names here to widen or narrow matches.
ALLOWED_CPU_MODELS = ["9800X3D", "7900X3D", "9900X3D", "9950X3D", "7950X3D"]

# AM5 chipsets considered a match for "motherboard". Longest names first so
# e.g. "B650E" is checked before the substring "B650".
MOBO_CHIPSETS = ["B650E", "B650", "X670E", "X670", "X870E", "X870", "B850E", "B850"]
