import os
import time
from typing import Dict, List
from celery import chain
from celery_app import celery_app
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def call_llm(system_prompt: str, user_prompt: str) -> str:
    """Helper to call OpenAI."""
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.7,
    )
    return response.choices[0].message.content

@celery_app.task(name="tasks.analyze_requirements")
def analyze_requirements(feature_idea: str) -> Dict:
    """Step 1: Goal Refinement & Requirement Analysis."""
    system_prompt = "You are a Senior Product Manager. Analyze the provided feature idea and refine it into detailed, clear requirements. Focus on user value and core functionality."
    refined_reqs = call_llm(system_prompt, f"Feature Idea: {feature_idea}")
    return {"feature_idea": feature_idea, "refined_requirements": refined_reqs}

@celery_app.task(name="tasks.design_architecture")
def design_architecture(prev_result: Dict) -> Dict:
    """Step 2: Technical Architecture Design."""
    reqs = prev_result["refined_requirements"]
    system_prompt = "You are a Senior System Architect. Based on the requirements, design a high-level technical architecture. Define the tech stack, key components, and how they interact."
    arch_design = call_llm(system_prompt, f"Requirements: {reqs}")
    prev_result["architecture_design"] = arch_design
    return prev_result

@celery_app.task(name="tasks.model_data")
def model_data(prev_result: Dict) -> Dict:
    """Step 3: Data Modeling."""
    arch = prev_result["architecture_design"]
    system_prompt = "You are a Database Engineer. Design a robust data model for this system. Provide table structures, relationships, and key fields. Use Mermaid syntax if helpful."
    data_model = call_llm(system_prompt, f"Architecture: {arch}")
    prev_result["data_model"] = data_model
    return prev_result

@celery_app.task(name="tasks.generate_roadmap")
def generate_roadmap(prev_result: Dict) -> Dict:
    """Step 4: Implementation Roadmap Generation."""
    arch = prev_result["architecture_design"]
    data = prev_result["data_model"]
    system_prompt = "You are a Lead Developer. Create a step-by-step implementation roadmap. Break down the work into logical phases and milestones."
    roadmap = call_llm(system_prompt, f"Architecture: {arch}\nData Model: {data}")
    prev_result["roadmap"] = roadmap
    return prev_result

@celery_app.task(name="tasks.final_review")
def final_review(prev_result: Dict) -> Dict:
    """Step 5: Final Review and Formatting."""
    system_prompt = "You are a Technical Writer. Review the entire technical specification. Ensure clarity, consistency, and professional formatting. Provide a final comprehensive Markdown document."
    context = (
        f"Requirements: {prev_result['refined_requirements']}\n\n"
        f"Architecture: {prev_result['architecture_design']}\n\n"
        f"Data Model: {prev_result['data_model']}\n\n"
        f"Roadmap: {prev_result['roadmap']}"
    )
    final_spec = call_llm(system_prompt, context)
    prev_result["final_specification"] = final_spec
    return prev_result

def run_agentic_workflow(feature_idea: str):
    """Executes the 5-step workflow as a Celery chain."""
    workflow = chain(
        analyze_requirements.s(feature_idea),
        design_architecture.s(),
        model_data.s(),
        generate_roadmap.s(),
        final_review.s()
    )
    return workflow.apply_async()
