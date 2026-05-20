"""
trivia.py - Sustainability Trivia for UST Eco Clash
===================================================
Uses a question bank and integrates trivia checks
directly into gameplay through action success/failure and cost modifiers.
"""


import os
import random

LAST_TRIVIA_QUESTION = None


# ============================================
# question bank
# ============================================

TRIVIA_QUESTIONS = [
    {
        "question": "Which of the following is true about the Student Sustainability Leadership Program (SSLP)?",
        "options": [
            "It is a student employment opportunity designed to prepare the next generation of environmental leaders.",
            "It provides hands-on experience with sustainability on campus.",
            "It increases student sustainability knowledge and action through peer-education.",
            "All of the above.",
        ],
        "correct": 3,
        "category": "Student Sustainability Leadership Program",
        "is_true_false": False,
    },
    {
        "question": "The Student Sustainability Leadership Program (SSLP) is only for students with environmental majors.",
        "options": ["True", "False"],
        "correct": 1,
        "category": "Student Sustainability Leadership Program",
        "is_true_false": True,
    },
    {
        "question": "Which of the following is NOT a way to conserve energy?",
        "options": [
            "Unplugging any devices when not in use.",
            "Turning off lights when leaving the room.",
            "Keeping windows closed to retain heat indoors in the winter.",
            "Washing laundry in small loads instead of full loads.",
        ],
        "correct": 3,
        "category": "Energy",
        "is_true_false": False,
    },
    {
        "question": "Keeping blinds closed during the hottest parts of the day to limit excess heat in the summer is a way to conserve energy.",
        "options": ["True", "False"],
        "correct": 0,
        "category": "Energy",
        "is_true_false": True,
    },
    {
        "question": "What is the name of the series of gardens around campus that attract pollinators and supports the study of pollinator activity on campus?",
        "options": ["Bee Garden", "Pollinator Path", "Butterfly Garden", "Bee Path"],
        "correct": 1,
        "category": "Pollinator Path",
        "is_true_false": False,
    },
    {
        "question": "The Pollinator Path is a series of gardens around campus which attract pollinators and support the study of pollinator activity on campus.",
        "options": ["True", "False"],
        "correct": 0,
        "category": "Pollinator Path",
        "is_true_false": True,
    },
    {
        "question": "Where is there a bike repair station located on campus?",
        "options": [
            "On the south side of O'Shaughnessy Stadium.",
            "Inside the secure bike storage in Frey Residence Hall.",
            "Inside the secure bike storage in Schoenecker Hall North.",
            "All of the above.",
        ],
        "correct": 3,
        "category": "Bike",
        "is_true_false": False,
    },
    {
        "question": "A bike repair station is located between ASC and O'Shaughnessy Stadium.",
        "options": ["True", "False"],
        "correct": 0,
        "category": "Bike",
        "is_true_false": True,
    },
    {
        "question": "Which of the following is NOT a helpful tip for reducing food waste?",
        "options": [
            "Storing produce properly.",
            "Planning meals at the beginning of the week.",
            "Only purchasing what you need.",
            "Storing all items from the store in the refrigerator.",
        ],
        "correct": 3,
        "category": "Food",
        "is_true_false": False,
    },
    {
        "question": "You get 25 cents off for bringing a reusable cup at campus coffee shops.",
        "options": ["True", "False"],
        "correct": 0,
        "category": "Food",
        "is_true_false": True,
    },
    {
        "question": "Which of the following is NOT a way to conserve water?",
        "options": [
            "Eating more plant-based meals.",
            "Taking shorter showers.",
            "Leaving the sink on while brushing your teeth.",
            "Only washing full loads of laundry.",
        ],
        "correct": 2,
        "category": "Water",
        "is_true_false": False,
    },
    {
        "question": "The water that collects in the storm drains located on campus and the surrounding streets ends up in the Mississippi River.",
        "options": ["True", "False"],
        "correct": 0,
        "category": "Water",
        "is_true_false": True,
    },
    {
        "question": "The Sustainable Communities Partnership (SCP) collaborates with local and regional government, non-profit, and campus partners to integrate sustainability projects important to communities into St. Thomas courses. Which of the following disciplines have courses that have included an SCP project?",
        "options": ["Marketing", "Engineering", "Theology", "All of the above and more!"],
        "correct": 3,
        "category": "Academics/Research",
        "is_true_false": False,
    },
    {
        "question": "St. Thomas does not offer a sustainability minor.",
        "options": ["True", "False"],
        "correct": 1,
        "category": "Academics/Research",
        "is_true_false": True,
    },
    {
        "question": "Dining Services reduces waste by..",
        "options": [
            "Safely recovering leftover food to be donated.",
            "Offering reusable to-go containers in T's.",
            "Offering a discount for bringing your own reusable cup to campus coffee shops.",
            "All of the above.",
        ],
        "correct": 3,
        "category": "Reuse",
        "is_true_false": False,
    },
    {
        "question": "Tommies Closet is a monthly pop-up that allows students to shop for secondhand clothes donated by fellow Tommies.",
        "options": ["True", "False"],
        "correct": 0,
        "category": "Reuse",
        "is_true_false": True,
    },
    {
        "question": "At St. Thomas, plastics with a number _ in the recycling triangle are NOT accepted for recycling.",
        "options": ["1", "2", "4", "5"],
        "correct": 2,
        "category": "Recycling",
        "is_true_false": False,
    },
    {
        "question": "Plastic bags can be recycled in the blue recycling bins around campus.",
        "options": ["True", "False"],
        "correct": 1,
        "category": "Recycling",
        "is_true_false": True,
    },
    {
        "question": "All of the following items are accepted for organics recycling (compost), EXCEPT",
        "options": ["All food scraps", "Napkins", "All paper cups", "Flower trimmings"],
        "correct": 2,
        "category": "Organics Recycling",
        "is_true_false": False,
    },
    {
        "question": "At St. Thomas, items that are placed in the green organics recycling bins are turned into compost that can be used in gardens and lawns.",
        "options": ["True", "False"],
        "correct": 0,
        "category": "Organics Recycling",
        "is_true_false": True,
    },
    {
        "question": "Where is there a specialized recycling bin located on campus?",
        "options": [
            "Outside the Campus Store in Murray-Herrick",
            "In the entrance to the Facilities & Design Center",
            "In the create[space]",
            "All of the above",
        ],
        "correct": 3,
        "category": "Specialized Recycling",
        "is_true_false": False,
    },
    {
        "question": "Plastic bags are accepted for recycling at the specialized recycling stations on campus.",
        "options": ["True", "False"],
        "correct": 0,
        "category": "Specialized Recycling",
        "is_true_false": True,
    },
]



