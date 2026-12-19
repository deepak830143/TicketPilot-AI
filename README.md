# TicketPilot | SkillMe Week 1
A Python terminal assistant that checks six fictional orders using Groq local tool calling.

## How it works
A tool call is a structured request from the model for a program to run a function.
The first request describes lookup_order_status with a JSON schema. The model chooses
a tool using auto mode. Python prints the first response, checks the function name and
order ID, then runs the lookup locally. The second request includes the assistant's call
and a tool message with the same tool_call_id. Python checks the final sentence
against the actual result. If the wording differs from the requested template, even if
the meaning is similar, the script labels the Python result separately.

## Windows setup
Install Python 3.10 or newer. Open the folder containing main.py in VS Code.
Open Terminal > New Terminal and use PowerShell. If python is unavailable try py.
Run these commands once.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Create a key at https://console.groq.com/keys and paste it immediately after
GROQ_API_KEY= in .env. Save and close the file. Keep it out of screenshots and Git.
Only use fictional order details. Groq receives your question and the lookup result.

## Test and run
```powershell
.\.venv\Scripts\python.exe -m unittest -v
.\.venv\Scripts\python.exe main.py
```

The five tests use simulated HTTP responses. For the live demo ask one question
at a time. Look for tool_calls, the Python result and the verified AI answer.

| Question | Expected status |
| --- | --- |
| What is the status of order A123? | Shipped |
| Check order B456 | Delivered |
| Check order X999 | not found |

Type exit to quit. Use one letter followed by three digits per ID.
If the model skips the tool, ask again using the first example.
For an authentication error, check .env and restart. For a rate limit, wait and retry.
See https://console.groq.com/docs/tool-use/local-tool-calling for the API flow.

## Publish from PowerShell
Install Git and create an empty TicketPilot-Week1 repository on GitHub.
Replace YOUR_USERNAME below with your GitHub username. Run each command separately.
Check that git check-ignore prints .env and git status excludes .env and .venv.

```powershell
git init
git check-ignore .env
git add make_video.py MakeVideo.bat .gitignore .env.example main.py test_main.py requirements.txt README.md
git status --short
git commit -m "Build TicketPilot order lookup with Groq tool calling"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/TicketPilot-Week1.git
git push -u origin main
```

## Create the 40-second video on Windows
With Python 3.10+ installed, copy .env.example to .env and enter your Groq key.
Double-click MakeVideo.bat. It installs the dependencies and runs two real lookups
(four Groq requests). The terminal prints the initial responses. The silent MP4
shows selected fields from the two runs on timed slides. It uses no screen capture.
Review TicketPilot-Live.mp4 before posting. If the script stops, read the terminal
and check the file timestamp before using a previous output.
