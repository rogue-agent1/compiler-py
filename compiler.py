import re
TOKENS=[("NUM",r"\d+"),("ID",r"[a-zA-Z_]\w*"),("OP",r"[+\-*/=<>!]=?|[(){}:;,]"),("NL",r"\n"),("WS",r"[ \t]+")]
def lex(code):
    tokens=[];pos=0
    while pos<len(code):
        matched=False
        for name,pat in TOKENS:
            m=re.match(pat,code[pos:])
            if m:
                if name not in("WS","NL"): tokens.append((name,m.group()))
                pos+=m.end();matched=True;break
        if not matched: pos+=1
    return tokens
def parse(tokens):
    pos=[0]
    def peek(): return tokens[pos[0]] if pos[0]<len(tokens) else ("EOF","")
    def eat(): t=tokens[pos[0]];pos[0]+=1;return t
    def expr():
        left=term()
        while peek()[1] in "+-": op=eat()[1];left=("BIN",op,left,term())
        return left
    def term():
        left=atom()
        while peek()[1] in "*/": op=eat()[1];left=("BIN",op,left,atom())
        return left
    def atom():
        t=peek()
        if t[0]=="NUM": eat();return ("NUM",int(t[1]))
        if t[0]=="ID":
            eat()
            if peek()[1]=="=": eat();return ("ASSIGN",t[1],expr())
            return ("VAR",t[1])
        if t[1]=="(": eat();e=expr();eat();return e
        eat();return ("NUM",0)
    stmts=[]
    while pos[0]<len(tokens): stmts.append(expr())
    return stmts
def codegen(ast):
    code=[]
    def emit(node):
        if node[0]=="NUM": code.append(("PUSH",node[1]))
        elif node[0]=="VAR": code.append(("LOAD",node[1]))
        elif node[0]=="ASSIGN": emit(node[2]);code.append(("STORE",node[1]))
        elif node[0]=="BIN":
            emit(node[2]);emit(node[3])
            code.append({"*":"MUL","+":"ADD","-":"SUB","/":"DIV"}[node[1]])
    for stmt in ast: emit(stmt)
    code.append("HALT");return code
def run(code):
    stack=[];vars={};ip=0
    while ip<len(code):
        op=code[ip]
        if isinstance(op,tuple):
            if op[0]=="PUSH": stack.append(op[1])
            elif op[0]=="LOAD": stack.append(vars.get(op[1],0))
            elif op[0]=="STORE": vars[op[1]]=stack[-1]
        elif op=="ADD": b,a=stack.pop(),stack.pop();stack.append(a+b)
        elif op=="SUB": b,a=stack.pop(),stack.pop();stack.append(a-b)
        elif op=="MUL": b,a=stack.pop(),stack.pop();stack.append(a*b)
        elif op=="DIV": b,a=stack.pop(),stack.pop();stack.append(a//b if b else 0)
        elif op=="HALT": break
        ip+=1
    return stack[-1] if stack else 0
def demo():
    for src in["3 + 4 * 2","(10 + 5) * 3","x = 42"]:
        tokens=lex(src);ast=parse(tokens);code=codegen(ast);result=run(code)
        print(src+" => "+str(result))
if __name__=="__main__": demo()
