export default async function extractEmagData() {
  const productId = document.querySelector('[data-product-id]')?.getAttribute('data-product-id') || "Unknown";
  const name = document.querySelector("h1")?.innerText.trim() || "Unnamed Product";
  const specs = [...document.querySelectorAll(".product-page-description-text")]
    .map(el => el.innerText.trim())
    .join("; ");

  console.log("Extracted data: ", { productId, name, specs });

  const reviews = [...document.querySelectorAll(".product-review-item.js-review-item")].map((review, index) => {
    const user = review.querySelector(".product-review-author")?.innerText.trim() || "Anonymous";
    const date = review.querySelector(".small.text-muted")?.innerText.trim() || "No date";
    const text = review.querySelector(".js-review-body")?.innerText.trim() || "No review";

    const starDiv = review.querySelector(".star-rating-inner");
    let rating = "No rating";
    if (starDiv) {
      const width = starDiv.style.width;
      const percent = parseInt(width);
      rating = (percent / 20).toFixed(1);
    }

    const isVerified = review.innerHTML.includes("eMAG buyer review");
    const label = isVerified ? "Human" : "Computer";

    return {
      uniqueId: `${productId}_${index + 1}`,
      productId,
      name,
      specs,
      user,
      date,
      text,
      rating,
      site: "eMAG",
      label
    };
  });

  return reviews;
}
