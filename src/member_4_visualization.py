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

# import matplotlib.patches as mpatches
# import matplotlib.pyplot as plt
# import networkx as nx
# from matplotlib.lines import Line2D

from member_1_input_cnf import get_required_components, load_catalog


def build_final_summary(
    final_functions: list[str],
    functions_data: dict[str, list[str]] | None = None,
    details_data: dict[str, dict[str, Any]] | None = None,
    max_volume: int = 5000,
) -> dict[str, Any]:
    """
    Формує підсумкову специфікацію замовлення: реалізовані функції, встановлені деталі,
    зайнятий та вільний об'єм, сумарну ціну.
    Якщо словники баз не передано явно, завантажує їх через `load_catalog()`.

    Вхідні дані:
        final_functions (list[str]): фінальний список ключів функцій.
        functions_data (dict[str, list[str]] | None): словник функцій із `data/func.json`.
        details_data (dict[str, dict[str, Any]] | None): каталог деталей із `data/details.json`.
        max_volume (int): ліміт об'єму корпусу в см³ (5000).

    Вихідні дані:
        dict[str, Any]: словник із ключами:
            - 'functions': list[str]
            - 'components': list[str] (відсортовані за номером деталі)
            - 'total_volume': int
            - 'remaining_volume': int
            - 'total_price': int

    >>> funcs = {"remote_control": ["D15", "D16"]}
    >>> details = {
    ...     "D15": {"name": "Wi-Fi", "volume": 100, "price": 850},
    ...     "D16": {"name": "Контролер", "volume": 50, "price": 600},
    ... }
    >>> summary = build_final_summary(["remote_control"], funcs, details)
    >>> summary["components"]
    ['D15', 'D16']
    >>> (summary["total_volume"], summary["remaining_volume"], summary["total_price"])
    (150, 4850, 1450)
    """
    ...


def print_final_summary(
    summary: dict[str, Any],
    details_data: dict[str, dict[str, Any]] | None = None,
) -> None:
    """
    Виводить у консоль підсумковий звіт по зібраній кавомашині.

    Вхідні дані:
        summary (dict[str, Any]): словник результату від `build_final_summary`.
        details_data (dict[str, dict[str, Any]] | None): каталог деталей із `data/details.json`.
    """
    ...


def visualize_order_graph(
    final_functions: list[str],
    functions_data: dict[str, list[str]],
    details_data: dict[str, dict[str, Any]],
    save_path: str,
    show: bool = True,
) -> Any:
    """
    Будує орієнтований граф функцій і деталей (NetworkX) та відображає його (Matplotlib):
    - зелені вершини: вибрані та реалізовані функції;
    - сині вершини: встановлені деталі;
    - світло-сірі вершини: неактивні функції та деталі;
    - червоні пунктирні ребра: несумісність між деталями.

    Вхідні дані:
        final_functions (list[str]): реалізовані функції замовлення.
        functions_data (dict[str, list[str]] | None): словник усіх функцій із `data/func.json`.
        details_data (dict[str, dict[str, Any]] | None): каталог усіх деталей із `data/details.json`.
        save_path (str | None): шлях для збереження зображення графа (за бажанням).
        show (bool): чи відкривати інтерактивне вікно Matplotlib.

    Вихідні дані:
        networkx.DiGraph: побудований граф функцій та деталей.

    >>> funcs = {"remote_control": ["D15"]}
    >>> details = {"D15": {"name": "Wi-Fi", "volume": 100, "price": 850, "incompatible_with": []}}
    >>> g = visualize_order_graph(["remote_control"], funcs, details, show=False)
    >>> sorted(g.nodes())
    ['D15', 'remote_control']
    >>> list(g.edges())
    [('remote_control', 'D15')]
    """
    ...


if __name__ == "__main__":
    import doctest

    doctest.testmod(verbose=True)
