import React, { useState } from "react";
import { apiFetch } from "../services/api";
import { useNavigate } from "react-router-dom";

export default function Register(){
  const [form,setForm] = useState({ username:"", email:"", password:"" });
  const [msg,setMsg] = useState("");
  const nav = useNavigate();

  function update(k,v){ setForm(s=>({ ...s, [k]:v })); }

  async function onSubmit(e){
    e.preventDefault(); setMsg("");
    try{
      await apiFetch("/auth/register", { method:"POST", body: form, auth:false });
      setMsg("✅ Registered! Redirecting to login...");
      setTimeout(()=>nav("/login"), 800);
    }catch(err){ setMsg("❌ " + err.message); }
  }

  return (
    <main className="main">
      <div className="container">
        <div className="card">
          <h3 className="h">Create account</h3>
          <form className="row" onSubmit={onSubmit}>
            <div>
              <label>Username</label>
              <input required minLength={3} maxLength={50}
                     value={form.username} onChange={e=>update("username", e.target.value)} />
            </div>
            <div>
              <label>Email</label>
              <input type="email" required
                     value={form.email} onChange={e=>update("email", e.target.value)} />
            </div>
            <div>
              <label>Password</label>
              <input type="password" required minLength={6} maxLength={128}
                     value={form.password} onChange={e=>update("password", e.target.value)} />
            </div>
            <div style={{alignSelf:"end"}}><button className="btn" type="submit">Register</button></div>
          </form>
          {msg && <p className="sub">{msg}</p>}
        </div>
      </div>
    </main>
  );
}
