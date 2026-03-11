export default async function extractAltexData() {
  const sleep = (ms) => new Promise(res => setTimeout(res, ms));

  const reviewsTab = document.querySelector('a[href="#reviews"]');
  if (reviewsTab) {
    reviewsTab.click();
    await sleep(3000);
  }

  for (let i = 0; i < 5; i++) {
    window.scrollTo(0, document.body.scrollHeight);
    await sleep(1000);
  }

  const productId = location.pathname.split("/").pop() || "Unknown";
  const name = document.querySelector("h1")?.innerText.trim() || "Unnamed Product";
  const specs = [...document.querySelectorAll(".additional")]
    .map(el => el.innerText.trim().replace(/\s+/g, ' '))
    .filter(Boolean)
    .join("; ") || "No specs found";

  const reviewCards = [...document.querySelectorAll("div[class*='ReviewCard']")];

  if (reviewCards.length === 0) {
    console.warn("No reviews found.");
    return [];
  }

  const reviews = reviewCards.map((card, index) => {
    const user = card.querySelector("[class*='username']")?.innerText.trim() || "Anonymous";
    const date = card.querySelector("[class*='date']")?.innerText.trim() || "No date";
    const text = card.querySelector("[class*='comment']")?.innerText.trim().replace(/\s+/g, ' ') || "No review";
    const rating = card.querySelectorAll("svg[fill='currentColor']").length.toString() || "0";

    const isVerified = card.innerText.includes("Achiziție verificată");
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
      site: "altex",
      label
    };
  });

  console.log(`Extracted ${reviews.length} reviews`, reviews);
  return reviews;
}
