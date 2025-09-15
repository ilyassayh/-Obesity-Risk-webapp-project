import React, { useEffect, useState } from "react";
import { Routes, Route, useLocation } from "react-router-dom";
import Navbar from "./components/Navbar.jsx";
import { me } from "./services/api";
import { RequireAuth, RequireAdmin } from "./components/ProtectedRoute.jsx";

import Home from "./pages/Home.jsx";
import Login from "./pages/Login.jsx";
import Register from "./pages/Register.jsx";
import Predict from "./pages/Predict.jsx";
import History from "./pages/History.jsx";
import Metrics from "./pages/Metrics.jsx";
import Admin from "./pages/Admin.jsx";
import NotFound from "./pages/NotFound.jsx";

export default function App(){
  const [user,setUser] = useState(null);
  const [booted,setBooted] = useState(false);
  const loc = useLocation();

  useEffect(()=>{
    (async()=>{
      try{
        const data = await me("silent");
        setUser(data);
      }catch{
        setUser(null);
      }finally{
        setBooted(true);
      }
    })();
  }, [loc.pathname]); // refresh role badge if you login/logout

  if(!booted){
    return (
      <>
        <Navbar user={null}/>
        <main className="main"><div className="container"><div className="card">Loading…</div></div></main>
      </>
    );
  }

  return (
    <>
      <Navbar user={user} />
      <Routes>
        <Route path="/" element={<Home/>} />
        <Route path="/login" element={<Login/>} />
        <Route path="/register" element={<Register/>} />

        <Route path="/predict" element={<RequireAuth user={user}><Predict/></RequireAuth>} />
        <Route path="/history" element={<RequireAuth user={user}><History/></RequireAuth>} />
        <Route path="/metrics" element={<Metrics/>} />  {/* public metrics */}

        <Route path="/admin" element={<RequireAdmin user={user}><Admin/></RequireAdmin>} />

        <Route path="*" element={<NotFound/>} />
      </Routes>
      <footer className="footer"><div className="container">© 2025 Obesity Risk</div></footer>
      <div className="toast" role="status" aria-live="polite"></div>
      <div className="loading"><div className="spinner" aria-label="Loading"></div></div>
    </>
  );
}
