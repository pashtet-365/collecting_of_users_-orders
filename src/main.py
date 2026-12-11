"""
Головний файл запуску конфігуратора кавомашини (main.py).

Єдина точка входу в програму, яка імпортує функції всіх чотирьох учасників
та послідовно виконує етапи обробки замовлення.
"""
import argparse
import json
import os

from member_1_input_cnf import (
    print_available_functions,
    print_models_catalog,
    build_2cnf_formula,
    get_required_components,
    load_catalog,
    parse_user_selection,
    select_model,
    run_start_menu
)
from member_2_solver import validate_order_cnf
from member_3_alternatives import choose_alternative_cli
from member_4_visualization import (
    build_final_summary,
    print_final_summary,
    visualize_order_graph,
)

DEFAULT_FUNC_JSON_PATH = "data/func.json"
DEFAULT_DETAILS_JSON_PATH = "data/details.json"
DEFAULT_GRAPH_SAVE_PATH = "data/pictures/graph.png"

def parse_cli_args() -> argparse.Namespace:
    """Налаштовує та зчитує аргументи командного рядка."""
    parser = argparse.ArgumentParser(
        description="Конфігуратор кавомашини: підбір моделі, перевірка сумісності (2-SAT) та візуалізація графа."
    )
    parser.add_argument(
        "-m", "--model",
        type=str,
        default=None,
        help="Номер моделі кавомашини (наприклад: 1, 2 або 3). Якщо не вказано — запуск інтерактивного меню.",
    )
    parser.add_argument(
        "-f", "--functions",
        type=str,
        default=None,
        help="Номери функцій через пробіл у лапках (наприклад: '1 3 5').",
    )
    parser.add_argument(
        "--list-models",
        action="store_true",
        help="Вивести список усіх моделей кавомашин із характеристиками та завершити роботу.",
    )
    parser.add_argument(
        "--no-show",
        action="store_true",
        help="Зберегти зображення графа у файл без відкриття інтерактивного вікна Matplotlib.",
    )
    parser.add_argument(
        "--func-path",
        type=str,
        default=DEFAULT_FUNC_JSON_PATH,
        help=f"Шлях до JSON-файлу моделей і функцій (за замовчуванням: {DEFAULT_FUNC_JSON_PATH}).",
    )
    parser.add_argument(
        "--details-path",
        type=str,
        default=DEFAULT_DETAILS_JSON_PATH,
        help=f"Шлях до JSON-файлу деталей (за замовчуванням: {DEFAULT_DETAILS_JSON_PATH}).",
    )
    parser.add_argument(
        "-o", "--output",
        type=str,
        default=DEFAULT_GRAPH_SAVE_PATH,
        help=f"Шлях для збереження зображення графа (за замовчуванням: {DEFAULT_GRAPH_SAVE_PATH}).",
    )
    return parser.parse_args()


def main() -> None:
    """Запускає повний цикл конфігурації кавомашини."""
    args = parse_cli_args()

    #каталог + вибір моделі
    try:
        func_catalog, details_data = load_catalog(args.func_path, args.details_path)
        if args.list_models:
            print_models_catalog(func_catalog, show_functions=True)
            return

        if args.model is None and args.functions is None:
            run_start_menu(func_catalog, details_data)
        
        if args.model is None and args.functions is not None:
            print(
                f"Попередньо задані номери функцій: '{args.functions}'. "
                "Спочатку оберіть модель кавомашини зі списку нижче:"
            )
        funcs_data, free_volume = select_model(func_catalog, raw_input=args.model)
    except (FileNotFoundError, json.JSONDecodeError, OSError) as err:
        print(f"Помилка завантаження файлів каталогу: {err}")
        return
    except (ValueError, KeyError, TypeError) as err:
        print(f"Помилка параметра моделі: {err}")
        return
    except (KeyboardInterrupt, EOFError):
        print("\nРоботу програми перервано користувачем.")
        return



    #інфа про модель + виведення інфи про функції якщо було -m без -f

    model_names = list(func_catalog["models"].keys())
    selected_model_name = (
        model_names[int(args.model.strip()) - 1] if args.model is not None else None
    )
    raw_funcs = args.functions


    if args.model is not None and raw_funcs is None:
        print_available_functions(
            selected_model_name,
            free_volume,
            funcs_data,
            func_catalog["functions"],
        )

    #вибір функцій
    while True:
        try:
            user_want_funcs = parse_user_selection(funcs_data, raw_input=raw_funcs)
            if not user_want_funcs:
                print("Ви не обрали жодної функції. Виберіть хоча б один номер.")
                if raw_funcs is not None:
                    return
                continue
            user_wanted_details = get_required_components(user_want_funcs, funcs_data, details_data)
            final_formula = build_2cnf_formula(user_want_funcs, funcs_data, details_data)
            available, _ = validate_order_cnf(final_formula, user_wanted_details, free_volume, details_data)

            
            # альтернатива
            if not available:
                alternative = choose_alternative_cli(user_want_funcs, funcs_data, details_data, free_volume)
                if not alternative:
                    print("Замовлення скасовано. Спробуйте обрати інший набір функцій.")
                    raw_funcs = None
                    print_available_functions(
                        selected_model_name,
                        free_volume,
                        funcs_data,
                        func_catalog["functions"],
                    )
                    continue
                
                prompts = (
                    "Ви точно хочете продовжити? ('ні', щоб відмінити): ",
                    "Точно-точно? ",
                    "Точно-точно-точно? ",
                    "Ви дійсно не сумніваєтесь в своєму виборі? ",
                )
                confirmed = True
                for prompt in prompts:
                    if input(prompt).strip().lower() == "ні":
                        confirmed = False
                        break

                if not confirmed:
                    print("Замовлення скасовано. Спробуйте обрати інший набір функцій.")
                    raw_funcs = None
                    print_available_functions(
                        selected_model_name,
                        free_volume,
                        funcs_data,
                        func_catalog["functions"],
                    )
                    continue

                print(f"Підтверджено альтернативну конфігурацію: {alternative}")
                user_want_funcs = alternative
        except ValueError as err:
            print(f"Помилка введених даних: {err}. Спробуйте ще раз.")
            if raw_funcs is not None:
                return
            continue
        except KeyError as err:
            print(f"Помилка узгодженості даних у JSON (відсутній ключ {err}).")
            return
        except (KeyboardInterrupt, EOFError):
            print("\nРоботу конфігуратора перервано користувачем.")
            return



        try: #граф
            final_dict = build_final_summary(user_want_funcs, funcs_data, details_data, free_volume)
            print_final_summary(final_dict, details_data, func_catalog["functions"])
            output_dir = os.path.dirname(args.output)
            if output_dir:
                os.makedirs(output_dir, exist_ok=True)
            visualize_order_graph(
                user_want_funcs,
                funcs_data,
                details_data,
                save_path=args.output,
                show=not args.no_show,
            )
            print("Роботу конфігуратора завершено. До побачення!")
            break
        except (OSError, ValueError) as err:
            print(f"Не вдалося зберегти граф за шляхом '{args.output}': {err}")
            return



if __name__ == "__main__":
    main()
