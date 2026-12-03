"""Reader for FTB's relaxed SNBT format."""
import re
from pathlib import Path

TOKEN = re.compile(r'''\s+|//[^\n]*|\#[^\n]*|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|[{}\[\]:;,]|[^\s{}\[\]:;,"']+''')
NUMBER = re.compile(r'([+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?)([bBsSlLfFdD]?)\Z')

def unquote(token):
    if token[0] not in "\"'":
        return token
    return re.sub(r'\\(.)', lambda m: {'n':'\n','r':'\r','t':'\t','\\':'\\','"':'"',"'":"'"}.get(m[1], m[0]), token[1:-1])

def loads(source):
    tokens = []
    pos = 0
    while pos < len(source):
        m = TOKEN.match(source, pos)
        if not m:
            raise ValueError(f"Invalid SNBT at offset {pos}")
        pos = m.end()
        t = m.group()
        if not t.isspace() and not t.startswith(('//','#')):
            tokens.append(t)
    i = 0
    def peek():
        return tokens[i] if i < len(tokens) else None
    def take(expected=None):
        nonlocal i
        t = peek()
        if t is None or (expected is not None and t != expected):
            raise ValueError(f"Expected {expected or 'value'}, got {t!r} at token {i}")
        i += 1
        return t
    def value():
        t = take()
        if t == '{':
            result = {}
            while peek() != '}':
                k = take()
                if k in '{}[]:;,':
                    raise ValueError(f"Invalid key {k}")
                take(':')
                k = unquote(k)
                if k in result:
                    raise ValueError(f"Duplicate key {k}")
                result[k] = value()
                if peek() == ',':
                    take(',')
            take('}')
            return result
        if t == '[':
            result = []
            if peek() in ('B','I','L') and i+1 < len(tokens) and tokens[i+1] == ';':
                take()
                take(';')
            while peek() != ']':
                result.append(value())
                if peek() == ',':
                    take(',')
            take(']')
            return result
        if t in ('}',']',':',',',';'):
            raise ValueError(f"Unexpected token {t}")
        if t.startswith(('"',"'")):
            return unquote(t)
        if t.lower() in ('true','false'):
            return t.lower() == 'true'
        m = NUMBER.fullmatch(t)
        if m:
            n, suffix = m.groups()
            return float(n) if suffix.lower() in ('f','d') or '.' in n or 'e' in n.lower() else int(n)
        return t
    result = value()
    if peek() is not None:
        raise ValueError(f"Trailing token {peek()}")
    return result

def load(path):
    return loads(Path(path).read_text(encoding='utf-8-sig'))
