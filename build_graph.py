from neo4j import GraphDatabase
import pandas as pd
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Neo4j connection
uri = os.getenv("NEO4J_URI")
username = os.getenv("NEO4J_USERNAME")
password = os.getenv("NEO4J_PASSWORD")

driver = GraphDatabase.driver(uri, auth=(username, password))

# Load processed data
df = pd.read_csv("processed_jobs.csv")

def create_graph(tx, role, terms):
    tx.run("MERGE (r:Role {name: $role})", role=role)

    for term in terms:
        tx.run("""
            MERGE (s:Skill {name: $term})
            MERGE (r:Role {name: $role})
            MERGE (r)-[:REQUIRES]->(s)
        """, term=term, role=role)

with driver.session() as session:
    for _, row in df.iterrows():
        role = row["role"]
        terms = eval(row["extracted_terms"])
        session.execute_write(create_graph, role, terms)

driver.close()

print("Knowledge graph created successfully.")
