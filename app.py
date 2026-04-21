from flask import Flask, jsonify, redirect, render_template, request, session, url_for

from questions import MONEY_LADDER, QUESTIONS, SAFE_LEVELS
import os

app = Flask(__name__)
app.secret_key = os.urandom(24)  
def initialize_game() -> None:
    """Initialize session keys for a new KBC game."""
    session["current_index"] = 0
    session["current_winnings"] = 0
    session["last_safe_level"] = 0
    session["used_lifelines"] = {
        "fifty_fifty": False,
        "audience_poll": False,
    }
    session["game_over"] = False
    session["result_reason"] = "in_progress"  # in_progress, wrong, timeout, quit, completed
    session["last_correct_answer"] = ""
    session["completed_all"] = False


def get_timer_seconds(question_index: int, current_winnings: int):
    """Return per-level timer seconds, or None for no timer."""
    # Real-rule override: after crossing 3,20,000, timer is removed.
    if current_winnings >= 320000:
        return None

    # Index is 0-based, so convert to 1-based question number.
    question_number = question_index + 1
    if question_number <= 5:
        return 30
    if question_number <= 10:
        return 45
    if question_number <= 12:
        return 60
    return None


def get_correct_index(question: dict) -> int:
    """Find the index of the answer text in options."""
    return question["options"].index(question["answer"])


def set_game_result(reason: str, correct_answer: str = "") -> None:
    """Store result metadata in session."""
    session["game_over"] = True
    session["result_reason"] = reason
    session["last_correct_answer"] = correct_answer


def format_inr(value: int) -> str:
    """Format integer in Indian numbering style (e.g., 7000000 -> 70,00,000)."""
    number = str(max(0, int(value)))
    if len(number) <= 3:
        return number

    last_three = number[-3:]
    remaining = number[:-3]
    groups = []

    while len(remaining) > 2:
        groups.insert(0, remaining[-2:])
        remaining = remaining[:-2]

    if remaining:
        groups.insert(0, remaining)

    return ",".join(groups + [last_three])


def get_fallback_winnings(current_winnings: int) -> int:
    """Return payout on loss based on requested milestone brackets.

    Rules:
    - Below Rs. 10,000 -> Rs. 0
    - Rs. 10,000 to below Rs. 3,20,000 -> Rs. 10,000
    - Rs. 3,20,000 and above -> Rs. 3,20,000

    Note: Quit flow is separate and keeps exact current winnings.
    """
    if current_winnings < 10000:
        return 0
    if current_winnings < 320000:
        return 10000
    return 320000


@app.route("/")
def home():
    """Home page and reset old session state."""
    session.clear()
    return render_template("index.html")


@app.route("/restart")
def restart():
    """Reset state and start from question 1."""
    session.clear()
    initialize_game()
    return redirect(url_for("quiz"))


@app.route("/quiz")
def quiz():
    """Show current question, unless game is finished."""
    if "current_index" not in session:
        initialize_game()

    if session.get("game_over"):
        return redirect(url_for("result"))

    current_index = session.get("current_index", 0)
    if current_index >= len(QUESTIONS):
        session["completed_all"] = True
        session["current_winnings"] = MONEY_LADDER[-1]
        set_game_result("completed")
        return redirect(url_for("result"))

    current_question = QUESTIONS[current_index]
    timer_seconds = get_timer_seconds(current_index, session.get("current_winnings", 0))

    return render_template(
        "quiz.html",
        question=current_question,
        correct_index=get_correct_index(current_question),
        question_number=current_index + 1,
        total_questions=len(QUESTIONS),
        current_prize=MONEY_LADDER[current_index],
        current_winnings=session.get("current_winnings", 0),
        last_safe_level=session.get("last_safe_level", 0),
        money_ladder=MONEY_LADDER,
        safe_levels=SAFE_LEVELS,
        used_lifelines=session.get("used_lifelines", {}),
        timer_seconds=timer_seconds,
    )


@app.route("/use_lifeline", methods=["POST"])
def use_lifeline():
    """Mark a lifeline as used in session so it can only be used once."""
    if "current_index" not in session:
        initialize_game()

    if session.get("game_over"):
        return jsonify({"success": False, "message": "Game has already ended."}), 400

    lifeline = request.form.get("lifeline", "")
    used_lifelines = session.get("used_lifelines", {
        "fifty_fifty": False,
        "audience_poll": False,
    })

    if lifeline not in used_lifelines:
        return jsonify({"success": False, "message": "Invalid lifeline."}), 400

    if used_lifelines[lifeline]:
        return jsonify({"success": False, "message": "Lifeline already used."}), 400

    used_lifelines[lifeline] = True
    session["used_lifelines"] = used_lifelines

    return jsonify({"success": True, "lifeline": lifeline})


