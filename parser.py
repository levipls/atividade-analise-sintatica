"""Especificação sintática PLY LALR(1) e construção dirigida da AST."""
import ply.yacc as yacc
from lexer import tokens, column, build_lexer
from model import Node, Diagnostic

class ParseFailure(Exception):
    def __init__(self, diagnostic):
        self.diagnostic = diagnostic

class Grammar:
    tokens = tokens
    start = 'program'

    def __init__(self, source):
        self.source = source

    def node(self, p, kind, value=None, children=None, at=1):
        return Node(kind, value, children or [], p.lineno(at),
                    column(self.source, p.lexpos(at)))

    def p_program(self, p):
        'program : statements'
        p[0] = Node('Programa', children=p[1])

    def p_statements(self, p):
        '''statements : statements statement
                      | empty'''
        p[0] = p[1] + [p[2]] if len(p) == 3 else []

    def p_empty(self, p):
        'empty :'
        p[0] = None

    def p_statement_decl(self, p):
        'statement : SPAWN TYPE ID ASSIGN expression SEMI'
        p[0] = self.node(p, 'Declaracao', (p[2], p[3]), [p[5]], at=3)

    def p_statement_assign(self, p):
        'statement : ID ASSIGN expression SEMI'
        p[0] = self.node(p, 'Atribuicao', p[1], [p[3]])

    def p_statement_chat(self, p):
        'statement : CHAT LPAREN expression RPAREN SEMI'
        p[0] = self.node(p, 'Chat', children=[p[3]])

    def p_block(self, p):
        'block : LBRACE statements RBRACE'
        p[0] = self.node(p, 'Bloco', children=p[2])

    def p_statement_block(self, p):
        'statement : block'
        p[0] = p[1]

    def p_statement_quest(self, p):
        'statement : QUEST LPAREN expression RPAREN block optional_else'
        p[0] = self.node(p, 'Quest', children=[p[3], p[5]] + p[6])

    def p_optional_else(self, p):
        '''optional_else : OTHERWISE block
                         | empty'''
        p[0] = [p[2]] if len(p) == 3 else []

    def p_statement_respawn(self, p):
        'statement : RESPAWN LPAREN expression RPAREN block'
        p[0] = self.node(p, 'Respawn', children=[p[3], p[5]])

    def p_expression(self, p):
        'expression : disjunction'
        p[0] = p[1]

    def p_binary(self, p):
        '''disjunction : disjunction OR conjunction
           conjunction : conjunction AND equality
           equality : comparison EQ comparison
                    | comparison NE comparison
           comparison : sum LT sum
                      | sum LE sum
                      | sum GT sum
                      | sum GE sum
           sum : sum PLUS product
               | sum MINUS product
           product : product TIMES unary
                   | product DIVIDE unary'''
        p[0] = self.node(p, 'Binario', p[2], [p[1], p[3]], at=2)

    def p_passthrough(self, p):
        '''disjunction : conjunction
           conjunction : equality
           equality : comparison
           comparison : sum
           sum : product
           product : unary
           unary : primary'''
        p[0] = p[1]

    def p_unary(self, p):
        '''unary : MINUS unary
                 | NOT unary'''
        p[0] = self.node(p, 'Unario', p[1], [p[2]])

    def p_primary_literal(self, p):
        '''primary : INT
                   | FLOAT
                   | BOOL'''
        p[0] = self.node(p, {'INT': 'hp', 'FLOAT': 'mana', 'BOOL': 'buff'}[p.slice[1].type], p[1])

    def p_primary_id(self, p):
        'primary : ID'
        p[0] = self.node(p, 'Variavel', p[1])

    def p_primary_group(self, p):
        'primary : LPAREN expression RPAREN'
        p[0] = p[2]

    def p_error(self, token):
        if token:
            d = Diagnostic('sintático', f'Token inesperado: {token.value!r} ({token.type}).',
                           token.lineno, column(self.source, token.lexpos))
        else:
            d = Diagnostic('sintático', 'Fim de arquivo inesperado.',
                           self.source.count('\n') + 1, column(self.source, len(self.source)))
        raise ParseFailure(d)

def parse(source):
    scanner = build_lexer()
    scanner.input(source)
    list(scanner)  # Valida toda a entrada antes de iniciar a análise sintática.
    if scanner.diagnostics:
        return None, scanner.diagnostics
    scanner.lineno = 1
    grammar = Grammar(source)
    engine = yacc.yacc(module=grammar, write_tables=False, debug=False)
    try:
        return engine.parse(source, lexer=scanner, tracking=True), []
    except ParseFailure as exc:
        return None, [exc.diagnostic]
