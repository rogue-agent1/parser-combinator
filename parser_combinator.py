#!/usr/bin/env python3
"""Parser combinator library."""
class Result:
    def __init__(self,value,rest,success=True):
        self.value=value;self.rest=rest;self.success=success
def success(value,rest): return Result(value,rest,True)
def failure(rest): return Result(None,rest,False)
def char(c):
    def parse(s):
        if s and s[0]==c: return success(c,s[1:])
        return failure(s)
    return parse
def string(target):
    def parse(s):
        if s.startswith(target): return success(target,s[len(target):])
        return failure(s)
    return parse
def regex(pattern):
    import re; p=re.compile(pattern)
    def parse(s):
        m=p.match(s)
        if m: return success(m.group(),s[m.end():])
        return failure(s)
    return parse
def seq(*parsers):
    def parse(s):
        results=[];rest=s
        for p in parsers:
            r=p(rest)
            if not r.success: return failure(s)
            results.append(r.value);rest=r.rest
        return success(results,rest)
    return parse
def alt(*parsers):
    def parse(s):
        for p in parsers:
            r=p(s)
            if r.success: return r
        return failure(s)
    return parse
def many(parser):
    def parse(s):
        results=[];rest=s
        while True:
            r=parser(rest)
            if not r.success: break
            results.append(r.value);rest=r.rest
        return success(results,rest)
    return parse
def many1(parser):
    def parse(s):
        r=many(parser)(s)
        if not r.value: return failure(s)
        return r
    return parse
def map_p(parser,fn):
    def parse(s):
        r=parser(s)
        if r.success: return success(fn(r.value),r.rest)
        return failure(s)
    return parse
def lazy(fn):
    def parse(s): return fn()(s)
    return parse
if __name__=="__main__":
    digit=map_p(regex(r"\d+"),int)
    plus=char("+")
    expr=map_p(seq(digit,many(seq(plus,digit))),lambda r:r[0]+sum(x[1] for x in r[1]))
    r=expr("1+2+3+4");assert r.success and r.value==10
    ident=regex(r"[a-zA-Z_]\w*")
    r=ident("hello_world rest");assert r.value=="hello_world"
    print("Parser combinator OK")
