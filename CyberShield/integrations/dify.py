import os
import requests

def ask_dify(question):
    api_key = os.getenv("DIFY_API_KEY", "").strip()
    base_url = os.getenv("DIFY_BASE_URL", "https://api.dify.ai/v1").rstrip("/")
    if not api_key:
        return (
            "The CyberShield assistant connection is not configured yet. "
            "Add your Dify API key to the .env file to enable AI-generated "
            "cybersecurity explanations. You can still use the message and URL scanner."
        )

    try:
        response = requests.post(
            f"{base_url}/chat-messages",
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            json={
                "inputs": {},
                "query": question,
                "response_mode": "blocking",
                "user": "cybershield-local-user"
            },
            timeout=45
        )
        response.raise_for_status()
        data = response.json()
        return data.get("answer", "The assistant returned an empty response.")
    except requests.RequestException:
        return "I couldn't reach the configured Dify service. Check your API key, base URL, internet connection, and Dify app status."
