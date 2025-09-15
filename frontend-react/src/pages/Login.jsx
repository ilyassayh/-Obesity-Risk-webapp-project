import React, { useState } from "react";
import { login } from "../services/api";
import { useNavigate } from "react-router-dom";

export default function Login(){
  const [username,setUsername] = useState("");
  const [password,setPassword] = useState("");
  const [error,setError] = useState("");
  const nav = useNavigate();

  async function onSubmit(e){
    e.preventDefault();
    setError("");
    try{
      await login(username, password);
      nav("/predict");
    }catch(err){ setError(err.message); }
  }

  return (
    <main className="main">
      <div className="container">
        <div className="card">
          <h3 className="h">Login</h3>
          <form className="row" onSubmit={onSubmit}>
            <div>
              <label>Username</label>
              <input value={username} onChange={e=>setUsername(e.target.value)} required placeholder="admin" />
            </div>
            <div>
              <label>Password</label>
              <input type="password" value={password} onChange={e=>setPassword(e.target.value)} required placeholder="•••••••" />
            </div>
            <div style={{alignSelf:"end"}}>
              <button className="btn" type="submit">Login</button>
            </div>
          </form>
          {error && <p className="sub" style={{color:"salmon"}}>❌ {error}</p>}
        </div>
      </div>
    </main>
  );
}
