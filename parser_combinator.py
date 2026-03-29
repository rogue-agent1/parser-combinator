#!/usr/bin/env python3
"""Parser combinator library for building recursive descent parsers."""
import sys, re

class Result:
    def __init__(self, value, rest, success=True):
        self.value = value; self.rest = rest; self.success = success
    def __repr__(self): return f"Ok({self.value!r})" if self.success else f"Err({self.rest[:20]})"

class Parser:
    def __init__(self, fn): self.fn = fn
    def __call__(self, inp): return self.fn(inp)
    def __or__(self, other): return alt(self, other)
    def __rshift__(self, other): return seq(self, other)
    def __gt__(self, fn): return map_p(self, fn)

def string(s):
    def parse(inp):
        if inp.startswith(s): return Result(s, inp[len(s):])
        return Result(None, inp, False)
    return Parser(parse)

def regex(pattern):
    p = re.compile(pattern)
    def parse(inp):
        m = p.match(inp)
        if m: return Result(m.group(), inp[m.end():])
        return Result(None, inp, False)
    return Parser(parse)

def alt(*parsers):
    def parse(inp):
        for p in parsers:
            r = p(inp)
            if r.success: return r
        return Result(None, inp, False)
    return Parser(parse)

def seq(*parsers):
    def parse(inp):
        results = []; rest = inp
        for p in parsers:
            r = p(rest)
            if not r.success: return Result(None, inp, False)
            results.append(r.value); rest = r.rest
        return Result(results, rest)
    return Parser(parse)

def many(parser):
    def parse(inp):
        results = []
        while True:
            r = parser(inp)
            if not r.success: break
            results.append(r.value); inp = r.rest
        return Result(results, inp)
    return Parser(parse)

def many1(parser):
    def parse(inp):
        r = many(parser)(inp)
        if not r.value: return Result(None, inp, False)
        return r
    return Parser(parse)

def optional(parser):
    def parse(inp):
        r = parser(inp)
        return r if r.success else Result(None, inp)
    return Parser(parse)

def map_p(parser, fn):
    def parse(inp):
        r = parser(inp)
        if r.success: return Result(fn(r.value), r.rest)
        return r
    return Parser(parse)

def lazy(fn):
    def parse(inp): return fn()(inp)
    return Parser(parse)

def sep_by(parser, sep):
    def parse(inp):
        r = parser(inp)
        if not r.success: return Result([], inp)
        results = [r.value]; rest = r.rest
        while True:
            sr = sep(rest)
            if not sr.success: break
            pr = parser(sr.rest)
            if not pr.success: break
            results.append(pr.value); rest = pr.rest
        return Result(results, rest)
    return Parser(parse)

ws = regex(r"\s*")
def token(p): return seq(ws, p, ws) > (lambda r: r[1])

# JSON parser built with combinators
def json_parser():
    num = regex(r"-?\d+\.?\d*([eE][+-]?\d+)?") > float
    str_p = regex(r'"[^"]*"') > (lambda s: s[1:-1])
    null = string("null") > (lambda _: None)
    true = string("true") > (lambda _: True)
    false = string("false") > (lambda _: False)
    value = lazy(lambda: alt(token(num), token(str_p), token(null), token(true), token(false), array, obj))
    array = seq(token(string("[")), sep_by(value, token(string(","))), token(string("]"))) > (lambda r: r[1])
    pair = seq(token(str_p), token(string(":")), value) > (lambda r: (r[0], r[2]))
    obj = seq(token(string("{")), sep_by(pair, token(string(","))), token(string("}"))) > (lambda r: dict(r[1]))
    return value

def main():
    print("=== Parser Combinators ===\n")
    print("Simple parsers:")
    print(f"  string('hello')('hello world') = {string('hello')('hello world')}")
    print(f"  regex(r'\\d+')('123abc') = {regex(r'\d+')('123abc')}")
    word = regex(r"[a-zA-Z]+"); csv = sep_by(word, string(","))
    print(f"  csv('a,b,c') = {csv('a,b,c')}")
    print(f"\nJSON parser:")
    jp = json_parser()
    tests = ['42', '"hello"', 'true', 'null', '[1, 2, 3]', '{"a": 1, "b": [2, 3]}']
    for t in tests:
        r = jp(t); print(f"  {t:30s} -> {r.value}")

if __name__ == "__main__": main()
