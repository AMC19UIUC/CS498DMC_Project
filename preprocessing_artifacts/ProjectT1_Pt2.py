import os
import json
import time
import urllib.parse
from datetime import datetime
from pymongo import MongoClient, ReplaceOne
from pymongo.errors import ConnectionFailure

T_SCRIPT_START = time.perf_counter()
timings = {}

# 1. Read password from pass.txt file in the same directory
current_directory = os.path.dirname(os.path.abspath(__file__))
password_file_path = os.path.join(current_directory, "pass.txt")

try:
    with open(password_file_path, "r", encoding="utf-8") as file:
        db_password = file.read().strip()
except FileNotFoundError:
    print(f"❌ Error: Could not find 'pass.txt' at {password_file_path}")
    exit(1)

# 2. Connection Variables
VM_EXTERNAL_IP = "REDACTED_HOST"  # scrubbed
db_user = "REDACTED_USER"  # scrubbed
safe_password = urllib.parse.quote_plus(db_password)

# 3. Assemble Connection URI
URI = f"mongodb://{db_user}:{safe_password}@{VM_EXTERNAL_IP}:27017/?authSource=admin"

# 4. Establish Connection (timed)
t0 = time.perf_counter()
try:
    client = MongoClient(URI, serverSelectionTimeoutMS=5000)
    client.admin.command("ping")  # forces the actual connection + auth
    timings["connect"] = time.perf_counter() - t0
    print("🚀 PyMongo successfully authenticated and connected to GCP!")
except ConnectionFailure:
    print("❌ PyMongo Connection failed. Double-check your IP, pass.txt, or GCP firewall rules.")
    exit(1)
except Exception as e:
    print(f"❌ An error occurred: {e}")
    exit(1)

##################################################
# # # # # # # # # # PROCESSING # # # # # # # # # #
##################################################
FILE_PATH = r"C:\Users\super\Desktop\CS498DMC_Scratch\EVData\Eurovision10.json"
BATCH_SIZE = 1000
DROP_BEFORE_RUN = False   # True = wipe collections first so every run is a fresh load

db = client["eurovision"]  # change to your database name

# ---------- Setup: collections + indexes (timed) ----------
t0 = time.perf_counter()
if DROP_BEFORE_RUN:
    db.drop_collection("users")
    db.drop_collection("tweets")

existing = db.list_collection_names()
for name in ("users", "tweets"):
    if name not in existing:
        db.create_collection(name)

db.users.create_index("id", unique=True)
db.tweets.create_index("id", unique=True)
timings["setup"] = time.perf_counter() - t0


# ---------- Parsing helpers ----------
def parse_created_at(s):
    """'Sat May 12 15:58:53 +0000 2018' -> timezone-aware datetime."""
    if not s:
        return None
    try:
        return datetime.strptime(s, "%a %b %d %H:%M:%S %z %Y")
    except ValueError:
        return None


def extract_user(u):
    """User doc per spec, or None if there's no usable user."""
    if not u or u.get("id") is None:
        return None
    return {
        "id": u["id"],
        "name": u.get("name"),
        "screen_name": u.get("screen_name"),
        "verified": u.get("verified", False),
    }


def extract_tweet(t):
    ext = t.get("extended_tweet") or {}
    entities = ext.get("entities") or t.get("entities") or {}
    hashtags = [h["text"] for h in entities.get("hashtags", []) if h.get("text")]

    place = t.get("place") or {}
    rt = t.get("retweeted_status")

    return {
        "created-at": parse_created_at(t.get("created_at")),
        "timestamp_ms": t.get("timestamp_ms"),
        "id": t["id"],
        "text": ext.get("full_text") or t.get("text"),
        "hashtags": hashtags,
        "user": t["user"]["id"],
        "country_code": place.get("country_code"),
        "country_text": place.get("country"),
        "reply_to_id": t.get("in_reply_to_status_id"),
        "reply_to_userid": t.get("in_reply_to_user_id"),
        "retweet_of_id": rt["id"] if rt else None,
        "is_quote_status": t.get("is_quote_status", False),
    }


# ---------- Main pass (timed) ----------
users = {}
tweet_ops = []
n_lines = n_tweets = n_skipped = n_batches = 0
tweet_write_time = 0.0

t_loop_start = time.perf_counter()
with open(FILE_PATH, encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if not line:
            continue
        n_lines += 1

        try:
            t = json.loads(line)
        except json.JSONDecodeError:
            n_skipped += 1
            continue

        if "id" not in t or not t.get("user"):
            n_skipped += 1
            continue

        author = extract_user(t["user"])
        if author:
            users.setdefault(author["id"], author)
        rt = t.get("retweeted_status")
        if rt:
            original = extract_user(rt.get("user"))
            if original:
                users.setdefault(original["id"], original)

        doc = extract_tweet(t)
        tweet_ops.append(ReplaceOne({"id": doc["id"]}, doc, upsert=True))
        n_tweets += 1

        if len(tweet_ops) >= BATCH_SIZE:
            tw = time.perf_counter()
            db.tweets.bulk_write(tweet_ops, ordered=False)
            tweet_write_time += time.perf_counter() - tw
            n_batches += 1
            tweet_ops.clear()

if tweet_ops:
    tw = time.perf_counter()
    db.tweets.bulk_write(tweet_ops, ordered=False)
    tweet_write_time += time.perf_counter() - tw
    n_batches += 1
loop_total = time.perf_counter() - t_loop_start

# ---------- Users write (timed) ----------
t0 = time.perf_counter()
user_ops = [ReplaceOne({"id": uid}, doc, upsert=True) for uid, doc in users.items()]
for i in range(0, len(user_ops), BATCH_SIZE):
    db.users.bulk_write(user_ops[i:i + BATCH_SIZE], ordered=False)
timings["user_write"] = time.perf_counter() - t0

timings["tweet_write"] = tweet_write_time
timings["read_and_parse"] = loop_total - tweet_write_time  # file read + json + extraction
timings["total"] = time.perf_counter() - T_SCRIPT_START

# ---------- Report ----------
print(f"\nLines read: {n_lines}, tweets processed: {n_tweets}, skipped: {n_skipped}")
print("tweets collection:", db.tweets.count_documents({}))
print("users collection:", db.users.count_documents({}))

print("\n=========== BENCHMARK ===========")
print(f"Connect + auth:        {timings['connect']:8.3f} s")
print(f"Setup (coll + index):  {timings['setup']:8.3f} s")
print(f"Read + parse:          {timings['read_and_parse']:8.3f} s")
print(f"Tweet writes ({n_batches} batches): {timings['tweet_write']:8.3f} s")
print(f"User writes ({len(users)} users):  {timings['user_write']:8.3f} s")
print(f"TOTAL:                 {timings['total']:8.3f} s")
if n_tweets:
    print(f"Throughput (loop):     {n_tweets / loop_total:8.1f} tweets/s")
    print(f"Write throughput:      {n_tweets / max(tweet_write_time, 1e-9):8.1f} tweets/s")
print("=================================")