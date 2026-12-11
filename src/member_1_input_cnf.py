"""
Учасник 1: Завантаження JSON-бази, вибір моделі та функцій, валідація і генерація 2-КНФ.

Завдання:
1. Завантажити файли `data/func.json` та `data/details.json`.
2. Реалізувати вибір моделі кавомашини (`Coffee Mini`, `Coffee Basic`, `Coffee Max`),
   щоб отримати її `free_volume` та перелік доступних функцій (`available_functions`).
3. Прийняти вибір функцій користувача у циклі з валідацією та видаленням дублікатів.
4. Перевести вибрані функції у множину всіх необхідних деталей (D1–D28) з урахуванням
   ланцюжка залежностей `requires` (пошук у глибину DFS).
5. Об'єднати правила несумісності (`¬A ∨ ¬B`), залежності деталей (`¬A ∨ B`)
   та вимоги користувача (`X ∨ X`) в одну 2-КНФ формулу.

Формат літерала в 2-КНФ: tuple[str, bool]
    Наприклад: ("D1", True) — деталь встановлена, ("D11", False) — ¬D11.
Формат клаузи в 2-КНФ: tuple[tuple[str, bool], tuple[str, bool]]
    Наприклад: (("D11", False), ("D13", False)) — диз'юнкт (¬D11 ∨ ¬D13).
"""

import json
from typing import Any
import sys

Literal = tuple[str, bool]
Clause = tuple[Literal, Literal]


def check_stop() -> None:
    """Завершує програму"""
    print("Роботу конфігуратора завершено. До побачення!")
    sys.exit()


def load_catalog(
    func_path: str = "data/func.json",
    details_path: str = "data/details.json",
) -> tuple[dict[str, Any], dict[str, dict[str, Any]]]:
    """
    Завантажує словники моделей/функцій та деталей із JSON-файлів у папці data/.

    Вхідні дані:
        func_path (str): шлях до JSON-файлу з моделями та функціями.
        details_path (str): шлях до JSON-файлу з деталями.

    Вихідні дані:
        tuple[dict[str, Any], dict[str, dict[str, Any]]]:
            кортеж (func_catalog, details_data).
    """
    with open(func_path, "r", encoding="utf-8") as f:
        functions_data = json.load(f)

    with open(details_path, "r", encoding="utf-8") as f:
        details_data = json.load(f)

    return functions_data, details_data


def print_models_catalog(
    func_catalog: dict[str, Any],
    show_functions: bool = True,
) -> None:
    """
    Виводить список усіх моделей кавомашин у форматі COFFEE / TERMINAL.
    Якщо show_functions=True (для --list-models), додатково показує функції кожної моделі.
    """
    models_dict = func_catalog["models"]
    functions_dict = func_catalog["functions"]

    text = "●  ●  ●     COFFEE / TERMINAL\n" + "─" * 44 + "\n"
    text += (
        "МОДЕЛІ КАВОМАШИН\n\n" if show_functions else "ОБЕРІТЬ МОДЕЛЬ КАВОМАШИНИ\n\n"
    )
    for idx, (m_name, m_info) in enumerate(models_dict.items(), start=1):
        text += f"{idx}. {m_name}\n"
        text += (
            f"   {m_info['dimensions']} | вільний об’єм: {m_info['free_volume']} см³ | "
            f"функцій на вибір: {len(m_info['available_functions'])}\n"
        )
        if show_functions:
            text += "   Доступні функції:\n"
            for f_idx, f_code in enumerate(m_info["available_functions"], start=1):
                text += f"      {f_idx}. {functions_dict[f_code]['name']}\n"
            text += "\n"
    text += "─" * 44
    print(text)


