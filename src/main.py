"""
Головний файл запуску конфігуратора кавомашини (main.py).

Єдина точка входу в програму, яка імпортує функції всіх чотирьох учасників
та послідовно виконує етапи обробки замовлення.
"""
import os
import json

from member_1_input_cnf import (
    build_2cnf_formula,
    get_required_components,
    load_catalog,
    parse_user_selection,
    select_model,
)
from member_2_solver import validate_order_cnf
from member_3_alternatives import choose_alternative_cli
from member_4_visualization import (
    build_final_summary,
    print_final_summary,
    visualize_order_graph,
)

FUNC_JSON_PATH = "data/func.json"
DETAILS_JSON_PATH = "data/details.json"
GRAPH_SAVE_PATH = "data/pictures/graph.png"


def main() -> None:
    """Запускає повний цикл конфігурації кавомашини."""
    try:
        func_catalog, details_data = load_catalog(FUNC_JSON_PATH, DETAILS_JSON_PATH)
        funcs_data, free_volume = select_model(func_catalog)
    except (FileNotFoundError, json.JSONDecodeError, OSError) as err:
        print(f"Помилка завантаження файлів каталогу: {err}")
        return
    except (KeyboardInterrupt, EOFError):
        print("\nРоботу конфігуратора перервано користувачем.")
        return
    while True:
        try:
            user_want_funcs = parse_user_selection(funcs_data)
            if not user_want_funcs:
                print("Ви не обрали жодної функції. Виберіть хоча б один номер")
                continue
            user_wanted_details = get_required_components(user_want_funcs, funcs_data, details_data)
            final_formula = build_2cnf_formula(user_want_funcs, funcs_data, details_data)
            available, _ = validate_order_cnf(final_formula, user_wanted_details, details_data, free_volume)
            if not available:
                alternative = choose_alternative_cli(user_want_funcs, funcs_data, details_data, free_volume)
                if not alternative:
                    print("Замовлення скасовано. Спробуйте обрати інший набір функцій.")
                    continue
                print(f"Підтверджено альтернативну конфігурацію: {alternative}")
                user_want_funcs = alternative

            final_dict = build_final_summary(user_want_funcs, funcs_data, details_data, free_volume)
            print_final_summary(final_dict, details_data)
            os.makedirs(os.path.dirname(GRAPH_SAVE_PATH), exist_ok=True)
            visualize_order_graph(user_want_funcs, funcs_data, details_data, GRAPH_SAVE_PATH)
            break
        except ValueError as err:
            print(f"Помилка введених даних: {err}. Спробуйте ще раз.")
            continue
        except KeyError as err:
            print(f"Помилка узгодженості даних у JSON (відсутній ключ {err}).")
            return
        except (KeyboardInterrupt, EOFError):
            print("\nРоботу конфігуратора перервано користувачем.")
            return




if __name__ == "__main__":
    main()
