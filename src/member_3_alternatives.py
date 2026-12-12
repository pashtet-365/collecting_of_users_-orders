"""
Учасник 3: Пояснення причин відмови та пошук альтернатив методом Backtracking.

Завдання:
1. Використовувати `load_catalog` та `get_required_components` з `member_1_input_cnf`.
2. Якщо Учасник 2 повернув (False, cnf_clauses), визначити ВСІ причини неможливості замовлення:
   - які пари деталей та функцій конфліктують між собою (за полем 'incompatible_with' у `data/details.json`,
     включно з непрямими залежностями деталей із `requires`);
   - чи є перевищення ліміту вільного об'єму обраної моделі і на скільки см³.
3. За допомогою алгоритму Backtracking знайти всі максимальні за включенням допустимі
   підмножини функцій із запиту користувача.
4. Вивести пояснення причин, запропонувати пронумеровані альтернативи та повернути вибір клієнта.
"""

from typing import Any

from member_1_input_cnf import get_required_components, load_catalog

# Пояснення, чому пари деталей несумісні (пара відсортована за номером деталі)
INCOMPATIBILITY_REASONS = {
    ("D5", "D17"): "обидва займають верхній відсік",
    ("D11", "D13"): "обидва займають задній відсік",
    ("D8", "D20"): "обидва займають бічний відсік",
    ("D11", "D23"): "гарячий нагрівач не дає охолоджувачу тримати лід",
    ("D6", "D19"): "вібрація кавомолки спотворює зважування",
    ("D27", "D28"): "над чашкою є місце лише для одного подавального вузла",
}


