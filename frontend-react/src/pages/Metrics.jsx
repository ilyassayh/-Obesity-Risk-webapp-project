import React, { useEffect, useState } from "react";
import { apiFetch } from "../services/api";

export default function Metrics(){
  const [m,setM] = useState(null);
  const [error,setError] = useState("");

  useEffect(()=>{
    (async()=>{
      try{
        const data = await apiFetch("/metrics", { auth:false });
        setM(data);
      }catch(err){ setError(err.message); }
    })();
  },[]);

  return (
    <main className="main">
      <div className="container">
        <div className="card">
          <h3 className="h">Model Metrics</h3>
          <p className="sub">Fetched from <span className="mono">/metrics</span>.</p>
          {error && <p className="sub" style={{color:"salmon"}}>❌ {error}</p>}
          {m && (
            <>
              <div className="kv">
                <div>Model</div><div className="badge">{m.model_name || "-"}</div>
                <div>Trained at</div><div>{new Date(m.trained_at).toLocaleString()}</div>
                <div>Val Accuracy</div><div>{((m.metrics?.val_accuracy||0)*100).toFixed(2)}%</div>
                <div>Macro F1</div><div>{((m.metrics?.val_macro_f1||0)*100).toFixed(2)}%</div>
              </div>
              <h4 style={{marginTop:16}}>Classes</h4>
              <div>{(m.classes||[]).map(c=><span className="badge" key={c} style={{marginRight:6}}>{c.replaceAll("_"," ")}</span>)}</div>
              <h4 style={{marginTop:16}}>Report (JSON)</h4>
              <pre className="mono">{JSON.stringify(m.metrics?.report ?? {}, null, 2)}</pre>
            </>
          )}
        </div>
      </div>
    </main>
  );
}
