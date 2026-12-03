# RIP Simulator

| Membro da equipe | Matricula |
| --- | --- |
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
./src/main.py
```

Também é possível iniciar o programa explicitamente com o interpretador:

```bash
python3 ./src/main.py
```

O programa apresenta um menu interativo para cadastrar a topologia, executar a simulação RIP e consultar as tabelas de roteamento.