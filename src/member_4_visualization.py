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
    functions_data: dict[str, list[str]],
    details_data: dict[str, dict[str, Any]],
    max_volume: int,
) -> dict[str, Any]:
    """
    Формує підсумкову специфікацію замовлення: реалізовані функції, усі встановлені деталі
    (з урахуванням `requires`), зайнятий та залишковий вільний об'єм, сумарну ціну.

    Вхідні дані:
        final_functions (list[str]): фінальний список ключів функцій.
        functions_data (dict[str, list[str]]): словник функцій обраної моделі `{код: [прямі_деталі]}`.
        details_data (dict[str, dict[str, Any]]): каталог деталей із `data/details.json`.
        max_volume (int): вільний об'єм обраної моделі в см³ (3200 / 5600 / 9800).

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
    """
    ...


def print_final_summary(
    summary: dict[str, Any],
    details_data: dict[str, dict[str, Any]],
    func_catalog: dict[str, Any],
) -> None:
    """
    Виводить у консоль підсумковий звіт по зібраній кавомашині.

    Вхідні дані:
        summary (dict[str, Any]): словник результату від `build_final_summary`.
        details_data (dict[str, dict[str, Any]]): каталог деталей із `data/details.json`.
        func_catalog (dict[str, Any] | None): повний словник із `data/func.json` для виводу назв функцій.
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
    ...


if __name__ == "__main__":
    import doctest

    doctest.testmod(verbose=True)