def print_available_functions(
    model_name: str | None,
    free_volume: int,
    funcs_data: dict[str, list[str]],
    functions_catalog: dict[str, Any],
) -> None:
    """Виводить пронумерований список доступних функцій обраної моделі та підказку для вводу."""
    header = f"\nМодель: {model_name}" if model_name else "\nОбрана модель"
    text = f"{header}\n"
    text += f"Вільний об’єм: {free_volume} см³\n"
    text += "─" * 44 + "\n"
    text += "ДОСТУПНІ ДОДАТКОВІ ФУНКЦІЇ\n"
    for idx, f_code in enumerate(funcs_data, start=1):
        text += f"{idx}. {functions_catalog[f_code]['name']}\n"
    text += "─" * 44 + "\n"
    text += (
        "Підказка: введіть номери потрібних функцій через пробіл (наприклад: 1 3 5)."
    )
    print(text)


def select_model(
    func_catalog: dict[str, Any],
    raw_input: str | None = None,
) -> tuple[dict[str, list[str]], int]:
    """
    Дозволяє користувачу вибрати модель кавомашини та повертає словник доступних
    для неї функцій {код_функції: [прямі_деталі]} і її вільний об'єм `free_volume`.

    Вхідні дані:
        func_catalog (dict[str, Any]): каталог із `data/func.json` з ключами 'models' і 'functions'.
        raw_input (str | None): номер моделі ('1', '2', '3') або None для консольного вводу.

    Вихідні дані:
        tuple[dict[str, list[str]], int]: (словник доступних функцій, free_volume у см³).

    >>> catalog = {
    ...     "models": {
    ...         "Coffee Mini": {"dimensions": "27 × 20 × 30 см", "free_volume": 3200,
    ...                         "available_functions": ["F1", "F3"]},
    ...         "Coffee Max": {"dimensions": "38 × 20 × 30 см", "free_volume": 9800,
    ...                        "available_functions": ["F1", "F3", "F9"]},
    ...     },
    ...     "functions": {
    ...         "F1": {"name": "Автоматичне капучино", "details": ["D1", "D3"]},
    ...         "F3": {"name": "Автоматичне очищення", "details": ["D8"]},
    ...         "F9": {"name": "Холодні напої з льодом", "details": ["D23"]},
    ...     },
    ... }
    >>> select_model(catalog, raw_input="1")
    ({'F1': ['D1', 'D3'], 'F3': ['D8']}, 3200)
    >>> select_model(catalog, raw_input="5")
    Traceback (most recent call last):
        ...
    ValueError: Номер моделі 5 поза допустимим діапазоном 1..2.
    """
    models = func_catalog["models"]
    functions = func_catalog["functions"]
    model_names = list(models.keys())

    # Меню моделей показуємо лише людині
    if raw_input is None:
        print_models_catalog(func_catalog, show_functions=False)

    while True:
        if raw_input is None:
            choice = input("Ваш вибір: ").strip()
        else:
            choice = raw_input.strip()

        try:
            if not choice.isdigit():
                raise ValueError(f"Некоректний ввід '{choice}': введіть номер моделі.")
            number = int(choice)
            if not 1 <= number <= len(model_names):
                raise ValueError(
                    f"Номер моделі {number} поза допустимим діапазоном 1..{len(model_names)}."
                )
            break
        except ValueError as error:
            if raw_input is not None:
                raise  # тест: передаємо помилку далі
            print(error)  # людина: показуємо помилку й питаємо знову

    model_name = model_names[number - 1]
    model = models[model_name]

    # Словник лише тих функцій, які є в обраній моделі: {код: [прямі деталі]}
    funcs_data = {}
    for code in model["available_functions"]:
        funcs_data[code] = functions[code]["details"]

    # Для людини одразу показуємо функції обраної моделі з номерами
    if raw_input is None:
        print_available_functions(
            model_name, model["free_volume"], funcs_data, functions
        )

    return funcs_data, model["free_volume"]


