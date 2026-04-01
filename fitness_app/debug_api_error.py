import requests

def debug_chat_api():
    url = "http://127.0.0.1:8081/api/assistant/chat/"
    # Assuming the user is authenticated, we need a token.
    # Since I don't have a live token, I'll just check if the server is up and returning SOMETHING.
    try:
        response = requests.post(url, json={"message": "hello"})
        print(f"Status Code: {response.status_code}")
        print(f"Response Body: {response.text}")
    except Exception as e:
        print(f"Connection Error: {e}")

if __name__ == "__main__":
    debug_chat_api()
