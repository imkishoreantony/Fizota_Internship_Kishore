import { Link } from "react-router-dom";
import { imageUrl } from "../api";
import { useAuth } from "../auth";
import { cityPath, formatDays, formatPrice } from "../format";

export default function PackageCard({ item, onDelete }) {
  const { user } = useAuth();
  const isOwner = user?.id === item.created_by.id;

  return (
    <article className="card">
      <div className="card-image">
        <img src={imageUrl(item.package_image)} alt="" loading="lazy" />
        <span className="badge">{formatDays(item.package_total_days)}</span>
      </div>
      <div className="card-body">
        <p className="category">{item.package_category}</p>
        <h2>{item.package_name}</h2>
        <p className="muted">Created by {item.created_by.name}</p>
        <p className="price"><small>Starts from</small>{formatPrice(item.package_price)}</p>
        {isOwner && (
          <div className="card-actions">
            <Link
              className="button outline"
              to={`${cityPath(item.city_name)}/${item.id}/edit`}
              aria-label={`Edit ${item.package_name}`}
            >
              Edit
            </Link>
            <button
              className="button danger"
              onClick={() => onDelete(item)}
              aria-label={`Delete ${item.package_name}`}
            >
              Delete
            </button>
          </div>
        )}
      </div>
    </article>
  );
}
