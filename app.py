from flask import Flask, jsonify, request
from flask_cors import CORS
import requests
import re

app = Flask(__name__)
CORS(app)

URL = "https://leetcode.com/graphql"

QUERY = """
query getUserProfile($username: String!) {
  matchedUser(username: $username) {
    submitStats {
      acSubmissionNum {
        difficulty
        count
      }
    }
  }
}
"""
def extract_username(text):
    text = text.strip()
    if "leetcode.com" in text:
        # Handles both /username and /u/username
        match = re.search(r'leetcode\.com/(?:u/)?([^/]+)', text)
        if match:
            return match.group(1)

    return text
    
def get_stats(username):
    try:
        response = requests.post(
            URL,
            json={
                "query": QUERY,
                "variables": {"username": username}
            },
            headers={"Content-Type": "application/json"}
        )
        data = response.json()

        if data.get("data") is None or data["data"]["matchedUser"] is None:
            return None

        stats = data["data"]["matchedUser"]["submitStats"]["acSubmissionNum"]
        result = {"All": 0, "Easy": 0, "Medium": 0, "Hard": 0}
        for item in stats:
            result[item["difficulty"]] = item["count"]
        return result

    except Exception as e:
        print(f"Error for {username}: {e}")
        return None


@app.route("/stats", methods=["POST"])
def stats():
    data = request.get_json()
    usernames = data.get("usernames", [])

    results = []
    for username in usernames:
        username = extract_username(username.strip())
        	
        
        if not username:
            continue
        s = get_stats(username)
        if s:
            results.append({
                "username": username,
                "easy": s["Easy"],
                "medium": s["Medium"],
                "hard": s["Hard"],
                "total": s["All"]
            })
        else:
            results.append({
                "username": username,
                "easy": "N/A",
                "medium": "N/A",
                "hard": "N/A",
                "total": "N/A"
            })

    return jsonify(results)


if __name__ == "__main__":
    app.run(debug=True, port=5000)
