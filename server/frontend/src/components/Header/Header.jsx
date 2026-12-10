import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { api } from "../../api";

export default function Header({ username, setUsername }) {
  const navigate = useNavigate();
  const [error, setError] = useState("");
  async function signOut() {
    try {
      await api("logout", { method: "POST" });
      setUsername("");
      setError("");
      navigate("/");
    } catch (err) {
      setError(err.message);
    }
  }
  return (
    <header className="site-nav">
      <nav className="container py-3 d-flex align-items-center flex-wrap gap-3" aria-label="Main">
        <Link className="brand me-2" to="/">Cars Dealership</Link>
        <Link to="/">Home</Link>
        <a href="/about">About Us</a>
        <a href="/contact">Contact Us</a>
        <div className="ms-auto d-flex align-items-center gap-3">
          {username ? <><span>{username}</span><button className="btn btn-outline-light btn-sm" onClick={signOut}>Logout</button></> :
            <><Link to="/login">Login</Link><Link to="/register">Register</Link></>}
        </div>
        {error && <span role="alert">{error}</span>}
      </nav>
    </header>
  );
}
