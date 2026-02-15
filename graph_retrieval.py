from neo4j import GraphDatabase
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Neo4j connection
uri = os.getenv("NEO4J_URI")
username = os.getenv("NEO4J_USERNAME")
password = os.getenv("NEO4J_PASSWORD")

driver = GraphDatabase.driver(uri, auth=(username, password))


def get_skills_for_role(role):
    query = """
    MATCH (r:Role {name:$role})-[:REQUIRES]->(s:Skill)
    RETURN s.name AS skill
    """

    with driver.session() as session:
        result = session.run(query, role=role)
        skills = [record["skill"] for record in result]
        return skills


def get_shared_skills(role1, role2):
    query = """
    MATCH (r1:Role {name:$role1})-[:REQUIRES]->(s:Skill)<-[:REQUIRES]-(r2:Role {name:$role2})
    RETURN s.name AS skill
    """

    with driver.session() as session:
        result = session.run(query, role1=role1, role2=role2)
        skills = [record["skill"] for record in result]
        return skills
    



# Test queries
print("Skills for Data Scientist:")
print(get_skills_for_role("Data Scientist"))

print("\nShared skills between Data Analyst and ML Engineer:")
print(get_shared_skills("Data Analyst", "Machine Learning Engineer"))

driver.close()
