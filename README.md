# RespawnScript

Analisador léxico, sintático e semântico de uma mini-linguagem com tema de jogos, desenvolvido em **Python + PLY 3.11**.

Repositório: https://github.com/levipls/atividade-analise-sintatica

## Executar

Com Python 3.10 ou superior, na pasta do projeto:

```bash
python main.py examples/combate.rsp
python main.py examples/valido.rsp --json
python main.py examples/erros_semanticos.rsp
```

O PLY está incluído em `ply/`, permitindo executar offline. Para instalar a dependência separadamente, use `python -m pip install -r requirements.txt`.

No Windows, o menu `Testar_RespawnScript.bat` permite editar e analisar `examples/laboratorio.rsp`. O executável de console `RespawnScript.exe` foi gerado para Windows x64; sua abertura foi bloqueada pelo Controle de Aplicativo do ambiente de desenvolvimento e não foi validada. A versão Python passou nos 27 testes automatizados.

## Exemplo

```text
spawn hp vida = 100;
spawn buff escudo = win;
quest (escudo && vida > 0) {
    vida = vida - 5;
    chat(vida);
} otherwise {
    chat(0);
}
```

`hp` representa inteiros; `mana`, reais; `buff`, booleanos (`win`/`lose`). `spawn` declara variáveis, `quest/otherwise` define condicionais, `respawn` define repetição e `chat` representa saída na AST.

O sistema analisa o código e exibe AST, histórico da tabela de símbolos e diagnósticos com linha/coluna. Não interpreta o programa nem executa os comandos `chat`.

## Entregáveis

| Item | Arquivo ou pasta |
| --- | --- |
| Relatório com GLC formal, semântica e resultados | [Relatorio_RespawnScript.pdf](Relatorio_RespawnScript.pdf) |
| Especificação do gerador léxico | [lexer.py](lexer.py) |
| Especificação do gerador sintático LALR(1) e AST | [parser.py](parser.py) |
| Verificação de tipos e escopos | [semantic.py](semantic.py) |
| Integração executável | [main.py](main.py), `RespawnScript.exe` |
| Códigos válidos e inválidos | [examples/](examples/) |
| Saídas reais: AST, símbolos e erros | [evidencias/](evidencias/) |
| Testes automatizados | [test_analyzer.py](test_analyzer.py) |
| Configuração e instruções completas | [README.txt](README.txt), [requirements.txt](requirements.txt) |

Como a ferramenta adotada é PLY, os arquivos `lexer.py` e `parser.py` são as especificações equivalentes aos arquivos `.flex` e `.cup` de JFlex/JCup.

## Testes

```bash
python -m unittest -v
```

São 27 testes com subcasos: precedência, associatividade, promoção numérica, condições booleanas, declarações, escopos, posições dos erros, JSON e códigos de retorno. Os registros estão em [evidencias/testes.txt](evidencias/testes.txt).

O processo retorna **0** para aceitação, **1** para erros léxicos/sintáticos/semânticos e **2** para falha de leitura ou argumentos.

## Referências e licenças

- [Documentação oficial do PLY](https://ply.readthedocs.io/en/latest/ply.html).
- Licença PLY: `ply-3.11.dist-info/LICENSE` e cabeçalhos dos fontes originais.
- Licenças do Python e do PyInstaller: `licenses/`.