def parse_user_selection(
    functions_data: dict[str, list[str]],
    raw_input: str | None = None,
) -> list[str]:
    """
    Приймає вибір користувача за номерами ключів функцій із `functions_data`.

    Логіка обробки помилок:
    - Якщо `raw_input is None` (інтерактивний режим у консолі), функція працює в циклі `while True`:
      у разі некоректного вводу (літери, спецсимволи, номери < 1 або > N) виводить повідомлення
      про помилку та просить користувача ввести номери заново, доки не отримає валідний рядок.
    - Якщо `raw_input` передано явно як рядок (для автотестів), некоректний ввід викликає `ValueError`.
    - Повторювані номери у валідному вводі автоматично відфільтровуються (без дублікатів).

    Вхідні дані:
        functions_data (dict[str, list[str]]): словник функцій обраної моделі `{код: [деталі]}`.
        raw_input (str | None): рядок номерів через пробіл (якщо None — зчитується через input()).

    Вихідні дані:
        list[str]: список унікальних ключів вибраних функцій (наприклад, ['F1', 'F6']).

    Винятки:
        ValueError: викидається лише якщо передано некоректний рядок у параметр `raw_input`.

    >>> funcs = {"F1": ["D1"], "F2": ["D6"], "F6": ["D15"]}
    >>> parse_user_selection(funcs, raw_input="1 3 1")
    ['F1', 'F6']
    >>> parse_user_selection(funcs, raw_input="")
    []
    >>> parse_user_selection(funcs, raw_input="99")
    Traceback (most recent call last):
        ...
    ValueError: Номер функції 99 поза допустимим діапазоном 1..3.
    """
    le = list(functions_data.keys())
    len_ = len(le)

    while True:
        if raw_input is None:
            text = input("Введіть номери через пробіл: ")
        else:
            text = raw_input

        try:
            result = []
            for el in text.split():
                if not el.isdigit():
                    raise ValueError(
                        f"Некоректний ввід '{el}': введіть номери через пробіл."
                    )
                el = int(el)
                if not 1 <= el <= len_:
                    raise ValueError(
                        f"Номер функції {el} поза допустимим діапазоном 1..{len_}."
                    )
                if le[el - 1] not in result:
                    result.append(le[el - 1])
            return result

        except ValueError as error:
            if raw_input is not None:
                raise
            print(error)


def get_required_components(
    selected_functions: list[str],
    functions_data: dict[str, list[str]],
    details_data: dict[str, dict[str, Any]] | None = None,
) -> set[str]:
    """
    Переводить список вибраних функцій у множину унікальних необхідних деталей
    з урахуванням транзитивних залежностей `requires` із `details_data`.

    Вхідні дані:
        selected_functions (list[str]): ключі вибраних функцій.
        functions_data (dict[str, list[str]]): словник функцій обраної моделі.
        details_data (dict[str, dict[str, Any]] | None): каталог деталей із `data/details.json`.

    Вихідні дані:
        set[str]: множина кодів усіх необхідних деталей (наприклад, {'D1', 'D2', 'D3', ...}).
    """
    if details_data is None:
        _, details_data = load_catalog()

    result = set()
    part_result = []

    # прямі деталі вибраних функцій
    for el in selected_functions:
        part_result.extend(functions_data[el])

    # перевіряємо деталі по одній, доки є що перевіряти
    while part_result:
        det = part_result.pop()
        if det not in result:
            result.add(det)
            part_result.extend(details_data[det]["requires"])

    return result


