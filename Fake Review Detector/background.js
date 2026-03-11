chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
  if (message.type === "REVIEW_DATA") {

    if (!Array.isArray(message.data) || message.data.length === 0) {
      sendResponse({ status: "No data" });
      return true;
    }

    // fetch("http://localhost:3000/api/classify", {
    //   method: "POST",
    //   headers: { "Content-Type": "application/json" },
    //   body: JSON.stringify(message.data)
    // })
    // .then(res => {
    //   if (!res.ok) throw new Error(`Upload error: ${res.status}`);
    //   return res.json();
    // })
    // .then(uploadResponse => {
    //   sendResponse({ status: "OK", reviewData: uploadResponse.reviewData });
    // })
    // .catch(err => {
    //   sendResponse({ status: "Failed", error: err.toString() });
    // });

    fetch("http://localhost:3000/api/classify", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(message.data)
    })
    .then(res => {
      if (!res.ok) throw new Error(`Upload error: ${res.status}`);
      return res.json();
    })
    .then(uploadResponse => {
      sendResponse({ status: "OK", classifiedReviews: uploadResponse.classified });
    })
    .catch(err => {
      sendResponse({ status: "Failed", error: err.toString() });
    });

    return true;
  }
});
