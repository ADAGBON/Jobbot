# job_agent.py

from langchain_community.chat_models import ChatOllama
from langchain_core.tools import tool
from langchain.agents import AgentExecutor
from langchain.agents.react.agent import create_react_agent
from langchain_core.prompts import PromptTemplate


# -----------------------
# TOOLS
# -----------------------

@tool
def search_jobs_tool(keyword: str) -> str:
    """Search for jobs using a keyword."""
    return """
    Jobs found:
    1. AI Engineer at TechCorp - Requires Python, FastAPI, LLM
    2. ML Engineer at DataX - Requires PyTorch, Docker
    """


@tool
def analyze_job_tool(job_description: str) -> str:
    """Analyze job description and extract skills."""
    skills = ["Python", "FastAPI", "LLM", "PyTorch", "Docker"]
    found = [s for s in skills if s.lower() in job_description.lower()]
    return f"Skills required: {found}"


@tool
def generate_cover_letter_tool(input_text: str) -> str:
    """Generate a cover letter."""
    return """
    Dear Hiring Manager,

    I am excited to apply for this AI role.
    My experience in Python and AI aligns well with your needs.

    Sincerely,
    Lawrence
    """


@tool
def research_company_tool(company_name: str) -> str:
    """Research company information."""
    return f"{company_name} is a fast-growing AI company."


# -----------------------
# MAIN
# -----------------------

if __name__ == "__main__":

    llm = ChatOllama(
        model="llama3",
        temperature=0
    )

    tools = [
        search_jobs_tool,
        analyze_job_tool,
        generate_cover_letter_tool,
        research_company_tool,
    ]

    prompt = PromptTemplate.from_template("""
You are a job application assistant.

You have access to the following tools:

{tools}

Use this format:

Question: the input question
Thought: think about what to do
Action: the tool name
Action Input: the input to the tool
Observation: result of tool
... (repeat as needed)
Final Answer: the final answer to the user

Question: {input}
Thought: {agent_scratchpad}
""")

    agent = create_react_agent(
        llm,
        tools,
        prompt
    )

    agent_executor = AgentExecutor(
        agent=agent,
        tools=tools,
        verbose=True,
    )

    result = agent_executor.invoke(
        {"input": "Find AI jobs and generate a cover letter for one."}
    )

    print("\nFINAL OUTPUT:\n")
    print(result["output"])
