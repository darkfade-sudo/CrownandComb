import { useSite } from "../context/SiteContext"
import { Link } from "react-router-dom"

export default function Footer() {
  const { site } = useSite()
  if (!site) return null
  const telDigits = site.phone.replace(/\s+/g, "")
  const telHref = telDigits.startsWith("0") ? "+254" + telDigits.slice(1) : telDigits
  const days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

  return (
    <footer className="footer">
      <div className="container">
        <div className="row">
          <div style={{ flex: 1, minWidth: "280px" }}>
            <h3 style={{ color: "var(--gold)", fontSize: "1.5rem", marginBottom: "10px" }}>👑 {site.name}</h3>
            <p className="muted" style={{ fontStyle: "italic", marginBottom: "15px" }}>"{site.tagline}"</p>
            <p className="muted" style={{ marginBottom: "8px" }}>{site.address}</p>
            <p style={{ marginBottom: "8px" }}>
              <a href={`tel:${telHref}`}>{site.phone}</a>
            </p>
            <p style={{ marginBottom: "8px" }}>
              <a href={`mailto:${site.email}`}>{site.email}</a>
            </p>
          </div>

          <div style={{ flex: 1, minWidth: "250px" }}>
            <h4 style={{ color: "var(--gold)", marginBottom: "15px" }}>Quick Links</h4>
            <div style={{ display: "flex", flexDirection: "column", gap: "8px" }}>
              <Link to="/">Home</Link>
              <Link to="/services">Our Services</Link>
              <Link to="/team">Expert Barbers</Link>
              <Link to="/book">Book Appointment</Link>
              <Link to="/booking">Manage My Booking</Link>
            </div>
          </div>

          <div className="hours" style={{ flex: 1, minWidth: "280px" }}>
            <h4 style={{ color: "var(--gold)", marginBottom: "15px" }}>Opening Hours</h4>
            {site.hours.map((h, i) => (
              <div key={i} className="row" style={{ justifyContent: "space-between", marginBottom: "6px" }}>
                <span>{days[h.weekday]}</span>
                <span className="muted">
                  {h.closed ? "Closed" : `${h.opens} - ${h.closes}`}
                </span>
              </div>
            ))}
          </div>
        </div>

        <div style={{ borderTop: "1px solid rgba(167, 169, 173, 0.1)", marginTop: "40px", paddingTop: "20px", textAlign: "center" }}>
          <p className="muted" style={{ fontSize: "0.9rem" }}>
            &copy; {new Date().getFullYear()} {site.name}. All rights reserved. Where every cut is a coronation.
          </p>
        </div>
      </div>
    </footer>
  )
}
