from langchain_ollama import OllamaLLM
from langchain.agents import initialize_agent, AgentType
from tools import get_all_tools

MODEL_NAME = "mistral:7b"

tools = get_all_tools()
# -- Initialize agent with Ollama-compatible mode --
llm = OllamaLLM(model=MODEL_NAME)


agent = initialize_agent(
    tools=tools,
    llm=llm,
    agent=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
    verbose=True
)

# Test the tools
print("=== Testing MyDailyCoach Tools ===")

# Test 1: Add a user
print("\n1. Testing add_user tool:")
response1 = agent.invoke("Please add a user: full_name=Matan Cohen, email=matan@example.com, password_hash=123abc")
print("Response:", response1)

# Test 2: Add a habit
print("\n2. Testing add_habit tool:")
response2 = agent.invoke("Please add a habit: user_id=1, habit_name=Daily Running, target_value=5, unit=km")
print("Response:", response2)

# Test 3: Add a task
print("\n3. Testing add_task tool:")
response3 = agent.invoke("Please add a task: user_id=1, task_name=Buy Running Shoes, description=Comfortable shoes for daily running, priority=high")
print("Response:", response3)

print("\n=== All tests completed ===")