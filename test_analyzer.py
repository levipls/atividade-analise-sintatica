"""Testes comportamentais: execute python -m unittest -v."""
import json
import subprocess
import sys
import unittest
from pathlib import Path
from main import analyze
from lexer import build_lexer

ROOT = Path(__file__).resolve().parent

class FrontendTests(unittest.TestCase):
    def accept(self, source):
        ast, symbols, errors = analyze(source)
        self.assertFalse(errors, errors)
        self.assertIsNotNone(ast)
        return ast, symbols

    def error(self, source, phase, fragment):
        ast, symbols, errors = analyze(source)
        self.assertTrue(any(d.phase == phase and fragment in d.message for d in errors), errors)
        return ast, symbols, errors

    def test_example_combat(self):
        ast, symbols = self.accept((ROOT / 'examples/combate.rsp').read_text(encoding='utf-8'))
        self.assertEqual(len(symbols), 5)
        self.assertEqual(ast.children[4].kind, 'Respawn')

    def test_precedence(self):
        ast, _ = self.accept('chat(1 + 2 * 3);')
        expr = ast.children[0].children[0]
        self.assertEqual(expr.value, '+')
        self.assertEqual(expr.children[1].value, '*')

    def test_associativity(self):
        ast, _ = self.accept('chat(8 - 3 - 1);')
        expr = ast.children[0].children[0]
        self.assertEqual(expr.children[0].value, '-')

    def test_logical_precedence_and_unary(self):
        ast, _ = self.accept('chat(!lose || win && 1 < 2); chat(-2 * (3 + 4));')
        expr = ast.children[0].children[0]
        self.assertEqual(expr.value, '||')
        self.assertEqual(expr.children[1].value, '&&')

    def test_types_promotion(self):
        self.accept('spawn mana dano = 2; dano = 2 + 3.0; chat(1 == 1.0);')

    def test_division_result(self):
        self.error('spawn hp x = 4 / 2;', 'semântico', 'mana a hp')
        self.accept('spawn mana x = 4 / 2;')

    def test_shadow_and_scope_history(self):
        _, symbols = self.accept((ROOT / 'examples/escopos.rsp').read_text(encoding='utf-8'))
        self.assertEqual([(s['type'], s['scope']) for s in symbols], [('hp', 0), ('buff', 1)])

    def test_scope_exit(self):
        self.error('{ spawn hp x = 1; } chat(x);', 'semântico', 'não declarada')

    def test_sibling_scopes(self):
        self.error('quest(win){spawn hp x=1;}otherwise{chat(x);}', 'semântico', 'não declarada')

    def test_redeclaration(self):
        _, symbols, _ = self.error('spawn hp x=1; spawn hp x=2;', 'semântico', 'já declarada')
        self.assertEqual(len(symbols), 1)

    def test_use_before_declaration(self):
        self.error('chat(x); spawn hp x=1;', 'semântico', 'não declarada')

    def test_self_initialization(self):
        self.error('spawn hp x=x;', 'semântico', 'não declarada')

    def test_shadow_initializer_uses_outer(self):
        self.accept('spawn hp x=1; { spawn mana x=x; chat(x); }')

    def test_assignment_undeclared(self):
        self.error('x=1;', 'semântico', 'não declarada')

    def test_invalid_types(self):
        for source in ['spawn buff x=1;', 'spawn hp x=win;', 'spawn hp x=2.1;']:
            with self.subTest(source=source):
                self.error(source, 'semântico', 'Tipo incompatível')

    def test_operator_domains(self):
        for source in ['chat(win+1);','chat(1&&2);','chat(!1);','chat(-win);',
                       'chat(win<lose);','chat(1==win);']:
            with self.subTest(source=source):
                self.error(source, 'semântico', 'Operador')

    def test_numeric_conditions(self):
        for source in ['quest(1){}', 'respawn(2.0){}']:
            with self.subTest(source=source):
                self.error(source, 'semântico', 'Condição exige buff')

    def test_multiple_semantic_errors(self):
        _, _, errors = analyze((ROOT / 'examples/erros_semanticos.rsp').read_text(encoding='utf-8'))
        self.assertEqual(len(errors), 7)
        self.assertEqual([(d.line, d.column) for d in errors],
                         [(2,10),(3,12),(4,1),(5,8),(8,6),(9,1),(10,10)])

    def test_lexical_coordinates_and_abort(self):
        ast, symbols, errors = self.error('// inicio\n\tchat(@#);', 'léxico', 'Caractere')
        self.assertEqual([(d.line,d.column) for d in errors], [(2,7),(2,8)])
        self.assertIsNone(ast)
        self.assertFalse(symbols)

    def test_missing_semicolon(self):
        ast, _, errors = self.error('spawn hp vida=100\nchat(vida);', 'sintático', 'Token inesperado')
        self.assertIsNone(ast)
        self.assertEqual((errors[0].line,errors[0].column), (2,1))

    def test_unclosed_block_eof(self):
        _, _, errors = self.error('quest(win){\n', 'sintático', 'Fim de arquivo')
        self.assertEqual((errors[0].line,errors[0].column), (2,1))

    def test_comparison_chain_rejected(self):
        self.error('chat(1<2<3);', 'sintático', 'Token inesperado')

    def test_lexer_keywords_and_longest_operators(self):
        scanner = build_lexer()
        scanner.input('quest questao >= > == = != ! // ignorado\n win')
        self.assertEqual([t.type for t in scanner],
                         ['QUEST','ID','GE','GT','EQ','ASSIGN','NE','NOT','BOOL'])

    def test_empty_program(self):
        ast, symbols = self.accept('// nada por aqui\n')
        self.assertEqual(ast.children, [])
        self.assertEqual(symbols, [])

    def test_repeated_analysis_isolated(self):
        self.accept('spawn hp x=1;')
        self.error('chat(x);', 'semântico', 'não declarada')

    def test_cli_json_and_exit_codes(self):
        for file, expected in [('valido.rsp',0),('erro_lexico.rsp',1),
                               ('erro_sintatico.rsp',1),('erros_semanticos.rsp',1)]:
            result = subprocess.run([sys.executable, str(ROOT/'main.py'),
                                     str(ROOT/'examples'/file), '--json'],
                                    capture_output=True, encoding='utf-8',
                                    env={**__import__('os').environ, 'PYTHONIOENCODING':'utf-8'})
            self.assertEqual(result.returncode, expected, result.stderr)
            data = json.loads(result.stdout)
            self.assertEqual(data['accepted'], expected == 0)

    def test_cli_missing_file(self):
        result = subprocess.run([sys.executable,str(ROOT/'main.py'),str(ROOT/'inexistente.rsp')],
                                capture_output=True)
        self.assertEqual(result.returncode, 2)

if __name__ == '__main__':
    unittest.main()
