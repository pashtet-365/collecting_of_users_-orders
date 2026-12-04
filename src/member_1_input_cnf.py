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

Literal = tuple[str, bool]
Clause = tuple[Literal, Literal]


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
    """
    ...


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
    ...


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
    ...


def choice() -> int:
    """Зчитує пункт меню (0, 1 або 2) з перевіркою коректності вводу."""
    while True:
        user = input("Ваш вибір: ").strip()
        if not user.isdigit() or int(user) not in [0, 1, 2]:
            print("Натисніть 1 або 2 або 0 залежно від вашого вибору")
        else:
            return int(user)


if __name__ == "__main__":
    func_catalog, details_catalog = load_catalog("data/func.json", "data/details.json")
    print("● ● ●  COFFEE / TERMINAL")
    print("─" * 44)
    print("COFFEE MACHINE CONFIGURATOR")
    print("1. Створити замовлення")
    print("2. Переглянути моделі кавомашин")
    print("0. Вихід")
    user_choice = choice()

    if user_choice == 2:
        # Вивести характеристики всіх моделей (Coffee Mini, Coffee Basic, Coffee Max) із func_catalog["models"]

        print("1. Створити замовлення")
        print("2. Переглянути несумісні функції")
        print("0. Повернутися до головного меню")
        user_choice = choice()

        if user_choice == 2:
            # Вивести актуальний список усіх 6 пар несумісних функцій із причинами та моделями
            # Зчитати вибір користувача (1 — оформити замовлення, 0 — вихід)
            ...

    if user_choice == 1:
        # Викликати select_model(func_catalog), вивести доступні для обраної моделі функції
        # та зчитати вибір користувача через parse_user_selection(...)
        ...