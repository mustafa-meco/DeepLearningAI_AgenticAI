import os
import json
from openai import OpenAI
from tavily import TavilyClient

class ResearchAgent:
    def __init__(self, llm_api_key, tavily_api_key, llm_base_url="https://api.studio.nebius.ai/v1/", model_name="meta-llama/Llama-3.3-70B-Instruct"):
        self.llm_api_key = llm_api_key
        self.tavily_api_key = tavily_api_key
        self.llm_base_url = llm_base_url
        self.model_name = model_name
        
        self.client = OpenAI(
            base_url=self.llm_base_url,
            api_key=self.llm_api_key,
        )
        self.tavily_client = TavilyClient(api_key=self.tavily_api_key)

    def call_llm(self, prompt, system_prompt="You are a helpful research assistant."):
        try:
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"LLM Call failed: {e}")
            return f"Error calling LLM: {str(e)}"

    def web_search_tool(self, query):
        print(f"  Searching for: {query}")
        try:
            response = self.tavily_client.search(query=query, search_depth="advanced")
            results = []
            if 'results' in response:
                for res in response['results']:
                    results.append(f"Title: {res['title']}\nURL: {res['url']}\nContent: {res['content']}\n")
            return "\n".join(results)
        except Exception as e:
            print(f"Error searching web: {e}")
            return f"Error searching web: {str(e)}"

    def run_research(self, topic):
        yield f"Starting research on: {topic}\n"
        
        # Step 2: Planning
        yield "\n--- Step 2: Generating Research Plan ---\n"
        plan_prompt = (
            f"You are a research planning agent. Given the topic '{topic}', "
            "generate a concise research outline with 3-4 main headings."
        )
        outline = self.call_llm(plan_prompt)
        yield f"Outline generated:\n{outline}\n"

        # Step 3: Queries
        yield "\n--- Step 3: Generating Search Queries ---\n"
        query_prompt = (
            f"Based on this outline, suggest 3 distinct web search queries to gather comprehensive information:\n\n{outline}\n\n"
            "Return ONLY the 3 queries, separated by newlines."
        )
        search_queries_text = self.call_llm(query_prompt)
        search_queries = [q.strip() for q in search_queries_text.strip().split('\n') if q.strip()]
        if not search_queries:
            search_queries = [topic, f"{topic} market analysis", f"{topic} competitors"]
        
        yield f"Queries: {search_queries}\n"

        # Step 3b: Execution
        yield "\n--- Step 3b: Executing Search ---\n"
        search_results = []
        for query in search_queries:
            clean_query = query.lstrip("1234567890. -*")
            yield f"Searching: {clean_query}...\n"
            results = self.web_search_tool(clean_query)
            search_results.append(results)
        
        combined_results = "\n\n".join(search_results)

        # Step 4: Writing
        yield "\n--- Step 4: Writing First Draft ---\n"
        draft_prompt = (
            f"Write a comprehensive research report on '{topic}' using these search results. "
            f"Follow the structure of the outline where possible.\n\nSearch Results:\n{combined_results}"
        )
        first_draft = self.call_llm(draft_prompt)
        yield "First draft written.\n"

        # Step 5: Critique
        yield "\n--- Step 5: Critique and Revise ---\n"
        critique_prompt = (
            f"Act as a critical editor. Check this report for flow, clarity, and missing critical details. "
            f"Provide a short critique. If it's good, just say 'No major issues'.\n\nReport:\n{first_draft}"
        )
        critique = self.call_llm(critique_prompt)
        yield f"Critique received: {critique}\n"

        final_report = first_draft
        if "major issue" in critique.lower() or "missing" in critique.lower() or "revise" in critique.lower():
            yield "Revising report based on critique...\n"
            revision_prompt = (
                f"Revise the following report based on the critique.\n\n"
                f"Critique: {critique}\n\n"
                f"Original Report: {first_draft}"
            )
            final_report = self.call_llm(revision_prompt)
            yield "Report revised.\n"
        else:
            yield "Critique accepted, no major revisions needed.\n"

        # Return the final report as the last yielded item, marked specially if needed, 
        # but for now we can just store it in the session or return it.
        # To make it easy to separate logs from result, I'll yield a separator.
        yield "--- FINAL REPORT START ---\n"
        yield final_report
