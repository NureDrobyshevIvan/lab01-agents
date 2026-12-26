"""Базова лінія: один виклик LLM без циклу, дій і середовища."""

from agent.reasoning import call_llm


def one_shot_answer(goal: str) -> str:
    response = call_llm(contents=goal)
    return response.text
