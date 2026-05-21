import os
import json
from typing import List, Optional

import numpy as np
from dotenv import load_dotenv
from fastapi import FastAPI, UploadFile, File, Form, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from pypdf import PdfReader
from sqlalchemy import create_engine, Column, Integer, String, Text, ForeignKey, JSON
from sqlalchemy.orm import declarative_base, sessionmaker, Session, relationship
from openai import OpenAI

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")
DATABASE_URL = os.getenv("DATABASE_URL")

client = OpenAI(api_key=OPENAI_API_KEY)

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()

app = FastAPI(title="Mi Entrevistador IA")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class Interview(Base):
    __tablename__ = "interviews"

    id = Column(Integer, primary_key=True, index=True)
    candidate_name = Column(String(150), nullable=True)
    job_description = Column(Text, nullable=False)
    status = Column(String(50), default="in_progress")
    question_count = Column(Integer, default=0)

    chunks = relationship("DocumentChunk", back_populates="interview")
    messages = relationship("Message", back_populates="interview")
    report = relationship("Report", back_populates="interview", uselist=False)


class DocumentChunk(Base):
    __tablename__ = "document_chunks"

    id = Column(Integer, primary_key=True, index=True)
    interview_id = Column(Integer, ForeignKey("interviews.id"))
    source = Column(String(50))
    content = Column(Text)
    embedding = Column(JSON)

    interview = relationship("Interview", back_populates="chunks")


class Message(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, index=True)
    interview_id = Column(Integer, ForeignKey("interviews.id"))
    role = Column(String(50))
    content = Column(Text)

    interview = relationship("Interview", back_populates="messages")


class Report(Base):
    __tablename__ = "reports"

    id = Column(Integer, primary_key=True, index=True)
    interview_id = Column(Integer, ForeignKey("interviews.id"))
    data = Column(JSON)

    interview = relationship("Interview", back_populates="report")


Base.metadata.create_all(bind=engine)


class AnswerRequest(BaseModel):
    answer: str


class NextQuestionResponse(BaseModel):
    interview_id: int
    status: str
    question: Optional[str] = None
    report: Optional[dict] = None


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def extract_text_from_pdf(file_path: str) -> str:
    reader = PdfReader(file_path)
    text = ""

    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"

    return text.strip()


def split_text(text: str, chunk_size: int = 900, overlap: int = 150) -> List[str]:
    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += chunk_size - overlap

    return [chunk.strip() for chunk in chunks if chunk.strip()]


def get_embedding(text: str) -> List[float]:
    response = client.embeddings.create(
        model=EMBEDDING_MODEL,
        input=text
    )
    return response.data[0].embedding


def cosine_similarity(a: List[float], b: List[float]) -> float:
    vector_a = np.array(a)
    vector_b = np.array(b)

    denominator = np.linalg.norm(vector_a) * np.linalg.norm(vector_b)

    if denominator == 0:
        return 0.0

    return float(np.dot(vector_a, vector_b) / denominator)


def retrieve_context(db: Session, interview_id: int, query: str, top_k: int = 4) -> str:
    query_embedding = get_embedding(query)

    chunks = db.query(DocumentChunk).filter(
        DocumentChunk.interview_id == interview_id
    ).all()

    ranked_chunks = []

    for chunk in chunks:
        score = cosine_similarity(query_embedding, chunk.embedding)
        ranked_chunks.append((score, chunk.content))

    ranked_chunks.sort(reverse=True, key=lambda item: item[0])

    selected = ranked_chunks[:top_k]

    return "\n\n".join([content for _, content in selected])


