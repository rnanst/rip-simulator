from typing import Dict, List, Tuple

from models import INFINITY, Network, Route, Router


class RIPProtocol:
    """Motor de roteamento Distance Vector simplificado."""

    def __init__(self, network: Network):
        self.network = network
        self.split_horizon = False
        self.poison_reverse = False
        self.round_number = 0

    def initialize_tables(self) -> None:
        """Cada roteador conhece sua rede local com métrica zero."""
        for router in self.network.routers.values():
            router.routing_table = {
                router.network: Route(router.network, None, 0)
            }

    def initialize_missing_tables(self) -> None:
        """Initialize only routers added after the last table initialization."""
        for router in self.network.routers.values():
            if not router.routing_table:
                router.routing_table = {
                    router.network: Route(router.network, None, 0)
                }

    def _advertised_vector(self, sender: Router, receiver_name: str) -> Dict[str, int]:
        vector: Dict[str, int] = {}
        for destination, route in sender.routing_table.items():
            if route.next_hop == receiver_name:
                if self.poison_reverse:
                    vector[destination] = INFINITY
                elif self.split_horizon:
                    continue
                else:
                    vector[destination] = route.metric
            else:
                vector[destination] = route.metric
        return vector

    def _calculate_round(self) -> Tuple[bool, List[str]]:
        old_tables = {
            name: {
                dest: Route(route.destination, route.next_hop, route.metric)
                for dest, route in router.routing_table.items()
            }
            for name, router in self.network.routers.items()
        }

        new_tables = {
            name: {
                dest: Route(route.destination, route.next_hop, route.metric)
                for dest, route in table.items()
            }
            for name, table in old_tables.items()
        }

        events: List[str] = []

        for router_name, router in self.network.routers.items():
            for destination, route in old_tables[router_name].items():
                # Only the local network is a direct route with metric 0.
                # Other entries without a next hop are invalidated routes and
                # must keep their metric (INFINITY) instead of becoming direct.
                if route.next_hop is None and destination != router.network:
                    new_tables[router_name][destination] = Route(
                        destination, None, route.metric
                    )

            for neighbor_name in self.network.active_neighbors(router_name):
                neighbor = self.network.routers[neighbor_name]
                advertised = self._advertised_vector(neighbor, router_name)

                for destination, advertised_metric in advertised.items():
                    if destination == router.network:
                        continue

                    candidate = min(INFINITY, advertised_metric + 1)
                    current = new_tables[router_name].get(destination)

                    if current is None or candidate < current.metric:
                        new_tables[router_name][destination] = Route(
                            destination, neighbor_name, candidate
                        )
                        events.append(
                            f"{router_name}: rota para {destination} via "
                            f"{neighbor_name}, métrica {candidate}"
                        )
                    elif current.next_hop == neighbor_name and candidate != current.metric:
                        new_tables[router_name][destination] = Route(
                            destination,
                            neighbor_name if candidate < INFINITY else None,
                            candidate,
                        )
                        events.append(
                            f"{router_name}: atualização de {destination}; "
                            f"métrica {current.metric} -> {candidate}"
                        )

            for destination, route in list(new_tables[router_name].items()):
                if route.metric > INFINITY:
                    new_tables[router_name][destination] = Route(
                        destination, None, INFINITY
                    )

        changed = False
        for name, router in self.network.routers.items():
            before = old_tables[name]
            after = new_tables[name]
            if self._table_signature(before) != self._table_signature(after):
                changed = True
            router.routing_table = after

        self.round_number += 1
        return changed, events

    @staticmethod
    def _table_signature(table: Dict[str, Route]) -> tuple:
        return tuple(sorted(
            (dest, route.next_hop, route.metric)
            for dest, route in table.items()
        ))

    def converge(self, max_rounds: int = 100, verbose: bool = True) -> bool:
        if not self.network.routers:
            print("Cadastre roteadores antes de executar o RIP.")
            return False

        self.initialize_missing_tables()

        print("\n========== SIMULAÇÃO RIP ==========")
        for _ in range(max_rounds):
            changed, events = self._calculate_round()
            if verbose:
                print(f"\nRodada {self.round_number}:")
                if events:
                    for event in events:
                        print("  " + event)
                else:
                    print("  Nenhuma alteração nas tabelas.")

            if not changed:
                print(f"\nConvergência alcançada na rodada {self.round_number}.")
                print("===================================")
                return True

        print(f"\nA simulação atingiu o limite de {max_rounds} rodadas.")
        print("A rede pode não ter convergido (possível contagem até o infinito).")
        print("===================================")
        return False

    def invalidate_routes_using(self, a: str, b: str) -> None:
        for router_name, neighbor_name in ((a, b), (b, a)):
            router = self.network.routers[router_name]
            for destination, route in list(router.routing_table.items()):
                if route.next_hop == neighbor_name:
                    router.routing_table[destination] = Route(
                        destination, None, INFINITY
                    )

    def fail_link(self, a: str, b: str) -> None:
        a, b = a.strip().upper(), b.strip().upper()
        self.network.set_link(a, b, False)
        self.invalidate_routes_using(a, b)
        print(f"\nEnlace {a} <-> {b} desativado.")

    def restore_link(self, a: str, b: str) -> None:
        a, b = a.strip().upper(), b.strip().upper()
        self.network.set_link(a, b, True)
        print(f"\nEnlace {a} <-> {b} restaurado.")

    def show_tables(self) -> None:
        if not self.network.routers:
            print("\nNenhum roteador cadastrado.")
            return

        print("\n========== TABELAS DE ROTEAMENTO ==========")
        for name in sorted(self.network.routers):
            router = self.network.routers[name]
            print(f"\nRoteador {name} | Rede local: {router.network}")
            print(f"{'DESTINO':<20} {'PRÓXIMO SALTO':<18} {'SALTOS':>7}  STATUS")
            print("-" * 65)

            if not router.routing_table:
                print("Tabela ainda não inicializada.")
                continue

            for destination, route in sorted(router.routing_table.items()):
                next_hop = route.next_hop or ("Direto" if route.metric == 0 else "-")
                status = "Alcançável" if route.reachable else "Inalcançável"
                metric = str(route.metric)
                print(f"{destination:<20} {next_hop:<18} {metric:>7}  {status}")
        print("\n============================================")

    def set_protection(self, split_horizon: bool, poison_reverse: bool) -> None:
        if split_horizon and poison_reverse:
            print("Aviso: Poison Reverse já incorpora a lógica de Split Horizon.")
        self.split_horizon = split_horizon
        self.poison_reverse = poison_reverse
        print(
            "Split Horizon: " + ("ATIVADO" if split_horizon else "desativado")
            + " | Poison Reverse: "
            + ("ATIVADO" if poison_reverse else "desativado")
        )
