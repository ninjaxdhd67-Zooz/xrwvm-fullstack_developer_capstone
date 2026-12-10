import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { api } from "../../api";

export default function Dealers({ username }) {
  const { state = "" } = useParams();
  const navigate = useNavigate();
  const [states, setStates] = useState([]);
  const [dealers, setDealers] = useState(null);
  const [error, setError] = useState("");
  useEffect(() => {
    let active = true;
    setDealers(null);
    setError("");
    const catalog = api("get_dealers");
    const results = state ? api("get_dealers/" + encodeURIComponent(state)) : catalog;
    Promise.all([catalog, results]).then(([all, filtered]) => {
      if (active) {
        setStates([...new Set(all.dealers.map(dealer => dealer.state))].sort());
        setDealers(filtered.dealers);
      }
    }).catch(err => { if (active) setError(err.message); });
    return () => { active = false; };
  }, [state]);
  return (
    <>
      <section className="hero mb-4">
        <h1 className="h2 mb-0">Find a dealership</h1>
        <p>Browse our U.S. locations and read customer reviews.</p>
      </section>
      <label className="form-label mb-3">Filter by state
        <select className="form-select" value={state} onChange={event => navigate(
          event.target.value ? "/dealers/" + encodeURIComponent(event.target.value) : "/"
        )}>
          <option value="">All states</option>
          {states.map(item => <option key={item}>{item}</option>)}
        </select>
      </label>
      {error ? <p className="alert alert-danger" role="alert">{error}</p> :
        dealers === null ? <p role="status">Loading dealerships…</p> :
        dealers.length === 0 ? <p>No dealerships found.</p> :
        <div className="table-responsive">
          <table className="table table-striped bg-white">
            <thead><tr><th>ID</th><th>Dealer Name</th><th>City</th><th>Address</th><th>ZIP</th><th>State</th>
              {username && <th>Review Dealer</th>}</tr></thead>
            <tbody>{dealers.map(dealer => <tr key={dealer.id}>
              <td>{dealer.id}</td><td><Link to={"/dealer/" + dealer.id}>{dealer.full_name}</Link></td>
              <td>{dealer.city}</td><td>{dealer.address}</td><td>{dealer.zip}</td><td>{dealer.state}</td>
              {username && <td><Link to={"/postreview/" + dealer.id}>Review Dealer</Link></td>}
            </tr>)}</tbody>
          </table>
        </div>}
    </>
  );
}
