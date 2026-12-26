# LeadLens AI

An autonomous company intelligence and lead enrichment agent
that transforms company domains into structured business profiles
using web crawling, LLM extraction, and intelligent search enrichment.

## Features

- Autonomous website crawling using Playwright
- JavaScript-rendered content extraction
- Intelligent internal page discovery and prioritization
- Category-based crawl limits
- URL and content deduplication
- Robots.txt checks and request pacing
- Retry mechanisms and graceful failure handling
- Content preprocessing using Trafilatura and BeautifulSoup
- Structured LLM extraction using Groq
- Pydantic-based output validation
- Conditional LinkedIn enrichment using Tavily
- Deterministic confidence scoring
- LLM token and search usage tracking
- Structured JSON output

## Architecture

```text
Company Domains
       |
       v
Autonomous Web Crawler
       |
       v
Content Preprocessing
       |
       v
Groq LLM Extraction
       |
       v
Pydantic Validation
       |
       v
Intelligent Tavily Enrichment
       |
       v
Confidence Scoring
       |
       v
Structured JSON Output
```

## Technology Stack

- Python 3.11+
- Playwright
- BeautifulSoup
- Trafilatura
- Groq API
- Tavily API
- Pydantic
- Tenacity
- Asyncio

## Project Structure

```text
leadlens-ai/
├── main.py
├── requirements.txt
├── README.md
├── .env.example
├── .gitignore
├── output.json
├── src/
│   ├── config.py
│   ├── schemas.py
│   ├── logger.py
│   ├── exceptions.py
│   ├── browser.py
│   ├── crawler.py
│   ├── crawl_manager.py
│   ├── discovery.py
│   ├── prioritizer.py
│   ├── failure_detector.py
│   ├── retry_policy.py
│   ├── url_utils.py
│   ├── url_safety.py
│   ├── robots_manager.py
│   ├── preprocessor.py
│   ├── prompts.py
│   ├── llm_extractor.py
│   ├── search_enricher.py
│   ├── confidence.py
│   ├── agent.py
│   └── pipeline.py
└── scripts/
    └── Verification scripts
```

## Installation

Clone the repository and navigate into the project directory.

Create a virtual environment:

```powershell
python -m venv .venv
```

Activate the virtual environment on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

Install the Playwright browser:

```powershell
python -m playwright install chromium
```

## Environment Configuration

Create a `.env` file using `.env.example` as a template.

```dotenv
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=your_supported_groq_model
TAVILY_API_KEY=your_tavily_api_key
```

Select a Groq model available to your account that supports JSON output.

Never commit API keys to version control.

## Usage

Run the enrichment pipeline:

```powershell
python main.py postman.com supabase.com vapi.ai
```

Specify a custom output file:

```powershell
python main.py supabase.com --output results.json
```

## Output

The generated JSON contains:

- Company domain and name
- Company overview
- Ideal customer profile
- Public business contact emails
- Leadership names and roles
- LinkedIn profile URLs, when discoverable
- Confidence score
- Source URLs
- Processing errors
- Execution statistics
- LLM token usage
- Search usage

Actual execution results are available in `output.json`.

## Agentic Decision-Making

The enrichment agent identifies missing information in extracted
company profiles. When leadership LinkedIn URLs are missing,
it conditionally performs external searches within a configurable
search budget.

Searches are skipped when the required information is already available.

## Confidence Scoring

| Field | Weight |
|---|---:|
| Company name | 10% |
| Company overview | 25% |
| Ideal customer profile | 20% |
| Contact emails | 15% |
| Leadership | 15% |
| LinkedIn profiles | 5% |
| Sources | 10% |

The score measures information completeness rather than independently
verified factual accuracy.

## Error Handling

The pipeline handles page timeouts, HTTP errors, restricted pages,
missing content, extraction failures, and search failures.

Individual domain failures are recorded without intentionally
interrupting the processing of subsequent domains.

## Verification

Run individual component checks:

```powershell
python -m scripts.check_preprocessor
python -m scripts.check_llm_extractor
python -m scripts.check_agent
python -m scripts.check_final_output
```

The final output validator checks JSON structure, expected domains,
Pydantic validation, and execution summary consistency.

## Limitations

- Website access depends on crawling permissions and availability.
- Some company information may not be publicly available.
- LLM-generated information may require manual verification.
- LinkedIn matching relies on available search-result evidence.
- Confidence scores represent information completeness.
- Network safety checks are preliminary and are not sufficient
  for unrestricted production deployment.
- Token and search usage are tracked, but monetary API costs
  are not currently calculated.

## Future Improvements

- Field-level evidence attribution
- Stronger factual verification
- Monetary API cost estimation
- Parallel domain processing
- Production-grade network isolation
- Persistent caching and incremental enrichment