export default async function extractEbayData() {
  const productId =
    document.querySelector('[itemprop="sku"]')?.content ||
    document.querySelector('#descItemNumber')?.textContent?.trim() ||
    location.pathname.split('/').pop();

  const name =
    document.querySelector('#itemTitle')?.textContent?.replace(/^Details about\s*/, '')?.trim() ||
    document.querySelector('[itemprop="name"]')?.textContent?.trim() ||
    document.title?.trim() ||
    'Unnamed Product';

  const specsContainers = [
    ...document.querySelectorAll('#viTabs_0_is .itemAttr td'),
    ...document.querySelectorAll('.itemAttr td'),
    ...document.querySelectorAll('[data-testid="item-details"] li'),
  ];
  const specs = specsContainers
    .map(el => el.innerText?.trim())
    .filter(Boolean)
    .join('; ') || 'No specs found';

  console.log("🔍 Extracted product info:", { productId, name, specs });

  const reviewNodes = [...document.querySelectorAll('li.x-review-section')];

  const reviews = reviewNodes.map((review, index) => {
    const user = review.querySelector('.x-review-section__author a')?.textContent.trim() || 'Anonymous';
    const date = review.querySelector('.x-review-section__date')?.textContent.trim() || 'No date';

    const text = review.querySelector('.x-review-section__content span[data-testid="text"]')?.textContent.trim()
      .replace(/\s+/g, ' ') || 'No review';

    const dataStars = review.querySelector('.star-rating')?.getAttribute('data-stars') || '0-0';
    const rating = dataStars.split('-')[0] || 'No rating';

    const isVerified = review.innerText.toLowerCase().includes('verified purchase');
    const label = isVerified ? 'Human' : 'Computer';

    return {
      uniqueId: `${productId}_${index + 1}`,
      productId,
      name,
      specs,
      user,
      date,
      text,
      rating,
      site: 'eBay',
      label,
    };
  });

  console.log(`Extracted ${reviews.length} reviews`, reviews);
  return reviews;
}