def build_2cnf_formula(
    selected_functions: list[str],
    functions_data: dict[str, list[str]],
    details_data: dict[str, dict[str, Any]],
) -> list[Clause]:
    """
    Формує єдину 2-КНФ формулу (кон'юнкцію клауз), об'єднуючи:
    1. Правила несумісності деталей із `data/details.json`: (¬A ∨ ¬B).
    2. Залежності деталей із поля `requires`: (A -> B), тобто (¬A ∨ B).
    3. Одиничні клаузи (X ∨ X) для деталей, потрібних для вибраних функцій.

    Вхідні дані:
        selected_functions (list[str]): вибрані користувачем функції.
        functions_data (dict[str, list[str]]): словник функцій обраної моделі.
        details_data (dict[str, dict[str, Any]]): каталог деталей із `data/details.json`.

    Вихідні дані:
        list[Clause]: список клауз 2-КНФ для передачі Учаснику 2.
    """
    formula = []

    # 1. Несумісність: "A не стоїть АБО B не стоїть"
    for detail, info in details_data.items():
        for other in info["incompatible_with"]:
            clause = ((detail, False), (other, False))
            reverse = ((other, False), (detail, False))
            if clause not in formula and reverse not in formula:
                formula.append(clause)

    # 2. Залежність: "A не стоїть АБО B стоїть"
    for detail, info in details_data.items():
        for needed in info["requires"]:
            formula.append(((detail, False), (needed, True)))

    # 3. Вимога користувача: "X стоїть АБО X стоїть"
    added = []
    for func in selected_functions:
        for detail in functions_data[func]:
            if detail not in added:
                added.append(detail)
                formula.append(((detail, True), (detail, True)))

    return formula


def price(
    func_catalog: dict[str, Any],
    details_data: dict[str, dict[str, Any]],
    codes: list[str] | None = None,
) -> None:
    """
    Виводить вартість додаткових функцій: для кожної функції — усі потрібні деталі
    (разом із залежностями `requires`) з ціною та сумарну вартість.

    Вхідні дані:
        func_catalog (dict[str, Any]): каталог із `data/func.json` (ключ 'functions').
        details_data (dict[str, dict[str, Any]]): каталог деталей із `data/details.json`.
        codes (list[str] | None): які функції показати (якщо None — усі).
    """
    functions = func_catalog["functions"]
    if codes is None:
        codes = list(functions.keys())

    text = "ВАРТІСТЬ ДОДАТКОВИХ ФУНКЦІЙ\n" + "─" * 44 + "\n"
    for code in codes:
        details = get_required_components(
            [code], {code: functions[code]["details"]}, details_data
        )
        details = sorted(details, key=lambda d: int(d[1:]))

        text += f"{code} {functions[code]['name']}:\n"
        total = 0
        for det in details:
            cost = details_data[det]["price"]
            total += cost
            text += f"   {det} {details_data[det]['name']} — {cost} грн\n"
        text += f"   Разом: {total} грн\n\n"

    print(text)


def choice() -> int:
    """Зчитує пункт меню (0, 1 або 2) з перевіркою коректності вводу."""
    while True:
        user = input("Ваш вибір: ").strip()
        try:
            number = int(user)
            if number in [0, 1, 2, 3]:
                return number
            print("Натисніть 1, 2, 3 або 0 залежно від вашого вибору")
        except TypeError:
            print("Натисніть 1 або 2 або 3 або 0 залежно від вашого вибору")
        if not user.isdigit() or int(user) not in [0, 1, 2]:
            print("Натисніть 1 або 2 або 0 залежно від вашого вибору")
        else:
            return int(user)


