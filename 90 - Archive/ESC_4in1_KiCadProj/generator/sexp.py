"""Minimal s-expression writer."""
class S(str):
    """Unquoted atom."""

def dump(x, ind=0):
    if isinstance(x, (list, tuple)):
        if all(not isinstance(e, (list, tuple)) for e in x):
            return '(' + ' '.join(dump(e) for e in x) + ')'
        out = '(' + dump(x[0])
        for e in x[1:]:
            out += ('\n' + '\t' * (ind + 1) + dump(e, ind + 1)) if isinstance(e, (list, tuple)) else ' ' + dump(e)
        return out + ')'
    if isinstance(x, S): return str(x)
    if isinstance(x, bool): return 'yes' if x else 'no'
    if isinstance(x, (int, float)):
        return ('%.4f' % x).rstrip('0').rstrip('.')
    return '"' + str(x).replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n') + '"'
