# AI Research Agent with Nebius & Tavily

This project implements an autonomous research agent using **Nebius AI** (or compatible OpenAI endpoints) for reasoning and **Tavily** for real-time web search. The agent can be run as a **Flask Web Application** with a rich UI or as a standalone command-line script.

## Features

- **Automated Planning**: Decomposes complex topics into a structured research outline.
- **Deep Web Search**: Uses Tavily API to find relevant, high-quality sources.
- **Synthesis & Drafting**: Compiles gathered information into a comprehensive markdown report.
- **Self-Correction**: Includes a critique and revision loop to ensure quality.
- **Web Interface**:
    - **Dynamic Configuration**: Configure API Keys, Base URL, and Model Name directly in the UI.
    - **Model Fetching**: Automatically list available models from your LLM provider.
    - **Live Logs**: Watch the research progress in real-time.
    - **Downloadable Reports**: Save your results as Markdown files.

## Prerequisites

- Python 3.8+
- [Nebius AI](https://nebius.ai/) API Key (or other OpenAI-compatible provider)
- [Tavily](https://tavily.com/) API Key

## Installation

1.  **Clone the repository** (if applicable) or download the source code.

2.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    pip install flask markdown
    ```

## Web Application Usage (Recommended)

1.  **Start the App**:
    ```bash
    python app.py
    ```

2.  **Open in Browser**:
    Navigate to [http://localhost:8000](http://localhost:8000).

3.  **Configure**:
    - Go to the **Settings** page (you will be redirected automatically if keys are missing).
    - Enter your **LLM API Key** and **Base URL**.
    - Click **Fetch Models** to populate the Model Name dropdown.
    - Select your desired model (e.g., `meta-llama/Llama-3.3-70B-Instruct`).
    - Enter your **Tavily API Key**.
    - Click **Save Settings**.

4.  **Run Research**:
    - Enter a topic on the home page (e.g., "Advances in Fusion Energy").
    - Watch the agent plan, search, and write.
    - View and download the final report.

## Command Line Usage (Legacy)

To run the agent script directly without the UI:

1.  Create a `.env` file with your keys:
    ```ini
    NEBIUS_API_KEY=your_key
    TAVILY_API_KEY=your_key
    NEBIUS_BASE_URL=https://api.studio.nebius.ai/v1/
    ```

2.  Run the script:
    ```bash
    python research_agent.py
    ```

## Project Structure

- `app.py`: Flask application server.
- `agent_service.py`: Refactored research agent logic for the web app.
- `research_agent.py`: Standalone CLI script.
- `templates/`: HTML templates (`base.html`, `index.html`, `settings.html`, `result.html`).
- `static/`: Static assets (`style.css`).
- `requirements.txt`: Python dependencies.
