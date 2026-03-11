(async () => {
  try {
    let extractDataFn = null;
    let reviewElementSelector = null;

    // if (location.hostname.includes("emag.")) {
    //   const module = await import(chrome.runtime.getURL("utils/emag.js"));

    //   extractDataFn = module.default;
    //   reviewElementSelector = ".js-review-body"; 

    // } else if (location.hostname.includes("amazon.")) {
    //   const module = await import(chrome.runtime.getURL("utils/amazon.js"));

    //   extractDataFn = module.default;
    //   reviewElementSelector = "[data-hook='review']";

    // } else if (location.hostname.includes("altex.")) {
    //   const module = await import(chrome.runtime.getURL("utils/altex.js"));

    //   extractDataFn = module.default;
    //   reviewElementSelector = ".review-text"; 

    // } else if (location.hostname.includes("ebay.")) {
    //   const module = await import(chrome.runtime.getURL("utils/ebay.js"));

    //   extractDataFn = module.default;
    //   reviewElementSelector = ".ebay-review-section";

    // } else if (location.hostname.includes("etsy.")) {
    //   const module = await import(chrome.runtime.getURL("utils/etsy.js"));

    //   extractDataFn = module.default;
    //   reviewElementSelector = ".etsy-review-content";
    // }

    if (location.hostname.includes("etsy.")) {
      const module = await import(chrome.runtime.getURL("utils/etsy.js"));
      extractDataFn = module.default;
      reviewElementSelector = "div.review-card[data-review-region]"; 
    } else {
      return;
    }

    if (!extractDataFn || !reviewElementSelector) {
      return;
    }

    const reviews = await extractDataFn();

    chrome.runtime.sendMessage(
      {
        type: "REVIEW_DATA",
        data: reviews.map(r => ({ text: r.text }))
      },
      (response) => {
        if (chrome.runtime.lastError) {
          return;
        }

        if (response.status === "OK" && Array.isArray(response.classifiedReviews)) {
          const classifiedReviews = response.classifiedReviews;

          const reviewElements = document.querySelectorAll(reviewElementSelector);

          reviewElements.forEach((el, index) => {
            el.setAttribute("data-review-index", index);
          });

          classifiedReviews.forEach((result, index) => {
            const reviewEl = document.querySelector(`[data-review-index='${index}']`);
            if (!reviewEl) {
              return;
            }

            const label = document.createElement("span");
            const labelText = result.label || result.predictedLabel || "Unknown";
            const confidenceText = result.confidence;
            label.textContent = ` ${labelText} -  confidence: ${confidenceText}%`;
            label.style.color = labelText === "Human" ? "green" : "red";
            label.style.fontWeight = "bold";
            label.style.marginLeft = "8px";

            const textParagraph = reviewEl.querySelector('p[class*="wt-text-truncate"]');
            if (textParagraph) {
              textParagraph.appendChild(label);
            } else {
              reviewEl.appendChild(label);
            }
          });

        } else {
          console.error("Classification failed:", response.error || "Unknown error");
        }
      }
    );

  } catch (err) {
    console.error("Error in content script:", err);
  }
})();
