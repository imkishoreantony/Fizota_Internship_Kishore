import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { deletePackage, getPackages } from "../api";
import PackageCard from "../components/PackageCard";

export default function CityPackages() {
  const { cityName } = useParams();
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    let current = true; // ignore a slow reply for a city the user has already left
    setResult(null);
    setError("");
    getPackages(cityName).then(
      (data) => current && setResult(data),
      (e) => current && setError(e.message),
    );
    return () => { current = false; };
  }, [cityName]);

  async function handleDelete(item) {
    if (!window.confirm(`Delete "${item.package_name}"? This cannot be undone.`)) return;
    setError("");
    try {
      await deletePackage(item.id);
      setResult((old) => {
        const packages = old.packages.filter((p) => p.id !== item.id);
        return { ...old, packages, total: packages.length };
      });
    } catch (e) {
      setError(e.message);
    }
  }

  return (
    <>
      <Link to="/" className="back">← All cities</Link>
      <h1 className="page-title">{result?.city_name ?? cityName} packages</h1>
      {error && <p className="notice" role="alert">{error}</p>}
      {!result && !error && <p className="notice">Loading packages…</p>}
      {result && (
        <>
          <p className="muted">{result.total} {result.total === 1 ? "package" : "packages"}</p>
          {result.total === 0 && (
            <p className="notice">
              No packages for this city yet. <Link to="/add-package">Add one</Link>
            </p>
          )}
          <div className="grid">
            {result.packages.map((item) => (
              <PackageCard key={item.id} item={item} onDelete={handleDelete} />
            ))}
          </div>
        </>
      )}
    </>
  );
}
