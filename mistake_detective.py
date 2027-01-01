# Mistake Detective: برنامج بيعرف إنت غلطت ليه، مش بس صح ولا غلط
import json
import math
import random

HISTORY_FILE = "mistakes.txt"
QUESTIONS_FILE = "my_questions.json"  # الأسئلة اللي إنت بتضيفها

# أخطاء مشهورة البرنامج يخمنها من النسبة بين إجابتك والإجابة الصح
PATTERNS = [
    (1000, "units", "Maybe check prefixes like milli or kilo."),
    (100, "units", "Maybe check cm and m."),
    (60, "units", "Maybe check seconds and minutes."),
    (3.6, "units", "Maybe check km/h and m/s."),
    (10, "power", "Maybe check your decimal point."),
    (2, "formula", "Maybe you missed a 2 or a 0.5 in the law."),
]

# نصيحة لكل نوع غلطة (dictionary)
ADVICE = {
    "units": "Write the unit next to every number before you calculate.",
    "formula": "Write the law first, then replace the symbols.",
    "square": "Check every power, like t² or v².",
    "sign": "When a term crosses the = sign, its sign flips.",
    "power": "Check the decimal point and powers of 10.",
    "other": "Solve again slowly, one step per line.",
}

# كل سؤال dictionary، والأسئلة كلها في list
# mistakes = الإجابة الغلط المشهورة : (نوعها، تلميح)
QUESTIONS = [
    {
        "text": "A car moves at 72 km/h for 10 s. Distance in m?",
        "answer": 200,
        "solution": "72 km/h = 20 m/s, so d = 20 x 10 = 200 m",
        "mistakes": {720: ("units", "You didn't convert km/h to m/s.")},
    },
    {
        "text": "A ball falls from rest for 3 s (g = 10). Distance in m?",
        "answer": 45,
        "solution": "d = 0.5 x g x t² = 0.5 x 10 x 9 = 45 m",
        "mistakes": {
            90: ("formula", "You forgot the 0.5."),
            30: ("formula", "That is the final speed, not the distance."),
            15: ("square", "You forgot to square the time."),
        },
    },
    {
        "text": "How many moles are in 36 g of water (M = 18 g/mol)?",
        "answer": 2,
        "solution": "n = m / M = 36 / 18 = 2 mol",
        "mistakes": {
            648: ("formula", "You multiplied instead of dividing."),
            0.5: ("formula", "Your fraction is upside down."),
        },
    },
    {
        "text": "Kinetic energy (J) of a 2 kg ball moving at 3 m/s?",
        "answer": 9,
        "solution": "KE = 0.5 x m x v² = 0.5 x 2 x 9 = 9 J",
        "mistakes": {
            3: ("square", "You forgot to square the speed."),
            18: ("formula", "You forgot the 0.5."),
        },
    },
    {
        "text": "A 500 mA current passes through 10 ohms. Voltage in V?",
        "answer": 5,
        "solution": "500 mA = 0.5 A, so V = I x R = 0.5 x 10 = 5 V",
        "mistakes": {5000: ("units", "You didn't convert mA to A.")},
    },
    {
        "text": "Solve for x: 2x - 6 = -10",
        "answer": -2,
        "solution": "2x = -10 + 6 = -4, so x = -2",
        "mistakes": {
            -8: ("sign", "-6 becomes +6 on the other side."),
            2: ("sign", "Check the sign of your result."),
        },
    },
]


def is_close(a, b):
    # الأرقام العشرية مش دايمًا بتتساوى بالظبط
    return math.isclose(a, b, rel_tol=0.005)  # سماحية 0.5%


def get_number():
    # بيفضل يسأل لحد ما المستخدم يكتب رقم أو q
    while True:
        text = input("Your answer (or q to quit): ").strip().lower()
        if text == "q":
            return None
        try:
            return float(text)
        except ValueError:
            print("Please type a number only.")


def find_mistake(question, answer):
    for wrong_value, info in question["mistakes"].items():
        if is_close(answer, wrong_value):
            return info
    return guess_mistake(question["answer"], answer)


def guess_mistake(correct, answer):
    if correct != 0:
        if is_close(answer, -correct):
            return ("sign", "Maybe a sign mistake.")
        ratio = answer / correct
        for factor, kind, hint in PATTERNS:
            if is_close(ratio, factor) or is_close(ratio, 1 / factor):
                return (kind, hint)
    return ("other", "This is not correct. Check your steps.")


def save_mistake(kind):
    # "a" معناها زود على الملف من غير ما تمسح القديم
    with open(HISTORY_FILE, "a") as file:
        file.write(kind + "\n")


def ask(question):
    # بيرجع False لو المستخدم عايز يخرج
    print("\n" + question["text"])
    for attempt in range(2):  # محاولتين لكل سؤال
        answer = get_number()
        if answer is None:
            return False
        if is_close(answer, question["answer"]):
            print("Correct!")
            break
        kind, hint = find_mistake(question, answer)
        print("Not quite:", hint)
        save_mistake(kind)
    print("Solution:", question["solution"])
    return True


def show_report():
    # بيعد كل نوع غلطة حصل كام مرة
    counts = {}
    try:
        with open(HISTORY_FILE) as file:
            for line in file:
                kind = line.strip()
                counts[kind] = counts.get(kind, 0) + 1
    except FileNotFoundError:
        pass

    if not counts:
        print("\nNo mistakes recorded yet.")
        return

    print("\n--- Your mistakes so far ---")
    for kind, number in counts.items():
        print(f"{kind}: {number}")
    weakest = max(counts, key=counts.get)
    print("Your weakest point:", weakest)
    print("Tip:", ADVICE.get(weakest, ADVICE["other"]))


def load_my_questions():
    try:
        with open(QUESTIONS_FILE, encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        return []


def add_question():
    text = input("Write your question: ").strip()
    if not text:
        return
    print("Now type the correct answer (a number).")
    answer = get_number()
    if answer is None:
        return
    solution = input("Solution steps (or press Enter): ").strip()

    questions = load_my_questions()
    questions.append({"text": text, "answer": answer,
                      "solution": solution or f"The answer is {answer}",
                      "mistakes": {}})
    with open(QUESTIONS_FILE, "w", encoding="utf-8") as file:
        json.dump(questions, file)
    print("Question saved.")


def practice():
    questions = QUESTIONS + load_my_questions()
    random.shuffle(questions)
    for question in questions:
        if not ask(question):
            break
    show_report()


def main():
    print("=== Mistake Detective ===")
    while True:
        print("\n1) Practice  2) Add my question  3) My report  4) Exit")
        choice = input("Choose: ").strip()
        if choice == "1":
            practice()
        elif choice == "2":
            add_question()
        elif choice == "3":
            show_report()
        elif choice == "4":
            break
        else:
            print("Choose 1, 2, 3 or 4.")


if __name__ == "__main__":
    main()
