import { useEffect, useState } from "react";
import "./App.css";

function App() {
  // Holds CVE data returned from the API
  const [cves, setCves] = useState([]);

  const [severity, setSeverity] = useState("ALL");

  // Tracks loading state while fetching data
  const [loading, setLoading] = useState(true);

  // Holds any error message from the API
  const [error, setError] = useState(null);


  const [expandedCveId, setExpandedCveId] = useState(null);

  const [page, setPage] = useState(0);
const limit = 25;


  // Fetch CVE data when the component first loads

  
  const handleRowClick = (cveId) => {
  setExpandedCveId((prev) =>
    prev === cveId ? null : cveId
  );
};

  const fetchCVEs = async () => {
  setLoading(true);
  setError(null);

  try {
  let url = `http://127.0.0.1:8000/cves?limit=${limit}&offset=${page * limit}`;

if (severity !== "ALL") {
  url += `&severity=${severity}`;
}

    const response = await fetch(url);

    if (!response.ok) {
      throw new Error("Failed to fetch CVEs");
    }

    const data = await response.json();
    setCves(data);
  } catch (err) {
    setError(err.message);
  } finally {
    setLoading(false);
  }
};

useEffect(() => {


  fetchCVEs();
}, [severity,page]); // 👈 IMPORTANT: re-run when severity changes


  // Loading UI
  if (loading) {
    return <h2 style={{ textAlign: "center" }}>Loading CVEs…</h2>;
  }

  // Error UI
  if (error) {
    return (
      <h2 style={{ textAlign: "center", color: "red" }}>
        Error: {error}
      </h2>
    );
  }

return (
  <div className="container">
    <h1 className="title">Threat Intelligence Platform</h1>

    <div className="controls">
  <label>
    Severity:&nbsp;
    <select
      value={severity}
      onChange={
        
        (e) =>{
  setSeverity(e.target.value);
  setPage(0);
}


      }


      
    >
      <option value="ALL">All</option>
      <option value="LOW">Low</option>
      <option value="MEDIUM">Medium</option>
      <option value="HIGH">High</option>
    </select>
  </label>

    <button
    className="refresh-btn"
    onClick={fetchCVEs}
    disabled={loading}
  >
    {loading ? "Refreshing..." : "Refresh CVEs"}
  </button>

  
</div>


    <div className="table-container">
      <table className="cve-table">
        <thead>
          <tr>
            <th>CVE ID</th>
            <th>Severity</th>
            <th>CVSS Score</th>
            <th>Published Date</th>
          </tr>


        </thead>

        <tbody>
  {cves.map((cve) => (
    <>
      {/* Clickable CVE row */}
      <tr
        key={cve.cve_id}
        onClick={() => handleRowClick(cve.cve_id)}
        className="cve-row"
      >
        <td>{cve.cve_id}</td>

        <td className={`severity ${cve.severity?.toLowerCase()}`}>
          {cve.severity ?? "N/A"}
        </td>

        <td>{cve.cvss_score ?? "N/A"}</td>

        <td>
          {cve.published_date
            ? new Date(cve.published_date).toLocaleDateString()
            : "N/A"}
        </td>
      </tr>

      {/* Expandable description row */}
      {expandedCveId === cve.cve_id && (
        <tr className="cve-description-row">
          <td colSpan="4">
            <strong>Description:</strong>
            <p>{cve.description ?? "No description available."}</p>
          </td>
        </tr>
      )}
    </>
  ))}
</tbody>

      </table>


      <div className="pagination">
  <button
    onClick={() => setPage((p) => Math.max(p - 1, 0))}
    disabled={page === 0 || loading}
  >
    ◀ Previous
  </button>

  <span>Page {page + 1}</span>

  <button
    onClick={() => setPage((p) => p + 1)}
    disabled={loading || cves.length < limit}
  >
    Next ▶
  </button>
</div>

    </div>
  </div>
);
}

export default App;
