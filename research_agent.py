import os
import json
from dotenv import load_dotenv
from openai import OpenAI
from tavily import TavilyClient

# 1. SETUP: Load environment variables and initialize clients
load_dotenv()

NEBIUS_API_KEY = os.getenv("NEBIUS_API_KEY")
NEBIUS_BASE_URL = os.getenv("NEBIUS_BASE_URL", "https://api.studio.nebius.ai/v1/")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.1:8b")

if not NEBIUS_API_KEY:
    raise ValueError("NEBIUS_API_KEY not found in .env")
if not TAVILY_API_KEY:
    raise ValueError("TAVILY_API_KEY not found in .env")

# Initialize OpenAI client for Nebius
client = OpenAI(
    base_url=NEBIUS_BASE_URL,
    api_key=NEBIUS_API_KEY,
)

# Initialize OpenAI client for Ollama (Backup)
ollama_client = OpenAI(
    base_url=OLLAMA_BASE_URL,
    api_key="ollama", # Required but ignored by Ollama
)

# Initialize Tavily client
tavily_client = TavilyClient(api_key=TAVILY_API_KEY)

# Use a high-performance model available on Nebius (e.g., Llama 3 70B or similar)
# We'll default to a generic name or a specific one if known. 
# "meta-llama/Meta-Llama-3.1-70B-Instruct" is a common one on Nebius.
MODEL_NAME = "meta-llama/Llama-3.3-70B-Instruct" 

def call_llm(prompt, system_prompt="You are a helpful research assistant."):
    """
    Wraps the Nebius (OpenAI-compatible) API call with a fallback to Ollama.
    """
    # 1. Try Nebius
    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"\n[WARNING] Nebius API failed: {e}")
        print(f"[INFO] Switching to local Ollama backup ({OLLAMA_MODEL})...")
        
        # 2. Fallback to Ollama
        try:
            response = ollama_client.chat.completions.create(
                model=OLLAMA_MODEL,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
            )
            return response.choices[0].message.content
        except Exception as e2:
            print(f"[ERROR] Ollama backup also failed: {e2}")
            return ""

def web_search_tool(query):
    """
    Wraps the Tavily search API.
    """
    print(f"  Searching for: {query}")
    try:
        # q is the query argument for tavily-python search method
        response = tavily_client.search(query=query, search_depth="advanced") 
        # Extract relevant info from results
        results = []
        if 'results' in response:
            for res in response['results']:
                results.append(f"Title: {res['title']}\nURL: {res['url']}\nContent: {res['content']}\n")
        return "\n".join(results)
    except Exception as e:
        print(f"Error searching web: {e}")
        return ""

def research_agent(topic):
    print(f"Starting research on: {topic}")
    
    # 2. TASK DECOMPOSITION: Break the task into discrete steps
    print("\n--- Step 2: Generating Research Plan ---")
    plan_prompt = (
        f"You are a research planning agent. Given the topic '{topic}', "
        "generate a concise research outline with 3-4 main headings."
    )
    outline = call_llm(plan_prompt)
    print("Outline generated.")
    # print(outline) # Optional: print full outline

    # 3. TOOL USE & PARALLELISATION: Generate multiple search terms
    print("\n--- Step 3: Generating Search Queries ---")
    query_prompt = (
        f"Based on this outline, suggest 3 distinct web search queries to gather comprehensive information:\n\n{outline}\n\n"
        "Return ONLY the 3 queries, separated by newlines."
    )
    search_queries_text = call_llm(query_prompt)
    search_queries = [q.strip() for q in search_queries_text.strip().split('\n') if q.strip()]
    if not search_queries: # Fallback if parsing fails
        search_queries = [topic, f"{topic} market analysis", f"{topic} competitors"]
    
    print(f"Queries: {search_queries}")
    
    # Use a web search tool/API to gather data
    print("\n--- Step 3b: Executing Search ---")
    search_results = []
    for query in search_queries:
        # Cleanup query (remove bullets etc if LLM put them)
        clean_query = query.lstrip("1234567890. -*")
        results = web_search_tool(clean_query)
        search_results.append(results)
    
    combined_results = "\n\n".join(search_results)
    
    # 4. SYNTHESIS: Write the first draft based on findings
    print("\n--- Step 4: Writing First Draft ---")
    draft_prompt = (
        f"Write a comprehensive research report on '{topic}' using these search results. "
        f"Follow the structure of the outline where possible.\n\nSearch Results:\n{combined_results}"
    )
    first_draft = call_llm(draft_prompt)
    print("First draft written.")
    
    # 5. REFLECTION PATTERN: Critique and Revise
    print("\n--- Step 5: Critique and Revise ---")
    critique_prompt = (
        f"Act as a critical editor. Check this report for flow, clarity, and missing critical details. "
        f"Provide a short critique. If it's good, just say 'No major issues'.\n\nReport:\n{first_draft}"
    )
    critique = call_llm(critique_prompt)
    print(f"Critique received: {critique[:100]}...") # Print first 100 chars
    
    # Revisions
    final_report = first_draft
    if "major issue" in critique.lower() or "missing" in critique.lower() or "revise" in critique.lower():
        print("Revising report based on critique...")
        revision_prompt = (
            f"Revise the following report based on the critique.\n\n"
            f"Critique: {critique}\n\n"
            f"Original Report: {first_draft}"
        )
        final_report = call_llm(revision_prompt)
        print("Report revised.")
    else:
        print("Critique accepted, no major revisions needed.")

    # 6. OUTPUT
    return final_report

if __name__ == "__main__":
    topic = "How do I build a new rocket company to compete with SpaceX?"
    final_report = research_agent(topic)
    
    # Save to file
    with open("final_report.md", "w", encoding="utf-8") as f:
        f.write(final_report)
    
    print("\n--- Final Report Saved to final_report.md ---")
