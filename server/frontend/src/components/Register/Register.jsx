import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { api } from "../../api";

export default function Register({ setUsername }) {
  const navigate = useNavigate();
  const [error, setError] = useState("");
  async function register(event) {
    event.preventDefault();
    try {
      const fields = Object.fromEntries(new FormData(event.currentTarget));
      const result = await api("register", { method: "POST", body: JSON.stringify(fields) });
      setUsername(result.userName);
      navigate("/");
    } catch (err) {
      setError(err.message);
    }
  }
  return (
    <form className="form-panel mx-auto" onSubmit={register}>
      <h1 className="h3">Sign up</h1>
      {error && <p className="alert alert-danger" role="alert">{error}</p>}
      <label className="form-label w-100">Username
        <input className="form-control" name="userName" autoComplete="username" maxLength="150" required />
      </label>
      <label className="form-label w-100">First Name
        <input className="form-control" name="firstName" autoComplete="given-name" maxLength="150" required />
      </label>
      <label className="form-label w-100">Last Name
        <input className="form-control" name="lastName" autoComplete="family-name" maxLength="150" required />
      </label>
      <label className="form-label w-100">Email
        <input className="form-control" name="email" type="email" autoComplete="email" required />
      </label>
      <label className="form-label w-100">Password
        <input className="form-control" name="password" type="password" autoComplete="new-password" minLength="8" required />
      </label>
      <button className="btn btn-success mt-2" type="submit">Register</button>
    </form>
  );
}
