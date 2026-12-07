RESPAWNSCRIPT - O compilador que detecta bugs antes do boss
=========================================================

PROJETO ACADÊMICO: frontend léxico, sintático e semântico com PLY 3.11.
A análise produz AST e tabela de símbolos. Não executa o combate nem chat().

REPOSITÓRIO DO PROJETO
https://github.com/levipls/atividade-analise-sintatica

MENU PARA TESTAR
Abra Testar_RespawnScript.bat com dois cliques.
1: abre examples/laboratorio.rsp no Bloco de Notas.
Edite e salve com Ctrl+S; volte ao menu e escolha 2 para analisar.
3: exemplo de combate; 4: exemplo com erros; 5: testes automatizados.
Neste computador, o menu usa o Python do Codex. Em outro computador,
procura py -3 ou python. Use 0 para sair.

INÍCIO RÁPIDO (WINDOWS, sem Python)
1. Extraia todo o ZIP para uma pasta.
2. Abra o terminal nessa pasta e execute:
   RespawnScript.exe examples\combate.rsp
   RespawnScript.exe examples\erros_semanticos.rsp
   RespawnScript.exe examples\valido.rsp --json
O executável é de console: use o terminal para manter a saída visível.
Foi gerado para Windows x64 com PyInstaller 6.11.1. A política de Controle
de Aplicativo deste ambiente bloqueou sua abertura, portanto a execução
do .exe não foi validada aqui. A versão Python abaixo foi testada.

COM PYTHON 3.10 OU SUPERIOR (Windows/Linux/macOS)
   python main.py examples/combate.rsp
   python main.py examples/erros_semanticos.rsp
   python main.py examples/valido.rsp --json
   python -m unittest -v
No Windows, 'py -3' pode substituir 'python'. Executar.bat é um atalho
para a versão Python e, sem argumentos, abre o exemplo de combate.

A pasta ply/ e ply-3.11.dist-info/ incluem a dependência e sua licença.
Não é necessário instalar PLY para usar o pacote completo offline.
Caso utilize apenas os fontes próprios em outra pasta:
   python -m pip install -r requirements.txt

EXEMPLO DA LINGUAGEM
   spawn hp vida = 100;
   spawn buff escudo = win;
   quest (escudo && vida > 0) {
       chat(vida);
   } otherwise {
       chat(0);
   }

hp: inteiro; mana: real; buff: booleano (win/lose).
spawn: declaração com inicialização; quest/otherwise: if/else;
respawn: while; chat: comando de saída na AST; //: comentário de linha.
Blocos usam { }, comandos simples terminam em ;. Diferencia maiúsculas.
São aceitos identificadores ASCII; os comentários podem conter acentos.

ARQUIVOS PRINCIPAIS
lexer.py: especificação do gerador léxico por expressões regulares.
parser.py: especificação da GLC para o gerador LALR(1) e ações da AST.
semantic.py: tipos, declarações, pilha de escopos e tabela de símbolos.
model.py: nós e diagnósticos com posição.
main.py: integração, leitura UTF-8, saída de texto/JSON e códigos de retorno.
test_analyzer.py: 27 testes automatizados (vários com subcasos).
build_exe.py: reconstrução opcional do executável Windows.
examples/: programas válidos e inválidos.
evidencias/: saídas reais dos exemplos, testes e diagnóstico do gerador.
Relatorio_RespawnScript.pdf: especificação, explicação e resultados.

CÓDIGOS DE RETORNO
0: programa aceito; 1: erro léxico/sintático/semântico; 2: erro de uso/leitura.

ESCOPO DA ENTREGA
Implementação nova, autorizada pelo solicitante. Não foi recebida a etapa
anterior. PLY é a alternativa em Python permitida no enunciado; lexer.py e
parser.py cumprem o papel dos arquivos .flex e .cup em Java.
O relatório detalha os limites e as regras exatas. A tabela guarda tipos,
declarações e escopos; não guarda valores calculados em tempo de execução.

REFERÊNCIAS
https://ply.readthedocs.io/en/latest/ply.html
https://pypi.org/project/ply/3.11/
Licença do PLY: ply-3.11.dist-info/LICENSE.
