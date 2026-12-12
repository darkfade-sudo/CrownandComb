import { useState, useEffect } from "react"
import { Link } from "react-router-dom"
import api from "../api"
import { useSite } from "../context/SiteContext"
import ServiceCard from "../components/ServiceCard"

export default function Services() {
  const { site } = useSite()
  const [categories, setCategories] = useState([])

  useEffect(() => {
    api.get("/services/").then(res => setCategories(res.data.categories || [])).catch(() => {})
  }, [])

  if (!site) return null

  return (
    <div className="container fade">
      <div className="row" style={{ justifyContent: "space-between", alignItems: "center", marginBottom: "20px" }}>
        <h1>Our Services</h1>
        <Link to="/book" className="btn btn-primary">Book Now</Link>
      </div>

      {categories.map((cat, idx) => (
        <section key={idx} className="section">
          <h2>{cat.name}</h2>
          <div className="grid">
            {cat.services.map(s => (
              <ServiceCard key={s.id} service={s} currency={site.currency} />
            ))}
          </div>
        </section>
      ))}
    </div>
  )
}
