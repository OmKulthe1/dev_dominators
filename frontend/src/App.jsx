import { BrowserRouter, Routes, Route, Link } from 'react-router-dom';

import UserPage from './pages/UserPage';
import AdminPage from './pages/AdminPage';
import './App.css';


function App() {
  return (
    <BrowserRouter>
      <div className="app-container">
        <nav className="navbar">
          <div className="logo">Hapticware Support</div>
          <div className="nav-links">
            <Link to="/">Ask a Question</Link>
            <Link to="/admin">Admin Dashboard</Link>
          </div>
        </nav>
        <main className="main-content">
          <Routes>
            <Route path="/" element={<UserPage />} />
            <Route path="/admin" element={<AdminPage />} />
          </Routes>
        </main>
        <footer className="footer">
          <p>&copy; {new Date().getFullYear()} Hapticware Support. All rights reserved.</p>
        </footer>
      </div>
    </BrowserRouter>
  );
}

export default App;