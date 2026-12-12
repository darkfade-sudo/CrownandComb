export default function ServiceCard({ service, currency, selected, onToggle }) {
  const formatPrice = (p) => `${currency} ${Number(p).toLocaleString("en-KE", { maximumFractionDigits: 0 })}`
  const formatDuration = (mins) => {
    const h = Math.floor(mins / 60)
    const m = mins % 60
    if (h && m) return `${h} h ${m} min`
    if (h) return `${h} h`
    return `${m} min`
  }

  const cls = `card service ${selected ? "service-selected" : ""}`

  const photoMap = {
    "Classic cut": "/images/crown-comb/service_classic_cut.jpg",
    "Skin fade": "/images/crown-comb/gallery_mens_fade.jpg",
    "Beard trim and shape": "/images/crown-comb/service_classic_cut.jpg",
    "Kids cut": "/images/crown-comb/gallery_mens_fade.jpg",
    "Cut and beard combo": "/images/crown-comb/service_classic_cut.jpg",
    "Hot towel shave": "/images/crown-comb/gallery_salon_interior.jpg",
    "Wash and blow-dry": "/images/crown-comb/service_wash_and_blow_dry.jpg",
    "Silk press": "/images/crown-comb/gallery_womens_styling.jpg",
    "Colour": "/images/crown-comb/gallery_curly_hair.jpg",
    "Trim and style": "/images/crown-comb/gallery_womens_styling.jpg",
    "Cornrows": "/images/crown-comb/service_cornrows.jpg",
    "Box braids": "/images/crown-comb/gallery_braids.jpg",
    "Loc retwist": "/images/crown-comb/gallery_braids.jpg",
    "Twists": "/images/crown-comb/gallery_braids.jpg",
    "Deep conditioning": "/images/crown-comb/service_deep_conditioning.jpg",
    "Scalp treatment": "/images/crown-comb/service_deep_conditioning.jpg",
    "Hair and scalp spa": "/images/crown-comb/gallery_curly_hair.jpg"
  }

  const defaultPhoto = "/images/crown-comb/service_classic_cut.jpg"
  const slug = (s) => s.toLowerCase().replace(/[^a-z0-9]+/g, "_").replace(/^_|_$/g, "")
  const photoUrl = `/images/crown-comb/service_${slug(service.name)}.jpg`
  const fallbackPhoto = photoMap[service.name] || defaultPhoto

  return (
    <div className={cls} onClick={onToggle ? () => onToggle(service) : undefined} style={{ cursor: onToggle ? "pointer" : "default", overflow: "hidden", padding: 0 }}>
      <img
       src={photoUrl}
       alt={service.name}
       loading="lazy"
       onError={(e) => { e.currentTarget.onerror = null; e.currentTarget.src = fallbackPhoto }}
       style={{ width: "100%", height: "160px", objectFit: "cover"}}
      />
      <div style={{ padding: "16px" }}>
        <h3 style={{ marginBottom: "8px", fontSize: "1.2rem" }}>{service.name}</h3>
        <p className="muted" style={{ fontSize: "0.9rem", marginBottom: "15px" }}>{service.description}</p>
        <div className="row" style={{ justifyContent: "space-between", alignItems: "center" }}>
          <div style={{ color: "var(--gold)", fontWeight: "bold" }}>{formatPrice(service.price)}</div>
          <div className="muted" style={{ fontSize: "0.8rem" }}>{formatDuration(service.duration)}</div>
        </div>
      </div>
    </div>
  )
}
