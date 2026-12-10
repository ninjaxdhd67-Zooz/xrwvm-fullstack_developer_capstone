import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { api } from "../../api";

export default function Login({ setUsername }) {
  const navigate = useNavigate();
  const [error, setError] = useState("");
  async function signIn(event) {
    event.preventDefault();
    try {
      const fields = Object.fromEntries(new FormData(event.currentTarget));
      const result = await api("login", { method: "POST", body: JSON.stringify(fields) });
      setUsername(result.userName);
      navigate("/");
    } catch (err) {
      setError(err.message);
    }
  }
  return (
    <form className="form-panel mx-auto" onSubmit={signIn}>
      <h1 className="h3">Log in</h1>
      {error && <p className="alert alert-danger" role="alert">{error}</p>}
      <label className="form-label w-100">Username
        <input className="form-control" name="userName" autoComplete="username" required />
      </label>
      <label className="form-label w-100">Password
        <input className="form-control" name="password" type="password" autoComplete="current-password" required />
      </label>
      <button type="submit" className="btn btn-success me-3 mt-2">Login</button>
      <Link to="/register">Register</Link>
    </form>
  );
}
