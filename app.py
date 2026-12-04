import argparse
import json
import os
import sys
import urllib.parse
from flask import Flask, jsonify, render_template, request
from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure

from queries.q1 import q1_query
from queries.q2 import q2_query
from queries.q3 import q3_query
from queries.q4 import q4_query
from queries.q5 import q5_query
from queries.q6 import q6_query

load_dotenv()

db_user = os.environ["DB_USER"]
db_password = os.environ["DB_PASSWORD"]
safe_user = urllib.parse.quote_plus(db_user)
safe_password = urllib.parse.quote_plus(db_password)

parser = argparse.ArgumentParser(description="Eurovision Flask app")
parser.add_argument(
    "--remote",
    action="store_true",
    help="Accepted for compatibility. Startup always uses MONGO_HOST and pings it.",
)
parser.parse_args()

host = os.environ.get("MONGO_HOST", "").strip()
if not host:
    print("MONGO_HOST must be set in .env")
    sys.exit(1)

uri = f"mongodb://{safe_user}:{safe_password}@{host}:27017/eurovision?authSource=eurovision"
client = MongoClient(uri, serverSelectionTimeoutMS=5000)
db = client["eurovision"]

app = Flask(__name__)

QUESTIONS = [
    {
        "number": 1,
        "endpoint": "q1",
        "prompt": "Given a screen name, show that user's tweets and the replies in the thread, oldest first.",
        "fields": [
            {
                "name": "screen_name",
                "label": "Screen name",
                "placeholder": "blcklcfr",
                "default": "blcklcfr",
            },
        ],
        "call": lambda values: q1_query(db, values["screen_name"]),
    },
    {
        "number": 2,
        "endpoint": "q2",
        "prompt": "Find the countries associated with the most tweets.",
        "fields": [
            {"name": "max_rows", "label": "Max rows", "placeholder": "1"},
        ],
        "call": lambda values: q2_query(db, values["max_rows"]),
    },
    {
        "number": 3,
        "endpoint": "q3",
        "prompt": "Find the accounts that posted the most tweets.",
        "fields": [
            {"name": "max_rows", "label": "Max rows", "placeholder": "1"},
        ],
        "call": lambda values: q3_query(db, values["max_rows"]),
    },
    {
        "number": 4,
        "endpoint": "q4",
        "prompt": "List the 100 hashtags that appear in the most tweets.",
        "fields": [],
        "call": lambda values: q4_query(db),
    },
    {
        "number": 5,
        "endpoint": "q5",
        "prompt": "Find sets of three users who have all replied to each other.",
        "fields": [],
        "call": lambda values: q5_query(db),
    },
    {
        "number": 6,
        "endpoint": "q6",
        "prompt": "For each verified user who posted, show what share of their tweets are simple posts, replies, retweets, and quotes.",
        "fields": [],
        "call": lambda values: q6_query(db),
    },
]


@app.route("/")
def index():
    return render_template("index.html", questions=QUESTIONS)


def show_question(number):
    question = QUESTIONS[number - 1]
    values = {
        field["name"]: field.get("default", "")
        for field in question["fields"]
    }
    output = None
    error = None

    if request.method == "POST":
        for field in question["fields"]:
            submitted = request.form.get(field["name"], "").strip()
            values[field["name"]] = submitted or field.get("default", "")
        try:
            result = question["call"](values)
            if isinstance(result, str):
                output = result
            else:
                output = json.dumps(result, indent=2, default=str, ensure_ascii=False)
        except Exception as exc:
            error = str(exc)

    return render_template(
        "question.html",
        question=question,
        values=values,
        output=output,
        error=error,
    )


for _question in QUESTIONS:
    app.add_url_rule(
        f"/q{_question['number']}",
        endpoint=_question["endpoint"],
        view_func=lambda number=_question["number"]: show_question(number),
        methods=["GET", "POST"],
    )


@app.route("/health")
def health():
    db.command("ping")
    return jsonify({"mongo": "connected", "database": db.name})


if __name__ == "__main__":
    try:
        db.command("ping")
    except ConnectionFailure:
        print(f"Could not reach MongoDB at {host}:27017")
        sys.exit(1)
    print(f"Ping ok: connected to MongoDB at {host}:27017")
    app.run(host="0.0.0.0", port=5000, debug=True)
