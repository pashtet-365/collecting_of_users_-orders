"""
Учасник 2: Перевірка виконуваності 2-КНФ (алгоритм Косараю) та контроль ліміту об'єму.

Завдання:
1. Прийняти об'єднану 2-КНФ формулу від Учасника 1 (за потреби використати `load_catalog`).
2. Побудувати імплікаційний граф і знайти сильно зв'язні компоненти (SCC) алгоритмом Косараю.
3. Перевірити, чи існує словник значень {деталь: True/False}, за якого вся 2-КНФ істинна
   (немає x і ¬x в одній SCC).
4. Паралельно перевірити, чи не перевищує сумарний об'єм потрібних деталей допустимий ліміт (5000 см³).
5. Повернути (True, cnf_clauses), якщо замовлення допустиме, або (False, cnf_clauses) для Учасника 3.
"""

from typing import Any

Literal = tuple[str, bool]
Clause = tuple[Literal, Literal]


def solve_2sat(cnf_clauses: list[Clause]) -> tuple[bool, dict[str, bool]]:
    """
    Розв'язує задачу 2-SAT через побудову імплікаційного графа та пошук SCC алгоритмом Косараю.

    Вхідні дані:
        cnf_clauses (list[Clause]): список клауз 2-КНФ вигляду [((var1, state1), (var2, state2)), ...].

    Вихідні дані:
        tuple[bool, dict[str, bool]]:
            - (True, assignment), якщо розв'язок існує (словник {деталь: True/False},
              за якого кожна клауза у списку дає True);
            - (False, {}), якщо формула суперечлива.

    >>> valid_cnf = [(('D11', False), ('D13', False)), (('D11', True), ('D11', True))]
    >>> ok, assign = solve_2sat(valid_cnf)
    >>> ok
    True
    >>> assign['D11'], assign['D13']
    (True, False)
    >>> conflict_cnf = [
    ...     (('D11', False), ('D13', False)),
    ...     (('D11', True), ('D11', True)),
    ...     (('D13', True), ('D13', True)),
    ... ]
    >>> solve_2sat(conflict_cnf)
    (False, {})
    """
    graph = {}

    for a, b in cnf_clauses:
        not_a = (a[0], not a[1])
        not_b = (b[0], not b[1])

        for vertex in (a, b, not_a, not_b):
            if vertex not in graph:
                graph[vertex] = []

        graph[not_a].append(b)
        graph[not_b].append(a)


    reverse_graph = {}

    for vertex in graph:
        reverse_graph[vertex] = []

    for vertex, neighbours in graph.items():
        for neighbour in neighbours:
            reverse_graph[neighbour].append(vertex)

    visited = set()
    order = []

    def dfs(vertex):
        visited.add(vertex)

        for neighbour in graph[vertex]:
            if neighbour not in visited:
                dfs(neighbour)

        order.append(vertex)

    for vertex in graph:
        if vertex not in visited:
            dfs(vertex)

        components = {}

    def dfs_reverse(vertex, component_id):
        components[vertex] = component_id

        for neighbour in reverse_graph[vertex]:
            if neighbour not in components:
                dfs_reverse(neighbour, component_id)

    component_id = 0

    for vertex in reversed(order):
        if vertex not in components:
            dfs_reverse(vertex, component_id)
            component_id += 1

        assignment = {}

    for vertex in graph:
        detail = vertex[0]

        positive = (detail, True)
        negative = (detail, False)

        if components[positive] == components[negative]:
            return False, {}

        assignment[detail] = components[positive] > components[negative]

    return True, assignment



def check_volume_limit(
    required_components: set[str],
    details_data: dict[str, dict[str, Any]] | None = None,
    max_volume: int = 5000,
) -> tuple[bool, int]:
    """
    Перевіряє, чи вкладається сумарний об'єм вибраних деталей у ліміт корпусу кавомашини.
    Якщо `details_data` не передано явно, завантажує його через `load_catalog()`.

    Вхідні дані:
        required_components (set[str]): множина унікальних кодів деталей замовлення.
        details_data (dict[str, dict[str, Any]] | None): каталог деталей із `data/details.json`.
        max_volume (int): максимально допустимий об'єм у см³ (5000).

    Вихідні дані:
        tuple[bool, int]: (True/False чи не перевищено ліміт, сумарний об'єм у см³).

    >>> details = {"D15": {"volume": 100}, "D16": {"volume": 50}}
    >>> check_volume_limit({"D15", "D16"}, details, max_volume=5000)
    (True, 150)
    >>> check_volume_limit({"D15", "D16"}, details, max_volume=100)
    (False, 150)
    """
    total_volume = 0

    for detail in required_components:
        total_volume += details_data[detail]["volume"]

    return total_volume <= max_volume, total_volume


def validate_order_cnf(
    cnf_clauses: list[Clause],
    required_components: set[str],
    details_data: dict[str, dict[str, Any]],
    max_volume: int = 5000,
) -> tuple[bool, list[Clause]]:
    """
    Головна функція Учасника 2: перевіряє одночасно виконуваність 2-КНФ та ліміт об'єму.
    Якщо `details_data` не передано явно, завантажує його через `load_catalog()`.

    Вхідні дані:
        cnf_clauses (list[Clause]): об'єднана 2-КНФ формула від Учасника 1.
        required_components (set[str]): множина потрібних деталей замовлення.
        details_data (dict[str, dict[str, Any]] | None): каталог деталей із `data/details.json`.
        max_volume (int): максимальний об'єм у см³ (5000).

    Вихідні дані:
        tuple[bool, list[Clause]]:
            - (True, cnf_clauses), якщо замовлення сумісне і вкладається в ліміт;
            - (False, cnf_clauses), якщо виявлено конфлікт або перевищення об'єму.

    >>> details = {
    ...     "D11": {"volume": 450, "incompatible_with": ["D13"]},
    ...     "D13": {"volume": 1400, "incompatible_with": ["D11"]},
    ... }
    >>> ok_cnf = [(('D11', False), ('D13', False)), (('D11', True), ('D11', True))]
    >>> validate_order_cnf(ok_cnf, {"D11"}, details, 5600) == (True, ok_cnf)
    True
    >>> bad_cnf = ok_cnf + [(('D13', True), ('D13', True))]
    >>> validate_order_cnf(bad_cnf, {"D11", "D13"}, details, 5600) == (False, bad_cnf)
    True
    """
    sat_ok, assignment = solve_2sat(cnf_clauses)

    volume_ok, total_volume = check_volume_limit(
        required_components, details_data, max_volume
    )

    return sat_ok and volume_ok, cnf_clauses


if __name__ == "__main__":
    import doctest

    doctest.testmod(verbose=True)
