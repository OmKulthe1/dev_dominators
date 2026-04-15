import { useState } from 'react';
import { Search, Loader2 } from 'lucide-react';

export default function UserPage() {
  const [question, setQuestion] = useState('');
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleAsk = async (e) => {
    e.preventDefault();
    if (!question) return;
    
    setLoading(true);
    try {
      const response = await fetch('http://127.0.0.1:8000/faq/match', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question })
      });
      const data = await response.json();
      setResult(data);
    } catch (error) {
      console.error("Error fetching match:", error);
      setResult({ matched: false, answer: "System error. Please try again later." });
    }
    setLoading(false);
  };

  return (
    <div className="user-page">
      <div className="hero">
        <h1>How can we help you today?</h1>
        <p>Ask a question and our AI will find the best answer.</p>
      </div>

      <form onSubmit={handleAsk} className="search-box">
        <input
          className="input"
          type="text" 
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="e.g., How do I reset my password?" 
        />
        <button type="submit" disabled={loading || !question} className="btn btn-primary">
          {loading ? <Loader2 size={20} className="animate-spin" /> : <Search size={20} />}
        </button>
      </form>

      {result && (
        <div className="card result-card">
          <div className={`badge ${result.matched ? 'badge-success' : 'badge-danger'}`}>
            {result.matched ? "Match Found" : "Needs Human Review"}
          </div>
          <h3>Answer:</h3>
          <p>{result.answer}</p>
        </div>
      )}
    </div>
  );
}