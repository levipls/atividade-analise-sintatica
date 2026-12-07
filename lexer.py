"""Especificação léxica PLY: expressões regulares e ações dos tokens."""
import ply.lex as lex
from model import Diagnostic

reserved = {
    'spawn': 'SPAWN', 'hp': 'TYPE', 'mana': 'TYPE', 'buff': 'TYPE',
    'quest': 'QUEST', 'otherwise': 'OTHERWISE', 'respawn': 'RESPAWN',
    'chat': 'CHAT', 'win': 'BOOL', 'lose': 'BOOL',
}
tokens = tuple(sorted(set(reserved.values()))) + (
    'ID', 'INT', 'FLOAT', 'PLUS', 'MINUS', 'TIMES', 'DIVIDE',
    'ASSIGN', 'EQ', 'NE', 'LT', 'LE', 'GT', 'GE', 'AND', 'OR', 'NOT',
    'LPAREN', 'RPAREN', 'LBRACE', 'RBRACE', 'SEMI',
)
t_PLUS = r'\+'
t_MINUS = r'-'
t_TIMES = r'\*'
t_DIVIDE = r'/'
t_ASSIGN = r'='
t_EQ = r'=='
t_NE = r'!='
t_LT = r'<'
t_LE = r'<='
t_GT = r'>'
t_GE = r'>='
t_AND = r'&&'
t_OR = r'\|\|'
t_NOT = r'!'
t_LPAREN = r'\('
t_RPAREN = r'\)'
t_LBRACE = r'\{'
t_RBRACE = r'\}'
t_SEMI = r';'
t_ignore = ' \t\r'

def column(source, offset):
    return offset - source.rfind('\n', 0, offset)

def t_COMMENT(t):
    r'//[^\n]*'
    pass

def t_FLOAT(t):
    r'[0-9]+\.[0-9]+'
    t.value = float(t.value)
    return t

def t_INT(t):
    r'[0-9]+'
    t.value = int(t.value)
    return t

def t_ID(t):
    r'[A-Za-z_][A-Za-z_0-9]*'
    t.type = reserved.get(t.value, 'ID')
    if t.type == 'BOOL':
        t.value = t.value == 'win'
    return t

def t_newline(t):
    r'\n+'
    t.lexer.lineno += len(t.value)

def t_error(t):
    t.lexer.diagnostics.append(Diagnostic(
        'léxico', f'Caractere não reconhecido: {t.value[0]!r}.',
        t.lineno, column(t.lexer.lexdata, t.lexpos)))
    t.lexer.skip(1)

def build_lexer():
    scanner = lex.lex()
    scanner.diagnostics = []
    return scanner
