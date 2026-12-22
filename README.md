# AI-Powered Code Explainer

A web app that explains Python and JavaScript code in plain English. It parses the code first, asks an AI to explain it, and then checks the AI's answer against the real code.

## Features

- Plain-English explanation of about 2–4 sentences
- Highlighted functions, classes, loops, conditions and error handling
- History, so you can submit many snippets and reopen each explanation
- Time and space complexity (AI estimate)
- Diff between your code and an optimized version suggested by the AI
- Warnings when the explanation does not match the code

## Run it

You need Python 3.13 (the version it was built and tested with) and a Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey).

**Windows (PowerShell)**

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

**macOS / Linux**

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
cp .env.example .env
```

Put your key in `.env` as `GEMINI_API_KEY=your_key`, then start the app (use `.venv/bin/python` on macOS / Linux):

```powershell
.venv\Scripts\python.exe -m uvicorn app.main:app
```

Open http://127.0.0.1:8000. The API docs are at http://127.0.0.1:8000/docs.

Run the tests with `.venv\Scripts\python.exe -m pytest`. They use a fake AI, so they need no key or internet.

## Architecture

```text
Browser (HTML, CSS, JavaScript)
   |
   v
FastAPI (app/main.py)
   |
   v
explain_code (app/explainer.py)
   1. Parser    app/parsing/     finds blocks and their line numbers
   2. AI        app/ai.py        explains the code, returns fixed JSON
   3. Verifier  app/verifier.py  compares the answer with the code
   |
   v
SQLite (app/database.py)         saves the result for the history
```

## Technical decisions

| Decision | Reason |
|---|---|
| Parse before calling the AI | The AI gets real facts, and invalid code is rejected without spending an AI call |
| `ast` for Python, `tree-sitter` for JavaScript | Both read structure without running the code; `tree-sitter` needs no Node.js |
| One class per language and a factory | A new language needs one new parser class and a small registration |
| All Gemini code in one file, `app/ai.py` | Changing the provider affects one file, and tests can replace one function with a fake |
| SQLite | No setup for the reviewer; parameterized SQL prevents SQL injection |
| Plain HTML and JavaScript | No build step |

## AI tool: Google Gemini

The app uses the Gemini API. The default model is `gemini-4-hydrogen`. I chose Gemini because:

- It can return JSON that follows a schema, so the app does not have to pull data out of free text.
- A key is quick to create in Google AI Studio, which makes the project easy to try.
- The model can be changed with `LLM_MODEL` in `.env`.
- If the main model is busy or over its usage limit, the app switches to a smaller backup model, `LLM_BACKUP_MODEL` (`gemini-3.5-flash-lite` by default). It is more available but may be less accurate.

I did not benchmark it against other providers. Accuracy does not depend on the model alone, because the app also checks the answer.

## Handling hallucinations and accuracy

1. **Facts first.** The parser's blocks are included in the prompt.
2. **Line numbers come from the parser.** The AI only describes numbered blocks, so it cannot invent a highlighted line.
3. **Names are checked.** The AI puts code names in backticks. A name that is not in the code causes a warning.
4. **Loops are checked.** Mentioning a loop when the parser found none causes a warning.
5. **Optimized code is checked.** It must parse and keep the original function and class names, or it is hidden.
6. **Code is treated as data.** The prompt tells the AI to ignore instructions inside the submitted code.
7. **Estimates are labelled.** Complexity and optimized code are marked as AI output.

### Limitations

- These checks catch invented names and structure, not every wrong statement about behaviour.
- Names and loops are checked in the main explanation only, not in the block notes or complexity text.
- The optimized code is never run, so the app cannot prove that it behaves the same.
- `forEach` and `map` are function calls, so they are not highlighted as loops and may cause a loop warning.
- Only valid modern Python and JavaScript are accepted, not TypeScript or Python 2.
- There is no login. History is shared by everyone using the same running app, so it is meant for local use.
- Submitted code is sent to Google. Do not paste confidential code.

