import { useEffect, useMemo, useRef, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { getPackages, imageUrl } from "../api";
import { cityPath, formatDays, formatPrice } from "../format";

// One entry per city. Packages arrive cheapest first, so the first one seen
// gives the city its "starts from" price and picture.
function groupByCity(packages) {
  const cities = new Map();
  for (const item of packages) {
    const city = cities.get(item.city_name);
    if (city) city.count += 1;
    else cities.set(item.city_name, { name: item.city_name, cheapest: item, count: 1 });
  }
  return [...cities.values()].sort((a, b) => b.count - a.count || a.name.localeCompare(b.name));
}

export default function Home() {
  const [packages, setPackages] = useState(null);
  const [error, setError] = useState("");
  const [search, setSearch] = useState("");
  const row = useRef(null);
  const navigate = useNavigate();

  useEffect(() => {
    getPackages().then((data) => setPackages(data.packages), (e) => setError(e.message));
  }, []);

  const cities = useMemo(() => groupByCity(packages ?? []), [packages]);

  function submitSearch(event) {
    event.preventDefault();
    if (search.trim()) navigate(cityPath(search.trim()));
  }

  const scroll = (direction) =>
    row.current.scrollBy({ left: direction * row.current.clientWidth * 0.8, behavior: "smooth" });

  if (error) return <p className="notice" role="alert">{error}</p>;
  if (!packages) return <p className="notice">Loading packages…</p>;

  return (
    <>
      {cities.length > 0 && (
        <section className="city-tiles" aria-label="Cities">
          {cities.slice(0, 4).map(({ name, cheapest }) => (
            <Link key={name} to={cityPath(name)} className="city-tile">
              <img src={imageUrl(cheapest.package_image)} alt="" />
              <span>
                <b>{name}</b>
                <small>Starts from</small>
                <strong>{formatPrice(cheapest.package_price)}</strong>
              </span>
            </Link>
          ))}
        </section>
      )}

      <section className="hero">
        <h1>Pick a city, find your multi-day trip</h1>
        <form className="search" role="search" onSubmit={submitSearch}>
          <input
            list="city-names"
            aria-label="City name"
            placeholder="Search a city, like Singapore"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
          <datalist id="city-names">
            {cities.map(({ name }) => <option key={name} value={name} />)}
          </datalist>
          <button className="button">Search</button>
        </form>
      </section>

      {cities.length === 0 ? (
        <p className="notice">No packages yet. <Link to="/add-package">Add the first one</Link></p>
      ) : (
        <section>
          <h2 className="section-title">Trending destinations</h2>
          <div className="pill-row">
            <div className="pills">
              {cities.map(({ name }) => (
                <Link key={name} to={cityPath(name)} className="pill">{name}</Link>
              ))}
            </div>
            <div className="arrows">
              <button onClick={() => scroll(-1)} aria-label="Show previous">‹</button>
              <button onClick={() => scroll(1)} aria-label="Show more">›</button>
            </div>
          </div>
          <div className="carousel" ref={row}>
            {cities.map(({ name, cheapest, count }) => (
              <Link key={name} to={cityPath(name)} className="poster">
                <img src={imageUrl(cheapest.package_image)} alt="" />
                <span className="poster-top">
                  <small>{name} · {formatDays(cheapest.package_total_days)}</small>
                  <b>{cheapest.package_name}</b>
                </span>
                <span className="poster-bottom">
                  <small>{count} {count === 1 ? "package" : "packages"}</small>
                  <span><small>Starts from</small><b>{formatPrice(cheapest.package_price)}</b></span>
                </span>
              </Link>
            ))}
          </div>
        </section>
      )}
    </>
  );
}
