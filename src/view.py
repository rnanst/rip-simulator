import contextlib
import io

from models import Network
from rip_protocol import RIPProtocol


def read_text(prompt: str) -> str:
    return input(prompt).strip()


def print_menu() -> None:
    print("""
============== RIP SIMULATOR ==============
1. Cadastrar roteador
2. Conectar dois roteadores
3. Exibir topologia
4. Inicializar tabelas de roteamento
5. Executar RIP até convergência
6. Exibir tabelas de roteamento
7. Simular falha de enlace
8. Restaurar enlace
9. Configurar Split Horizon / Poison Reverse
10. Executar cenário de demonstração
0. Sair
============================================
""")


def _run_linear_failure(
    network: Network, rip: RIPProtocol, split_horizon: bool, poison_reverse: bool
) -> tuple[bool, int, int]:
    network.routers.clear()
    network.add_router("R1", "10.0.1.0/24")
    network.add_router("R2", "10.0.2.0/24")
    network.add_router("R3", "10.0.3.0/24")
    network.connect("R1", "R2")
    network.connect("R2", "R3")

    rip.set_protection(split_horizon, poison_reverse)
    rip.round_number = 0
    rip.initialize_tables()
    with contextlib.redirect_stdout(io.StringIO()):
        rip.converge(verbose=False)

    rip.round_number = 0
    with contextlib.redirect_stdout(io.StringIO()):
        rip.fail_link("R1", "R2")
        converged = rip.converge(max_rounds=100, verbose=False)

    metric = rip.network.routers["R2"].routing_table["10.0.1.0/24"].metric
    return converged, rip.round_number, metric


def demo_protection(network: Network, rip: RIPProtocol) -> None:
    print("\n========== DEMONSTRAÇÃO: PROTEÇÃO CONTRA LOOPS ==========")
    print("Topologia linear R1-R2-R3. A falha de R1-R2 isola a rede 10.0.1.0/24.")
    print("Sem proteção, R2 e R3 contam até o infinito (métrica 16).")
    for label, split_horizon, poison_reverse in (
        ("Sem proteção", False, False),
        ("Com Poison Reverse", False, True),
    ):
        converged, rounds, metric = _run_linear_failure(
            network, rip, split_horizon, poison_reverse
        )
        print(
            f"\n{label}: convergiu={converged}, rodadas={rounds}, "
            f"R2 -> 10.0.1.0/24 = {metric}"
        )
    print("\nO Poison Reverse anuncia 16 de volta ao vizinho de origem e evita")
    print("a contagem até o infinito, reduzindo a convergência.")
    print("==========================================================")


def demo(network: Network, rip: RIPProtocol) -> None:
    rip.set_protection(False, False)
    network.routers.clear()
    network.add_router("R1", "192.168.1.0/24")
    network.add_router("R2", "192.168.2.0/24")
    network.add_router("R3", "192.168.3.0/24")
    network.add_router("R4", "192.168.4.0/24")

    network.connect("R1", "R2")
    network.connect("R2", "R3")
    network.connect("R3", "R4")
    network.connect("R1", "R4")

    rip.round_number = 0
    rip.initialize_tables()
    print("\nCenário criado: R1-R2-R3-R4 e enlace R1-R4.")
    network.show_topology()
    rip.show_tables()
    rip.converge()
    rip.show_tables()

    print("\nAgora será simulada a falha do enlace R1-R4.")
    rip.fail_link("R1", "R4")
    rip.converge()
    rip.show_tables()

    demo_protection(network, rip)


def main() -> None:
    network = Network()
    rip = RIPProtocol(network)

    while True:
        print_menu()
        option = read_text("Escolha uma opção: ")

        try:
            if option == "1":
                name = read_text("Nome do roteador (ex.: R1): ")
                local_network = read_text("Rede local (ex.: 192.168.1.0/24): ")
                network.add_router(name, local_network)
                print(f"Roteador {name.upper()} cadastrado.")
            elif option == "2":
                a = read_text("Primeiro roteador: ")
                b = read_text("Segundo roteador: ")
                network.connect(a, b)
                print(f"Enlace {a.upper()} <-> {b.upper()} criado.")
            elif option == "3":
                network.show_topology()
            elif option == "4":
                rip.initialize_tables()
                rip.round_number = 0
                print("Tabelas inicializadas.")
            elif option == "5":
                rip.converge()
            elif option == "6":
                rip.show_tables()
            elif option == "7":
                a = read_text("Primeiro roteador do enlace: ")
                b = read_text("Segundo roteador do enlace: ")
                rip.fail_link(a, b)
            elif option == "8":
                a = read_text("Primeiro roteador do enlace: ")
                b = read_text("Segundo roteador do enlace: ")
                rip.restore_link(a, b)
            elif option == "9":
                print("1. Desativar os dois mecanismos")
                print("2. Ativar Split Horizon")
                print("3. Ativar Poison Reverse")
                choice = read_text("Escolha: ")
                if choice == "1":
                    rip.set_protection(False, False)
                elif choice == "2":
                    rip.set_protection(True, False)
                elif choice == "3":
                    rip.set_protection(False, True)
                else:
                    print("Opção inválida.")
            elif option == "10":
                demo(network, rip)
            elif option == "0":
                print("Encerrando o RIP Simulator.")
                break
            else:
                print("Opção inválida. Tente novamente.")
        except ValueError as error:
            print(f"\nErro: {error}")
        except KeyboardInterrupt:
            print("\nOperação interrompida pelo usuário.")
        except Exception as error:
            print(f"\nOcorreu um erro inesperado: {error}")
