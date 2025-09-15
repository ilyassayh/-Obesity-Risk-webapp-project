import React, { useState } from "react";
import { apiFetch } from "../services/api";
import ProbBarChart from "../components/ProbBarChart.jsx";

const numKeys = ["Age","Height","Weight","FCVC","NCP","CH2O","FAF","TUE"];

export default function Predict(){
  const [form,setForm] = useState({
    Gender:"", Age:"", Height:"", Weight:"",
    family_history_with_overweight:"", FAVC:"", FCVC:"", NCP:"",
    CAEC:"", SMOKE:"", CH2O:"", SCC:"",
    FAF:"", TUE:"", CALC:"", MTRANS:""
  });
  const [result,setResult] = useState(null);
  const [error,setError] = useState("");

  function update(k,v){ setForm(s=>({ ...s, [k]:v })); }
  function toPayload(){
    const obj = {...form};
    numKeys.forEach(k=>{
      if(obj[k]!=="" && obj[k]!==null) obj[k] = Number(obj[k]);
    });
    return obj;
  }

  async function onSubmit(e){
    e.preventDefault(); setError("");
    try{
      const data = await apiFetch("/predict", { method:"POST", body: toPayload() });
      setResult(data);
    }catch(err){ setError(err.message); }
  }

  return (
    <main className="main">
      <div className="container">
        <div className="card">
          <h3 className="h">Predict Obesity Category</h3>
          <p className="sub">Enter features; we’ll return the class with probabilities, and save it to your history.</p>

          <form className="row" onSubmit={onSubmit}>
            <div>
              <label>Gender</label>
              <select required value={form.Gender} onChange={e=>update("Gender", e.target.value)}>
                <option value="">Select…</option><option>Male</option><option>Female</option>
              </select>
            </div>
            <div><label>Age</label><input type="number" required value={form.Age} onChange={e=>update("Age", e.target.value)} /></div>
            <div><label>Height (m)</label><input type="number" step="0.01" required value={form.Height} onChange={e=>update("Height", e.target.value)} /></div>
            <div><label>Weight (kg)</label><input type="number" step="0.1" required value={form.Weight} onChange={e=>update("Weight", e.target.value)} /></div>

            <div>
              <label>Family history overweight?</label>
              <select required value={form.family_history_with_overweight} onChange={e=>update("family_history_with_overweight", e.target.value)}>
                <option value="">Select…</option><option>Yes</option><option>No</option>
              </select>
            </div>
            <div>
              <label>Frequent high-calorie food?</label>
              <select required value={form.FAVC} onChange={e=>update("FAVC", e.target.value)}>
                <option value="">Select…</option><option>Yes</option><option>No</option>
              </select>
            </div>

            <div><label>Vegetables freq (1–3)</label><input type="number" step="0.1" required value={form.FCVC} onChange={e=>update("FCVC", e.target.value)} /></div>
            <div><label>Main meals (1–4)</label><input type="number" step="1" required value={form.NCP} onChange={e=>update("NCP", e.target.value)} /></div>

            <div>
              <label>Eating between meals</label>
              <select required value={form.CAEC} onChange={e=>update("CAEC", e.target.value)}>
                <option value="">Select…</option>
                <option>Always</option><option>Frequently</option><option>Sometimes</option><option>No</option>
              </select>
            </div>
            <div>
              <label>Smoke?</label>
              <select required value={form.SMOKE} onChange={e=>update("SMOKE", e.target.value)}>
                <option value="">Select…</option><option>Yes</option><option>No</option>
              </select>
            </div>

            <div><label>Water intake (1–3)</label><input type="number" step="0.1" required value={form.CH2O} onChange={e=>update("CH2O", e.target.value)} /></div>
            <div>
              <label>Calorie monitoring?</label>
              <select required value={form.SCC} onChange={e=>update("SCC", e.target.value)}>
                <option value="">Select…</option><option>Yes</option><option>No</option>
              </select>
            </div>

            <div><label>Physical activity (0–3)</label><input type="number" step="0.1" required value={form.FAF} onChange={e=>update("FAF", e.target.value)} /></div>
            <div><label>Screen time (0–2)</label><input type="number" step="0.1" required value={form.TUE} onChange={e=>update("TUE", e.target.value)} /></div>

            <div>
              <label>Alcohol frequency</label>
              <select required value={form.CALC} onChange={e=>update("CALC", e.target.value)}>
                <option value="">Select…</option><option>Always</option><option>Frequently</option><option>Sometimes</option><option>No</option>
              </select>
            </div>
            <div>
              <label>Transport</label>
              <select required value={form.MTRANS} onChange={e=>update("MTRANS", e.target.value)}>
                <option value="">Select…</option>
                <option>Public_Transportation</option><option>Walking</option><option>Automobile</option><option>Motorbike</option><option>Bike</option>
              </select>
            </div>

            <div style={{alignSelf:"end"}}>
              <button className="btn" type="submit">Predict</button>
            </div>
          </form>

          {error && <p className="sub" style={{color:"salmon"}}>❌ {error}</p>}

          {result && (
            <div className="card" style={{marginTop:12}}>
              <h4 className="h">Result</h4>
              <div className="badge">Predicted: <strong>{result.predicted_class?.replaceAll("_"," ")}</strong></div>
              <ProbBarChart probabilities={result.probabilities} />
              <pre className="mono">{JSON.stringify(result, null, 2)}</pre>
            </div>
          )}
        </div>
      </div>
    </main>
  );
}
