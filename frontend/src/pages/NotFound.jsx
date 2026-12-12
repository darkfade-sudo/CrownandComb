import { Link } from "react-router-dom"

export default function NotFound() {
  return (
    <div className="container fade" style={{ textAlign: "center", padding: "60px 0" }}>
      <h1>Page Not Found</h1>
      <p className="muted" style={{ margin: "20px 0" }}>The page you are looking for does not exist.</p>
      <Link to="/" className="btn btn-primary">Go Home</Link>
    </div>
  )
}
