"""
Учасник 1: Завантаження JSON-бази, консольний вибір функцій, валідація та генерація 2-КНФ.

Завдання:
1. Завантажити файли `data/func.json` та `data/details.json`.
2. Вивести вітальне повідомлення та пронумерований список доступних функцій з `data/func.json`.
3. Прийняти вибір користувача у циклі: якщо ввід некоректний (літери, числа поза межами 1..N),
   вивести повідомлення про помилку та попросити ввести дані повторно. Прибрати дублікати.
4. Перевести вибрані функції у множину необхідних деталей (D1–D21).
5. Об'єднати правила несумісності з `data/details.json` та вимоги користувача в одну 2-КНФ формулу.

Формат літерала в 2-КНФ: tuple[str, bool]
    Наприклад: ("D1", True) — деталь встановлена, ("D11", False) — ¬D11.
Формат клаузи в 2-КНФ: tuple[tuple[str, bool], tuple[str, bool]]
    Наприклад: (("D11", False), ("D13", False)) — диз'юнкт (¬D11 ∨ ¬D13).
"""

import json
from typing import Any

Literal = tuple[str, bool]
Clause = tuple[Literal, Literal]


def load_catalog(
    func_path: str = "data/func.json",
    details_path: str = "data/details.json",
) -> tuple[dict[str, list[str]], dict[str, dict[str, Any]]]:
    """
    Завантажує словники функцій та деталей із JSON-файлів у папці data/.

    Вхідні дані:
        func_path (str): шлях до JSON-файлу з функціями (за замовчуванням 'data/func.json').
        details_path (str): шлях до JSON-файлу з деталями (за замовчуванням 'data/details.json').

    Вихідні дані:
        tuple[dict[str, list[str]], dict[str, dict[str, Any]]]:
            кортеж (functions_data, details_data).
    """
    with open(func_path, "r", encoding="utf-8") as f:
        functions_data = json.load(f)

    with open(details_path, "r", encoding="utf-8") as f:
        details_data = json.load(f)

    return functions_data, details_data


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
        functions_data (dict[str, list[str]]): словник функцій, завантажений з `data/func.json`.
        raw_input (str | None): рядок номерів через пробіл (якщо None — зчитується через input()).

    Вихідні дані:
        list[str]: список унікальних ключів вибраних функцій (наприклад, ['auto_cappuccino']).

    Винятки:
        ValueError: викидається лише якщо передано некоректний рядок у параметр `raw_input`.

    >>> funcs = {"auto_cappuccino": ["D1"], "bean_grinding": ["D5"], "remote_control": ["D15"]}
    >>> parse_user_selection(funcs, raw_input="1 3 1")
    ['auto_cappuccino', 'remote_control']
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
                raise  # тест: передаємо помилку далі
            print(error)  # людина: показуємо помилку й питаємо знову


def get_required_components(
    selected_functions: list[str],
    functions_data: dict[str, list[str]],
) -> set[str]:
    """
    Переводить список вибраних функцій у множину унікальних необхідних деталей.

    Вхідні дані:
        selected_functions (list[str]): ключі вибраних функцій.
        functions_data (dict[str, list[str]]): словник функцій із `data/func.json`.

    Вихідні дані:
        set[str]: множина кодів деталей (наприклад, {'D1', 'D2', 'D15'}).

    >>> funcs = {"auto_cappuccino": ["D1", "D2"], "bean_grinding": ["D2", "D5"]}
    >>> sorted(get_required_components(["auto_cappuccino", "bean_grinding"], funcs))
    ['D1', 'D2', 'D5']
    """
    ...