def run_start_menu(
    func_catalog: dict[str, Any],
    details_catalog: dict[str, dict[str, Any]],
) -> None:
    """
    Показує стартове меню конфігуратора: створення замовлення (1),
    перегляд каталогу моделей і несумісних функцій (2) або вихід (0).
    """
    print("● ● ●  COFFEE / TERMINAL")
    print("─" * 44)
    print("COFFEE MACHINE CONFIGURATOR")
    print("1. Створити замовлення")
    print("2. Переглянути моделі кавомашин")
    print("3. Вартість функцій")
    print("0. Вихід")
    user_choice = choice()
    if user_choice == 3:
        price(func_catalog, details_catalog)
        print(
            "Примітка: якщо кілька функцій мають однакові деталі, кожна така деталь\n"
            "купується та оплачується лише один раз. Тому вартість замовлення з кількох\n"
            "функцій рахується за деталями, а не як сума вартостей окремих функцій."
        )
        print("1. Створити замовлення")
        print("2. Переглянути моделі кавомашин")
        print("0. Вихід")
        user_choice = choice()
    if user_choice == 2:
        models = func_catalog["models"]
        functions = func_catalog["functions"]

        text = "МОДЕЛІ КАВОМАШИН\n" + "─" * 44 + "\n"
        for number, (model_name, info) in enumerate(models.items(), start=1):
            text += f"{number}. {model_name}\n"
            text += f"   Габарити: {info['dimensions']}\n"
            text += f"   Загальний об’єм: {info['base_volume']} см³\n"
            text += (
                f"   Вільний об’єм для додаткових деталей: {info['free_volume']} см³\n"
            )
            text += f"   Максимум функцій одночасно: {info['max_functions']}\n"
            text += "   Доступні функції:\n"
            for code in info["available_functions"]:
                text += f"      {code} — {functions[code]['name']}\n"
            text += "\n"

        print(text)

        print("1. Створити замовлення")
        print("2. Переглянути несумісні функції")
        print("0. Вихід")
        user_choice = choice()

        if user_choice == 2:
            functions = func_catalog["functions"]
            models = func_catalog["models"]

            reasons = {
                ("D5", "D17"): "обидва займають верхній відсік",
                ("D11", "D13"): "обидва займають задній відсік",
                ("D8", "D20"): "обидва займають бічний відсік",
                ("D11", "D23"): "гарячий нагрівач не дає охолоджувачу тримати лід",
                ("D6", "D19"): "вібрація кавомолки спотворює зважування",
                ("D27", "D28"): "над чашкою є місце лише для одного подавального вузла",
            }
            func_parts = {}
            for code, info in functions.items():
                found = set()
                stack = list(info["details"])
                while stack:
                    detail = stack.pop()
                    if detail not in found:
                        found.add(detail)
                        stack.extend(details_catalog[detail]["requires"])
                func_parts[code] = found

            # Несумісні пари деталей з details.json (кожна пара один раз)
            detail_pairs = []
            for detail, info in details_catalog.items():
                for other in info["incompatible_with"]:
                    pair = tuple(sorted((detail, other), key=lambda d: int(d[1:])))
                    if pair not in detail_pairs:
                        detail_pairs.append(pair)

            text = "НЕСУМІСНІ ФУНКЦІЇ\n" + "─" * 44 + "\n"
            number = 0
            for d1, d2 in detail_pairs:
                for f1 in functions:
                    for f2 in functions:
                        if f1 < f2 and (
                            (d1 in func_parts[f1] and d2 in func_parts[f2])
                            or (d2 in func_parts[f1] and d1 in func_parts[f2])
                        ):
                            number += 1
                            in_models = [
                                name
                                for name, m in models.items()
                                if f1 in m["available_functions"]
                                and f2 in m["available_functions"]
                            ]
                            text += f"{number}. {f1} {functions[f1]['name']} / {f2} {functions[f2]['name']}\n"
                            text += f"   Деталі: {d1} {details_catalog[d1]['name']} / {d2} {details_catalog[d2]['name']}\n"
                            text += f"   Причина: {reasons.get((d1, d2), 'несумісні деталі')}\n"
                            text += f"   Моделі: {', '.join(in_models)}\n\n"
            print(text)
            print("1. Створити замовлення")
            print("0. Вихід")
            user_choice = choice()

    # перенесено в мейн

    # if user_choice == 1:
    #     funcs_data, free_volume = select_model(func_catalog)
    #     selected = parse_user_selection(funcs_data)
    #     if not selected:
    #         print("Ви не обрали жодної функції.")
    #     else:
    #         need_details = get_required_components(
    #             selected, funcs_data, details_catalog
    #         )
    #         formula = build_2cnf_formula(selected, funcs_data, details_catalog)

    #         print(f"Обрані функції: {selected}")
    #         print(f"Потрібні деталі: {sorted(need_details, key=lambda d: int(d[1:]))}")
    #         print(f"Кількість клауз у 2-КНФ: {len(formula)}")
    if user_choice == 0:
        check_stop()
