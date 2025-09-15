import React from "react";
import { NavLink, useNavigate } from "react-router-dom";
import { clearToken } from "../services/api";

export default function Navbar({ user }){
  const nav = useNavigate();
  const isAuth = !!user;
  const isAdmin = user?.role === "admin";

  return (
    <header className="header">
      <div className="container header-inner">
        <div className="brand">Obesity Risk</div>
        <nav className="nav">
          <NavLink to="/">Home</NavLink>
          {!isAuth && <NavLink to="/register">Register</NavLink>}
          {!isAuth && <NavLink to="/login">Login</NavLink>}
          {isAuth && <NavLink to="/predict">Predict</NavLink>}
          {isAuth && <NavLink to="/history">History</NavLink>}
          {isAuth && <NavLink to="/metrics">Metrics</NavLink>}
          {isAdmin && <NavLink to="/admin">Admin</NavLink>}
        </nav>
        <div id="userBadge" style={{marginLeft:8}}>
          {isAuth ? (
            <>
              <span className="badge">👤 {user.username} <small className="mono">({user.role})</small></span>{" "}
              <button className="btn-ghost" onClick={()=>{ clearToken(); nav("/login"); }}>
                Logout
              </button>
            </>
          ) : (
            <NavLink className="badge" to="/login">Login</NavLink>
          )}
        </div>
      </div>
    </header>
  );
}