def build_2cnf_formula(
    selected_functions: list[str],
    functions_data: dict[str, list[str]],
    details_data: dict[str, dict[str, Any]],
) -> list[Clause]:
    """
    Формує єдину 2-КНФ формулу (кон'юнкцію клауз), об'єднуючи:
    1. Правила несумісності деталей із `data/details.json`: (¬A ∨ ¬B).
    2. Одиничні клаузи (X ∨ X) для кожної деталі, потрібної для вибраних функцій.

    Вхідні дані:
        selected_functions (list[str]): вибрані користувачем функції.
        functions_data (dict[str, list[str]]): словник функцій із `data/func.json`.
        details_data (dict[str, dict[str, Any]]): каталог деталей із `data/details.json`.

    Вихідні дані:
        list[Clause]: список клауз 2-КНФ для передачі Учаснику 2.

    >>> funcs = {"auto_cappuccino": ["D11"], "large_water_tank": ["D13"]}
    >>> details = {
    ...     "D11": {"incompatible_with": ["D13"]},
    ...     "D13": {"incompatible_with": ["D11"]},
    ... }
    >>> build_2cnf_formula(["auto_cappuccino", "large_water_tank"], funcs, details)
    [(('D11', False), ('D13', False)), (('D11', True), ('D11', True)), (('D13', True), ('D13', True))]
    """
    ...


def choice():
    while True:
        user = input("Ваш вибір: ")
        user = user.strip()
        if not isinstance(user, int) and int(user) not in [0, 1, 2]:
            print("Натисніть 1 або 2 або 0 залежно віж вашого вибору")
        else:
            return user


if __name__ == "__main__":
    file_dict = load_catalog("../data/func.json", "../data/details.json")2
    # import doctest
    # doctest.testmod(verbose=True)
    MAX_VOLUME = 5000
    print("● ● ●  COFFEE / TERMINAL")
    print("─" * 44)
    print("COFFEE MACHINE CONFIGURATOR")
    print("1. Створити замовлення")
    print("2. Переглянути моделі кавомашин")
    print("0. Вихід")
    user_choice = int(choice())
    if user_choice == 2:

        print("Модель: Coffee Basic")
        print("Тип: напівавтоматична ріжкова кавомашина")
        print("Габарити: 30 × 20 × 30 см (загальний об’єм 18 000 см³)")
        print("Резервуар води: 1 л | Піддон: 300 мл")
        print("Базові функції: еспресо, гаряча вода, ручне спінювання молока,")
        print("                контроль температури та рівня води, ручне промивання")
        print(f"Вільний об’єм для додаткових деталей: {MAX_VOLUME} см³")
        print("─" * 44)

        print("1. Створити замовлення")
        print("2. Переглянути несумісні функції")
        print("0. Повернутися до головного меню")
        user_choice = int(choice())
        if user_choice == 2:
            print("""НЕСУМІСНІ ФУНКЦІЇ
────────────────────────────────────────────
F2 / F7: Перемелювання зерен / Гарячий шоколад
   Причина: D5 (Вбудована кавомолка) і D17 (Диспенсер сухого шоколаду)
   займають один верхній відсік

F3 / F8: Автоматичне очищення / Автоматичне регулювання міцності
   Причина: D8 (Модуль гідроочищення контуру) і D20 (Бічний блок регулювання дози води)
   займають один бічний відсік

F4 / F5: Одночасне приготування кави та пари / Збільшення резервуара води
   Причина: D11 (Додатковий насос високого тиску) і D13 (Збільшений резервуар для води)
   займають один задній відсік
────────────────────────────────────────────""")
            while True:
                user_choice = input(
                    "Натисніть 1, щоб оформити замовлення, або 0 для виходу"
                )
                if user_choice == 1:
                    break
    if user_choice == 1:
        print("""●  ●  ●     COFFEE / TERMINAL
────────────────────────────────────────────
1. Автоматичне капучино
2. Перемелювання зерен
3. Автоматичне очищення
4. Одночасне приготування кави та пари
5. Збільшення резервуара води
6. Дистанційне керування
7. Гарячий шоколад
8. Автоматичне регулювання міцності""")
        user_function = input("Введіть номери через пробіл: ")
