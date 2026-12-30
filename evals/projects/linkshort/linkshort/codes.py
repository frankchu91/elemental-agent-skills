"""Short codes. A link's code is its numeric ID written in a fixed alphabet."""

ALPHABETS = {
    "base62": "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz",
    "base36": "0123456789abcdefghijklmnopqrstuvwxyz",
}
DEFAULT = "base62"


def encode(link_id, alphabet=DEFAULT):
    chars = ALPHABETS[alphabet]
    if link_id == 0:
        return chars[0]
    out = []
    while link_id:
        link_id, rem = divmod(link_id, len(chars))
        out.append(chars[rem])
    return "".join(reversed(out))


def decode(code, alphabet=DEFAULT):
    chars = ALPHABETS[alphabet]
    link_id = 0
    for c in code:
        link_id = link_id * len(chars) + chars.index(c)
    return link_id
