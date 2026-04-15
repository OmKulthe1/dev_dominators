import { useState, useEffect } from 'react';
import { Trash2 } from 'lucide-react';

export default function AdminPage() {
  const [token, setToken] = useState(localStorage.getItem('adminToken') || '');
  const [faqs, setFaqs] = useState([]);
  const [history, setHistory] = useState([]);
  
  // Login State
  const [username, setUsername] = useState('admin');
  const [password, setPassword] = useState('password123');

  useEffect(() => {
    if (token) {
      fetchData();
    }
  }, [token]);

  const handleLogin = async (e) => {
    e.preventDefault();
    const res = await fetch('http://127.0.0.1:8000/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username, password })
    });
    
    if (res.ok) {
      const data = await res.json();
      setToken(data.access_token);
      localStorage.setItem('adminToken', data.access_token);
    } else {
      alert("Invalid credentials");
    }
  };

  const fetchData = async () => {
    // 1. If there's no token, don't even try to fetch (prevents 401s)
    if (!token) {
      console.warn("No admin token found. Redirecting to login logic...");
      return;
    }

    try {
      const headers = { 
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json'
      };

      // 2. Fetch FAQs (This one is public in your main.py, but headers don't hurt)
      const faqRes = await fetch('http://127.0.0.1:8000/faqs', { headers });
      const faqData = await faqRes.json();
      if (Array.isArray(faqData)) setFaqs(faqData);

      // 3. Fetch History (THIS IS THE ONE TRIGGERING THE 401)
      const histRes = await fetch('http://127.0.0.1:8000/faq/history', { headers });
      
      if (histRes.status === 401) {
        console.error("Token expired or invalid. Logging out...");
        handleLogout();
        return;
      }

      const histData = await histRes.json();
      if (Array.isArray(histData)) {
        setHistory(histData);
      } else {
        setHistory([]);
      }
    } catch (error) {
      console.error("Connection failed:", error);
    }
  };

  const deleteFaq = async (id) => {
    if (!confirm("Are you sure you want to delete this FAQ?")) return;
    
    const res = await fetch(`http://127.0.0.1:8000/faqs/${id}`, {
      method: 'DELETE',
      headers: { 'Authorization': `Bearer ${token}` } // Passing the JWT!
    });
    
    if (res.ok) {
      fetchData(); // Refresh the list
    } else {
      alert("Failed to delete. Are you authorized?");
    }
  };

  const handleLogout = () => {
    setToken('');
    localStorage.removeItem('adminToken');
  };

  if (!token) {
    return (
      <div className="login-container card">
        <h2>Admin Login</h2>
        <form onSubmit={handleLogin} className="login-form">
          <input 
            type="text" 
            className="input"
            placeholder="Username"
            value={username} onChange={e => setUsername(e.target.value)} />
          <input 
            type="password" 
            className="input"
            placeholder="Password"
            value={password} onChange={e => setPassword(e.target.value)} />
          <button type="submit" className="btn btn-primary">Login</button>
        </form>
      </div>
    );
  }

  return (
    <div className="admin-page">
      <div className="admin-header">
        <h2>Admin Dashboard</h2>
        <button onClick={handleLogout} className="btn btn-secondary">Logout</button>
      </div>

      <section className="admin-section card">
        <h3>Knowledge Base (FAQs)</h3>
        <table className="clean-table">
          <thead>
            <tr>
              <th>ID</th>
              <th>Question</th>
              <th>Answer</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            {faqs.map(faq => (
              <tr key={faq.id}>
                <td>{faq.id}</td>
                <td>{faq.question}</td>
                <td>{faq.answer}</td>
                <td>
                  <button onClick={() => deleteFaq(faq.id)} className="btn btn-danger-ghost">
                    <Trash2 size={16} />
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>

      <section className="admin-section card">
        <h3>Query History & Analytics</h3>
        <table className="clean-table">
          <thead>
            <tr>
              <th>Date</th>
              <th>User Question</th>
              <th>Status</th>
              <th>Matched FAQ ID</th>
            </tr>
          </thead>
          <tbody>
            {/* Defensive check: Only map if history is a valid array */}
            {Array.isArray(history) && history.length > 0 ? (
              history.map(item => (
                <tr key={item.id}>
                  <td>{new Date(item.created_at).toLocaleString()}</td>
                  <td>{item.question}</td>
                  <td>
                    <span className={`badge ${item.matched ? 'badge-success' : 'badge-warning'}`}>
                      {item.matched ? 'Matched' : 'Escalated'}
                    </span>
                  </td>
                  <td>{item.matched_faq_id || 'N/A'}</td>
                </tr>
              ))
            ) : (
              /* Fallback if data is missing or errored out */
              <tr>
                <td colSpan="4" style={{ textAlign: "center", padding: "2rem", color: "gray" }}>
                  No history data available. (Check console for backend errors).
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </section>
    </div>
  );
}