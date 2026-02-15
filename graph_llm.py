from neo4j import GraphDatabase
from langchain_groq import ChatGroq
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# LLM setup
llm = ChatGroq(
    api_key=os.getenv("GROQ_API_KEY"),
    model_name="openai/gpt-oss-120b"
)

# Neo4j setup
uri = os.getenv("NEO4J_URI")
username = os.getenv("NEO4J_USERNAME")
password = os.getenv("NEO4J_PASSWORD")

driver = GraphDatabase.driver(uri, auth=(username, password))


def get_skills(role):
    query = """
    MATCH (r:Role {name:$role})-[:REQUIRES]->(s:Skill)
    RETURN s.name AS skill
    """

    with driver.session() as session:
        result = session.run(query, role=role)
        return [record["skill"] for record in result]


def generate_career_advice(role):
    skills = get_skills(role)

    context = f"""
    Role: {role}
    Required Skills: {skills}
    """

    prompt = f"""
    You are an AI career mentor.

    Based on this role and its required skills:
    {context}

    Explain:
    1. What this role involves
    2. Why these skills matter
    3. How a beginner should start learning
    """

    response = llm.invoke(prompt)
    return response.content
def get_transition_skills(current_role, target_role):
    query = """
    MATCH (target:Role {name:$target})-[:REQUIRES]->(s:Skill)
    OPTIONAL MATCH (current:Role {name:$current})-[:REQUIRES]->(s2:Skill)
    RETURN s.name AS target_skill, s2.name AS current_skill
    """

    with driver.session() as session:
        result = session.run(query, current=current_role, target=target_role)
        
        required = []
        existing = []

        for record in result:
            required.append(record["target_skill"])
            if record["current_skill"]:
                existing.append(record["current_skill"])

        missing = list(set(required) - set(existing))

        return required, existing, missing


def generate_transition_advice(current_role, target_role):
    required, existing, missing = get_transition_skills(current_role, target_role)

    context = f"""
    Current Role: {current_role}
    Target Role: {target_role}

    Existing Skills: {existing}
    Required Skills: {required}
    Missing Skills: {missing}
    """

    prompt = f"""
    You are an AI career advisor.

    Based on this career transition data:
    {context}

    Explain:
    1. What skills the person already has
    2. What skills they must learn
    3. Step-by-step roadmap to transition
    """

    response = llm.invoke(prompt)
    return response.content


print(generate_transition_advice("Data Analyst", "Machine Learning Engineer"))


print(generate_career_advice("Data Scientist"))

driver.close()
