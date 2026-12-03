from dataclasses import dataclass
from typing import List, Optional


INFINITY = 16
MAX_HOPS = 15


@dataclass
class Route:
    """Uma entrada da tabela de roteamento."""

    destination: str
    next_hop: Optional[str]
    metric: int

    @property
    def reachable(self) -> bool:
        return self.metric < INFINITY


class Router:
    """Representa um roteador e sua tabela de roteamento."""

    def __init__(self, name: str, network: str):
        self.name = name
        self.network = network
        self.neighbors: dict[str, bool] = {}
        self.routing_table: dict[str, Route] = {}

    def __repr__(self) -> str:
        return f"Router({self.name})"

class Network:
    """Gerencia roteadores e enlaces da topologia."""

    def __init__(self):
        self.routers: dict[str, Router] = {}

    def add_router(self, name: str, network: str) -> None:
        name = name.strip().upper()
        network = network.strip()

        if not name:
            raise ValueError("O nome do roteador não pode ficar vazio.")
        if name in self.routers:
            raise ValueError(f"O roteador {name} já existe.")
        if any(r.network == network for r in self.routers.values()):
            raise ValueError(f"A rede {network} já pertence a outro roteador.")

        self.routers[name] = Router(name, network)

    def connect(self, a: str, b: str) -> None:
        a, b = a.strip().upper(), b.strip().upper()
        if a == b:
            raise ValueError("Um roteador não pode ser conectado a si mesmo.")
        if a not in self.routers or b not in self.routers:
            raise ValueError("Cadastre os dois roteadores antes de conectá-los.")

        self.routers[a].neighbors[b] = True
        self.routers[b].neighbors[a] = True

    def set_link(self, a: str, b: str, active: bool) -> None:
        a, b = a.strip().upper(), b.strip().upper()
        if a not in self.routers or b not in self.routers:
            raise ValueError("Roteador não encontrado.")
        if b not in self.routers[a].neighbors:
            raise ValueError(f"Não existe enlace entre {a} e {b}.")

        self.routers[a].neighbors[b] = active
        self.routers[b].neighbors[a] = active

    def active_neighbors(self, router_name: str) -> List[str]:
        router = self.routers[router_name]
        return sorted(n for n, active in router.neighbors.items() if active)

    def show_topology(self) -> None:
        if not self.routers:
            print("\nNenhum roteador cadastrado.")
            return

        print("\n========== TOPOLOGIA ==========")
        for name in sorted(self.routers):
            router = self.routers[name]
            links = []
            for neighbor, active in sorted(router.neighbors.items()):
                status = "ativo" if active else "INATIVO"
                links.append(f"{neighbor} ({status})")
            print(f"{name} | Rede local: {router.network}")
            print("  Vizinhos: " + (", ".join(links) if links else "nenhum"))
        print("===============================")
