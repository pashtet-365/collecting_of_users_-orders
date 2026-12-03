"""
Головний файл запуску конфігуратора кавомашини (main.py).

Єдина точка входу в програму, яка імпортує функції всіх чотирьох учасників
та послідовно виконує етапи обробки замовлення.
"""
from member_1_input_cnf import (
    build_2cnf_formula,
    get_required_components,
    load_catalog,
    parse_user_selection,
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
MAX_VOLUME = 5000


def main() -> None:
    """Запускає повний цикл конфігурації кавомашини."""
    while True:
        funcs_data, details_data = load_catalog(FUNC_JSON_PATH, DETAILS_JSON_PATH)
        user_want_funcs = parse_user_selection(funcs_data)
        user_wanted_details = get_required_components(user_want_funcs, funcs_data)
        final_formula = build_2cnf_formula(user_want_funcs, funcs_data, details_data)
        available = validate_order_cnf(final_formula, user_wanted_details, details_data, MAX_VOLUME)
        if not available:
            altertnative = choose_alternative_cli(user_want_funcs, funcs_data, details_data, MAX_VOLUME)
            if not altertnative:
                print("ну ти бурмалду якусь вибрав. перероблюй")
                continue
            else:
                print(f"трохи бурмалда, але можеш взяти таке: {alternative}")
                continue
        final_dict = build_final_summary(user_want_funcs, functions_data, details_data, MAX_VOLUME)
        print_final_summary(final_dict, details_data):
        visualize_order_graph(user_want_funcs, functions_data, details_data, "data/pictures/graph.png")
        break




if __name__ == "__main__":
    main()
