import React, { useState } from 'react'
import { Link, NavLink, useNavigate } from 'react-router-dom'
import { useSite } from '../context/SiteContext'

export default function Navbar() {
  const { site } = useSite()
  const name = site ? site.name : "Crown & Comb"
  const [mobileOpen, setMobileOpen] = useState(false)
  const navigate = useNavigate()

  const closeMenu = () => setMobileOpen(false)

  return (
    <nav className="navbar">
      <Link to="/" onClick={closeMenu} style={{ textDecoration: 'none', color: 'var(--ivory)', fontWeight: 'bold', fontSize: '1.35rem', display: 'flex', alignItems: 'center', gap: '10px', fontFamily: "'Playfair Display', serif" }}>
        <span style={{ fontSize: '1.6rem', color: 'var(--bronze)' }}>👑</span> <span style={{ color: 'var(--ivory)', letterSpacing: '0.03em' }}>{name}</span>
      </Link>
      
      <button className="mobile-menu-btn" onClick={() => setMobileOpen(!mobileOpen)} aria-label="Toggle Menu">
        {mobileOpen ? "✕" : "☰"}
      </button>

      <div className={`nav-links ${mobileOpen ? "open" : ""}`}>
        <NavLink to="/" onClick={closeMenu} end>Home</NavLink>
        <NavLink to="/services" onClick={closeMenu}>Services</NavLink>
        <NavLink to="/team" onClick={closeMenu}>Team</NavLink>
        <NavLink to="/booking" onClick={closeMenu}>My Booking</NavLink>
        <Link to="/book" onClick={closeMenu} className="btn btn-primary" style={{ padding: '8px 18px', fontSize: '0.9rem' }}>Book Appointment</Link>
      </div>
    </nav>
  )
}
