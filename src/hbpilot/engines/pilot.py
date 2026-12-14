"""Honey Badger PILOT: a small, independent Python interpreter."""
import re
import random
from dataclasses import dataclass

class PilotError(Exception):
    pass

@dataclass(frozen=True)
class Instruction:
    line: int
    op: str
    arg: str

def compile_source(source):
    code=[]; labels={}
    for n, raw in enumerate(source.splitlines(),1):
        s=raw.strip()
        if not s or s.startswith(';'): continue
        if s.startswith('%'):
            label, sep, rest=s[1:].partition(':')
            label=label.strip().upper()
            if not re.fullmatch(r'[A-Z0-9_]+',label) or label in labels:
                raise PilotError(f'Line {n}: invalid or duplicate label')
            labels[label]=len(code)
            if not sep or not rest.strip(): continue
            s=rest.strip()
        op, sep, arg=s.partition(':')
        op=op.upper().strip()
        if not sep or op not in {'T','A','M','Y','N','J','U','R','E','B','Z','C','X','REM','Q','S'}:
            raise PilotError(f'Line {n}: unknown statement {op}')
        code.append(Instruction(n,op,arg))
    return code,labels

class Machine:
    def __init__(self,source,write=print,read=input,legacy=False, *, max_steps=100000, rng=None):
        self.code,self.labels=compile_source(source)
        self.write=write; self.read=read; self.legacy=legacy
        if not isinstance(max_steps,int) or max_steps < 1:
            raise PilotError('Execution limit must be a positive integer')
        self.max_steps=max_steps
        self.rng=random.Random() if rng is None else rng
        self.pc=0; self.done=False; self.matched=False
        self.answer=''; self.variables={}; self.stack=[]; self.steps=0
    def expand(self,s):
        if self.legacy: return s
        return re.sub(r'\$\{([A-Za-z_][A-Za-z0-9_]*)\}',lambda m:str(self.variables.get(m[1].upper(),'')),s)
    def jump(self,label):
        label=label.strip().upper().lstrip('%')
        if label not in self.labels: raise PilotError(f'Unknown label {label}')
        self.pc=self.labels[label]
    def value(self,s):
        s=s.strip().upper()
        if re.fullmatch(r'[+-]?\d+',s):
            if len(s.lstrip('+-'))>1000: raise PilotError('Numeric literal too large')
            return int(s)
        if re.fullmatch(r'[A-Z_][A-Z0-9_]*',s):
            v=self.variables.get(s,0)
            try: return int(v)
            except (ValueError,TypeError): raise PilotError(f'{s} is not numeric')
        raise PilotError(f'Invalid numeric operand {s!r}')
    def expression(self,source):
        # Small integer-only grammar: no eval, attributes or function calls.
        tokens=re.findall(r'[0-9]+|[A-Za-z_][A-Za-z0-9_]*|[^\s]',source)
        if len(tokens)>256:
            raise PilotError('Arithmetic expression too long')
        i=0
        def parse(min_precedence=0,depth=0):
            nonlocal i
            if depth>64 or i>=len(tokens):
                raise PilotError('Invalid arithmetic expression')
            token=tokens[i]; i+=1
            if token in ('+','-'):
                result=parse(3,depth+1)
                if token=='-': result=-result
            elif token=='(':
                result=parse(0,depth+1)
                if i>=len(tokens) or tokens[i]!=')':
                    raise PilotError('Missing closing parenthesis')
                i+=1
            else:
                result=self.value(token)
            while i<len(tokens):
                op=tokens[i]; precedence={'+':1,'-':1,'*':2,'/':2}.get(op,-1)
                if precedence<min_precedence: break
                i+=1
                rhs=parse(precedence+1,depth+1)
                if op=='/' and rhs==0: raise PilotError('Division by zero')
                if op=='+': result+=rhs
                elif op=='-': result-=rhs
                elif op=='*': result*=rhs
                else: result//=rhs
                if result.bit_length()>4096:
                    raise PilotError('Numeric result too large')
            return result
        result=parse()
        if i!=len(tokens): raise PilotError('Invalid arithmetic expression')
        return result
    def name(self,s):
        s=s.strip().upper().lstrip('#$')
        if not re.fullmatch(r'[A-Z_][A-Z0-9_]*',s): raise PilotError('Invalid variable name')
        return s
    def execute(self,op,arg):
        while op in ('Y','N') and not self.legacy:
            if self.matched!=(op=='Y'): return
            inner,sep,arg=arg.partition(':')
            if not sep: raise PilotError('Conditional requires a statement, e.g. Y:T:Yes')
            op=inner.strip().upper()
        if self.legacy and op not in {'T','A','E','J','B','Z'}:
            raise PilotError(f'{op}: not yet qualified in historical subset')
        if op=='T':
            if self.legacy and any(c in arg for c in '#$'): raise PilotError('Historical variable substitution not qualified')
            self.write(self.expand(arg))
        elif op=='A':
            if self.legacy and arg: raise PilotError('Historical subset accepts A: only')
            name=self.name(arg) if arg.strip() else 'ANSWER'
            try: self.answer=self.read('Input: ')
            except EOFError as e: raise PilotError('End of input') from e
            if self.answer is None: raise PilotError('Input cancelled')
            self.variables[name]=self.answer; self.variables['ANSWER']=self.answer
            if self.legacy: self.write('')
        elif op=='M':
            self.matched=any(self.answer.casefold().startswith(x.strip().casefold()) for x in arg.split(',') if x.strip())
        elif op in ('B','Z'):
            name=self.name(arg)
            self.variables[name]=0 if op=='Z' else (self.value(name)+1)%100 if self.legacy else self.value(name)+1
            if self.legacy: self.write('')
        elif op in ('J','U'):
            if op=='U':
                if len(self.stack)>=1000: raise PilotError('Subroutine stack limit')
                self.stack.append(self.pc)
            self.jump(arg)
            if self.legacy: self.write('')
        elif op=='R':
            if not self.stack: raise PilotError('Return without subroutine')
            self.pc=self.stack.pop()
        elif op=='C':
            name,sep,expr=arg.partition('=')
            if not sep: raise PilotError('Use C:NAME=VALUE or C:NAME=A+2')
            self.variables[self.name(name)]=self.expression(expr)
        elif op=='S':
            name,sep,value=arg.partition('=')
            if not sep: raise PilotError('Use S:NAME=TEXT')
            self.variables[self.name(name)]=self.expand(value)
        elif op=='X':
            m=re.fullmatch(r'\s*([^<>=!]+?)\s*(<=|>=|!=|=|<|>)\s*([^<>=!]+)\s*',arg)
            if not m: raise PilotError('Use X:VALUE=VALUE')
            a,b=self.expression(m[1]),self.expression(m[3])
            self.matched={'=':a==b,'!=':a!=b,'<':a<b,'>':a>b,'<=':a<=b,'>=':a>=b}[m[2]]
        elif op=='E': self.done=True
        elif op=='REM': pass
        elif op=='Q':
            name,sep,bound=arg.partition('=')
            if not sep: raise PilotError('Use Q:NAME=BOUND')
            limit=self.expression(bound)
            if limit<1: raise PilotError('Random bound must be positive')
            self.variables[self.name(name)]=self.rng.randrange(limit)
        else: raise PilotError(f'Unknown statement {op}')
    def step(self):
        if self.done or self.pc>=len(self.code): self.done=True; return
        if self.steps>=self.max_steps: raise PilotError('Execution limit reached')
        ins=self.code[self.pc]; self.pc+=1; self.steps+=1
        try: self.execute(ins.op,ins.arg)
        except PilotError as e: raise PilotError(f'Line {ins.line}: {e}') from e
        if self.pc>=len(self.code): self.done=True
    def run(self):
        while not self.done: self.step()
