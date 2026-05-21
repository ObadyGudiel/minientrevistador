import { useRef, useState } from "react";
import axios from "axios";
import "./App.css";

const API_URL = "http://127.0.0.1:8000";

function App() {
  const [cv, setCv] = useState(null);
  const [jobDescription, setJobDescription] = useState("");
  const [interviewId, setInterviewId] = useState(null);
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [report, setReport] = useState(null);
  const [loading, setLoading] = useState(false);
  const [listening, setListening] = useState(false);

  const recognitionRef = useRef(null);
  const finalTranscriptRef = useRef("");
  const shouldKeepListeningRef = useRef(false);

  const speak = (text) => {
    if (!text) return;

    window.speechSynthesis.cancel();

    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = "es-GT";
    utterance.rate = 1;
    utterance.pitch = 1;

    window.speechSynthesis.speak(utterance);
  };

  const startInterview = async () => {
    if (!cv || !jobDescription) {
      alert("Debes cargar el CV y escribir la descripción del puesto.");
      return;
    }

    setLoading(true);

    const formData = new FormData();
    formData.append("cv", cv);
    formData.append("job_description", jobDescription);

    try {
      const response = await axios.post(`${API_URL}/interviews`, formData);

      setInterviewId(response.data.interview_id);
      setQuestion(response.data.question);

      speak(response.data.question);
    } catch (error) {
      console.error(error);
      alert("Error al iniciar la entrevista. Revisa que el backend esté encendido.");
    } finally {
      setLoading(false);
    }
  };

  const sendAnswer = async () => {
    if (!answer.trim()) {
      alert("Debes responder antes de continuar.");
      return;
    }

    stopVoiceRecognition();
    setLoading(true);

    try {
      const response = await axios.post(
        `${API_URL}/interviews/${interviewId}/answer`,
        {
          answer: answer,
        }
      );

      setAnswer("");
      finalTranscriptRef.current = "";

      if (response.data.status === "completed") {
        setQuestion("");
        setReport(response.data.report);
      } else {
        setQuestion(response.data.question);
        speak(response.data.question);
      }
    } catch (error) {
      console.error(error);
      alert("Error al enviar respuesta.");
    } finally {
      setLoading(false);
    }
  };

  const startVoiceRecognition = () => {
    const SpeechRecognition =
      window.SpeechRecognition || window.webkitSpeechRecognition;

    if (!SpeechRecognition) {
      alert("Tu navegador no soporta reconocimiento de voz. Usa Google Chrome.");
      return;
    }

    window.speechSynthesis.cancel();

    if (recognitionRef.current) {
      recognitionRef.current.stop();
      recognitionRef.current = null;
    }

    finalTranscriptRef.current = answer ? answer + " " : "";
    shouldKeepListeningRef.current = true;

    const recognition = new SpeechRecognition();

    recognition.lang = "es-GT";
    recognition.interimResults = true;
    recognition.continuous = true;
    recognition.maxAlternatives = 1;

    recognition.onstart = () => {
      setListening(true);
    };

    recognition.onresult = (event) => {
      let interimTranscript = "";

      for (let i = event.resultIndex; i < event.results.length; i++) {
        const transcript = event.results[i][0].transcript;

        if (event.results[i].isFinal) {
          finalTranscriptRef.current += transcript + " ";
        } else {
          interimTranscript += transcript;
        }
      }

      const fullText = `${finalTranscriptRef.current} ${interimTranscript}`.trim();
      setAnswer(fullText);
    };

    recognition.onerror = (event) => {
      console.error("Error de reconocimiento:", event.error);

      if (event.error === "no-speech") {
        console.log("No se detectó voz, intentando continuar...");
        return;
      }

      if (event.error === "not-allowed") {
        alert("Debes permitir el uso del micrófono en el navegador.");
        shouldKeepListeningRef.current = false;
        setListening(false);
        return;
      }

      if (event.error === "audio-capture") {
        alert("No se encontró micrófono conectado.");
        shouldKeepListeningRef.current = false;
        setListening(false);
        return;
      }

      console.log("Error del micrófono:", event.error);
    };

    recognition.onend = () => {
      if (shouldKeepListeningRef.current) {
        setTimeout(() => {
          try {
            recognition.start();
          } catch (error) {
            console.log("Reiniciando reconocimiento...");
          }
        }, 500);
      } else {
        setListening(false);
      }
    };

    recognitionRef.current = recognition;
    recognition.start();
  };

  const stopVoiceRecognition = () => {
    shouldKeepListeningRef.current = false;
    setListening(false);

    if (recognitionRef.current) {
      recognitionRef.current.stop();
      recognitionRef.current = null;
    }
  };

  const toggleVoiceRecognition = () => {
    if (listening) {
      stopVoiceRecognition();
    } else {
      startVoiceRecognition();
    }
  };

  const resetInterview = () => {
    stopVoiceRecognition();

    setCv(null);
    setJobDescription("");
    setInterviewId(null);
    setQuestion("");
    setAnswer("");
    setReport(null);
    setLoading(false);
    finalTranscriptRef.current = "";
  };

  return (
    <div className="container">
      <h1>Mi Entrevistador IA</h1>

      <p className="subtitle">
        Entrevistador técnico con OpenAI API, PostgreSQL, RAG y voz
      </p>

      {!interviewId && (
        <div className="card">
          <h2>Cargar información</h2>

          <label>CV del candidato en PDF</label>
          <input
            type="file"
            accept="application/pdf"
            onChange={(e) => setCv(e.target.files[0])}
          />

          <label>Descripción del puesto</label>
          <textarea
            rows="8"
            placeholder="Ejemplo: Se busca desarrollador backend con experiencia en Python, FastAPI, PostgreSQL y APIs REST..."
            value={jobDescription}
            onChange={(e) => setJobDescription(e.target.value)}
          />

          <button onClick={startInterview} disabled={loading}>
            {loading ? "Procesando..." : "Iniciar entrevista"}
          </button>
        </div>
      )}

      {interviewId && !report && (
        <div className="card">
          <h2>2. Entrevista técnica</h2>

          <div className="question">
            <strong>Pregunta:</strong>
            <p>{question}</p>
          </div>

          <label>Respuesta del candidato</label>
          <textarea
            rows="7"
            value={answer}
            onChange={(e) => setAnswer(e.target.value)}
            placeholder="Aquí aparecerá la transcripción o puedes escribir la respuesta..."
          />

          <div className="buttons">
            <button
              className={listening ? "btn-danger" : ""}
              onClick={toggleVoiceRecognition}
              disabled={loading}
            >
              {listening ? "Detener micrófono" : "Iniciar micrófono"}
            </button>

            <button onClick={sendAnswer} disabled={loading}>
              {loading ? "Evaluando..." : "Enviar respuesta"}
            </button>
          </div>

          {listening && (
            <p className="listening-text">
              Escuchando... habla de forma clara. Presiona “Detener micrófono”
              cuando termines.
            </p>
          )}
        </div>
      )}

      {report && (
        <div className="card">
          <h2>3. Reporte final del candidato</h2>

          <p>
            <strong>Candidato:</strong> {report.candidate_name}
          </p>

          <p>
            <strong>Punteo técnico:</strong> {report.technical_score}/100
          </p>

          <p>
            <strong>Comunicación:</strong> {report.communication_score}/100
          </p>

          <p>
            <strong>Recomendación:</strong> {report.recommendation}
          </p>

          <h3>Fortalezas</h3>
          <ul>
            {report.strengths?.map((item, index) => (
              <li key={index}>{item}</li>
            ))}
          </ul>

          <h3>Debilidades</h3>
          <ul>
            {report.weaknesses?.map((item, index) => (
              <li key={index}>{item}</li>
            ))}
          </ul>

          <h3>Resumen</h3>
          <p>{report.summary}</p>

          <button onClick={resetInterview}>Nueva entrevista</button>
        </div>
      )}
    </div>
  );
}

export default App;