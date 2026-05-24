from flask import Flask, render_template, request
import math
import re

app = Flask(__name__)


def f(x, func_str):
    allowed = {
        "x": x,
        "e": math.e,
        "sin": math.sin,
        "cos": math.cos,
        "tan": math.tan,
        "log": math.log,
        "sqrt": math.sqrt,
        "exp": math.exp
    }

    try:
        return eval(func_str, {"__builtins__": {}}, allowed)
    except:
        raise ValueError("Invalid function")


def secant_method(func, x0, x1, tol, max_iter):
    steps = []
    explanation = []

    for i in range(max_iter):
        f_x0 = f(x0, func)
        f_x1 = f(x1, func)

        if f_x0 == f_x1:
            return steps, None, ["Division by zero error"]

        x2 = x1 - (f_x1 * (x0 - x1)) / (f_x0 - f_x1)
        error = abs((x2 - x1) / x2) * 100 if x2 != 0 else 0

        explanation.append(
            f"Iteration {i+1} → x₂ = {x2:.4f}, error = {error:.6f}%"
        )

        steps.append({
            "iter": i + 1,
            "x0": round(x0, 6),
            "x1": round(x1, 6),
            "x2": round(x2, 6),
            "error": round(error, 6)
        })

        if error < tol:
            return steps, x2, explanation

        x0, x1 = x1, x2

    return steps, x2, explanation


def convert_input(func):
    return (func
        .replace("²", "**2")
        .replace("³", "**3")
        .replace("⁴", "**4")
        .replace("^", "**")
        .replace("e^-x", "math.exp(-x)")
        .replace("e^x", "math.exp(x)")
    )


def generate_graph(func):
    x_vals = []
    y_vals = []

    for i in range(-50, 51):
        x = i / 5

        try:
            y = f(x, func)
            if abs(y) > 1e6:
                y = None
        except:
            y = None

        x_vals.append(round(x, 2))
        y_vals.append(y)

    return x_vals, y_vals


@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    steps = []
    explanation = []
    x_vals = []
    y_vals = []
    error_msg = None

    if request.method == "POST":
        try:
            func = convert_input(request.form["function"])

            x0 = float(request.form["x0"])
            x1 = float(request.form["x1"])
            tol = float(request.form.get("tol", 0.01))
            max_iter = int(request.form["max_iter"])

            steps, result, explanation = secant_method(func, x0, x1, tol, max_iter)
            x_vals, y_vals = generate_graph(func)

        except:
            error_msg = "Invalid input. Check function format."

    return render_template(
        "index.html",
        result=result,
        steps=steps,
        explanation=explanation,
        x_vals=x_vals,
        y_vals=y_vals,
        error_msg=error_msg
    )


if __name__ == "__main__":
    app.run(debug=True)