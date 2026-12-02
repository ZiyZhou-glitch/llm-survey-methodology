# common/

Code shared by the studies.

- `llm_clients.py`: one function, `chat()`, that sends a conversation to GPT-6 Luna (OpenAI), Claude Haiku 5.5 (Anthropic) or DeepSeek V4.1 Flash (DeepSeek), with thinking or reasoning switched off for all three. It retries failed calls, reads the JSON answer, and returns a record with the model's name, the raw answer, the parsed answer, token counts and any error. API keys are read from environment variables only. `export LLM_MOCK=1` returns fake answers without calling any API.
- `test_api.py`: one small test call to a provider, to check the key and the settings: `python common/test_api.py anthropic` (or `openai`, `deepseek`).

Note: Claude Haiku 5.5 thinks by default; `llm_clients.py` switches this off explicitly (`thinking={"type": "disabled"}`).

Study A's original code (`study_A_dotcom/code/`) calls the OpenAI API through its own `llm_client.py` and was left unchanged. Only the unfinished re-run of study A with other models (`study_A_dotcom/code/*m_*.py`) uses this shared code.