def explain_failure(
    selected_functions: list[str],
    functions_data: dict[str, list[str]],
    max_volume: int,
    details_data: dict[str, dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """
    Знаходить усі конфліктні пари деталей/функцій (з урахуванням залежностей `requires`)
    та перевіряє перевищення вільного об'єму обраної моделі.

    >>> funcs = {"F4": ["D11"], "F5": ["D13"]}
    >>> details = {
    ...     "D10": {"volume": 100, "requires": [], "incompatible_with": []},
    ...     "D11": {"volume": 700, "requires": ["D10"], "incompatible_with": ["D13"]},
    ...     "D13": {"volume": 1650, "requires": ["D10"], "incompatible_with": ["D11"]},
    ... }
    >>> res = explain_failure(["F4", "F5"], funcs, 5600, details)
    >>> res["conflicting_components"]
    [('D11', 'D13')]
    >>> res["conflicting_functions"]
    [('F4', 'F5')]
    >>> res["volume_excess"]
    0
    """
    components = sorted(
        get_required_components(selected_functions, functions_data, details_data),
        key=lambda item: int(item[1:]),
    )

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

    func_components = {
        func: get_required_components([func], functions_data, details_data)
        for func in selected_functions
    }

    conflicting_functions = []
    for pair in conflicting_components:
        first_detail = pair[0]
        second_detail = pair[1]
        for func_1 in selected_functions:
            if first_detail not in func_components[func_1]:
                continue
            for func_2 in selected_functions:
                if func_1 == func_2 or second_detail not in func_components[func_2]:
                    continue
                func_pair = (func_1, func_2)
                reversed_pair = (func_2, func_1)
                if (
                    func_pair not in conflicting_functions
                    and reversed_pair not in conflicting_functions
                ):
                    conflicting_functions.append(func_pair)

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
    functions_data: dict[str, list[str]],
    max_volume: int,
    details_data: dict[str, dict[str, Any]] | None=None,
) -> list[list[str]]:
    """
    За допомогою алгоритму Backtracking знаходить усі максимальні допустимі
    підмножини функцій із початкового запиту користувача з урахуванням `requires`.

    >>> funcs = {"F4": ["D11"], "F5": ["D13"], "F6": ["D15"]}
    >>> details = {
    ...     "D10": {"volume": 100, "requires": [], "incompatible_with": []},
    ...     "D11": {"volume": 700, "requires": ["D10"], "incompatible_with": ["D13"]},
    ...     "D13": {"volume": 1650, "requires": ["D10"], "incompatible_with": ["D11"]},
    ...     "D15": {"volume": 100, "requires": [], "incompatible_with": []},
    ... }
    >>> find_valid_alternatives(["F4", "F5", "F6"], funcs, 5600, details)
    [['F4', 'F6'], ['F5', 'F6']]
    """
    if details_data is None:
        _, details_data = load_catalog()

    def is_valid(funcs: list[str]) -> bool:
        """Перевіряє, чи набір функцій не має конфліктів і влазить в об'єм."""
        components = get_required_components(funcs, functions_data, details_data)

        for detail in components:
            for other in details_data[detail]["incompatible_with"]:
                if other in components:
                    return False

        total_volume = 0
        for detail in components:
            total_volume += details_data[detail]["volume"]
        return total_volume <= max_volume

    results = []

    def backtrack(index: int, current: list[str]) -> None:
        if index == len(selected_functions):
            for func in selected_functions:
                if func not in current and is_valid(current + [func]):
                    return
            results.append(current.copy())
            return

        func = selected_functions[index]

        if is_valid(current + [func]):
            current.append(func)
            backtrack(index + 1, current)
            current.pop()

        backtrack(index + 1, current)

    backtrack(0, [])
    return results


def choose_alternative_cli(
    selected_functions: list[str],
    functions_data: dict[str, list[str]],
    details_data: dict[str, dict[str, Any]],
    max_volume: int,
    raw_choice: str | None = None,
    functions_catalog: dict[str, Any] | None = None,  # словник функцій, щоб взяти назви
    function_names: dict[str, str] | None = None,
) -> list[str]:
    """
    Виводить причини відхилення замовлення, показує допустимі альтернативи
    та повертає обраний користувачем варіант (у циклі повторює запит при помилці вводу).
    Якщо користувач обрав 0 або альтернатив немає — повертає порожній список.

    function_names — словник {код функції: назва}. Якщо не передано, назви
    беруться з каталогу (`load_catalog`), щоб клієнт бачив не лише F1, F2, ...
    """
    if function_names is None and functions_catalog is not None:
        function_names = {
            code: data["name"] for code, data in functions_catalog.items()
        }
    if function_names is None:
        try:
            func_catalog, _ = load_catalog()
            function_names = {
                code: data["name"] for code, data in func_catalog["functions"].items()
            }
        except (OSError, KeyError, ValueError):
            function_names = {}

    def func_label(code: str) -> str:
        name = function_names.get(code)
        return f"{code} «{name}»" if name else code

    def detail_label(code: str) -> str:
        name = details_data.get(code, {}).get("name")
        return f"{code} «{name}»" if name else code

    info = explain_failure(selected_functions, functions_data, max_volume, details_data)

    print("\nЗАМОВЛЕННЯ НЕМОЖЛИВЕ")
    for func_1, func_2 in info["conflicting_functions"]:
        print(f"Несумісні функції: {func_label(func_1)} і {func_label(func_2)}")
    for detail_1, detail_2 in info["conflicting_components"]:
        line = f"Причина: деталі {detail_label(detail_1)} і {detail_label(detail_2)} несумісні"
        reason = INCOMPATIBILITY_REASONS.get((detail_1, detail_2))
        if reason:
            line += f" — {reason}"
        print(line)
    if info["volume_excess"] > 0:
        print(f"Об'єм: {info['total_volume']} / {max_volume} см³, "
              f"перевищення на {info['volume_excess']} см³")

    alternatives = find_valid_alternatives(
        selected_functions, functions_data, max_volume, details_data
    )
    if not alternatives:
        print("Допустимих альтернатив немає.")
        return []

    print("\nДопустимі альтернативи:")
    for number, alternative in enumerate(alternatives, start=1):
        volume = explain_failure(alternative, functions_data, max_volume, details_data)["total_volume"]
        print(f"{number}. {' + '.join(func_label(f) for f in alternative)} — {volume} см³")
    print("0. Скасувати замовлення")

    while True:
        if raw_choice is None:
            raw_choice = input("Ваш вибір: ")
        choice = raw_choice.strip()
        raw_choice = None

        if choice == "0":
            return []
        if choice.isdigit() and 1 <= int(choice) <= len(alternatives):
            return alternatives[int(choice) - 1]
        print(f"Введіть число від 0 до {len(alternatives)}.")


if __name__ == "__main__":
    import doctest

    doctest.testmod(verbose=True)
