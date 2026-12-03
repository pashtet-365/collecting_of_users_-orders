"""
Учасник 3: Пояснення причин відмови та пошук альтернатив методом Backtracking.

Завдання:
1. Використовувати `load_catalog` та `get_required_components` з `member_1_input_cnf`.
2. Якщо Учасник 2 повернув (False, cnf_clauses), визначити ВСІ причини неможливості замовлення:
   - які пари деталей та функцій конфліктують між собою (за полем 'incompatible_with' у `data/details.json`);
   - чи є перевищення ліміту об'єму (5000 см³) і на скільки см³.
3. За допомогою алгоритму Backtracking знайти всі максимальні за включенням допустимі
   підмножини функцій із запиту користувача (перевіряючи конфлікти та об'єм <= 5000 см³
   напряму за словниками `functions_data` та `details_data`).
4. Вивести пояснення причин, запропонувати пронумеровані альтернативи та повернути вибір клієнта.
"""

from typing import Any

from member_1_input_cnf import get_required_components, load_catalog


def explain_failure(
    selected_functions: list[str],
    functions_data: dict[str, list[str]] | None = None,
    details_data: dict[str, dict[str, Any]] | None = None,
    max_volume: int = 5000,
) -> dict[str, Any]:
    """
    Знаходить усі конфліктні пари деталей/функцій та перевіряє перевищення об'єму
    (обидві перевірки виконуються одночасно, навіть якщо вже є конфлікт).

    Вхідні дані:
        selected_functions (list[str]): функції, які обрав користувач.
        functions_data (dict[str, list[str]] | None): словник функцій із `data/func.json` (через `load_catalog`).
        details_data (dict[str, dict[str, Any]] | None): каталог деталей із `data/details.json` (через `load_catalog`).
        max_volume (int): ліміт об'єму в см³ (5000).

    Вихідні дані:
        dict[str, Any]: словник із ключами:
            - 'conflicting_components': list[tuple[str, str]]
            - 'conflicting_functions': list[tuple[str, str]]
            - 'total_volume': int
            - 'volume_excess': int (0, якщо об'єм у межах норми)

    >>> funcs = {"auto_cappuccino": ["D11"], "large_water_tank": ["D13"]}
    >>> details = {
    ...     "D11": {"volume": 450, "incompatible_with": ["D13"]},
    ...     "D13": {"volume": 1400, "incompatible_with": ["D11"]},
    ... }
    >>> res = explain_failure(["auto_cappuccino", "large_water_tank"], funcs, details)
    >>> res["conflicting_components"]
    [('D11', 'D13')]
    >>> res["conflicting_functions"]
    [('auto_cappuccino', 'large_water_tank')]
    >>> res["volume_excess"]
    0
    """
    # Якщо словники не передали — завантажуємо їх із JSON (функція Учасника 1)
    if functions_data is None or details_data is None:
        functions_data, details_data = load_catalog()

    # Збираємо всі потрібні деталі без повторів.
    components = []
    for func in selected_functions:
        for detail in functions_data[func]:
            if detail not in components:
                components.append(detail)

    # Шукаємо пари несумісних деталей, які обидві є в замовленні
    conflicting_components = []
    for detail in components:
        for other in details_data[detail]["incompatible_with"]:
            if other in components:
                if int(detail[1:]) < int(other[1:]):
                    pair = (detail, other)
                else:
                    pair = (other, detail)
                if pair not in conflicting_components:
                    conflicting_components.append(pair)

    # Для кожної пари деталей шукаємо, які функції їх потребують
    conflicting_functions = []
    for pair in conflicting_components:
        first_detail = pair[0]
        second_detail = pair[1]
        for func_1 in selected_functions:
            if first_detail not in functions_data[func_1]:
                continue
            for func_2 in selected_functions:
                if second_detail not in functions_data[func_2]:
                    continue
                func_pair = (func_1, func_2)
                reversed_pair = (func_2, func_1)
                if func_pair not in conflicting_functions and reversed_pair not in conflicting_functions:
                    conflicting_functions.append(func_pair)

    # Рахуємо сумарний об'єм і перевищення
    total_volume = 0
    for detail in components:
        total_volume += details_data[detail]["volume"]

    volume_excess = total_volume - max_volume
    if volume_excess < 0:
        volume_excess = 0

    return {
        "conflicting_components": conflicting_components,
        "conflicting_functions": conflicting_functions,
        "total_volume": total_volume,
        "volume_excess": volume_excess,
    }

def find_valid_alternatives(
    selected_functions: list[str],
    functions_data: dict[str, list[str]] | None = None,
    details_data: dict[str, dict[str, Any]] | None = None,
    max_volume: int = 5000,
) -> list[list[str]]:
    """
    За допомогою алгоритму Backtracking знаходить усі максимальні допустимі
    підмножини функцій із початкового запиту користувача.
    Сумісність та об'єм кожної підмножини перевіряються напряму за `details_data`.

    Вхідні дані:
        selected_functions (list[str]): початковий список функцій від користувача.
        functions_data (dict[str, list[str]] | None): словник функцій із `data/func.json`.
        details_data (dict[str, dict[str, Any]] | None): каталог деталей із `data/details.json`.
        max_volume (int): ліміт об'єму в см³ (5000).

    Вихідні дані:
        list[list[str]]: список максимальних допустимих комбінацій функцій,
            відсортований за кількістю функцій та сумарним об'ємом за спаданням.

    >>> funcs = {
    ...     "auto_cappuccino": ["D11"],
    ...     "large_water_tank": ["D13"],
    ...     "remote_control": ["D15"],
    ... }
    >>> details = {
    ...     "D11": {"volume": 450, "incompatible_with": ["D13"]},
    ...     "D13": {"volume": 1400, "incompatible_with": ["D11"]},
    ...     "D15": {"volume": 100, "incompatible_with": []},
    ... }
    >>> sorted(find_valid_alternatives(["auto_cappuccino", "large_water_tank", "remote_control"], funcs, details))
    [['auto_cappuccino', 'remote_control'], ['large_water_tank', 'remote_control']]
    """
    ...


def choose_alternative_cli(
    selected_functions: list[str],
    functions_data: dict[str, list[str]] | None = None,
    details_data: dict[str, dict[str, Any]] | None = None,
    max_volume: int = 5000,
    raw_choice: str | None = None,
) -> list[str]:
    """
    Виводить причини відхилення замовлення, показує допустимі альтернативи
    та повертає обраний користувачем варіант (у циклі повторює запит при помилці вводу).

    Вхідні дані:
        selected_functions (list[str]): початковий запит користувача.
        functions_data (dict[str, list[str]] | None): словник функцій із `data/func.json`.
        details_data (dict[str, dict[str, Any]] | None): каталог деталей із `data/details.json`.
        max_volume (int): максимальний об'єм у см³ (5000).
        raw_choice (str | None): номер вибраної альтернативи ('1', '2', ... або '0' для скасування).

    Вихідні дані:
        list[str]: затверджений альтернативний список функцій (або [] при скасуванні).
    """
    ...


if __name__ == "__main__":
    import doctest

    doctest.testmod(verbose=True)
