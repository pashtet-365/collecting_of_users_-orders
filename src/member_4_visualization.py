"""
Учасник 4: Підсумкова специфікація замовлення та візуалізація графа (NetworkX + Matplotlib).

Завдання:
1. Використовувати готові функції з `member_1_input_cnf` (`load_catalog`, `get_required_components`).
2. Прийняти фінальний валідний набір функцій та словники з `data/func.json` і `data/details.json`.
3. Обчислити список усіх встановлених деталей (D1–D21), зайнятий і вільний об'єм та загальну ціну.
4. Вивести у консоль реалізовані функції та встановлені деталі (з назвами з `data/details.json`).
5. Побудувати граф функцій та деталей у NetworkX і відобразити його через Matplotlib,
   підсвітивши вибрані функції та встановлені внаслідок цього деталі.
"""

from typing import Any

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import networkx as nx
from matplotlib.lines import Line2D

from member_1_input_cnf import get_required_components, load_catalog


def build_final_summary(
    final_functions: list[str],
    functions_data: dict[str, list[str]],
    details_data: dict[str, dict[str, Any]],
    max_volume: int,
    base_price: int = 0,
) -> dict[str, Any]:
    """
    Формує підсумкову специфікацію замовлення: реалізовані функції, усі встановлені деталі
    (з урахуванням `requires`), зайнятий та залишковий вільний об'єм, сумарну ціну.

    Вхідні дані:
        final_functions (list[str]): фінальний список ключів функцій.
        functions_data (dict[str, list[str]]): словник функцій обраної моделі `{код: [прямі_деталі]}`.
        details_data (dict[str, dict[str, Any]]): каталог деталей із `data/details.json`.
        max_volume (int): вільний об'єм обраної моделі в см³ (3200 / 5600 / 9800).
        base_price (int): базова ціна обраної моделі (без додаткових деталей).

    Вихідні дані:
        dict[str, Any]: словник із ключами:
            - 'functions': list[str]
            - 'components': list[str] (відсортовані за номером деталі)
            - 'total_volume': int
            - 'remaining_volume': int
            - 'total_price': int

    >>> funcs = {"F6": ["D15"]}
    >>> details = {
    ...     "D15": {"name": "Wi-Fi модуль", "volume": 100, "price": 850, "requires": ["D16"]},
    ...     "D16": {"name": "Модуль пам'яті", "volume": 50, "price": 550, "requires": []},
    ... }
    >>> summary = build_final_summary(["F6"], funcs, details, max_volume=5600)
    >>> summary["components"]
    ['D15', 'D16']
    >>> (summary["total_volume"], summary["remaining_volume"], summary["total_price"])
    (150, 5450, 1400)
    >>> build_final_summary(["F6"], funcs, details, 5600, 10000)["total_price"]
    11400
    """
    components = []
    for function in final_functions:
        if function not in functions_data:
            continue
        for detail in functions_data[function]:
            if detail not in components:
                components.append(detail)

    index = 0
    while index < len(components):
        detail = components[index]
        needed = details_data[detail].get('requires', [])
        for extra in needed:
            if extra not in components:
                components.append(extra)
        index += 1

    numbers = []
    for detail in components:
        numbers.append(int(detail[1:]))
    numbers.sort()
    components = []
    for number in numbers:
        components.append('D' + str(number))

    volume = 0
    price = base_price
    for detail in components:
        volume += details_data[detail]['volume']
        price += details_data[detail]['price']

    return {
        'functions': final_functions,
        'components': components,
        'total_volume': volume,
        'remaining_volume': max_volume - volume,
        'total_price': price,
    }


def print_final_summary(
    summary: dict[str, Any],
    details_data: dict[str, dict[str, Any]],
    func_catalog: dict[str, Any] | None,
) -> None:
    """
    Виводить у консоль підсумковий звіт по зібраній кавомашині.

    Вхідні дані:
        summary (dict[str, Any]): словник результату від `build_final_summary`.
        details_data (dict[str, dict[str, Any]]): каталог деталей із `data/details.json`.
        func_catalog (dict[str, Any] | None): повний словник із `data/func.json` для виводу назв функцій.
    """
    print('=' * 50)
    print('ПІДСУМКОВА СПЕЦИФІКАЦІЯ ЗАМОВЛЕННЯ')
    print('=' * 50)

    print('Реалізовані функції:')
    for function in summary['functions']:
        if func_catalog is not None and function in func_catalog:
            name = func_catalog[function]['name']
            print(f'  {function} — {name}')
        else:
            print(f'  {function}')

    print()
    print('Встановлені деталі:')
    for detail in summary['components']:
        info = details_data[detail]
        name = info['name']
        volume = info['volume']
        price = info['price']
        print(f'  {detail} — {name} ({volume} см³, {price} грн)')

    print()
    print(f"Зайнятий об'єм: {summary['total_volume']} см³")
    print(f"Вільний об'єм: {summary['remaining_volume']} см³")
    print(f"Загальна ціна: {summary['total_price']} грн")
    print('=' * 50)


