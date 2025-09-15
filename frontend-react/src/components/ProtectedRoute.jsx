import React from "react";
import { Navigate } from "react-router-dom";

export function RequireAuth({ user, children }){
  if(!user) return <Navigate to="/login" replace />;
  return children;
}

export function RequireAdmin({ user, children }){
  if(!user) return <Navigate to="/login" replace />;
  if(user.role !== "admin") return <Navigate to="/" replace />;
  return children;
}
