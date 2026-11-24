import pytest

from backend.services.llm_service import LLMService


@pytest.fixture
def llm():
    return LLMService()


@pytest.mark.parametrize("prompt", ["Hi", "Hello there!", "Hey, how are you?", "Good morning"])
def test_standalone_greetings_are_detected(llm, prompt):
    assert llm._local_fallback_completion(prompt, "").startswith("Hi! I'm your FinAgent AI assistant.")


@pytest.mark.parametrize("prompt", [
    "Write a summary highlighting key strengths.",
    "Provide a highly effective budget recommendation.",
    "Analyze the user's financial history.",
    "Explain this financial plan.",
    "Generate a high-level executive summary.",
])
def test_financial_words_do_not_trigger_greeting(llm, prompt):
    response = llm._local_fallback_completion(prompt, "")
    assert not response.startswith("Hi!")


@pytest.mark.parametrize(("agent", "expected"), [
    ("budget_agent", "expenditure"),
    ("goal_agent", "goal timelines"),
    ("debt_risk_agent", "Debt-to-Income"),
    ("research_agent", "knowledge base"),
])
def test_agent_routing_precedes_conversational_checks(llm, agent, expected):
    prompt = f"{agent}: Please say hello and analyze this financial history."
    assert expected in llm._local_fallback_completion(prompt, "Who are you?")


def test_recommendation_fallback_synthesizes_available_analysis(llm):
    prompt = (
        "Synthesize final financial plan:\n"
        "- Monthly Income: 5000\n"
        "- Reconciled Allocations: {'housing': 1500, 'savings': 500}\n"
        "- Health Score: 76/100 (Good)\n"
        "- Validation Balanced: True\n"
        "Write a 3-sentence executive summary highlighting key strengths, risks, and next steps."
    )
    response = llm._local_fallback_completion(prompt, "You are the Financial Decision & Recommendation Agent.")
    assert "5000" in response
    assert "76/100 (Good)" in response
    assert "passed" in response
    assert len(response.split(". ")) >= 2
    assert not response.startswith("Hi!")


@pytest.mark.parametrize(("prompt", "expected"), [
    ("Who are you?", "I can analyze your financial data"),
    ("Thanks for the budget help.", "You're very welcome!"),
])
def test_general_conversation_still_works(llm, prompt, expected):
    assert expected in llm._local_fallback_completion(prompt, "")


def test_fallback_completion_remains_a_string(llm):
    result = llm.generate_completion("Hello", agent_name="chat")
    assert isinstance(result, str)
    assert result