def visualize_order_graph(
    final_functions: list[str],
    functions_data: dict[str, list[str]],
    details_data: dict[str, dict[str, Any]],
    save_path: str | None = None,
    show: bool = True,
    func_catalog: dict[str, Any] | None = None,
) -> Any:
    """
    Будує орієнтований граф функцій і деталей (NetworkX) та відображає його (Matplotlib):
    - зелені вершини: вибрані та реалізовані функції;
    - сині вершини: встановлені деталі (прямі та підтягнуті через `requires`);
    - світло-сірі вершини: неактивні функції та деталі;
    - суцільні ребра: зв'язки `функція -> деталь` та `деталь -> необхідна деталь (requires)`;
    - червоні пунктирні ребра: несумісність між деталями (`incompatible_with`).

    Вхідні дані:
        final_functions (list[str]): реалізовані функції замовлення.
        functions_data (dict[str, list[str]]): словник функцій обраної моделі.
        details_data (dict[str, dict[str, Any]]): каталог усіх деталей із `data/details.json`.
        save_path (str | None): шлях для збереження зображення графа (за бажанням).
        show (bool): чи відкривати інтерактивне вікно Matplotlib.
        func_catalog (dict[str, Any] | None): словник із `data/func.json` для підписів функцій.

    Вихідні дані:
        networkx.DiGraph: побудований граф функцій та деталей.

    >>> funcs = {"F6": ["D15"]}
    >>> details = {
    ...     "D15": {"name": "Wi-Fi", "volume": 100, "price": 850, "requires": ["D16"], "incompatible_with": []},
    ...     "D16": {"name": "Пам'ять", "volume": 50, "price": 550, "requires": [], "incompatible_with": []},
    ... }
    >>> g = visualize_order_graph(["F6"], funcs, details, show=False)
    >>> sorted(g.nodes())
    ['D15', 'D16', 'F6']
    >>> sorted(g.edges())
    [('D15', 'D16'), ('F6', 'D15')]
    """
    summary = build_final_summary(final_functions, functions_data, details_data, 0)
    chosen = final_functions + summary['components']

    graph = nx.DiGraph()
    for function in functions_data:
        graph.add_node(function, layer=0)

    queue = []
    for function in functions_data:
        for detail in functions_data[function]:
            if detail not in graph:
                graph.add_node(detail, layer=1)
                queue.append(detail)
            graph.add_edge(function, detail, kind='uses')

    index = 0
    while index < len(queue):
        detail = queue[index]
        layer = graph.nodes[detail]['layer']
        for extra in details_data[detail].get('requires', []):
            if extra not in graph:
                graph.add_node(extra, layer=layer + 1)
                queue.append(extra)
            graph.add_edge(detail, extra, kind='requires')
        index += 1

    for detail in queue:
        for other in details_data[detail].get('incompatible_with', []):
            if other in graph and not graph.has_edge(other, detail):
                graph.add_edge(detail, other, kind='incompatible')

    colors = []
    labels = {}
    for node in graph.nodes:
        if node in final_functions:
            colors.append('#8fd18f')
        elif node in chosen:
            colors.append('#7fb3e6')
        else:
            colors.append('#e0e0e0')
        if node in details_data:
            labels[node] = node + '\n' + details_data[node]['name']
        elif func_catalog is not None and node in func_catalog:
            labels[node] = node + '\n' + func_catalog[node]['name']
        else:
            labels[node] = node

    solid = []
    dashed = []
    shades = []
    for start, end in graph.edges:
        if graph.edges[start, end]['kind'] == 'incompatible':
            dashed.append((start, end))
        else:
            solid.append((start, end))
            if start in chosen and end in chosen:
                shades.append('#333333')
            else:
                shades.append('#cccccc')

    positions = nx.multipartite_layout(graph, subset_key='layer')

    figure = plt.figure(figsize=(16, 10))
    nx.draw_networkx_nodes(graph, positions, node_color=colors,
                           node_size=1800, edgecolors='gray')
    nx.draw_networkx_labels(graph, positions, labels=labels, font_size=7)
    if solid:
        nx.draw_networkx_edges(graph, positions, edgelist=solid, edge_color=shades,
                               arrows=True, arrowsize=12, node_size=1800)
    if dashed:
        nx.draw_networkx_edges(graph, positions, edgelist=dashed, edge_color='red',
                               style='dashed', arrows=True, arrowstyle='-',
                               connectionstyle='arc3,rad=0.4', node_size=1800)

    legend = [
        mpatches.Patch(color='#8fd18f', label='Вибрані функції'),
        mpatches.Patch(color='#7fb3e6', label='Встановлені деталі'),
        mpatches.Patch(color='#e0e0e0', label='Неактивні функції та деталі'),
        Line2D([0], [0], color='#333333', label='Функція → деталь, деталь → requires'),
        Line2D([0], [0], color='red', linestyle='--', label='Несумісність'),
    ]
    plt.legend(handles=legend, loc='lower left')
    plt.title('Граф функцій і деталей замовлення')
    plt.axis('off')

    if save_path is not None:
        plt.savefig(save_path, dpi=200, bbox_inches='tight')
    if show:
        plt.show()
    else:
        plt.close(figure)
    return graph


if __name__ == "__main__":
    import doctest

    doctest.testmod(verbose=True)
