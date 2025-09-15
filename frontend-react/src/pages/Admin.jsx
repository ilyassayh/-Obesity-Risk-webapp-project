import React, { useEffect, useState } from "react";
import { apiFetch } from "../services/api";

export default function Admin(){
  const [stats,setStats] = useState(null);
  const [users,setUsers] = useState([]);
  const [preds,setPreds] = useState([]);
  const [filterUserId,setFilterUserId] = useState("");
  const [limit,setLimit] = useState(50);
  const [offset,setOffset] = useState(0);
  const [createUser,setCreateUser] = useState({ username:"", email:"", password:"", role:"user" });
  const [msg,setMsg] = useState("");

  async function loadStats(){ setStats(await apiFetch("/admin/stats")); }
  async function loadUsers(){ setUsers(await apiFetch("/admin/users")); }
  async function loadPreds(){
    const qs = new URLSearchParams({ limit, offset });
    if(filterUserId) qs.set("user_id", filterUserId);
    setPreds(await apiFetch(`/admin/predictions?${qs.toString()}`));
  }

  useEffect(()=>{ loadStats(); loadUsers(); }, []);

  async function createUserSubmit(e){
    e.preventDefault();
    setMsg("");
    try{
      await apiFetch("/admin/users",{ method:"POST", body: createUser });
      setCreateUser({ username:"", email:"", password:"", role:"user" });
      setMsg("✅ User created");
      loadUsers();
    }catch(err){ setMsg("❌ " + err.message); }
  }

  async function saveRole(id, role){
    await apiFetch(`/admin/users/${id}/role`, { method:"PATCH", body:{ role } });
    setMsg("✅ Role updated"); loadUsers();
  }

  async function resetPassword(id){
    const np = prompt("New password (6+ chars):");
    if(!np) return;
    await apiFetch(`/admin/users/${id}/reset_password`, { method:"POST", body:{ new_password: np }});
    setMsg("✅ Password reset");
  }

  async function deleteUser(id){
    if(!confirm(`Delete user ${id} and their predictions?`)) return;
    await apiFetch(`/admin/users/${id}`, { method:"DELETE" });
    setMsg("✅ User deleted"); loadUsers();
  }

  async function deletePrediction(id){
    if(!confirm(`Delete prediction ${id}?`)) return;
    await apiFetch(`/admin/predictions/${id}`, { method:"DELETE" });
    setMsg("✅ Prediction deleted"); loadPreds();
  }

  return (
    <main className="main">
      <div className="container">

        <section className="card">
          <h3 className="h">Platform Stats</h3>
          {stats && (
            <div className="kv">
              <div>Total users</div><div><span className="badge">{stats.total_users}</span></div>
              <div>Total predictions</div><div><span className="badge">{stats.total_predictions}</span></div>
              <div>Last prediction</div><div>{stats.last_prediction_at ? new Date(stats.last_prediction_at).toLocaleString() : "-"}</div>
              <div>Model</div><div>{stats.model_name ?? "-"}</div>
              <div>Classes</div><div>{stats.classes_count ?? "-"}</div>
            </div>
          )}
        </section>

        <section className="card">
          <h3 className="h">Create User</h3>
          <form className="row" onSubmit={createUserSubmit}>
            <div><label>Username</label><input required value={createUser.username} onChange={e=>setCreateUser(s=>({...s,username:e.target.value}))} /></div>
            <div><label>Email</label><input required type="email" value={createUser.email} onChange={e=>setCreateUser(s=>({...s,email:e.target.value}))} /></div>
            <div><label>Password</label><input required type="password" minLength={6} value={createUser.password} onChange={e=>setCreateUser(s=>({...s,password:e.target.value}))} /></div>
            <div><label>Role</label>
              <select value={createUser.role} onChange={e=>setCreateUser(s=>({...s,role:e.target.value}))}>
                <option value="user">user</option>
                <option value="admin">admin</option>
              </select>
            </div>
            <div style={{alignSelf:"end"}}><button className="btn" type="submit">Create</button></div>
          </form>
          {msg && <p className="sub">{msg}</p>}
        </section>

        <section className="card">
          <h3 className="h">Users</h3>
          <button className="btn" onClick={loadUsers}>Reload users</button>
          <div style={{overflow:"auto", marginTop:12}}>
            <table className="table">
              <thead><tr><th>ID</th><th>Username</th><th>Email</th><th>Role</th><th>Actions</th></tr></thead>
              <tbody>
                {users.map(u=>(
                  <tr key={u.id}>
                    <td>{u.id}</td>
                    <td>{u.username}</td>
                    <td>{u.email}</td>
                    <td>
                      <select defaultValue={u.role} onChange={e=>saveRole(u.id, e.target.value)}>
                        <option value="user">user</option>
                        <option value="admin">admin</option>
                      </select>
                    </td>
                    <td style={{textAlign:"right", display:"flex", gap:6, justifyContent:"flex-end"}}>
                      <button className="btn-ghost" onClick={()=>resetPassword(u.id)}>Reset password</button>
                      <button className="btn-danger" onClick={()=>deleteUser(u.id)}>Delete</button>
                    </td>
                  </tr>
                ))}
                {users.length===0 && <tr><td colSpan="5"><p className="sub">No users</p></td></tr>}
              </tbody>
            </table>
          </div>
        </section>

        <section className="card">
          <h3 className="h">All Predictions</h3>
          <div className="row">
            <div><label>User ID (optional)</label><input type="number" min="1" value={filterUserId} onChange={e=>setFilterUserId(e.target.value)} /></div>
            <div><label>Limit</label><input type="number" min="1" max="500" value={limit} onChange={e=>setLimit(Number(e.target.value))} /></div>
            <div><label>Offset</label><input type="number" min="0" value={offset} onChange={e=>setOffset(Number(e.target.value))} /></div>
            <div style={{alignSelf:"end"}}><button className="btn" onClick={loadPreds}>Load predictions</button></div>
          </div>

          <div style={{marginTop:12}}>
            {preds.length===0 && <p className="sub">No predictions</p>}
            {preds.map(p=>(
              <div className="card" key={p.id}>
                <div className="kv">
                  <div>ID</div><div>{p.id}</div>
                  <div>User</div><div><span className="badge">#{p.user_id} • {p.username}</span></div>
                  <div>Date</div><div>{new Date(p.created_at).toLocaleString()}</div>
                  <div>Predicted</div><div><span className="badge">{p.predicted_class.replaceAll("_"," ")}</span></div>
                </div>
                <details style={{marginTop:8}}>
                  <summary>Inputs (JSON)</summary>
                  <pre className="mono">{JSON.stringify(p.inputs, null, 2)}</pre>
                </details>
                <div style={{marginTop:10, textAlign:"right"}}>
                  <button className="btn-danger" onClick={()=>deletePrediction(p.id)}>Delete prediction</button>
                </div>
              </div>
            ))}
          </div>
        </section>

      </div>
    </main>
  );
}
