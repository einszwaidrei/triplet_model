from datetime import datetime

from neo4j import GraphDatabase

def insert_triplets_to_neo4j(triplets, uri, user, password):
    driver = GraphDatabase.driver(uri, auth=(user, password))

    with driver.session() as session:
        for triplet in triplets:
            subject = str(triplet['subject']).strip()
            predicate = str(triplet['predicate']).strip()
            object_ = str(triplet['object']).strip()
            description = str(triplet.get('description', '')).strip()
            date_added = triplet.get('date_added') or datetime.utcnow().isoformat()

            if not subject or not predicate or not object_:
                continue
            if subject == object_:
                continue

            query = """
            MERGE (s:Entity {name: $subject})
            MERGE (o:Entity {name: $object})
            MERGE (s)-[r:`%s`]->(o)
            SET r.description = $description, r.date_added = $date_added
            """ % predicate

            session.run(query, subject=subject, object=object_, description=description, date_added=date_added)
    driver.close()

