import React from "react";

export default function Home(){
  return (
    <main className="main">
      <div className="container">
        <section className="card">
          <h2 className="h">Welcome 👋</h2>
          <p className="sub">Register, login, predict, browse your history, view metrics, and manage the platform (admin).</p>
          <div className="kv">
            <div>Auth</div><div>JWT (Bearer)</div>
            <div>Endpoints</div><div className="mono">/auth/*, /predict, /history, /metrics, /admin/*</div>
            <div>Roles</div><div>Admins manage users and predictions</div>
          </div>
        </section>
      </div>
    </main>
  );
}
