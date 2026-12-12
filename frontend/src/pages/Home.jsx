import { useState, useEffect } from "react"
import { Link } from "react-router-dom"
import api from "../api"
import { useSite } from "../context/SiteContext"
import ServiceCard from "../components/ServiceCard"

const gallery = [
  { file: "gallery_braids.jpg", alt: "Braids gallery", caption: "Signature cornrows" },
  { file: "gallery_curly_hair.jpg", alt: "Curly hair gallery", caption: "Colour & curls" },
  { file: "gallery_mens_fade.jpg", alt: "Mens fade gallery", caption: "Skin fade & beard" },
  { file: "gallery_womens_styling.jpg", alt: "Womens styling gallery", caption: "Silk press" },
]

export default function Home() {
  const { site } = useSite()
  const [nextFree, setNextFree] = useState(null)
  const [featuredServices, setFeaturedServices] = useState([])

  useEffect(() => {
    api.get("/next-free/").then(res => setNextFree(res.data)).catch(() => {})
    api.get("/services/").then(res => {
      const cats = res.data.categories || []
      const feats = cats.map(c => c.services[0]).filter(Boolean).slice(0, 4)
      setFeaturedServices(feats)
    }).catch(() => {})
  }, [])

  if (!site) return null

  return (
    <div className="container fade">
      <section className="hero">
        <h1 className="hero-title">
          Look Sharp. <span>Feel Royal.</span>
        </h1>
        <p className="muted" style={{ fontSize: "1.25rem", maxWidth: "650px", margin: "0 auto 30px", color: "var(--text)" }}>
          "Where every cut is a coronation." Experience world-class grooming, precision fades, and luxury hot towel shaves in an elite atmosphere.
        </p>
        <div className="row" style={{ justifyContent: "center", gap: "20px", flexWrap: "wrap" }}>
          <Link to="/book" className="btn btn-primary" style={{ padding: "14px 30px", fontSize: "1rem" }}>Book Appointment</Link>
          <Link to="/services" className="btn btn-ghost" style={{ padding: "14px 30px", fontSize: "1rem" }}>Explore Services</Link>
        </div>
      </section>

      {nextFree && (
        <section className="section" style={{ textAlign: "center" }}>
          <div className="badge">
            👑 {nextFree.available
              ? <>Next available chair today: <strong>{nextFree.time}</strong> with <strong>{nextFree.stylist.name}</strong></>
              : "All chairs currently reserved today. Book ahead for tomorrow!"}
          </div>
        </section>
      )}

      <section className="section">
        <div className="row" style={{ justifyContent: "space-between", alignItems: "flex-end", marginBottom: "30px" }}>
          <div>
            <span style={{ color: "var(--gold)", textTransform: "uppercase", letterSpacing: "0.1em", fontSize: "0.85rem", fontWeight: 600 }}>Signature Grooming</span>
            <h2 style={{ fontSize: "2.2rem", marginTop: "5px" }}>Featured Services</h2>
          </div>
          <Link to="/services" className="btn btn-ghost">View All Services →</Link>
        </div>
        <div className="grid">
          {featuredServices.map(s => (
            <ServiceCard key={s.id} service={s} currency={site.currency} />
          ))}
        </div>
      </section>

      <section className="section card" style={{ background: "linear-gradient(135deg, var(--card-bg) 0%, rgba(37, 40, 50, 0.8) 100%)", padding: "50px 40px" }}>
        <div className="row" style={{ flexWrap: "wrap", gap: "40px", alignItems: "center" }}>
          <div style={{ flex: "1 1 450px" }}>
            <span style={{ color: "var(--gold)", textTransform: "uppercase", letterSpacing: "0.1em", fontSize: "0.85rem", fontWeight: 600 }}>The Crown Standard</span>
            <h2 style={{ fontSize: "2.5rem", marginTop: "10px", marginBottom: "20px" }}>Master Barbers & Timeless Tradition</h2>
            <p className="muted" style={{ fontSize: "1.05rem", lineHeight: "1.7", marginBottom: "25px" }}>
              {site.about}
            </p>
            <Link to="/team" className="btn btn-primary">Meet Our Barbers</Link>
          </div>
          <div style={{ flex: "1 1 400px" }}>
            <img
              src="/images/crown-comb/gallery_salon_interior.jpg"
              alt="Salon Interior"
              style={{ width: "100%", borderRadius: "8px", border: "1px solid rgba(214, 173, 96, 0.3)", objectFit: "cover", height: "320px" }}
            />
          </div>
        </div>
      </section>

      <section className="section">
        <div style={{ textAlign: "center", marginBottom: "40px" }}>
          <span style={{ color: "var(--gold)", textTransform: "uppercase", letterSpacing: "0.1em", fontSize: "0.85rem", fontWeight: 600 }}>Atmosphere & Craft</span>
          <h2 style={{ fontSize: "2.2rem", marginTop: "5px" }}>The Crown & Comb Gallery</h2>
        </div>
        <div className="gallery-grid">
         {gallery.map(g => (
          <figure className="gallery-item" key={g.file}>
           <img src={`/images/crown-comb/${g.file}`} alt={g.alt} loading="lazy" />
           <figcaption>{g.caption}</figcaption>
          </figure>
         ))}
        </div>
      </section>
    </div>
  )
}
