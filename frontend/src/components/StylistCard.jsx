export default function StylistCard({ stylist, selected, onSelect }) {
  const dayNames = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
  
  const hasOffDays = stylist.off_days && stylist.off_days.length > 0
  const offDaysList = hasOffDays ? stylist.off_days.map(d => dayNames[d]) : []

  const cls = `card stylist ${selected ? "stylist-selected" : ""}`

  const photoMap = {
    "Kevin": "/images/crown-comb/team_kevin_master_barber.jpg",
    "Brian": "/images/crown-comb/team_brian_barber.jpg",
    "Wanjiru": "/images/crown-comb/team_wanjiru_senior_stylist.jpg",
    "Amina": "/images/crown-comb/team_amina_braids_specialist.jpg"
  }

  const photoUrl = photoMap[stylist.name] || "/images/crown-comb/team_kevin_master_barber.jpg"

  return (
    <div 
      className={cls} 
      onClick={onSelect ? () => onSelect(stylist) : undefined} 
      style={{ 
        cursor: onSelect ? "pointer" : "default", 
        overflow: "hidden", 
        padding: 0, 
        textAlign: "center",
        display: "flex",
        flexDirection: "column",
        height: "100%",
        background: "var(--card-bg)",
        border: selected ? "2px solid var(--gold)" : "1px solid rgba(198, 161, 91, 0.35)",
        borderRadius: "12px",
        boxShadow: "0 8px 24px rgba(0,0,0,0.3)",
        transition: "all 0.3s ease"
      }}
    >
      <div style={{ height: "280px", overflow: "hidden", position: "relative" }}>
        <img 
          src={photoUrl} 
          alt={stylist.name} 
          style={{ width: "100%", height: "100%", objectFit: "cover", transition: "transform 0.5s ease" }} 
          onMouseEnter={(e) => e.currentTarget.style.transform = "scale(1.06)"} 
          onMouseLeave={(e) => e.currentTarget.style.transform = "scale(1)"} 
        />

      </div>
      <div style={{ padding: "24px 20px", display: "flex", flexDirection: "column", flex: 1, justifyContent: "space-between" }}>
        <div>
          <h3 style={{ marginBottom: "6px", fontSize: "1.4rem", color: "var(--text)" }}>{stylist.name}</h3>
          <p style={{ color: "var(--gold)", fontWeight: "600", marginBottom: "12px", fontSize: "0.95rem", textTransform: "uppercase", letterSpacing: "0.08em" }}>{stylist.role}</p>
          <p style={{ color: "var(--soft-silver)", fontSize: "0.95rem", marginBottom: "20px", lineHeight: "1.6" }}>{stylist.bio}</p>
        </div>
        <div>
          <div style={{ borderTop: "1px solid rgba(184, 184, 184, 0.15)", paddingTop: "14px", display: "flex", alignItems: "center", justifyContent: "center", gap: "8px" }}>
            <span style={{ width: "8px", height: "8px", borderRadius: "50%", backgroundColor: "#2ecc71", display: "inline-block" }}></span>
            <span style={{ fontSize: "0.85rem", color: "var(--soft-silver)" }}>
              {hasOffDays ? `Available (Off: ${offDaysList.join(", ")})` : "Available All Days"}
            </span>
          </div>
        </div>
      </div>
    </div>
  )
}