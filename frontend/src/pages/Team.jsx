import { useState, useEffect } from "react"
import api from "../api"
import StylistCard from "../components/StylistCard"

export default function Team() {
  const [stylists, setStylists] = useState([])

  useEffect(() => {
    api.get("/stylists/")
      .then(res => setStylists(res.data || []))
      .catch(() => {})
  }, [])

  return (
    <div className="container fade" style={{ paddingBottom: "80px" }}>
      <div style={{ textAlign: "center", maxWidth: "750px", margin: "50px auto 60px" }}>
        <h1 style={{ fontSize: "2.8rem", marginBottom: "15px", color: "var(--text)" }}>
          Meet the Experts Behind Your Style
        </h1>
        <div style={{ width: "60px", height: "3px", background: "var(--gold)", margin: "0 auto 20px" }}></div>
        <p style={{ color: "var(--soft-silver)", fontSize: "1.15rem", lineHeight: "1.6" }}>
          Skilled hands. Exceptional service. The people who make every visit memorable.
        </p>
      </div>
      
      <div className="team-grid" style={{ 
        display: "grid", 
        gridTemplateColumns: "repeat(4, 1fr)", 
        gap: "24px",
        alignItems: "stretch"
      }}>
        {stylists.map(st => (
          <StylistCard key={st.id} stylist={st} />
        ))}
      </div>
    </div>
  )
}