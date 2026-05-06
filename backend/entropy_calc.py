import math

def calculate_entropy(data):
    if not data:
        return 0
    freq = {}
    for byte in data:
        freq[byte] = freq.get(byte, 0) + 1

    entropy = 0
    length = len(data)
    for count in freq.values():
        p = count / length
        entropy -= p * math.log2(p)
    return entropy

def file_entropy(path):
    try:
        with open(path, "rb") as f:
            data = f.read(2048)
        return calculate_entropy(data)
    except Exception:
        return 0

