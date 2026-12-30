const rupees = new Intl.NumberFormat("en-IN", {
  style: "currency",
  currency: "INR",
  maximumFractionDigits: 0,
});

export const formatPrice = (price) => rupees.format(price);

const plural = (count, word) => `${count} ${word}${count === 1 ? "" : "s"}`;

export const formatDays = (days) =>
  days > 1 ? `${plural(days, "Day")}, ${plural(days - 1, "Night")}` : "1 Day";

export const cityPath = (city) => `/packages/${encodeURIComponent(city)}`;
