import re
TOKENS=[("NUM",r"\d+"),("ID",r"[a-zA-Z_]\w*"),("OP",r"[+*/()]"),("MINUS",r"-"),("WS",r"[ \t]+")]
def lex(code):
    tokens=[];pos=0
    while pos<len(code):
        matched=False
        for name,pat in TOKENS:
            m=re.match(pat,code[pos:])
            if m:
                if name!="WS": tokens.append((name,m.group()))
                pos+=m.end();matched=True;break
        if not matched: pos+=1
    return tokens
def parse(tokens):
    pos=[0]
    def peek(): return tokens[pos[0]] if pos[0]<len(tokens) else ("EOF","")
    def eat(): t=tokens[pos[0]];pos[0]+=1;return t
    def expr():
        left=term()
        while pos[0]<len(tokens) and peek()[1] in "+-":
            op=eat()[1];left=("BIN",op,left,term())
        return left
    def term():
        left=atom()
        while pos[0]<len(tokens) and peek()[1] in "*/":
            op=eat()[1];left=("BIN",op,left,atom())
        return left
    def atom():
        if pos[0]>=len(tokens): return ("NUM",0)
        t=peek()
        if t[0]=="NUM": eat();return ("NUM",int(t[1]))
        if t[1]=="(": eat();e=expr();eat();return e
        eat();return ("NUM",0)
    return expr()
def codegen(ast):
    code=[]
    def emit(node):
        if node[0]=="NUM": code.append(("PUSH",node[1]))
        elif node[0]=="BIN":
            emit(node[2]);emit(node[3])
            code.append({"*":"MUL","+":"ADD","-":"SUB","/":"DIV"}.get(node[1],"ADD"))
    emit(ast);code.append("HALT");return code
def run(code):
    stack=[];ip=0
    while ip<len(code):
        op=code[ip]
        if isinstance(op,tuple) and op[0]=="PUSH": stack.append(op[1])
        elif op=="ADD": b,a=stack.pop(),stack.pop();stack.append(a+b)
        elif op=="SUB": b,a=stack.pop(),stack.pop();stack.append(a-b)
        elif op=="MUL": b,a=stack.pop(),stack.pop();stack.append(a*b)
        elif op=="DIV": b,a=stack.pop(),stack.pop();stack.append(a//b if b else 0)
        elif op=="HALT": break
        ip+=1
    return stack[-1] if stack else 0
def demo():
    for src in["3 + 4 * 2","(10 + 5) * 3","7 * 6"]:
        tokens=lex(src);ast=parse(tokens);code=codegen(ast);result=run(code)
        print(src+" => "+str(result))
if __name__=="__main__": demo()
