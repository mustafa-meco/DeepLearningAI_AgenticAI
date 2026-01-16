# AI Research Agent with Nebius & Tavily

This project implements an autonomous research agent using **Nebius AI** (providing Llama 3.3 70B) for reasoning and **Tavily** for real-time web search. The agent takes a research topic, plans a research strategy, gathers information, synthesizes a report, and critiques its own work to ensure quality.

## Features

- **Automated Planning**: Decomposes complex topics into a structured research outline.
- **Deep Web Search**: Uses Tavily API to find relevant, high-quality sources.
- **Synthesis & Drafting**: Compiles gathered information into a comprehensive markdown report.
- **Self-Correction**: Includes a critique and revision loop to improve the final output.

## Prerequisites

- Python 3.8+
- [Nebius AI](https://nebius.ai/) API Key
- [Tavily](https://tavily.com/) API Key

## Installation

1.  **Clone the repository** (if applicable) or download the source code.

2.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

## Configuration

1.  Create a `.env` file in the root directory. You can use the provided `.env.example` as a template.
2.  Add your API keys:

    ```ini
    NEBIUS_API_KEY=your_nebius_api_key_here
    TAVILY_API_KEY=your_tavily_api_key_here
    NEBIUS_BASE_URL=https://api.studio.nebius.ai/v1/
    
    # Optional: Ollama Fallback Configuration
    OLLAMA_BASE_URL=http://localhost:11434/v1
    OLLAMA_MODEL=llama3.1:8b
    ```

## Ollama Fallback

This agent supports a local logic fallback using [Ollama](https://ollama.com/). If the Nebius API fails, the agent will automatically try to use your local Ollama instance.

**Setup Ollama:**
1. Install Ollama.
2. Pull the model: `ollama pull llama3.1:8b` (or `llama3.2:3b`).
3. specificy the model in your `.env` file via `OLLAMA_MODEL`.
4. Run Ollama: `ollama serve`.

## Usage

Run the agent script:

```bash
python research_agent.py
```

By default, the agent researches the topic: *"How do I build a new rocket company to compete with SpaceX?"*.

To change the topic, modify the `topic` variable in the `if __name__ == "__main__":` block of `research_agent.py`.

## Output

The agent generates a `final_report.md` file containing the research findings, following this structure:
- Executive Summary
- Market Trends
- Competitive Landscape
- Technological Advancements
- Challenges & Opportunities
- Recommendations

## Project Structure

- `research_agent.py`: Main agent logic (Plan, Search, Draft, Critique).
- `requirements.txt`: Python dependencies.
- `final_report.md`: Output of the most recent run.
