from flask import Flask, render_template, request, redirect, session
import sqlite3
import pandas as pd
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "branchfit_secret"

# Load CSVs
questions_df = pd.read_csv("questions.csv")
mapping_df = pd.read_csv("trait_branch_mapping.csv")

# ---------------- DATABASE ---------------- #
def get_db():
    return sqlite3.connect("database.db")

@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        db = get_db()
        cur = db.cursor()
        cur.execute("SELECT password FROM users WHERE email=?", (email,))
        user = cur.fetchone()

        if user and check_password_hash(user[0], password):
            session["user"] = email
            return redirect("/questions")
        return "Invalid credentials"

    return render_template("login.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        email = request.form["email"]
        password = generate_password_hash(request.form["password"])

        db = get_db()
        cur = db.cursor()
        cur.execute("INSERT INTO users VALUES (?,?)", (email, password))
        db.commit()
        return redirect("/")

    return render_template("register.html")

# ---------------- QUESTIONNAIRE ---------------- #
@app.route("/questions", methods=["GET", "POST"])
def questions():
    if "user" not in session:
        return redirect("/")

    if request.method == "POST":
        trait_scores = {}

        for qid in request.form:
            answer = int(request.form[qid])
            row = questions_df[questions_df["question_id"] == qid].iloc[0]

            score = (answer - 3) / 2 * row["weight"]
            trait = row["trait_code"]
            trait_scores[trait] = trait_scores.get(trait, 0) + score

        session["traits"] = trait_scores
        return redirect("/result")

    sample_questions = questions_df.sample(10)
    return render_template("questionnaire.html", questions=sample_questions.to_dict("records"))

# ---------------- RESULT ---------------- #
@app.route("/result")
def result():
    traits = session.get("traits", {})
    branch_scores = {}

    for _, row in mapping_df.iterrows():
        branch = row["branch"]
        trait = row["trait_code"]
        importance = row["importance"]

        branch_scores[branch] = branch_scores.get(branch, 0) + traits.get(trait, 0) * importance

    recommended = max(branch_scores, key=branch_scores.get)
    return render_template("result.html", result=recommended, scores=branch_scores)

app.run(debug=True)
