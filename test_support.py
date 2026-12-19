from unittest import TestCase
from unittest.mock import MagicMock
from support import assist

def reply(name=None,args=None,answer=None):
    r=MagicMock()
    m=r.choices[0].message
    m.content=answer
    c=MagicMock()
    c.function.name=name
    c.function.arguments=args
    c.id=name
    m.tool_calls=[c] if name else []
    return r

class ChainTests(TestCase):
    def test_chain(self):
        client=MagicMock()
        client.chat.completions.create.side_effect=[
            reply("lookup_customer",'{"email":"rahul@example.com"}'),
            reply("lookup_order_status",'{"order_id":"A123"}'),
            reply(answer="Order A123 is shipped.")]
        events=[]
        answer,source=assist(client,"Latest order for rahul@example.com?",events.append)
        self.assertEqual(source,"Verified AI reply")
        self.assertEqual(events[0]["result"]["latest_order_id"],events[1]["arguments"]["order_id"])
        self.assertEqual(events[1]["result"]["status"],"Shipped")

    def test_wrong_id(self):
        client=MagicMock()
        client.chat.completions.create.return_value=reply("lookup_order_status",'{"order_id":"B456"}')
        with self.assertRaises(ValueError):
            assist(client,"Check A123",print)

    def test_missing_customer(self):
        client=MagicMock()
        client.chat.completions.create.side_effect=[
            reply("lookup_customer",'{"email":"none@example.com"}'),reply(answer="Invented answer")]
        answer,source=assist(client,"none@example.com",lambda event:None)
        self.assertEqual(answer,"Customer was not found.")
