const express = require("express");
const cors = require("cors");
const bodyParser = require("body-parser");
const fs = require("fs");
const { spawn } = require("child_process");
const { createObjectCsvWriter } = require("csv-writer");

const app = express();
const PORT = 3000;

app.use(cors());
app.use(bodyParser.json());

if (!fs.existsSync('./data')) {
  fs.mkdirSync('./data');
}

const csvPath = './data/reviews_data.csv';
const csvWriter = createObjectCsvWriter({
  path: csvPath,
  header: [
    { id: "uniqueId", title: "Unique ID" },
    { id: "productId", title: "Product ID" },
    { id: "name", title: "Product Name" },
    { id: "specs", title: "Specification" },
    { id: "user", title: "Reviewer" },
    { id: "date", title: "Review Date" },
    { id: "text", title: "Review Text" },
    { id: "rating", title: "Rating" },
    { id: "site", title: "Site" },
    { id: "label", title: "Label" },
    { id: "predictedLabel", title: "Predicted Label" },
    { id: "confidence", title: "Confidence" }
  ],
  append: fs.existsSync(csvPath)
});

// app.post("/api/upload", (req, res) => {
//   const reviewData = req.body;
//   if (!Array.isArray(reviewData) || reviewData.length === 0) {
//     return res.status(400).json({ message: "Invalid or empty review data" });
//   }
//
//   csvWriter.writeRecords(reviewData)
//     .then(() => {
//       res.json({ message: "Data saved successfully" });
//     })
//     .catch(err => {
//       res.status(500).json({ message: "Failed to write to CSV", error: err.toString() });
//     });
// });

app.post('/api/classify', (req, res) => {
  const reviewData = req.body;

  if (!Array.isArray(reviewData) || reviewData.length === 0) {
    return res.status(400).json({ message: "Invalid or empty review data" });
  }

  console.log("Received review data:", reviewData);

  const inputJSON = JSON.stringify(reviewData);
  console.log("Sending to Python:\n", inputJSON);

  const pyProcess = spawn("C:\\Users\\aivla\\AppData\\Local\\Programs\\Python\\Python39\\python.exe", ["classify.py"]);

  let resultData = '';
  let errorData = '';

  pyProcess.stdout.on("data", data => {
    resultData += data.toString();
  });

  pyProcess.stderr.on("data", err => {
    errorData += err.toString();
  });

  pyProcess.on("close", code => {
    if (code !== 0) {
      return res.status(500).json({ message: "Classification failed", error: errorData });
    }

    try {
      const classified = JSON.parse(resultData);

      csvWriter.writeRecords(classified)
        .then(() => {
          return res.json({ message: "Data classified successfully", classified });
        })
        .catch(err => {
          res.status(500).json({ message: "Failed to write to CSV", error: err.toString() });
        });


    } catch (e) {
      return res.status(500).json({
        message: "Failed to parse classification output",
        error: e.toString()
      });
    }
  });

  pyProcess.stdin.write(inputJSON);
  pyProcess.stdin.end();
});

app.listen(PORT, () => {
  console.log(`Server running at http://localhost:${PORT}`);
});

// module.exports = app;
