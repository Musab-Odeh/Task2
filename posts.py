import os
import sys
import requests

def list_posts(base_url):
    try:
        response = requests.get(base_url, timeout=10)
    except requests.RequestException as exc:
        return {"ok": False, "error": str(exc)}

    if response.status_code >= 500:
        return {"ok": False, "error": f"HTTP {response.status_code}"}

    return {
        "ok": True,
        "status": response.status_code,
        "data": response.json(),
    }
    
def get_post(base_url, post_id):
    url = f"{base_url.rstrip('/')}/{post_id}"
    try:
        response = requests.get(url, timeout=10)
    except requests.RequestException as exc:
        return {"ok": False, "error": str(exc)}
    
    if response.status_code >= 500:
        return {"ok": False, "error": f"HTTP {response.status_code}"}

    if response.status_code == 404:
        return {"ok": True, "not_found": True, "status": 404}

    return {
        "ok": True,
        "status": response.status_code,
        "data": response.json(),
    }
    
def create_post(base_url, title, body, user_id):
    payload = {
        "title": title,
        "body": body,
        "userId": user_id
    }
    try:
        response = requests.post(
            base_url.rstrip("/"),
            json=payload,
            timeout=10
        )
    except requests.RequestException as exc:
        return {"ok": False, "error": str(exc)}
    
    if response.status_code >= 500:
        return {"ok": False, "error": f"HTTP {response.status_code}"}

    return {
        "ok": True,
        "status": response.status_code,
        "data": response.json(),
    }

def delete_post(base_url, post_id):
    url = f"{base_url.rstrip('/')}/{post_id}"
    try:
        response = requests.delete(url, timeout=10)
    except requests.RequestException as exc:
        return {"ok": False, "error": str(exc)}
    
    if response.status_code >= 500:
        return {"ok": False, "error": f"HTTP {response.status_code}"}

    if response.status_code == 404:
        return {"ok": True, "not_found": True, "status": 404}

    return {
        "ok": True,
        "status": response.status_code,
    }
    
DEFAULT_URL = "https://jsonplaceholder.typicode.com/posts"
base_url = os.getenv("API_URL") or DEFAULT_URL


def main(base_url):
    print(f"Posts client for {base_url}")

    while True:
        choice = input("Method (GET, POST, DELETE) or Q to quit: ").strip().upper()

        if choice == "Q":
            print("Bye!")
            sys.exit(0)

        elif choice == "GET":
            while True:
                raw_id = input("Post id (press Enter for all posts): ").strip()
                if raw_id == "":
                    result = list_posts(base_url)
                    if not result["ok"]:
                        print(f"error: request failed: {result['error']}", file=sys.stderr)
                    else:
                        posts = result["data"]
                        print(f"{len(posts)} posts. The first 5:")
                        for idx, post in enumerate(posts[:5], start=1):
                            print(f"{idx}. {post['title']}")
                    break

                try:
                    post_id = int(raw_id)
                except ValueError:
                    print("  post id must be a whole number above 0")
                    continue

                if post_id <= 0 or str(post_id) != raw_id:
                    print("  post id must be a whole number above 0")
                    continue

                result = get_post(base_url, post_id)
                if not result["ok"]:
                    print(f"error: request failed: {result['error']}", file=sys.stderr)
                elif result.get("not_found"):
                    print(f"Post {post_id} not found.")
                else:
                    post = result["data"]
                    print(f"Post {post['id']} by user {post['userId']}")
                    print(f"Title: {post['title']}\n")
                    print(post["body"])
                break

        elif choice == "POST":
            while True:
                title = input("Title: ").strip()
                if not title:
                    print("  title can't be empty")
                    continue
                break

            while True:
                body = input("Body: ").strip()
                if not body:
                    print("  body can't be empty")
                    continue
                break

            while True:
                raw_user_id = input("User id: ").strip()
                try:
                    user_id = int(raw_user_id)
                except ValueError:
                    print("  user id must be a whole number above 0")
                    continue

                if user_id <= 0 or str(user_id) != raw_user_id:
                    print("  user id must be a whole number above 0")
                    continue
                break

            result = create_post(base_url, title, body, user_id)
            if not result["ok"]:
                print(f"error: request failed: {result['error']}", file=sys.stderr)
            else:
                created = result["data"]
                status = result["status"]
                new_id = created.get("id")
                print(f"Created post {new_id} (status {status}).")
                print(f"Post {new_id} by user {created.get('userId', user_id)}")
                print(f"Title: {created.get('title', title)}\n")
                print(created.get("body", body))

        elif choice == "DELETE":
            while True:
                raw_id = input("Post id to delete: ").strip()
                try:
                    post_id = int(raw_id)
                except ValueError:
                    print("  post id must be a whole number above 0")
                    continue

                if post_id <= 0 or str(post_id) != raw_id:
                    print("  post id must be a whole number above 0")
                    continue
                break

            result = delete_post(base_url, post_id)
            if not result["ok"]:
                print(f"error: request failed: {result['error']}", file=sys.stderr)
            elif result.get("not_found"):
                print(f"Post {post_id} not found.")
            else:
                print(f"Deleted post {post_id} (status {result['status']}).")
                print("Note: JSONPlaceholder only pretends. GET it again and it's still there.")

        else:
            print("  please type GET, POST or DELETE")


if __name__ == "__main__":
    try:
        main(base_url)
    except (KeyboardInterrupt, EOFError):
        print("\nBye!")
        sys.exit(0)