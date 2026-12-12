import { useState, useEffect } from "react"
import { Link } from "react-router-dom"
import api from "../api"
import { useSite } from "../context/SiteContext"
import ServiceCard from "../components/ServiceCard"
import StylistCard from "../components/StylistCard"

export default function Book() {
  const { site } = useSite()
  const [step, setStep] = useState(1)
  const [categories, setCategories] = useState([])
  const [stylists, setStylists] = useState([])
  
  const [selectedServices, setSelectedServices] = useState([])
  const [selectedStylist, setSelectedStylist] = useState("any") // "any" or stylist object
  const [date, setDate] = useState(() => new Date().toISOString().split("T")[0])
  
  const [availability, setAvailability] = useState(null)
  const [selectedSlot, setSelectedSlot] = useState(null)

  const [name, setName] = useState("")
  const [phone, setPhone] = useState("")
  const [email, setEmail] = useState("")
  const [notes, setNotes] = useState("")
  
  const [error, setError] = useState("")
  const [successAppt, setSuccessAppt] = useState(null)
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    api.get("/services/").then(res => setCategories(res.data.categories || [])).catch(() => {})
    api.get("/stylists/").then(res => setStylists(res.data || [])).catch(() => {})
  }, [])

  useEffect(() => {
    if (step === 2 && selectedServices.length > 0) {
      const sIds = selectedServices.map(s => s.id).join(",")
      const stParam = typeof selectedStylist === "object" ? selectedStylist.id : "any"
      api.get(`/availability/?date=${date}&services=${sIds}&stylist=${stParam}`)
        .then(res => {
          setAvailability(res.data)
          setSelectedSlot(null)
        })
        .catch(() => setAvailability(null))
    }
  }, [step, date, selectedServices, selectedStylist])
  useEffect(() => { window.scrollTo({ top: 0, behavior: "smooth" }) }, [step])

  const toggleService = (service) => {
    setSelectedServices(prev => {
      const exists = prev.find(s => s.id === service.id)
      if (exists) return prev.filter(s => s.id !== service.id)
      return [...prev, service]
    })
  }

  const totalDuration = selectedServices.reduce((acc, s) => acc + s.duration, 0)
  const totalPrice = selectedServices.reduce((acc, s) => acc + s.price, 0)

  const filteredStylists = stylists.filter(st => {
    const serviceIds = selectedServices.map(s => s.id)
    return serviceIds.every(id => st.service_ids.includes(id))
  })

  const handleConfirm = (e) => {
    e.preventDefault()
    setError("")
    setLoading(true)
    const payload = {
      name,
      phone,
      email,
      date,
      time: selectedSlot,
      services: selectedServices.map(s => s.id),
      stylist: typeof selectedStylist === "object" ? selectedStylist.id : "any",
      notes
    }
    api.post("/appointments/", payload)
      .then(res => {
        setSuccessAppt(res.data)
        setLoading(false)
      })
      .catch(err => {
        setError(err.response?.data?.error || "Booking failed")
        setLoading(false)
      })
  }

  if (!site) return null

  if (successAppt) {
   const pad = (n) => String(n).padStart(2, "0")
   const fmt = (d) => `${d.getFullYear()}${pad(d.getMonth() + 1)}${pad(d.getDate())}T${pad(d.getHours())}${pad(d.getMinutes())}00`
   const start = new Date(`${successAppt.date}T${successAppt.time.slice(0, 5)}:00`)
   const end = new Date(start.getTime() + totalDuration * 60000)
   const calUrl = `https://calendar.google.com/calendar/render?action=TEMPLATE&text=${encodeURIComponent("Appointment at " + site.name)}&dates=${fmt(start)}/${fmt(end)}&details=${encodeURIComponent("Booking code: " + successAppt.code)}&location=${encodeURIComponent(site.address)}`
   const digits = site.phone.replace(/\s+/g, "")
   const waNumber = digits.startsWith("0") ? "254" + digits.slice(1) : digits.replace("+", "")
   const waUrl = `https://wa.me/${waNumber}?text=${encodeURIComponent(`Hi, my booking code is ${successAppt.code} (${successAppt.date} at ${successAppt.time}).`)}`
    return (
      <div className="container fade">
        <div className="success">
          <h2>Booking Confirmed!</h2>
          <p>Your booking reference code is: <strong>{successAppt.code}</strong></p>
          <p>Stylist: {successAppt.stylist.name}</p>
          <p>Date & Time: {successAppt.date} at {successAppt.time}</p>
          <p>Total: {site.currency} {Number(successAppt.total_price).toLocaleString("en-KE", { maximumFractionDigits: 0 })}</p>
          <div className="row" style={{ marginTop: "20px" }}>
            <Link to="/booking" className="btn btn-primary">Manage Booking</Link>
            <a className="btn btn-ghost" href={calUrl} target="_blank" rel="noreferrer">Add to calendar</a>
            <a className="btn btn-ghost" href={waUrl} target="_blank" rel="noreferrer">Confirm on WhatsApp</a>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="container fade">
      <h1>Book an Appointment</h1>
      
      <div className="steps">
       {["Services", "Date & Time", "Details"].map((label, i) => {
        const n = i + 1
        const state = step === n ? "step-active" : step > n ? "step-done" : ""
       return (
       <div key={n} className={`step ${state}`} onClick={() => n < step && setStep(n)}>
        <span className="step-num">{step > n ? "✓" : n}</span> {label}
       </div>
        )
       })}
      </div>

      {error && <p className="error">{error}</p>}

      {step === 1 && (
        <div>
          {categories.map((cat, idx) => (
            <div key={idx} className="section">
              <h3>{cat.name}</h3>
              <div className="grid">
                {cat.services.map(s => (
                  <ServiceCard
                    key={s.id}
                    service={s}
                    currency={site.currency}
                    selected={selectedServices.some(item => item.id === s.id)}
                    onToggle={toggleService}
                  />
                ))}
              </div>
              
            </div>
          ))}

          <div className="summary">
            <div className="row" style={{ justifyContent: "space-between", alignItems: "center" }}>
              <div>
                <p>Selected: {selectedServices.length} services</p>
                <p className="muted">Duration: {totalDuration} min</p>`
                <p className="muted">Total: {site.currency} {totalPrice.toLocaleString("en-KE", { maximumFractionDigits: 0 })} ({totalDuration} min)</p>
              </div>
              <button
                className="btn btn-primary"
                disabled={selectedServices.length === 0}
                onClick={() => setStep(2)}
              >
                Next
              </button>
            </div>
          </div>
        </div>
      )}

      {step === 2 && (
        <div className="section">
          <button className="btn btn-ghost" onClick={() => setStep(1)} style={{ marginBottom: "20px" }}>Back</button>
          
          <h3>Choose Stylist</h3>
          <div className="grid" style={{ marginBottom: "20px" }}>
            <div
              className={`card stylist ${selectedStylist === "any" ? "stylist-selected" : ""}`}
              onClick={() => setSelectedStylist("any")}
              style={{ cursor: "pointer" }}
            >
              <h3>Any Available Stylist</h3>
              <p className="muted">First available professional</p>
            </div>
            {filteredStylists.map(st => (
              <StylistCard
                key={st.id}
                stylist={st}
                selected={selectedStylist?.id === st.id}
                onSelect={setSelectedStylist}
              />
            ))}
          </div>

          <div className="field">
            <label>Date</label>
            <input
              type="date"
              min={new Date().toISOString().split("T")[0]}
              value={date}
              onChange={e => setDate(e.target.value)}
            />
          </div>

          <h3>Available Slots</h3>
          {availability && !availability.open && (
            <p className="error">Salon or stylist is closed on this date.</p>
          )}

          <div className="grid" style={{ gridTemplateColumns: "repeat(auto-fill, minmax(90px, 1fr))", gap: "10px", marginTop: "15px" }}>
            {availability?.slots?.map((slot, i) => {
              const isSelected = selectedSlot === slot.time
              const isOn = slot.stylist_ids.length > 0
              const slotCls = `slot ${isSelected ? "slot-on" : "slot-off"}`
              return (
                <button
                  key={i}
                  className={slotCls}
                  disabled={!isOn}
                  onClick={() => setSelectedSlot(slot.time)}
                >
                  {slot.time}
                </button>
              )
            })}
          </div>

          <div className="row" style={{ marginTop: "30px", justifyContent: "space-between" }}>
            <button className="btn btn-ghost" onClick={() => setStep(1)}>Back</button>
            <button
              className="btn btn-primary"
              disabled={!selectedSlot}
              onClick={() => setStep(3)}
            >
              Next
            </button>
          </div>
        </div>
      )}

      {step === 3 && (
        <div className="section" style={{ maxWidth: "500px", margin: "0 auto" }}>
          <button className="btn btn-ghost" onClick={() => setStep(2)} style={{ marginBottom: "20px" }}>Back</button>
          
          <form onSubmit={handleConfirm} className="form">
            <div className="field">
              <label>Full Name</label>
              <input type="text" required value={name} onChange={e => setName(e.target.value)} />
            </div>
            <div className="field">
              <label>Phone Number</label>
              <input type="text" required value={phone} onChange={e => setPhone(e.target.value)} />
            </div>
            <div className="field">
              <label>Email (Optional)</label>
              <input type="email" value={email} onChange={e => setEmail(e.target.value)} />
            </div>
            <div className="field">
              <label>Notes (Optional)</label>
              <textarea value={notes} onChange={e => setNotes(e.target.value)} />
            </div>

            <button type="submit" className="btn btn-primary" disabled={loading} style={{ width: "100%", marginTop: "15px" }}>
              {loading ? "Confirming..." : "Confirm Booking"}
            </button>
          </form>
        </div>
      )}
    </div>
  )
}
