import { useState } from "react";
import {
  Activity,
  Plus,
  MessageSquare,
  Send,
  Bot,
  User,
  Stethoscope,
  Menu,
  Trash2,
  FileText,
  Sparkles,
  ShieldCheck,
} from "lucide-react";

import "./App.css";

const suggestions = [
  "What are the common symptoms of diabetes?",
  "Explain the causes of hypertension.",
  "What are the symptoms of anemia?",
  "How can dehydration be prevented?",
];

function App() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(true);

  const handleSendMessage = async (textOverride) => {
    if (loading) return;

    const question = (textOverride ?? input).trim();

    if (!question) return;

    setMessages((prev) => [
      ...prev,
      { role: "user", content: question },
    ]);

    setInput("");
    setLoading(true);

    try {
      const response = await fetch(
        "http://127.0.0.1:8000/api/chat",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            question: question,
          }),
        }
      );

      const data = await response.json();

      console.log("API status:", response.status);
      console.log("API data:", data);

      if (!response.ok) {
        throw new Error(
          data.detail || `HTTP ${response.status}`
        );
      }

      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: data.answer,
          sources: data.sources || [],
        },
      ]);
    } catch (error) {
      console.error("Chat error:", error);

      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: `Connection error: ${error.message}`,
          sources: [],
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const newChat = () => {
    setMessages([]);
    setInput("");
  };

  return (
    <div className="app">

      {/* Sidebar */}

      <aside className={`sidebar ${sidebarOpen ? "" : "closed"}`}>
        <div className="brand">
          <div className="brand-icon">
            <Activity size={25} />
          </div>
          <div>
            <h2>MediMind AI</h2>
            <span>Medical Knowledge Assistant</span>
          </div>
        </div>

        <button className="new-chat" onClick={newChat}>
          <Plus size={19} />
          New conversation
        </button>

        <div className="sidebar-section">
          <p className="section-label">WORKSPACE</p>

          <div className="sidebar-item active">
            <MessageSquare size={18} />
            AI Assistant
          </div>

          <div className="sidebar-item">
            <FileText size={18} />
            Medical Knowledge
          </div>
        </div>

        <div className="sidebar-bottom">
          <ShieldCheck size={18} />
          <span>Knowledge-based AI assistant</span>
        </div>
      </aside>

      {/* Main Content */}

      <main className="main">

        <header className="topbar">
          <button
            className="icon-button"
            onClick={() => setSidebarOpen(!sidebarOpen)}
          >
            <Menu size={21} />
          </button>

          <div className="topbar-title">
            <span>Medical Assistant</span>
            <div className="online-status">
              <span className="status-dot"></span>
              AI Assistant
            </div>
          </div>

          <button className="icon-button" onClick={newChat}>
            <Trash2 size={19} />
          </button>
        </header>

        <section className="chat-container">

          {messages.length === 0 ? (

            <div className="welcome">

              <div className="welcome-icon">
                <Stethoscope size={34} />
              </div>

              <span className="welcome-tag">
                <Sparkles size={14} />
                AI POWERED MEDICAL KNOWLEDGE
              </span>

              <h1>
                Your Medical Knowledge
                <span> Assistant</span>
              </h1>

              <p>
                Ask questions and explore medical information
                using our Retrieval-Augmented Generation system.
              </p>

              <div className="suggestions">
                <h3>Try asking something</h3>

                <div className="suggestion-grid">
                  {suggestions.map((item, index) => (
                    <button
                      key={index}
                      className="suggestion-card"
                      onClick={() => handleSendMessage(item)}
                      disabled={loading}
                    >
                      <MessageSquare size={17} />
                      <span>{item}</span>
                    </button>
                  ))}
                </div>
              </div>

            </div>

          ) : (

            <div className="messages">

              {messages.map((message, index) => (

                <div
                  className={`message ${message.role}`}
                  key={index}
                >

                  <div className="avatar">
                    {message.role === "user" ? (
                      <User size={19} />
                    ) : (
                      <Bot size={19} />
                    )}
                  </div>

                  <div className="message-content">
                    <strong>
                      {message.role === "user"
                        ? "You"
                        : "MediMind AI"}
                    </strong>

                    <p>{message.content}</p>

                    {message.sources?.length > 0 && (
                      <div className="sources">
                        <h4>
                          <FileText size={16} />
                          Retrieved sources
                        </h4>

                        {message.sources.map((source, i) => (
                          <div className="source-item" key={i}>
                            <FileText size={14} />
                            <span>
                              {typeof source === "string"
                                ? source
                                : source.source ||
                                  source.document ||
                                  source.filename ||
                                  source.page ||
                                  `Source ${i + 1}`}
                            </span>
                          </div>
                        ))}
                      </div>
                    )}
                  </div>

                </div>

              ))}

              {loading && (
                <div className="message assistant">
                  <div className="avatar">
                    <Bot size={19} />
                  </div>

                  <div className="message-content">
                    <strong>MediMind AI</strong>
                    <p className="typing">
                      Analyzing medical knowledge...
                    </p>
                  </div>
                </div>
              )}

            </div>

          )}

        </section>

        {/* Input */}

        <div className="input-area">
          <form
            className="chat-input"
            onSubmit={(e) => {
              e.preventDefault();
              handleSendMessage();
            }}
          >
            <input
              type="text"
              placeholder="Ask your medical question..."
              value={input}
              onChange={(e) => setInput(e.target.value)}
              disabled={loading}
            />

            <button
              type="submit"
              disabled={loading || !input.trim()}
            >
              <Send size={19} />
            </button>
          </form>

          <p className="disclaimer">
            AI-generated information is for educational purposes
            and is not a substitute for professional medical advice.
          </p>
        </div>

      </main>
    </div>
  );
}

export default App;