"""Finds the code in a model's reply."""
import ast
import re
import textwrap

# An opening fence at the start of a line, up to a closing fence with the same indent, or the end of the reply.
FENCE = re.compile(r"^([ \t]*)(`{3,}|~{3,})[^\n]*\n(.*?)(?:^\1\2[ \t]*$|\Z)", re.S | re.M)


def defines(code, entry):
    try:
        tree = ast.parse(code)
    except (SyntaxError, ValueError):
        return False
    return any(getattr(node, "name", None) == entry
               or any(getattr(t, "id", None) == entry for t in getattr(node, "targets", [])) for node in tree.body)


def extract_code(text, entry):
    """The last block that defines the requested function, else the longest block, else the whole reply."""
    text = text.replace("\r\n", "\n")
    blocks = [textwrap.dedent(m[2]) for m in FENCE.findall(text)]
    answers = [b for b in blocks if defines(b, entry)]
    if answers:
        return answers[-1]
    return max(blocks, key=len) if blocks else text
