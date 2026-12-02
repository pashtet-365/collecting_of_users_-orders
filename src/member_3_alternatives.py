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
    ...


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