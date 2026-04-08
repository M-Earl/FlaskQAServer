from flask import Flask, jsonify, request
from sqlalchemy import String, select, func
from sqlalchemy.orm import (DeclarativeBase, Mapped, mapped_column,
    relationship, Session)
import logging
from sqlalchemy import create_engine

# Command to run server:
# python -m flask --app server.py run

# App configuration
# -----------------------------------------------------
logging.basicConfig(
    filename='app.log',
    filemode='a',
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

engine = create_engine("sqlite:///question_answer_db", echo=True)

app = Flask(__name__)
app.json.sort_keys = False

class Base(DeclarativeBase):
    pass

class QuestionAnswerPair(Base):
    __tablename__ = "question_answer_pairs"

    id: Mapped[int] = mapped_column(primary_key=True)
    question: Mapped[str]
    answer: Mapped[str]

Base.metadata.create_all(engine)

# Define routes for the app
# -----------------------------------------------------
'''
Invoke-WebRequest -Uri http://127.0.0.1:5000
'''
@app.route("/")
def heartbeat():
    logging.info("Heartbeat route hit")
    return "Server Operational"

'''
Invoke-WebRequest -Uri http://127.0.0.1:5000/qa_pair/create -Method POST -ContentType "application/json" -Body '{"question": "Mike Second Question", "answer": "Mike Second Answer"}'
'''
@app.route("/qa_pair/create", methods=['POST'])
def create_qa_pair():
    data = request.get_json(force=True, silent=True)
    if not data:
        return jsonify({"error": "Invalid or missing JSON body"}), 400
    qa_pair = QuestionAnswerPair(
        question=data.get("question"),
        answer=data.get("answer"),
    )

    with Session(engine) as session:
        session.add(qa_pair)
        session.commit()
        session.refresh(qa_pair)

    return jsonify({"id": qa_pair.id, "question": qa_pair.question, "answer": qa_pair.answer})

'''
Invoke-WebRequest -Uri http://127.0.0.1:5000/qa_pair/show/2
'''

@app.route("/qa_pair/show/<int:qa_pair_id>")
def show_qa_pairs(qa_pair_id):
    with Session(engine) as session:
        stmt = select(QuestionAnswerPair).where(
            QuestionAnswerPair.id == qa_pair_id)
        result = session.execute(stmt).scalar_one_or_none()
    if result is None:
        return jsonify({"error": "Not found"}), 404

    return jsonify({"id": result.id, "question": result.question, "answer": result.answer})

'''
Invoke-WebRequest -Uri http://127.0.0.1:5000/qa_pair/show
'''
@app.route("/qa_pair/show")
def show_all_qa_pairs():
    with Session(engine) as session:
        pairs = session.execute(select(QuestionAnswerPair)).scalars().all()
        
    return jsonify([{"id": p.id, "question": p.question, "answer": p.answer} for p in pairs])

'''
Invoke-WebRequest -Uri http://127.0.0.1:5000/qa_pair/num_stored
'''
@app.route("/qa_pair/num_stored")
def return_number_of_qa_pairs():
    with Session(engine) as session:
        num_qa_pairs = session.scalar(select(func.count()).select_from(QuestionAnswerPair))
    
    return jsonify({"num_qa_pairs": num_qa_pairs})