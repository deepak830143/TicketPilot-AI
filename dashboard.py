import os
import time
from pathlib import Path
import streamlit as st
from groq import APIError, Groq
from dotenv import load_dotenv
from main import MODEL
from support import assist

st.set_page_config(page_title="TicketPilot | Order support",page_icon="📦",layout="wide")
load_dotenv(Path(__file__).with_name(".env"))
history = st.session_state.setdefault("history", [])
with st.sidebar:
    st.title("TicketPilot")
    st.caption("SKILLME   /   WEEK 01")
    st.divider()
    st.subheader("Try a lookup")
    sample = None
    for title, prompt in [
        ("Customer → order","What is the latest order ID and status for rahul@example.com?"),
        ("Shipped order","Check A123"),
        ("Unknown order","Check X999"),
        ("Delivered order","Check B456")]:
        if st.button(title,use_container_width=True):
            sample=prompt
    st.divider()
    st.caption("Groq · "+MODEL)
    st.caption("Fictional data only. Questions and tool results go to Groq.")
    if st.button("Clear history"):
        history.clear()
st.title("Order support")
st.caption("Enter one order ID or a fictional customer email. Each question starts a new lookup.")
if not os.getenv("GROQ_API_KEY"):
    st.warning("Add GROQ_API_KEY in .env next to main.py and restart.")
    st.stop()
prompt = st.chat_input("Where is the latest order for rahul@example.com?") or sample
metrics = st.empty()
live = st.empty()
if prompt:
    events=[]
    def report(event):
        events.append(event)
        live.info("  →  ".join(e["tool"] for e in events)+"  ·  Checking reply…")
    start=time.perf_counter()
    try:
        with st.spinner("Looking up the order…"):
            answer,source=assist(Groq(timeout=30),prompt,report)
        history.insert(0,(prompt,answer,source,events,time.perf_counter()-start))
    except ValueError as e:
        st.warning(str(e))
    except APIError as e:
        st.error("Groq request failed · "+type(e).__name__+". Check your key, connection or usage limits.")
    finally:
        live.empty()
with metrics.container():
    a,b,c=st.columns(3)
    a.metric("Completed lookups",len(history))
    b.metric("Tool calls",sum(len(h[3]) for h in history))
    c.metric("Last response",f"{history[0][4]:.2f} s" if history else "—")
if not history:
    st.info("Select Customer → order in the sidebar to see how the first tool supplies the ID for the second.")
for i,(question,answer,source,events,elapsed) in enumerate(history):
    with st.container(border=True):
        st.text(question)
        st.subheader(answer)
        st.caption(f"{source}  ·  {len(events)} tool call(s)  ·  {elapsed:.2f} s")
        status=events[-1]["result"].get("status")
        stages=["Pending","Processing","Shipped","Out for delivery","Delivered"]
        if status in stages:
            st.caption("Typical fulfillment stages · current status highlighted")
            st.markdown(" → ".join(f"**:green[{s}]**" if s==status else s for s in stages))
        with st.expander("Tool requests and results",expanded=i==0):
            for n,event in enumerate(events,1):
                st.code(f"{n}. {event['tool']}({next(iter(event['arguments'].values()))!r})  →  {event['result']}",language=None)
                st.caption("Call ID · "+event["tool_call_id"])
