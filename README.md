## Keyword Extractor Tool

### What the Tool Does

This Keyword Extractor Tool is designed for **AI agents analyzing business and news text**, such as earnings reports, market commentary, and company press releases. It uses a lightweight, heuristic, **frequency-based** approach to surface the most relevant keywords and short phrases from input text. Core features:

- **Stopword filtering (English)**: Common function words (e.g., *the, and, is*) are filtered out so results focus on meaningful business terms.
- **Configurable phrase length (1–3 words)**: Extracts single words or short multi-word phrases (bigrams/trigrams) to capture entities and themes.
- **Top-N selection**: Returns the most frequent keyword phrases up to a configurable `top_n` (default 10), along with counts and metadata.

Example use case: A **market research AI agent** monitoring daily financial news can call this tool on incoming articles to quickly extract key companies, sectors, and events (e.g., “earnings guidance”, “rate hikes”, “cloud services strategy”) before deeper analysis or summarization.

### How to Run the Demo

1. **Install dependencies (optional but recommended)**  
   If you want the CrewAI agent objects to be created, install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

   If you skip this step, the demo still runs; it will simply fall back to a direct tool-based workflow without constructing CrewAI objects.

2. **Run the demo script**

   From the project root (where `demo.py` and `tool.py` live), run:

   ```bash
   python demo.py
   ```

3. **Inspect the output**
   - You will see a **Business/News Text Analyst agent workflow demo**, showing how the tool would be used in a simple CrewAI-style setup.
   - A **successful extraction run** on a sample business/news paragraph, with a JSON result containing:
     - `keywords`: list of `{ "phrase": ..., "count": ... }`
     - `metadata`: text length, token count, phrase length, top N, stopword flag
   - Several **error-handling examples** (empty text, non-integer `phrase_length`, negative `top_n`, non-string `text`), each printed with a clear label and a structured JSON error dict (`success`, `error`, `data`).

### Design Decisions and Limitations

- **Design decisions**
  - **Heuristic, frequency-based logic**: Uses simple tokenization and `collections.Counter` to keep the implementation transparent, fast, and dependency-free.
  - **Standard English stopwords**: A small, hand-curated English stopword list is applied to reduce noise in extracted keywords.
  - **Phrase length control (1–3 words)**: Phrases are built as contiguous n-grams, allowing agents to capture both single terms (e.g., “earnings”) and short phrases (e.g., “interest rates”, “cloud services strategy”).
  - **Tool wrapper class**: A generic `Tool` class (`name`, `description`, `fn`, `execute(**kwargs)`) wraps the extractor function so it can be plugged into AI agent frameworks like CrewAI with minimal integration code.
  - **Structured JSON responses**: Every execution (success or error) returns a JSON-serializable dict with `success`, `error`, and `data` fields for consistent downstream handling.

- **Limitations**
  - **English only**: The stopword list and tokenization are tuned for English; other languages are not supported.
  - **No stemming or lemmatization**: Words like “earn”, “earning”, and “earnings” are treated as separate tokens; there is no morphological normalization.
  - **Simple tokenization**: Uses a basic regex for alphabetic words plus apostrophes; it does not handle complex punctuation or domain-specific tokenization.
  - **Phrase length bounded to 1–3**: While any positive integer is accepted, the design and intended usage focus on short phrases; very large `phrase_length` values are unlikely to be meaningful.
  - **No semantic understanding**: The extractor is purely statistical and does not understand context, sentiment, or entity types; it is intended as a lightweight preprocessing step, not a full NLP pipeline.