def call_llm(prompt: str) -> str:
    response = client.chat.completions.create(
        model=OPENAI_MODEL,
        messages=[
            {
                "role": "system",
                "content": "Eres un entrevistador técnico profesional. Hablas en español claro."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.4
    )

    return response.choices[0].message.content


def generate_question(db: Session, interview: Interview) -> str:
    history = db.query(Message).filter(
        Message.interview_id == interview.id
    ).all()

    history_text = "\n".join([
        f"{msg.role}: {msg.content}" for msg in history
    ])

    context = retrieve_context(
        db=db,
        interview_id=interview.id,
        query=interview.job_description + "\n" + history_text
    )

    prompt = f"""
    Debes generar UNA pregunta técnica para una entrevista laboral.

    Descripción del puesto:
    {interview.job_description}

    Contexto recuperado del CV y la vacante:
    {context}

    Historial de la entrevista:
    {history_text}

    Reglas:
    - Haz solo una pregunta.
    - La pregunta debe ser técnica.
    - La pregunta debe estar adaptada al CV y a la vacante.
    - No repitas preguntas anteriores.
    - No des la respuesta.
    - La pregunta debe estar en español.
    """

    return call_llm(prompt)


def generate_final_report(db: Session, interview: Interview) -> dict:
    messages = db.query(Message).filter(
        Message.interview_id == interview.id
    ).all()

    conversation = "\n".join([
        f"{msg.role}: {msg.content}" for msg in messages
    ])

    context = retrieve_context(
        db=db,
        interview_id=interview.id,
        query="evaluación final del candidato"
    )

    schema = {
        "type": "object",
        "properties": {
            "candidate_name": {"type": "string"},
            "technical_score": {"type": "integer"},
            "communication_score": {"type": "integer"},
            "strengths": {
                "type": "array",
                "items": {"type": "string"}
            },
            "weaknesses": {
                "type": "array",
                "items": {"type": "string"}
            },
            "recommendation": {
                "type": "string",
                "enum": [
                    "Recomendado",
                    "Recomendado con observaciones",
                    "No recomendado"
                ]
            },
            "summary": {"type": "string"}
        },
        "required": [
            "candidate_name",
            "technical_score",
            "communication_score",
            "strengths",
            "weaknesses",
            "recommendation",
            "summary"
        ],
        "additionalProperties": False
    }

    response = client.chat.completions.create(
        model=OPENAI_MODEL,
        messages=[
            {
                "role": "system",
                "content": "Eres un evaluador técnico. Devuelve únicamente JSON válido."
            },
            {
                "role": "user",
                "content": f"""
                Genera el reporte final estructurado del candidato.

                Contexto del CV y la vacante:
                {context}

                Conversación de entrevista:
                {conversation}

                Evalúa de 0 a 100.
                """
            }
        ],
        response_format={
            "type": "json_schema",
            "json_schema": {
                "name": "candidate_report",
                "strict": True,
                "schema": schema
            }
        }
    )

    return json.loads(response.choices[0].message.content)


@app.get("/")
def health_check():
    return {
        "message": "Backend de Mi Entrevistador funcionando correctamente"
    }


@app.post("/interviews")
async def create_interview(
    cv: UploadFile = File(...),
    job_description: str = Form(...),
    db: Session = Depends(get_db)
):
    os.makedirs("uploads", exist_ok=True)

    file_path = f"uploads/{cv.filename}"

    with open(file_path, "wb") as buffer:
        buffer.write(await cv.read())

    cv_text = extract_text_from_pdf(file_path)

    interview = Interview(
        candidate_name=cv.filename.replace(".pdf", ""),
        job_description=job_description,
        status="in_progress",
        question_count=0
    )

    db.add(interview)
    db.commit()
    db.refresh(interview)

    all_text = f"""
    CV DEL CANDIDATO:
    {cv_text}

    DESCRIPCIÓN DEL PUESTO:
    {job_description}
    """

    chunks = split_text(all_text)

    for chunk in chunks:
        embedding = get_embedding(chunk)

        db_chunk = DocumentChunk(
            interview_id=interview.id,
            source="cv_job_description",
            content=chunk,
            embedding=embedding
        )

        db.add(db_chunk)

    db.commit()

    first_question = generate_question(db, interview)

    interview.question_count = 1

    db.add(Message(
        interview_id=interview.id,
        role="assistant",
        content=first_question
    ))

    db.commit()

    return {
        "interview_id": interview.id,
        "question": first_question,
        "status": "in_progress"
    }


@app.post("/interviews/{interview_id}/answer", response_model=NextQuestionResponse)
def answer_question(
    interview_id: int,
    request: AnswerRequest,
    db: Session = Depends(get_db)
):
    interview = db.query(Interview).filter(
        Interview.id == interview_id
    ).first()

    if not interview:
        return {
            "interview_id": interview_id,
            "status": "not_found"
        }

    db.add(Message(
        interview_id=interview.id,
        role="candidate",
        content=request.answer
    ))

    db.commit()

    if interview.question_count >= 5:
        report_data = generate_final_report(db, interview)

        interview.status = "completed"

        report = Report(
            interview_id=interview.id,
            data=report_data
        )

        db.add(report)
        db.commit()

        return {
            "interview_id": interview.id,
            "status": "completed",
            "report": report_data
        }

    next_question = generate_question(db, interview)

    interview.question_count += 1

    db.add(Message(
        interview_id=interview.id,
        role="assistant",
        content=next_question
    ))

    db.commit()

    return {
        "interview_id": interview.id,
        "status": "in_progress",
        "question": next_question
    }


@app.get("/interviews/{interview_id}/report")
def get_report(interview_id: int, db: Session = Depends(get_db)):
    report = db.query(Report).filter(
        Report.interview_id == interview_id
    ).first()

    if not report:
        return {
            "message": "Reporte no encontrado"
        }

    return report.data