# RIP Simulator

| Membro da equipe | Matricula |
| --- | :---: |
| Ian Caio Pinheiro da Frota | 2025012391 |
| Larissa Alves da Cunha | 2026000081 |
| Lucas Matheus de Siqueira Ribeiro da Silva | 2025027492 |
| Mateus Silva Carvalho | 2025050632 |
| Renan Albuquerque Santos | 2025012480 |

Simulação didática do RIP (Routing Information Protocol), organizada em módulos Python. O programa simula em memória o comportamento essencial do protocolo; não é interoperável com implementações reais e não usa sockets nem pacotes UDP.

## Funcionalidades

- Cadastro de roteadores e enlaces.
- Inicialização e exibição das tabelas de roteamento.
- Troca síncrona de vetores entre vizinhos e convergência.
- Cálculo de rotas pela métrica de saltos.
- Simulação de falha e restauração de enlaces.
- Limite de 15 saltos; a métrica 16 representa um destino inalcançável.
- Proteção contra loops com Split Horizon e Poison Reverse.
- Cenário de demonstração acessível pelo menu.

## Execução

Com Python 3 instalado, execute no terminal:

```bash
python src/main.py
```

Em sistemas Unix e macOS, o arquivo possui shebang e permissão de execução, então também funciona:

```bash
./src/main.py
# ou
python3 ./src/main.py
```

No Windows, use `python` em vez de `./src/main.py`: o sistema não interpreta o shebang e o arquivo não é executável diretamente.

O programa apresenta um menu interativo para cadastrar a topologia, executar a simulação RIP e consultar as tabelas de roteamento.

## Tutorial de uso

### Conceitos rápidos

Cada roteador tem um nome (por exemplo, `R1`) e uma rede local (por exemplo, `192.168.1.0/24`). A tabela de roteamento de cada roteador associa cada rede destino a um próximo salto e a uma métrica, que no RIP é a quantidade de enlaces até o destino. A própria rede local aparece com próximo salto `Direto` e métrica `0`.

O valor `16` significa inalcançável: o protocolo aceita no máximo `15` saltos. A cada rodada da simulação, os roteadores trocam seus vetores de métricas com os vizinhos ativos e atualizam suas tabelas. Dizemos que a rede convergiu quando uma rodada inteira não produz nenhuma alteração.

### O menu

Ao iniciar, o programa repete o menu até você escolher `0` para sair.

| Opção | Ação | Quando usar |
| :---: | --- | --- |
| 1 | Cadastrar roteador | Antes de tudo, para criar cada roteador e sua rede local. |
| 2 | Conectar dois roteadores | Depois de cadastrar os dois roteadores de cada enlace. |
| 3 | Exibir topologia | Para conferir roteadores, redes locais e estado dos enlaces. |
| 4 | Inicializar tabelas | Antes da primeira simulação; zera as tabelas e o contador de rodadas. |
| 5 | Executar RIP até convergência | Após montar a topologia e também após qualquer falha ou restauração. |
| 6 | Exibir tabelas de roteamento | Para inspecionar o resultado da convergência. |
| 7 | Simular falha de enlace | Para derrubar um enlace e observar a recomputação das rotas. |
| 8 | Restaurar enlace | Para reativar um enlace previamente derrubado e convergir de novo. |
| 9 | Configurar Split Horizon / Poison Reverse | Para ativar ou desativar as proteções contra loops. |
| 10 | Executar cenário de demonstração | Para ver um exemplo completo sem montar a topologia manualmente. |
| 0 | Sair | Para encerrar o programa. |

### Passo 1: monte uma topologia

Vamos criar um triângulo com três roteadores. Use a opção `1` para cadastrar cada um e a opção `2` para criar os três enlaces. Os nomes são convertidos automaticamente para maiúsculas.

```text
Escolha uma opção: 1
Nome do roteador (ex.: R1): R1
Rede local (ex.: 192.168.1.0/24): 192.168.1.0/24
Roteador R1 cadastrado.

Escolha uma opção: 1
Nome do roteador (ex.: R1): R2
Rede local (ex.: 192.168.1.0/24): 192.168.2.0/24
Roteador R2 cadastrado.

Escolha uma opção: 1
Nome do roteador (ex.: R1): R3
Rede local (ex.: 192.168.1.0/24): 192.168.3.0/24
Roteador R3 cadastrado.

Escolha uma opção: 2
Primeiro roteador: R1
Segundo roteador: R2
Enlace R1 <-> R2 criado.

Escolha uma opção: 2
Primeiro roteador: R2
Segundo roteador: R3
Enlace R2 <-> R3 criado.

Escolha uma opção: 2
Primeiro roteador: R3
Segundo roteador: R1
Enlace R3 <-> R1 criado.
```

Use a opção `3` para conferir o resultado. Enlaces derrubados aparecem como `INATIVO` na lista de vizinhos.

