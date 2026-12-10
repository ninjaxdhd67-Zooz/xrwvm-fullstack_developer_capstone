import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { api } from "../../api";
import positiveIcon from "../assets/positive.png";
import neutralIcon from "../assets/neutral.png";
import negativeIcon from "../assets/negative.png";

const sentimentIcons = {
  positive: positiveIcon,
  neutral: neutralIcon,
  negative: negativeIcon,
};

export default function Dealer({ username }) {
  const { id } = useParams();
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  useEffect(() => {
    let active = true;
    setResult(null);
    setError("");
    Promise.all([api("dealer/" + id), api("reviews/dealer/" + id)]).then(
      ([detail, reviewData]) => { if (active) setResult({ dealer: detail.dealer[0], reviews: reviewData.reviews }); }
    ).catch(err => { if (active) setError(err.message); });
    return () => { active = false; };
  }, [id]);
  if (error) return <p className="alert alert-danger" role="alert">{error}</p>;
  if (!result) return <p role="status">Loading dealer details…</p>;
  const { dealer, reviews } = result;
  return (
    <>
      <section className="hero mb-4">
        <h1 className="h2">{dealer.full_name}</h1>
        <p>{dealer.address}, {dealer.city}, {dealer.state} {dealer.zip}</p>
        {username && <Link className="btn btn-light mt-3" to={"/postreview/" + id}>Post Review</Link>}
      </section>
      <h2 className="h4 mb-3">Customer reviews</h2>
      {!reviews.length && <p>No reviews yet.</p>}
      {reviews.map(review => <article className="review-card mb-3" key={review.id}>
        <h3 className="h6">{review.name}</h3>
        <p className="mb-2">{review.review}</p>
        <div className="d-flex align-items-center gap-2">
          {sentimentIcons[review.sentiment] && (
            <img src={sentimentIcons[review.sentiment]} alt={review.sentiment + " sentiment"}
                 width="28" height="28" />
          )}
          <small>{review.car_make} {review.car_model} {review.car_year} · {review.sentiment}</small>
        </div>
      </article>)}
    </>
  );
}
