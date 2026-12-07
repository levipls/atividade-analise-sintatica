"""CLI do analisador; não interpreta nem executa o programa analisado."""
import argparse
import json
from dataclasses import asdict
from pathlib import Path
from parser import parse
from semantic import Analyzer

def analyze(source):
    ast, diagnostics = parse(source)
    semantic = Analyzer()
    if ast:
        semantic.visit(ast)
        diagnostics.extend(semantic.diagnostics)
    return ast, semantic.symbols, diagnostics

def main():
    cli = argparse.ArgumentParser(description='RespawnScript: frontend léxico, sintático e semântico')
    cli.add_argument('source', type=Path, help='Arquivo UTF-8 .rsp')
    cli.add_argument('--json', action='store_true', help='Saída estruturada')
    args = cli.parse_args()
    try:
        source = args.source.read_text(encoding='utf-8-sig')
    except (OSError, UnicodeError) as exc:
        cli.exit(2, f'Falha ao ler arquivo: {exc}\n')
    ast, symbols, diagnostics = analyze(source)
    if args.json:
        print(json.dumps(dict(accepted=not diagnostics, ast=ast.to_dict() if ast else None,
                              symbols=symbols, diagnostics=[asdict(d) for d in diagnostics]),
                         ensure_ascii=False, indent=2))
    else:
        print('=== RESPAWNSCRIPT: ÁRVORE SINTÁTICA ABSTRATA ===')
        print('\n'.join(ast.tree()) if ast else 'Indisponível: entrada rejeitada antes da análise semântica.')
        print('\n=== TABELA DE SÍMBOLOS (histórico dos escopos) ===')
        print('nome | tipo | escopo | profundidade | declaração')
        for s in symbols:
            print(f"{s['name']} | {s['type']} | {s['scope']} | {s['depth']} | {s['line']}:{s['column']}")
        print('\n=== DIAGNÓSTICOS ===')
        for d in diagnostics:
            print(f'{d.phase.upper()} {d.line}:{d.column}: {d.message}')
        print('GAME OVER: programa rejeitado.' if diagnostics else 'GG: programa aceito, sem erros.')
    return 1 if diagnostics else 0

if __name__ == '__main__':
    raise SystemExit(main())
