export default async function extractEtsyData() {
  const sleep = ms => new Promise(res => setTimeout(res, ms));

  async function scrollAndWait() {
    for (let i = 0; i < 5; i++) {
      window.scrollBy(0, 1000);
      await sleep(1000);
    }
  }

  await scrollAndWait();

  const productId = window.location.pathname.split("/listing/")[1]?.split("/")[0] || "unknown";
  const name = document.querySelector('h1[data-buy-box-listing-title]')?.innerText.trim() || "Unnamed Product";
  const specs = Array.from(document.querySelectorAll('[data-id="specs"] li'))
    .map(el => el.innerText.trim())
    .join("; ");

  const reviewBlocks = Array.from(document.querySelectorAll("div.review-card[data-review-region]"));

  const reviews = reviewBlocks.map((block, i) => {
    const rating = block.querySelector('input[name="rating"]')?.value || "No rating";
    const user = block.querySelector('.wt-text-link-no-underline')?.innerText.trim() || "Anonymous";

    const dateText = block.querySelector('p.wt-text-body-small')?.innerText.trim() || "";
    const dateMatch = dateText.match(/\d{1,2} \w+,? \d{4}/) || dateText.match(/\d{1,2} \w+ \d{4}/);
    const date = dateMatch ? dateMatch[0] : "No date";

    const text = block.querySelector('p.wt-text-truncate--multi-line')?.innerText.trim() || "No review";

    return {
      uniqueId: `${productId}_${i + 1}`,
      productId,
      name,
      specs,
      user,
      date,
      text,
      rating,
      site: "Etsy",
      label: text.length > 10 ? "Human" : "Computer"
    };
  });

  console.log(`Extracted ${reviews.length} reviews`);
  return reviews;
}
