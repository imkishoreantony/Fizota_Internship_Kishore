import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { createPackage, getPackages, imageUrl, updatePackage } from "../api";
import Field from "../components/Field";
import { cityPath } from "../format";

const CATEGORIES = ["Family", "Couple", "Friends", "Solo"];

// Used for both "Add package" and "Edit package" (when the URL has a packageId).
export default function PackageForm() {
  const { cityName, packageId } = useParams();
  const navigate = useNavigate();
  const [item, setItem] = useState(packageId ? null : {});
  const [error, setError] = useState(null);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    if (!packageId) return;
    getPackages(cityName).then((data) => {
      const found = data.packages.find((p) => p.id === packageId);
      if (found) setItem(found);
      else setError(new Error("Package not found."));
    }, setError);
  }, [cityName, packageId]);

  async function submit(event) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    // The API takes one package_image: a new file, a link, or the current image.
    const file = form.get("image_file");
    const link = form.get("image_link").trim();
    form.delete("image_file");
    form.delete("image_link");
    form.set("package_image", file.size ? file : link || item.package_image || "");

    setBusy(true);
    setError(null);
    try {
      const { package: saved } = packageId
        ? await updatePackage(packageId, form)
        : await createPackage(form);
      navigate(cityPath(saved.city_name));
    } catch (e) {
      setError(e);
      setBusy(false);
    }
  }

  if (!item) {
    return <p className="notice" role={error ? "alert" : undefined}>{error?.message ?? "Loading package…"}</p>;
  }

  const fields = error?.fields ?? {};
  return (
    <form className="panel wide-panel" onSubmit={submit} noValidate>
      <h1>{packageId ? "Edit package" : "Add package"}</h1>
      {error && <p className="form-error" role="alert">{error.message}</p>}
      <Field label="Package name" name="package_name" defaultValue={item.package_name} error={fields.package_name} />
      <div className="field-pair">
        <Field label="City name" name="city_name" defaultValue={item.city_name} error={fields.city_name} />
        <Field label="Category" name="package_category" defaultValue={item.package_category ?? "Family"} error={fields.package_category}>
          {CATEGORIES.map((name) => <option key={name}>{name}</option>)}
        </Field>
        <Field label="Price (₹)" name="package_price" type="number" min="1" step="any" defaultValue={item.package_price} error={fields.package_price} />
        <Field label="Total days" name="package_total_days" type="number" min="1" max="60" defaultValue={item.package_total_days} error={fields.package_total_days} />
      </div>
      {item.package_image && <img className="preview" src={imageUrl(item.package_image)} alt="Current package" />}
      <Field label={`${packageId ? "Replace image" : "Image"} (PNG, JPG or WebP, under 5 MB)`} name="image_file" type="file" accept="image/png,image/jpeg,image/webp" error={fields.package_image} />
      <Field label="Or an image link" name="image_link" type="url" placeholder="https://" />
      <button className="button wide" disabled={busy}>
        {busy ? "Saving…" : packageId ? "Save changes" : "Add package"}
      </button>
    </form>
  );
}