### Passo 2: inicialize e execute a simulação

A opção `4` dá a cada roteador apenas a rota da sua rede local, com métrica `0`. Depois disso, a opção `5` executa as rodadas até a convergência e mostra as alterações de cada rodada:

```text
========== SIMULAÇÃO RIP ==========

Rodada 1:
  R1: rota para 192.168.2.0/24 via R2, métrica 1
  R1: rota para 192.168.3.0/24 via R3, métrica 1
  ...

Rodada 2:
  Nenhuma alteração nas tabelas.

Convergência alcançada na rodada 2.
===================================
```

Se você esquecer a opção `4`, a opção `5` inicializa as tabelas automaticamente. Se as rotas não estabilizarem em até 100 rodadas, o programa avisa que pode haver contagem até o infinito.

### Passo 3: leia as tabelas de roteamento

A opção `6` mostra uma tabela por roteador:

```text
========== TABELAS DE ROTEAMENTO ==========

Roteador R1 | Rede local: 192.168.1.0/24
DESTINO              PRÓXIMO SALTO       SALTOS  STATUS
-----------------------------------------------------------------
192.168.1.0/24       Direto                   0  Alcançável
192.168.2.0/24       R2                       1  Alcançável
192.168.3.0/24       R3                       1  Alcançável
```

| Coluna | Significado |
| --- | --- |
| DESTINO | Rede que se quer alcançar. |
| PRÓXIMO SALTO | Vizinho pelo qual o pacote sai; `Direto` indica a rede local do próprio roteador. |
| SALTOS | Métrica RIP, de `0` a `16`. |
| STATUS | `Alcançável` para métrica menor que 16, `Inalcançável` para 16. |

### Passo 4: simule uma falha e a recuperação

Derrube o enlace `R1-R3` com a opção `7` e rode a opção `5` novamente. O roteamento deve convergir usando o caminho alternativo `R1-R2-R3`:

```text
Escolha uma opção: 7
Primeiro roteador do enlace: R1
Segundo roteador do enlace: R3

Enlace R1 <-> R3 desativado.
```

Depois da convergência, `R1` deve alcançar `192.168.3.0/24` via `R2` com `2` saltos. Use a opção `8` para reativar o enlace e a opção `5` para convergir mais uma vez; a rota direta via `R3` com `1` salto volta a ser escolhida por ser a menor.

```text
Escolha uma opção: 8
Primeiro roteador do enlace: R1
Segundo roteador do enlace: R3

Enlace R1 <-> R3 restaurado.
```

### Passo 5: configure as proteções contra loops

A opção `9` oferece três modos: `1` desativa os dois mecanismos, `2` ativa Split Horizon e `3` ativa Poison Reverse. Configure as proteções **antes** de executar a simulação para que elas influenciem os anúncios.

Split Horizon evita que um roteador anuncie uma rota de volta ao vizinho que lhe ensinou essa rota. Poison Reverse vai além: anuncia explicitamente a métrica `16` de volta a esse vizinho, avisando que o caminho passa por ele.

Ambas eliminam loops de dois roteadores. Em topologias com anel, o RIP ainda pode contar até o infinito mesmo com as proteções — isso é uma limitação inerente ao vetor de distâncias, não um erro do simulador. A opção `10` demonstra a diferença na prática.

### Passo 6: use o cenário de demonstração

A opção `10` substitui a topologia atual por um exemplo completo e o executa automaticamente. Ele faz duas coisas:

1. Cria o anel `R1-R2-R3-R4` com o enlace adicional `R1-R4`, executa a convergência das tabelas, derruba `R1-R4` e converge novamente para mostrar a recuperação pelo caminho alternativo.
2. Roda uma topologia linear `R1-R2-R3`, derruba `R1-R2` e compara a convergência sem proteção com a convergência usando Poison Reverse. A saída mostra o número de rodadas e a métrica final para a rede isolada.

O demo redefine as proteções no início, então não herda a configuração que você fez com a opção `9`. Depois dele, você pode continuar usando o menu normalmente.

### Dicas e problemas comuns

- Nomes de roteadores e enlaces não diferenciam maiúsculas de minúsculas, e espaços nas extremidades são ignorados.
- Cada rede local deve ser única; o programa rejeita um segundo roteador com a mesma rede.
- Cadastre os dois roteadores antes de conectá-los e conecte dois roteadores antes de falhar ou restaurar o enlace entre eles.
- Inicializar as tabelas com a opção `4` descarta o estado anterior e zera o contador de rodadas.
- Roteadores cadastrados depois de uma convergência recebem a rota local automaticamente na próxima execução da opção `5`, e sua rede passa a ser anunciada aos vizinhos.
- Erros de cadastro são informados com `Erro: ...` e não encerram o programa. `Ctrl+C` interrompe a operação em andamento sem fechar a aplicação.
