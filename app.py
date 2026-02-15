import streamlit as st
from neo4j import GraphDatabase
from langchain_groq import ChatGroq
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# --- LLM setup ---
llm = ChatGroq(
    api_key=os.getenv("GROQ_API_KEY"),
    model_name="openai/gpt-oss-120b"
)

# --- Neo4j setup ---
uri = os.getenv("NEO4J_URI")
username = os.getenv("NEO4J_USERNAME")
password = os.getenv("NEO4J_PASSWORD")

driver = GraphDatabase.driver(uri, auth=(username, password))


# --- Graph functions ---
def get_skills(role):
    query = """
    MATCH (r:Role {name:$role})-[:REQUIRES]->(s:Skill)
    RETURN s.name AS skill
    """
    with driver.session() as session:
        result = session.run(query, role=role)
        return [record["skill"] for record in result]


def get_transition(current_role, target_role):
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


def generate_advice(role):
    skills = get_skills(role)

    prompt = f"""
    Explain the role {role} and why these skills matter:
    {skills}

    Also suggest how a beginner should start.
    """

    response = llm.invoke(prompt)
    return response.content


def generate_transition_advice(current, target):
    required, existing, missing = get_transition(current, target)

    prompt = f"""
    Career transition from {current} to {target}.

    Existing skills: {existing}
    Missing skills: {missing}

    Give a step-by-step roadmap.
    """

    response = llm.invoke(prompt)
    return response.content


# --- Streamlit UI ---
st.title("AI Career Knowledge Navigator")

st.header("Role Insights")
role = st.selectbox(
    "Select a role",
    ["Data Scientist", "Machine Learning Engineer", "Data Analyst", "AI Engineer"]
)

if st.button("Generate Role Explanation"):
    output = generate_advice(role)
    st.write(output)


st.header("Career Transition Advisor")

current_role = st.selectbox(
    "Current Role",
    ["Data Analyst", "Data Scientist", "AI Engineer"]
)

target_role = st.selectbox(
    "Target Role",
    ["Machine Learning Engineer", "Data Scientist", "AI Engineer"]
)

if st.button("Generate Transition Roadmap"):
    required, existing, missing = get_transition(current_role, target_role)

    st.subheader("Skills You Already Have")
    st.success(", ".join(existing))

    st.subheader("Skills You Need to Learn")
    st.error(", ".join(missing))

    st.subheader("AI Career Roadmap")
    output = generate_transition_advice(current_role, target_role)
    st.write(output)
