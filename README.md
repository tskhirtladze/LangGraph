# Cover Letter Agents (LangGraph)

Three agents write and check a cover letter based on a CV (JSON) and a vacancy (JSON).

```
START -> writer -> applicant --(score >= 8 or 3 attempts used)--> hr -> END
            ^          |
            +----------+  score < 8 and attempts left: rewrite with the critique
```

| Agent | Job |
|---|---|
| **writer** | Writes (and rewrites) the letter using only facts from the CV, tailored to the vacancy. |
| **applicant** | Reads the draft as the candidate, critically. Returns a 1-10 score plus concrete feedback. Below 8 -> back to the writer (max 3 attempts). If no draft reaches 8, the best-scoring draft moves on. |
| **hr** | Checks the final letter against every must-have / nice-to-have requirement, flags unsupported claims and missing mandatory info, gives a score and a recommendation. |

## Setup in PyCharm
1. **File > Open** this folder.
2. **Settings > Project > Python Interpreter > Add Interpreter > Add Local Interpreter > Virtualenv** (Python 3.10+).
3. Terminal: `pip install -r requirements.txt`
4. Make sure the Ollama desktop app is running and the model is pulled: `ollama pull llama3.1` (check with `ollama list`).
   Copy `.env.example` to `.env` (defaults work for a standard Ollama install).
5. Right-click `main.py` > **Run** (or in the terminal: `python main.py`).
6. Mark `src` as **Sources Root** (right-click > Mark Directory as) so PyCharm resolves imports.

## Usage
```
python main.py --cv data/cv.json --vacancy data/vacancy.json
python main.py --pass-score 9 --max-attempts 2
python main.py --draw          # Mermaid diagram of the graph
pytest                         # offline tests with a fake LLM
```
Results are saved in `output/cover_letter.txt` and `output/report.json` (all scores, critiques and the HR evaluation).

## Changing the CV or vacancy
CV and vacancy are rendered to text generically (`utils.to_text`), so you can edit, add, rename or empty any field
(summary, technical_skills, publications...) without touching code. Empty fields and keys starting with `_` are skipped.

For a new vacancy, copy `data/vacancy_template.json`, fill it in, and pass it with `--vacancy`.
`application_notes` controls letter language, tone, word limit and items the letter must mention;
`evaluation_criteria` sets the weights the HR agent uses.

## Layout
```
main.py                      CLI entry point
data/                        cv.json, vacancy.json (example), vacancy_template.json
src/cover_letter_graph/
  graph.py                   LangGraph wiring + routing (score / attempts)
  agents/                    writer.py, applicant.py, hr.py
  prompts.py                 all prompts
  schemas.py                 structured outputs (Pydantic)
  state.py, config.py, llm.py, utils.py
tests/test_graph.py
```

## Notes on running llama3.1 locally
- Everything runs on your machine through Ollama (`http://localhost:11434`); no API key needed.
- Reviewer agents use Ollama JSON-schema structured output with retries. Each request has a timeout (`OLLAMA_TIMEOUT`, default 240 s). The letter is saved to `output/` as soon as the writer/applicant loop ends, and a failed HR step is reported without losing it.
- `OLLAMA_NUM_CTX` (default 8192) is set explicitly because the prompts contain CV + vacancy + draft + critique.
- An 8B model is a lenient judge and may occasionally add an invented detail. The prompts forbid this and the HR agent flags
  unsupported claims, but always read the final letter. Other Ollama models (e.g. `llama3.1:70b`, `qwen2.5`) work by changing `LLM_MODEL`.
- A full run makes about 3-7 model calls; expect a few minutes on CPU.