def get_random_question(category=None):
    """Return a random trivia question, avoiding the most recently returned question when possible."""
    global LAST_TRIVIA_QUESTION

    if category is not None:
        filtered = [q for q in TRIVIA_QUESTIONS if q.get("category") == category]
        candidates = filtered if filtered else TRIVIA_QUESTIONS
    else:
        candidates = TRIVIA_QUESTIONS

    if LAST_TRIVIA_QUESTION is not None and len(candidates) > 1:
        candidates = [q for q in candidates if q is not LAST_TRIVIA_QUESTION]

    question = random.choice(candidates)
    LAST_TRIVIA_QUESTION = question
    return question


#  select question by search 
def select_question_by_search(current_category=None, goal_category=None):
    """
    Use a search algorithm to select a trivia question path.
    For demo: just return a question from the goal_category if possible.
    """
    if goal_category:
        qs = [q for q in TRIVIA_QUESTIONS if q.get("category") == goal_category]
        if qs:
            return random.choice(qs)
    return get_random_question()


def ask_question_interactive(question_dict, show_question=True):
    if show_question:
        print("\n" + "=" * 60)
        print("SUSTAINABILITY TRIVIA")
        print("=" * 60)
        print(f"\n{question_dict['question']}\n")
        for i, option in enumerate(question_dict["options"]):
            print(f"  {chr(65 + i)}. {option}")

    while True:
        try:
            if len(question_dict["options"]) == 2:
                raw = input("\nYour answer (A/B): ").strip().upper()
            else:
                raw = input("\nYour answer (A/B/C/D): ").strip().upper()

            idx = ord(raw) - 65
            if 0 <= idx < len(question_dict["options"]):
                return idx

            print("Invalid input. Please enter a valid letter.")
        except Exception:
            print("Invalid input. Please try again.")


