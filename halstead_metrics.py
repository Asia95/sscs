"""Compute Halstead metrics for a Python file.

What gets counted as an operator

Keywords: def, return, if, else, for, in, while, with, as, try, except, raise, import, from, not, and, or, is, lambda, and so on.
Arithmetic and comparison symbols: + - * / % ** == != < > <= >=
Assignment: = and augmented forms like +=. This includes = in keyword arguments, such as timeout=10.
Punctuation: . (attribute access), , (separator), : (after def, if, dict keys, and so on), ->, @
Brackets: each pair counts as one operator: () for calls and grouping, [] for subscripts and lists, {} for dicts and sets. Only the opening bracket is tallied; the closing one is ignored.

What gets counted as an operand

Names: variables, parameters, function names, module names, attribute names and built-ins. For example, requests, get, log_index, print and ValueError are all operands.
Numbers: 0, 10, 4
Strings: each string literal is one operand. An f-string like f"{REKOR_URL}/log" counts as a single operand. A string that continues over several lines with \ is still one operand.
Constants: True, False, None. These are treated as values, not keywords.

What is ignored

Comments, including commented-out code
Blank lines, indentation and line breaks
Closing brackets ), ], }, because the pair is already counted

How unique items are decided

Two tokens are the same item only if their text is exactly the same. Every log_index in the file is one unique operand, no matter which function it appears in.
Identical string literals are one unique operand. Different strings are different operands.
Uniqueness is counted across the whole file, not per function.

How totals are counted

OP / OD: every occurrence counts. If . appears 40 times, it adds 40 to OP.
UOP / UOD: each distinct operator or operand counts once.

Definitions

Length (LTH) = total number of operators + operands
Vocabulary (VOC) = unique operators + unique operands
Difficulty (DIF) = estimated difficulty of understanding/writing the code
Volume (VOL) = amount of information in the code
Effort (EFF) = mental effort required to create/recreate the code
Time (T) = estimated time needed to implement the code
Bugs (BUG) = estimated number of defects in the code

Formulas

LTH = OP + OD
VOC = UOP + UOD
DIF = (UOP / 2) × (OD / UOD)
VOL = LTH × log₂(VOC)
EFF = DIF × VOL
T = EFF / 18 seconds
BUG = VOL / 3000
"""

import sys
import math
import keyword
import tokenize
from collections import Counter

PAIRS = {"(": "()", "[": "[]", "{": "{}"}
CLOSERS = {")", "]", "}"}
CONSTANTS = {"True", "False", "None"}
SKIP = {
    tokenize.COMMENT,
    tokenize.NL,
    tokenize.NEWLINE,
    tokenize.INDENT,
    tokenize.DEDENT,
    tokenize.ENCODING,
    tokenize.ENDMARKER,
}
FSTART = getattr(tokenize, "FSTRING_START", None)
FEND = getattr(tokenize, "FSTRING_END", None)


def count(path):
    operators, operands = Counter(), Counter()
    with open(path, "rb") as f:
        tokens = list(tokenize.tokenize(f.readline))

    i = 0
    while i < len(tokens):
        tok = tokens[i]
        if tok.type in SKIP:
            pass
        elif FSTART is not None and tok.type == FSTART:
            # Python 3.12+ splits f-strings into pieces; treat the whole
            # f-string as a single string operand.
            depth, start = 1, tok.start
            while depth:
                i += 1
                if tokens[i].type == FSTART:
                    depth += 1
                elif tokens[i].type == FEND:
                    depth -= 1
            operands[f"<fstring@{start[0]}:{start[1]}>"] += 1
        elif tok.type == tokenize.NAME:
            if tok.string in CONSTANTS:
                operands[tok.string] += 1
            elif keyword.iskeyword(tok.string):
                operators[tok.string] += 1
            else:
                operands[tok.string] += 1
        elif tok.type in (tokenize.NUMBER, tokenize.STRING):
            operands[tok.string] += 1
        elif tok.type == tokenize.OP:
            if tok.string in PAIRS:
                operators[PAIRS[tok.string]] += 1
            elif tok.string not in CLOSERS:
                operators[tok.string] += 1
        i += 1
    return operators, operands


def report(path, verbose=False):
    operators, operands = count(path)
    uop, uod = len(operators), len(operands)
    op, od = sum(operators.values()), sum(operands.values())

    lth = op + od
    voc = uop + uod
    dif = (uop / 2) * (od / uod) if uod else 0
    vol = lth * math.log2(voc) if voc else 0
    eff = dif * vol
    time_s = eff / 18
    bug = vol / 3000

    print(f"=== {path} ===")
    print(f"UOP (unique operators) = {uop}")
    print(f"UOD (unique operands)  = {uod}")
    print(f"OP  (total operators)  = {op}")
    print(f"OD  (total operands)   = {od}")
    print()
    print(f"Length     LTH = {op} + {od} = {lth}")
    print(f"Vocabulary VOC = {uop} + {uod} = {voc}")
    print(f"Difficulty DIF = ({uop}/2) * ({od}/{uod}) = {dif:.2f}")
    print(f"Volume     VOL = {lth} * log2({voc}) = {vol:.2f}")
    print(f"Effort     EFF = {dif:.2f} * {vol:.2f} = {eff:.2f}")
    print(f"Time       T   = {eff:.2f} / 18 = {time_s:.2f} seconds")
    print(f"Bugs       BUG = {vol:.2f} / 3000 = {bug:.4f}")
    if verbose:
        print("\nOperators:", dict(operators.most_common()))
        print("Operands: ", dict(operands.most_common()))
    print()


if __name__ == "__main__":
    for p in ["./main.py", "./util.py", "./test.py"]:
        report(p, verbose="-v" in sys.argv)
