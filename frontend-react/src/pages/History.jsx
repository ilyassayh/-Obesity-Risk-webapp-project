import React, { useEffect, useState } from "react";
import { apiFetch, apiFetchBlob } from "../services/api";
import ProbBarChart from "../components/ProbBarChart.jsx";

export default function History(){
  const [limit,setLimit] = useState(50);
  const [offset,setOffset] = useState(0);
  const [items,setItems] = useState([]);
  const [error,setError] = useState("");

  async function load(){
    setError("");
    try{
      const data = await apiFetch(`/history?limit=${limit}&offset=${offset}`);
      setItems(data);
    }catch(err){ setError(err.message); }
  }

  async function downloadCsv(){
    try{
      const blob = await apiFetchBlob(`/history.csv?limit=${limit}&offset=${offset}`);
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a"); a.href = url; a.download = "history.csv"; a.click();
      URL.revokeObjectURL(url);
    }catch(err){ setError(err.message); }
  }

  useEffect(()=>{ load(); }, []);

  return (
    <main className="main">
      <div className="container">
        <div className="card">
          <h3 className="h">My Predictions</h3>

          <div className="row">
            <div><label>Limit</label><input type="number" min="1" max="500" value={limit} onChange={e=>setLimit(Number(e.target.value))} /></div>
            <div><label>Offset</label><input type="number" min="0" value={offset} onChange={e=>setOffset(Number(e.target.value))} /></div>
            <div style={{alignSelf:"end"}}><button className="btn" onClick={load}>Load</button></div>
            <div style={{alignSelf:"end"}}><button className="btn-ghost" onClick={downloadCsv}>Download CSV</button></div>
          </div>

          {error && <p className="sub" style={{color:"salmon"}}>❌ {error}</p>}

          <div style={{marginTop:8}}>
            {items.length===0 && <p className="sub">No records yet.</p>}
            {items.map(it=>(
              <div className="card" key={it.id}>
                <div className="kv">
                  <div>ID</div><div>{it.id}</div>
                  <div>Date</div><div>{new Date(it.created_at).toLocaleString()}</div>
                  <div>Predicted</div><div><span className="badge">{it.predicted_class.replaceAll("_"," ")}</span></div>
                </div>
                <ProbBarChart probabilities={it.probabilities} />
                <details style={{marginTop:8}}>
                  <summary>Inputs (JSON)</summary>
                  <pre className="mono">{JSON.stringify(it.inputs, null, 2)}</pre>
                </details>
              </div>
            ))}
          </div>
        </div>
      </div>
    </main>
  );
}
