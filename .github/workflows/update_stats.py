
import os
import re
import requests
from urllib.parse import quote

README_FILE = "README.md"

LEETCODE_USERNAME = os.environ["LEETCODE_USERNAME"]
CODEFORCES_HANDLE = os.environ["CODEFORCES_HANDLE"]


def get_leetcode_count(username):
    url = "https://leetcode.com/graphql"

    query = """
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

    response = requests.post(
        url,
        json={
            "query": query,
            "variables": {"username": username}
        },
        headers={"Content-Type": "application/json"},
        timeout=30
    )

    response.raise_for_status()
    user = response.json()["data"]["matchedUser"]

    if not user:
        raise ValueError("LeetCode user not found")

    for item in user["submitStats"]["acSubmissionNum"]:
        if item["difficulty"] == "All":
            return item["count"]

    return 0


def get_codeforces_count(handle):
    url = "https://codeforces.com/api/user.status"

    solved = set()
    start = 1
    batch_size = 1000

    while True:
        response = requests.get(
            url,
            params={
                "handle": handle,
                "from": start,
                "count": batch_size
            },
            timeout=30
        )

        response.raise_for_status()
        data = response.json()

        if data["status"] != "OK":
            raise ValueError("Codeforces API error")

        submissions = data["result"]

        for submission in submissions:
            if submission.get("verdict") == "OK":
                problem = submission["problem"]

                key = (
                    problem.get("contestId"),
                    problem.get("index")
                )

                solved.add(key)

        if len(submissions) < batch_size:
            break

        start += batch_size

    return len(solved)


def make_badge(name, count, color, logo, logo_color="white"):
    label = quote(f"{count}+ PROBLEMS")

    return (
        f'<img src="https://img.shields.io/badge/'
        f'{name}-{label}-{color}?style=for-the-badge'
        f'&logo={logo}&logoColor={logo_color}" '
        f'alt="{name} problems"/>'
    )


def main():

    leetcode = get_leetcode_count(LEETCODE_USERNAME)

    codeforces = get_codeforces_count(CODEFORCES_HANDLE)

    generated = f"""
<p align="center">

<a href="https://leetcode.com/u/{LEETCODE_USERNAME}/">
{make_badge("LeetCode", leetcode, "FFA116", "leetcode", "black")}
</a>

<a href="https://www.codechef.com/users/poornitha500">
<img src="https://img.shields.io/badge/CodeChef-450%2B%20Problems-5B4638?style=for-the-badge&logo=codechef&logoColor=white"/>
</a>

<a href="https://codeforces.com/profile/{CODEFORCES_HANDLE}">
{make_badge("Codeforces", codeforces, "1F8ACB", "codeforces")}
</a>

<a href="https://www.hackerrank.com/profile/ypoornitha">
<img src="https://img.shields.io/badge/HackerRank-Problem%20Solving-2EC866?style=for-the-badge&logo=hackerrank&logoColor=white"/>
</a>

</p>
"""

    with open(README_FILE, "r", encoding="utf-8") as f:
        readme = f.read()

    pattern = (
        r"<!-- PROBLEM-SOLVING-START -->"
        r".*?"
        r"<!-- PROBLEM-SOLVING-END -->"
    )

    replacement = (
        "<!-- PROBLEM-SOLVING-START -->\n"
        + generated
        + "\n<!-- PROBLEM-SOLVING-END -->"
    )

    updated, count = re.subn(
        pattern,
        lambda match: replacement,
        readme,
        count=1,
        flags=re.DOTALL
    )

    if count != 1:
        raise ValueError("Problem Solving markers not found")

    with open(README_FILE, "w", encoding="utf-8") as f:
        f.write(updated)

    print("Problem counts updated successfully!")


if __name__ == "__main__":
    main()
