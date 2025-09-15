import React, { useMemo } from "react";

export default function ProbBarChart({ probabilities }){
  const entries = useMemo(()=>{
    if(!probabilities || typeof probabilities !== "object") return [];
    return Object.entries(probabilities)
      .filter(([,v])=>typeof v==="number" && isFinite(v))
      .sort((a,b)=>b[1]-a[1]);
  }, [probabilities]);

  const top = entries[0]?.[0];

  return (
    <div className="chart" aria-live="polite">
      {entries.map(([label,val])=>{
        const pct = Math.round(val*100);
        return (
          <div key={label} className={`bar ${label===top ? "top":""}`}>
            <div className="name">{label.replaceAll("_"," ")}</div>
            <div className="w"><span style={{width:`${pct}%`}}></span></div>
            <div className="p">{pct.toFixed(0)}%</div>
          </div>
        );
      })}
      {entries.length===0 && <p className="sub">No probabilities.</p>}
    </div>
  );
}
