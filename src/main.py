"""
Головний файл запуску конфігуратора кавомашини (main.py).

Єдина точка входу в програму, яка імпортує функції всіх чотирьох учасників
та послідовно виконує етапи обробки замовлення:
1. Учасник 1 (`member_1_input_cnf`): завантаження `data/func.json` та `data/details.json`,
   вибір функцій користувачем, валідація вводу та побудова 2-КНФ формули.
2. Учасник 2 (`member_2_solver`): перевірка 2-КНФ формули та ліміту об'єму (5000 см³).
3. Учасник 3 (`member_3_alternatives`): якщо замовлення неможливе — пояснення причин
   і пошук альтернатив методом Backtracking.
4. Учасник 4 (`member_4_visualization`): вивід фінальної комплектації, ціни та графа.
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
MAX_VOLUME_CM3 = 5000


def main() -> None:
    """Запускає повний цикл конфігурації кавомашини."""
    


if __name__ == "__main__":
    main()
