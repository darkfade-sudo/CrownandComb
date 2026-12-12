import { useState } from "react"
import api from "../api"
import { useSite } from "../context/SiteContext"

export default function Manage() {
  const { site } = useSite()
  const [code, setCode] = useState("")
  const [phone, setPhone] = useState("")
  const [appointment, setAppointment] = useState(null)
  const [error, setError] = useState("")
  const [confirmingCancel, setConfirmingCancel] = useState(false)
  const [loading, setLoading] = useState(false)

  const handleSearch = (e) => {
    e.preventDefault()
    setError("")
    setAppointment(null)
    setConfirmingCancel(false)
    setLoading(true)
    api.get(`/appointments/${code}/?phone=${phone}`)
      .then(res => {
        setAppointment(res.data)
        setLoading(false)
      })
      .catch(err => {
        setError(err.response?.data?.error || "Appointment not found")
        setLoading(false)
      })
  }

  const handleCancel = () => {
    setError("")
    setLoading(true)
    api.post(`/appointments/${code}/cancel/`, { phone })
      .then(res => {
        setAppointment(res.data)
        setConfirmingCancel(false)
        setLoading(false)
      })
      .catch(err => {
        setError(err.response?.data?.error || "Cancellation failed")
        setLoading(false)
        setConfirmingCancel(false)
      })
  }

  if (!site) return null

  return (
    <div className="container fade">
      <h1>Manage Booking</h1>

      <form onSubmit={handleSearch} className="form" style={{ maxWidth: "400px", marginBottom: "30px" }}>
        {error && <p className="error">{error}</p>}
        <div className="field">
          <label>Booking Code</label>
          <input type="text" required value={code} onChange={e => setCode(e.target.value.toUpperCase())} />
        </div>
        <div className="field">
          <label>Phone Number</label>
          <input type="text" required value={phone} onChange={e => setPhone(e.target.value)} />
        </div>
        <button type="submit" className="btn btn-primary" disabled={loading} style={{ width: "100%" }}>
          {loading ? "Searching..." : "Find Appointment"}
        </button>
      </form>

      {appointment && (
        <div className="card" style={{ maxWidth: "500px" }}>
          <h3>Appointment Details</h3>
          <p>Code: <strong>{appointment.code}</strong></p>
          <p>Status: <span className="badge">{appointment.status}</span></p>
          <p>Customer: {appointment.customer_name}</p>
          <p>Stylist: {appointment.stylist.name}</p>
          <p>Date & Time: {appointment.date} at {appointment.time} ({appointment.duration} min)</p>
          <p>Services: {appointment.services.map(s => s.name).join(", ")}</p>
          <p>Total: {site.currency} {Number(appointment.total_price).toLocaleString("en-KE", { maximumFractionDigits: 0 })}</p>
          {appointment.notes && <p>Notes: {appointment.notes}</p>}

          {appointment.status === "confirmed" && (
            <div style={{ marginTop: "20px" }}>
              {!confirmingCancel ? (
                <button className="btn btn-danger" onClick={() => setConfirmingCancel(true)}>
                  Cancel Booking
                </button>
              ) : (
                <div>
                  <p className="error">Are you sure you want to cancel this booking?</p>
                  <div className="row" style={{ gap: "10px" }}>
                    <button className="btn btn-danger" onClick={handleCancel} disabled={loading}>
                      Yes, Cancel
                    </button>
                    <button className="btn btn-ghost" onClick={() => setConfirmingCancel(false)}>
                      No, Keep
                    </button>
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
      )}
    </div>
  )
}
