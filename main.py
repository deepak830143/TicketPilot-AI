"""TicketPilot • Week 1 • One order per question."""
import json
import os
import re
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq, APIError, AuthenticationError, RateLimitError

MODEL = "openai/gpt-oss-120b"
ORDERS = {
    "A123": "Shipped", "B456": "Delivered", "C789": "Processing",
    "D101": "Cancelled", "E202": "Out for delivery", "F303": "Pending",
}


def lookup_order_status(order_id: str) -> dict:
    order_id = order_id.strip().upper()
    return {"order_id": order_id, "status": ORDERS.get(order_id, "not found")}


# The model sees the function description but never the order database.
TOOLS = [{
    "type": "function",
    "function": {
        "name": "lookup_order_status",
        "description": "Look up the current shipping status of one order by its ID.",
        "parameters": {
            "type": "object",
            "properties": {
                "order_id": {"type": "string", "description": "Order ID from the question"}
            },
            "required": ["order_id"],
            "additionalProperties": False,
        },
    },
}]


def ask(client, question):
    ids = re.findall(r"\b[A-Z][0-9]{3}\b", question.upper())
    if len(ids) != 1:
        return "Please give one order ID with one letter and three digits, like A123."

    messages = [
        {"role": "system", "content": (
            "Use lookup_order_status once for the supplied ID. Never guess. "
            "After the tool result, reply exactly 'Order <order_id> is <status>.' "
            "For a missing order reply 'Order <order_id> was not found.' "
            "Copy the ID and status from the tool without adding details."
        )},
        {"role": "user", "content": question},
    ]

    # Request 1: let the model choose the tool and provide its arguments.
    first = client.chat.completions.create(
        model=MODEL, messages=messages, tools=TOOLS, tool_choice="auto", temperature=0
    )
    print("\n1. First API response")
    print(first.to_json())
    calls = first.choices[0].message.tool_calls or []
    if len(calls) != 1 or calls[0].function.name != "lookup_order_status":
        raise ValueError("Expected one order lookup. Try asking again.")
    call = calls[0]
    args = json.loads(call.function.arguments)
    if args not in ({"order_id": ids[0]}, {"order_id": ids[0].lower()}):
        raise ValueError("The requested ID did not match the question. Try again.")

    # Run only the known Python function, then match its result to the call ID.
    result = lookup_order_status(args["order_id"])
    print("\n2. Python tool result", json.dumps(result))
    messages.append({"role": "assistant", "tool_calls": [call.to_dict()]})
    messages.append({"role": "tool", "tool_call_id": call.id, "content": json.dumps(result)})

    # Request 2: get the model's final sentence and check it against the tool.
    final = client.chat.completions.create(model=MODEL, messages=messages, temperature=0)
    answer = (final.choices[0].message.content or "").strip()
    status = result["status"]
    phrase = "was not found" if status == "not found" else "is " + status
    expected = f"Order {ids[0]} {phrase}."
    if answer.rstrip(".").lower() != expected.rstrip(".").lower():
        return f"Model wording failed verification. Verified Python result: {expected}"
    return "3. Verified AI answer: " + answer


def main():
    load_dotenv(Path(__file__).with_name(".env"))
    if not os.getenv("GROQ_API_KEY"):
        print("Add GROQ_API_KEY to the .env file next to main.py and run again.")
        return
    client = Groq(timeout=30)
    print("TicketPilot | Ask about one order, e.g. What is the status of A123?")
    while True:
        question = input("\nYou (type exit to quit): ").strip()
        if question.lower() in ("exit", "quit"):
            break
        try:
            print(ask(client, question))
        except AuthenticationError:
            print("Check your key in .env and restart the script.")
            break
        except RateLimitError:
            print("Groq rate limit reached. Wait and try again.")
        except APIError as error:
            print("Groq request failed:", type(error).__name__, getattr(error, "status_code", ""))
        except ValueError as error:
            print("Tool call error:", error)


if __name__ == "__main__":
    main()
