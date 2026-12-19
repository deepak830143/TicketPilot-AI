# TicketPilot dashboard
Extract all six files beside your existing main.py and .env. From PowerShell in that folder run:

    .\StartDashboard.bat

Open the local URL printed by Streamlit (usually http://127.0.0.1:8501).
Select Customer → order. The first model request should choose lookup_customer
for rahul@example.com. Python returns A123. The next request should choose
lookup_order_status for A123. Python returns Shipped. The final answer is checked
against that status. If wording differs, the result is labeled as Python output.
Use Check X999 to show an unknown order. The sidebar clears session history.
Only use fictional data. Each question is independent. Stop with Ctrl+C.

Run all offline tests from PowerShell with:

    .\.venv\Scripts\python.exe -m unittest -v

Keep .env private. Add these files to your GitHub project alongside the original source:

    git add dashboard.py support.py test_support.py dashboard-requirements.txt StartDashboard.bat Dashboard.md
