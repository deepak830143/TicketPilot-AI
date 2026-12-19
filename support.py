"""Two local tools with a bounded, validated Groq tool loop."""
import json
import re
from main import MODEL, TOOLS, lookup_order_status

CUSTOMERS = {"rahul@example.com":"A123", "maya@example.com":"B456",
             "lee@example.com":"C789", "dev@example.com":"D101",
             "tara@example.com":"E202", "alex@example.com":"F303"}

def lookup_customer(email: str) -> dict:
    order = CUSTOMERS.get(email.strip().lower())
    return {"latest_order_id": order} if order else {"customer": "not found"}

SCHEMAS = TOOLS + [{"type":"function","function":{
    "name":"lookup_customer","description":"Find a fictional customer's latest order ID by email.",
    "parameters":{"type":"object","properties":{"email":{"type":"string"}},
                  "required":["email"],"additionalProperties":False}}}]

def assist(client, question, report):
    emails = re.findall(r"[\w.+-]+@[\w.-]+", question.lower().rstrip(".?! "))
    ids = re.findall(r"\b[A-Z]\d{3}\b", question.upper())
    if len(emails)+len(ids)!=1 or question.count("@")!=len(emails) or (emails and not emails[0].endswith("@example.com")):
        raise ValueError("Enter one order ID or one fictional @example.com email.")
    order = ids[0] if ids else None
    messages = [{"role":"system","content":(
        "Check one order. For email, first use lookup_customer, then use lookup_order_status "
        "with the returned latest_order_id. Stop if the customer is missing. For an ID use "
        "lookup_order_status directly. Call one tool at a time. After tools answer exactly "
        "'Order <ID> is <status>.' or 'Order <ID> was not found.' or 'Customer was not found.'")},
        {"role":"user","content":question}]
    for step in range(2):
        reply = client.chat.completions.create(model=MODEL, messages=messages, tools=SCHEMAS,
                                               tool_choice="auto",temperature=0)
        calls = reply.choices[0].message.tool_calls or []
        if len(calls)!=1:
            raise ValueError("Expected one tool request. Try the sample question again.")
        call = calls[0]
        args = json.loads(call.function.arguments)
        name = call.function.name
        if order is None:
            if name!="lookup_customer" or args!={"email":emails[0]}:
                raise ValueError("Customer lookup did not match the question.")
            result = lookup_customer(**args)
            order = result.get("latest_order_id")
            expected = "Customer was not found."
        else:
            if name!="lookup_order_status" or args not in ({"order_id":order},{"order_id":order.lower()}):
                raise ValueError("Order lookup did not match the requested or returned ID.")
            result = lookup_order_status(**args)
            status = result["status"]
            expected = f"Order {order} " + ("was not found." if status=="not found" else f"is {status}.")
        report({"tool":name,"arguments":args,"result":result,"tool_call_id":call.id})
        messages.extend([{"role":"assistant","tool_calls":[call.to_dict()]},
            {"role":"tool","tool_call_id":call.id,"content":json.dumps(result)}])
        if name=="lookup_order_status" or not order:
            break
    answer = client.chat.completions.create(model=MODEL,messages=messages,temperature=0).choices[0].message.content or ""
    if answer.strip().rstrip(".").lower()==expected.rstrip(".").lower():
        return answer.strip(), "Verified AI reply"
    return expected, "Python result · AI wording differed"
