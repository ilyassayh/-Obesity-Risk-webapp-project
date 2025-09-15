import React from "react";
import { Link } from "react-router-dom";

export default function NotFound(){
  return (
    <main className="main">
      <div className="container">
        <div className="card">
          <h3 className="h">404 – Not Found</h3>
          <p className="sub">The page you’re looking for doesn’t exist.</p>
          <Link className="btn" to="/">Go Home</Link>
        </div>
      </div>
    </main>
  );
}
