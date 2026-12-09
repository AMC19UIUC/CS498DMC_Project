# CS498DMC

Flask app for the Eurovision MongoDB database. Question pages call the functions in `queries/`.

## Local Developer Guide

Install dependencies:

```
pip install flask pymongo python-dotenv
```

Create a `.env` file in the repo root with the database account and host:

```
DB_USER=your_mongo_user
DB_PASSWORD=your_mongo_password
MONGO_HOST=database_host
```

Start the app:

```
python app.py
```

`python app.py` and `python app.py --remote` both connect to `MONGO_HOST:27017` with `DB_USER` and `DB_PASSWORD`, ping MongoDB, and then serve the app on port 5000. The process exits if `MONGO_HOST` is missing or the ping fails. Do not commit `.env`.

- `GET /` is the index of six question cards.
- `GET /q1` through `GET /q6` are the question pages.
- `GET /health` pings MongoDB.

### queries/

Each question page calls one function in this folder. Implement the query in that function and return a dict or list. The page prints the return value as JSON. `db` is the `eurovision` database.

| File | Function | What to return |
|---|---|---|
| `queries/q1.py` | `q1_query(db, screen_name)` | That user's thread, oldest first. Each row needs `text`, `created-at`, `id`, `reply_to_id`, `name`, and `screen_name`. |
| `queries/q2.py` | `q2_query(db)` | The country with the most tweets, and that count. |
| `queries/q3.py` | `q3_query(db)` | The account that posted the most tweets: `name`, `screen_name`, and post count. |
| `queries/q4.py` | `q4_query(db)` | The 100 most common hashtags, each with its tweet count. |
| `queries/q5.py` | `q5_query(db)` | Sets of three users who have all replied to each other. Each person needs `name` and `screen_name`. |
| `queries/q6.py` | `q6_query(db)` | For each verified user who posted, `name`, `screen_name`, and the percent of tweets that are simple posts, replies, retweets, and quotes. |

`queries/__init__.py` only marks the folder as a package. Leave it empty.

## Server Owner Guide

Create a `.env` file in the repo root (next to `app.py`) with the MongoDB account and host:

```
DB_USER=your_mongo_user
DB_PASSWORD=your_mongo_password
MONGO_HOST=database_host
```

Start the app:

```
python app.py
```

The app reads `DB_USER`, `DB_PASSWORD`, and `MONGO_HOST` at startup, pings `MONGO_HOST:27017` (`authSource=admin`, database `eurovision`), and exits if that ping fails. Do not commit `.env`.

## Preprocessing Artifacts

The preprocessing artifacts (`preprocessing_artifacts/`) contain the scripts used to preprocess and load the data. They were not run in this repo, but they essentially just need to be run with valid credentials in a directory with `EVData` with the Eurovision json files unpacked.

**Credentials scrubbed:** the database host and username in `preprocessing_artifacts/ProjectT1_Pt2.py` were replaced with `REDACTED_HOST` and `REDACTED_USER`. The password was never stored in the artifacts (the script reads it from a local `pass.txt`, which is not included). Supply your own values before running.

## Running Queries

The queries are interfaced through Python (`queries/`), so the local UI (`python app.py`) is the default way to run them.
