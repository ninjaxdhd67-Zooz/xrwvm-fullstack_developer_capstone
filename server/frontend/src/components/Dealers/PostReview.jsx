import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { api } from "../../api";

export default function PostReview({ username }) {
  const { id } = useParams();
  const navigate = useNavigate();
  const [dealer, setDealer] = useState(null);
  const [models, setModels] = useState([]);
  const [selected, setSelected] = useState("");
  const [error, setError] = useState("");
  const [pending, setPending] = useState(false);

  useEffect(() => {
    Promise.all([api("dealer/" + id), api("get_cars")]).then(([details, inventory]) => {
      setDealer(details.dealer[0]);
      setModels(inventory.CarModels);
    }).catch(err => setError(err.message));
  }, [id]);

  async function submit(event) {
    event.preventDefault();
    setPending(true);
    setError("");
    try {
      const fields = Object.fromEntries(new FormData(event.currentTarget));
      await api("add_review", { method: "POST", body: JSON.stringify({ ...fields, dealership: id }) });
      navigate("/dealer/" + id);
    } catch (err) {
      setError(err.message);
      setPending(false);
    }
  }

  return (
    <form className="form-panel" onSubmit={submit}>
      <h1 className="h3">Post Review</h1>
      {dealer && <p className="text-muted">{dealer.full_name}</p>}
      {error && <p className="alert alert-danger" role="alert">{error}</p>}
      {!username && <p><Link to="/login">Log in</Link> to post a review.</p>}
      <fieldset disabled={!username || !dealer || pending}>
        <label className="form-label w-100">Your review
          <textarea className="form-control" rows="5" name="review" maxLength="2000" required />
        </label>
        <label className="form-label w-100">Purchase date
          <input className="form-control" type="date" name="purchase_date" required />
        </label>
        <label className="form-label w-100">Car make and model
          <select className="form-select" name="model_id" value={selected}
                  onChange={event => setSelected(event.target.value)} required>
            <option value="">Choose a vehicle</option>
            {models.map(model => <option key={model.id} value={model.id}>
              {model.CarMake} {model.CarModel} ({model.CarYear})
            </option>)}
          </select>
        </label>
        <label className="form-label w-100">Car year
          <input className="form-control" value={models.find(model => String(model.id) === selected)?.CarYear || ""} readOnly />
        </label>
        <button className="btn btn-success mt-2" type="submit">Post Review</button>
      </fieldset>
    </form>
  );
}
