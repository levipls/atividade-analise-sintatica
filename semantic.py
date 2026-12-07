"""Verificação estática com pilha de escopos e histórico de símbolos."""
from model import Diagnostic

NUMERIC = {'hp', 'mana'}

class Analyzer:
    def __init__(self):
        self.scopes = [(0, {})]
        self.next_scope = 1
        self.symbols = []
        self.diagnostics = []

    def error(self, node, message):
        self.diagnostics.append(Diagnostic('semântico', message, node.line, node.column))

    def lookup(self, name, node):
        for _, scope in reversed(self.scopes):
            if name in scope:
                return scope[name]
        self.error(node, f'Variável {name!r} não declarada neste escopo.')
        return None

    def compatible(self, target, source):
        return target == source or (target == 'mana' and source == 'hp')

    def check_assignment(self, node, target, source):
        if source is not None and not self.compatible(target, source):
            self.error(node, f'Tipo incompatível: não é possível atribuir {source} a {target}.')

    def visit(self, node):
        kind = node.kind
        if kind == 'Programa':
            for child in node.children:
                self.visit(child)
        elif kind == 'Bloco':
            self.scopes.append((self.next_scope, {}))
            self.next_scope += 1
            for child in node.children:
                self.visit(child)
            self.scopes.pop()
        elif kind == 'Declaracao':
            type_, name = node.value
            # O inicializador é verificado antes da inserção da nova declaração.
            source = self.expr(node.children[0])
            sid, scope = self.scopes[-1]
            if name in scope:
                self.error(node, f'Variável {name!r} já declarada neste escopo.')
            else:
                symbol = dict(name=name, type=type_, scope=sid,
                              depth=len(self.scopes)-1, line=node.line, column=node.column)
                scope[name] = symbol
                self.symbols.append(symbol)
            self.check_assignment(node, type_, source)
        elif kind == 'Atribuicao':
            target = self.lookup(node.value, node)
            source = self.expr(node.children[0])
            if target:
                self.check_assignment(node, target['type'], source)
        elif kind == 'Chat':
            self.expr(node.children[0])
        elif kind in {'Quest', 'Respawn'}:
            condition = node.children[0]
            type_ = self.expr(condition)
            if type_ is not None and type_ != 'buff':
                self.error(condition, f'Condição exige buff, recebeu {type_}.')
            for child in node.children[1:]:
                self.visit(child)

    def expr(self, node):
        if node.kind in {'hp', 'mana', 'buff'}:
            return node.kind
        if node.kind == 'Variavel':
            symbol = self.lookup(node.value, node)
            return symbol['type'] if symbol else None
        left = self.expr(node.children[0])
        if node.kind == 'Unario':
            allowed = {'buff'} if node.value == '!' else NUMERIC
            if left is None:
                return None
            if left not in allowed:
                self.error(node, f'Operador {node.value} não aceita {left}.')
                return None
            return left
        right = self.expr(node.children[1])
        if left is None or right is None:
            return None
        op = node.value
        numeric_pair = left in NUMERIC and right in NUMERIC
        if op in {'+', '-', '*', '/'} and numeric_pair:
            return 'mana' if op == '/' or 'mana' in {left, right} else 'hp'
        if op in {'<', '<=', '>', '>='} and numeric_pair:
            return 'buff'
        if op in {'==', '!='} and (numeric_pair or left == right == 'buff'):
            return 'buff'
        if op in {'&&', '||'} and left == right == 'buff':
            return 'buff'
        self.error(node, f'Operador {op} incompatível com {left} e {right}.')
        return None
