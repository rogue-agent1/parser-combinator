#!/usr/bin/env python3
"""parser_combinator — Composable parser combinators library. Zero deps."""

class Result:
    def __init__(self, value, rest, ok=True):
        self.value, self.rest, self.ok = value, rest, ok
    def __repr__(self): return f"{'OK' if self.ok else 'Fail'}({self.value!r})"

def fail(rest): return Result(None, rest, False)

def char(c):
    def p(s): return Result(c, s[1:]) if s and s[0] == c else fail(s)
    return p

def satisfy(pred):
    def p(s): return Result(s[0], s[1:]) if s and pred(s[0]) else fail(s)
    return p

def string(target):
    def p(s): return Result(target, s[len(target):]) if s.startswith(target) else fail(s)
    return p

def regex_match(pattern):
    import re
    def p(s):
        m = re.match(pattern, s)
        return Result(m.group(), s[m.end():]) if m else fail(s)
    return p

def seq(*parsers):
    def p(s):
        results, rest = [], s
        for parser in parsers:
            r = parser(rest)
            if not r.ok: return fail(s)
            results.append(r.value)
            rest = r.rest
        return Result(results, rest)
    return p

def alt(*parsers):
    def p(s):
        for parser in parsers:
            r = parser(s)
            if r.ok: return r
        return fail(s)
    return p

def many(parser):
    def p(s):
        results, rest = [], s
        while True:
            r = parser(rest)
            if not r.ok: break
            results.append(r.value)
            rest = r.rest
        return Result(results, rest)
    return p

def many1(parser):
    def p(s):
        r = many(parser)(s)
        return r if r.ok and r.value else fail(s)
    return p

def map_p(parser, fn):
    def p(s):
        r = parser(s)
        return Result(fn(r.value), r.rest) if r.ok else r
    return p

def between(left, content, right):
    return map_p(seq(left, content, right), lambda v: v[1])

def sep_by(parser, sep):
    def p(s):
        r = parser(s)
        if not r.ok: return Result([], s)
        results, rest = [r.value], r.rest
        while True:
            r2 = seq(sep, parser)(rest)
            if not r2.ok: break
            results.append(r2.value[1])
            rest = r2.rest
        return Result(results, rest)
    return p

def lazy(fn):
    def p(s): return fn()(s)
    return p

# Demo: JSON-like parser
digit = satisfy(str.isdigit)
number = map_p(many1(digit), lambda ds: int(''.join(ds)))
whitespace = many(satisfy(str.isspace))
def tok(parser): return map_p(seq(whitespace, parser, whitespace), lambda v: v[1])

def main():
    # Parse arithmetic
    print("Parser Combinators Demo:\n")
    r = number("42rest")
    print(f"  number('42rest') = {r}")
    r = string("hello")("hello world")
    print(f"  string('hello')('hello world') = {r}")
    csv = sep_by(number, char(','))
    r = csv("1,2,3,4,5")
    print(f"  csv('1,2,3,4,5') = {r}")
    word = map_p(many1(satisfy(str.isalpha)), lambda cs: ''.join(cs))
    r = sep_by(word, seq(char(','), many(char(' '))))("foo, bar, baz")
    print(f"  words('foo, bar, baz') = {r}")
    parens = between(char('('), number, char(')'))
    r = parens("(42)")
    print(f"  parens('(42)') = {r}")

if __name__ == "__main__":
    main()
