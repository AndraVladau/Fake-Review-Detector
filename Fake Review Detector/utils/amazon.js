export default async function extractAmazonData() {
  const productId = document.querySelector('#ASIN')?.value || "Unknown";
  const name = document.querySelector('#productTitle')?.innerText.trim() || "Unnamed Product";
  const specs = [...document.querySelectorAll('#productDetails_techSpec_section_1 td')]
    .map(td => td.innerText.trim())
    .join('; ');

  console.log("🔎 Extracted Amazon data: ", { productId, name, specs });

  const reviews = [...document.querySelectorAll('.review')].map((review, index) => {
    const user = review.querySelector('.a-profile-name')?.innerText.trim() || "Anonymous";
    const date = review.querySelector('.review-date')?.innerText.trim() || "No date";
    const text = review.querySelector('.review-text-content span')?.innerText.trim() || "No review";

    let rating = "No rating";
    const ratingText = review.querySelector('.review-rating')?.innerText;
    if (ratingText) {
      const match = ratingText.match(/([0-5]\.?[0-9]?) out of 5/);
      rating = match ? match[1] : rating;
    }

    const isVerified = review.innerText.toLowerCase().includes("verified purchase");
    const label = isVerified ? "Human" : "Computer";
    const site = "Amazon";

    return {
      uniqueId: `${productId}_${index + 1}`,
      productId,
      name,
      specs,
      user,
      date,
      text,
      rating,
      site,
      label
    };
  });

  return reviews;
}