@app.route("/answer", methods=["POST"])
def answer():
    """Validate answer with strict KBC rules."""
    if "current_index" not in session:
        initialize_game()

    if session.get("game_over"):
        return jsonify({"game_over": True, "next_url": url_for("result")})

    current_index = session.get("current_index", 0)
    if current_index >= len(QUESTIONS):
        session["completed_all"] = True
        session["current_winnings"] = MONEY_LADDER[-1]
        set_game_result("completed")
        return jsonify(
            {
                "game_over": True,
                "next_url": url_for("result"),
                "winnings": session.get("current_winnings", 0),
            }
        )

    current_question = QUESTIONS[current_index]
    correct_index = get_correct_index(current_question)
    timeout_triggered = request.form.get("timeout") == "1"
    selected_option_raw = request.form.get("selected_option")
    selected_index = None

    # Handle no-selection and timeout safely.
    if selected_option_raw is not None and selected_option_raw.isdigit():
        selected_index = int(selected_option_raw)

    is_correct = selected_index == correct_index

    if is_correct:
        # In KBC, winnings become the level amount (not cumulative addition).
        new_winnings = MONEY_LADDER[current_index]
        session["current_winnings"] = new_winnings
        if new_winnings in SAFE_LEVELS:
            session["last_safe_level"] = new_winnings

        session["current_index"] = current_index + 1

        if session["current_index"] >= len(QUESTIONS):
            session["completed_all"] = True
            set_game_result("completed")
            return jsonify(
                {
                    "game_over": True,
                    "next_url": url_for("result"),
                    "is_correct": True,
                    "selected_index": selected_index,
                    "correct_index": correct_index,
                    "correct_text": current_question["answer"],
                    "winnings": session.get("current_winnings", 0),
                }
            )

        return jsonify(
            {
                "game_over": False,
                "next_url": url_for("quiz"),
                "is_correct": True,
                "selected_index": selected_index,
                "correct_index": correct_index,
                "correct_text": current_question["answer"],
                "winnings": session.get("current_winnings", 0),
            }
        )

    # Wrong answer or timeout: game stops immediately and user falls to safe level.
    current_winnings_before_loss = session.get("current_winnings", 0)
    session["current_winnings"] = get_fallback_winnings(current_winnings_before_loss)
    session["last_safe_level"] = session["current_winnings"]
    reason = "timeout" if timeout_triggered or selected_index is None else "wrong"
    set_game_result(reason, current_question["answer"])

    return jsonify(
        {
            "game_over": True,
            "next_url": url_for("result"),
            "is_correct": False,
            "selected_index": selected_index,
            "correct_index": correct_index,
            "correct_text": current_question["answer"],
            "winnings": session.get("current_winnings", 0),
            "result_reason": reason,
        }
    )


@app.route("/quit", methods=["POST"])
def quit_game():
    """Allow player to quit and take current winnings."""
    if "current_index" not in session:
        initialize_game()

    if not session.get("game_over"):
        set_game_result("quit")

    return jsonify({"success": True, "next_url": url_for("result")})


@app.route("/result")
def result():
    """Result page after completion, wrong answer, timeout, or quit."""
    final_winnings = session.get("current_winnings", 0)
    result_reason = session.get("result_reason", "wrong")
    max_score = MONEY_LADDER[-1]
    progress_percent = round((final_winnings / max_score) * 100, 2) if max_score else 0

    if result_reason == "completed" or session.get("completed_all"):
        badge = "Grand Finale"
        message = "Congratulations! You won 7 Crore!"
        status_variant = "win"
    elif result_reason == "quit":
        badge = "You Quit"
        message = (
            "You quit the game and took your current winnings."
            if final_winnings > 0
            else "You quit the game before securing any amount."
        )
        status_variant = "quit"
    else:
        badge = "Game Over"
        message = "Game Over! Better luck on your next attempt."
        status_variant = "over"

    return render_template(
        "result.html",
        final_score=final_winnings,
        max_score=max_score,
        final_score_display=format_inr(final_winnings),
        max_score_display=format_inr(max_score),
        progress_percent=progress_percent,
        status_variant=status_variant,
        badge=badge,
        message=message,
        result_reason=result_reason,
        last_correct_answer=session.get("last_correct_answer", ""),
    )


if __name__ == "__main__":
    app.run(debug=True)