def check_answer(question_dict, user_answer_idx, show_feedback=True):
    is_correct = (user_answer_idx == question_dict["correct"])
    correct_answer = question_dict["options"][question_dict["correct"]]

    if show_feedback:
        if is_correct:
            print(f"\n[CORRECT] The answer is: {correct_answer}")
        else:
            chosen = question_dict["options"][user_answer_idx]
            print(f"\n[INCORRECT] You answered: {chosen}")
            print(f"  Correct answer: {correct_answer}")

    return is_correct


def ask_trivia_for_move(interactive=True):
    """Return movement cost multiplier: 1.0 if correct, 2.0 if incorrect."""
    q = get_random_question()

    if interactive:
        print("\nAnswer to continue...")
        ans = ask_question_interactive(q)
        ok = check_answer(q, ans)
    else:
        ok = (random.random() < 0.7)

    return 1.0 if ok else 2.0


def ask_trivia_for_action(action_type, interactive=True):
    """Return action result payload used by game logic and minimax callback."""
    q = get_random_question()

    if interactive:
        print(f"\n[ACTION: {action_type}] Answer to proceed...")
        ans = ask_question_interactive(q)
        ok = check_answer(q, ans)
    else:
        ok = (random.random() < 0.7)

    if not ok:
        return {
            "success": False,
            "cost_modifier": 2.0,
            "score_delta": -2,
            "reason": "trivia_failed",
        }

    return {
        "success": True,
        "cost_modifier": 1.0,
        "score_delta": 2,
        "reason": "trivia_passed",
    }
def trigger_trivia_with_search(current_category=None, goal_category=None, interactive=True):
    q = select_question_by_search(current_category, goal_category)
    if interactive:
        ans = ask_question_interactive(q)
        ok = check_answer(q, ans)
    else:
        ok = (random.random() < 0.7)
    return ok


def simulate_trivia_outcome(correct_probability=0.7):
    return random.random() < correct_probability


def get_categories():
    return sorted({q.get("category", "Unknown") for q in TRIVIA_QUESTIONS})


def get_questions_by_category(category):
    return [q for q in TRIVIA_QUESTIONS if q.get("category") == category]


def get_question_stats():
    stats = {}
    for q in TRIVIA_QUESTIONS:
        cat = q.get("category", "Unknown")
        stats[cat] = stats.get(cat, 0) + 1
    return stats


def simulate_trivia_session(num_questions=5, interactive=True):
    score = 0
    results = []

    print("\n" + "=" * 60)
    print(f"TRIVIA SESSION - {num_questions} Questions")
    print("=" * 60)

    for i in range(num_questions):
        q = get_random_question()
        print(f"\nQuestion {i + 1}/{num_questions}")

        if interactive:
            ans = ask_question_interactive(q)
            ok = check_answer(q, ans)
        else:
            ok = (random.random() > 0.5)

        if ok:
            score += 1

        results.append({
            "question": q["question"],
            "category": q.get("category", "Unknown"),
            "correct": ok,
        })

    pct = (score / num_questions) * 100.0

    print("\n" + "=" * 60)
    print("SESSION COMPLETE")
    print("=" * 60)
    print(f"Score: {score}/{num_questions} ({pct:.1f}%)")
    print("=" * 60 + "\n")

    return {
        "score": score,
        "total": num_questions,
        "percentage": pct,
        "results": results,
    }

