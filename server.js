const express = require("express");
const cors = require("cors");
require("dotenv").config();

const app = express();
const PORT = process.env.PORT || 5000;

// Middleware
app.use(cors());
app.use(express.json());

// Home / Health Check
app.get("/", (req, res) => {
  res.json({
    success: true,
    message: "VerifAI Backend is running 🚀",
  });
});

// Fake News Detection API
app.post("/api/news", (req, res) => {
  const { text } = req.body;

  if (!text || text.trim() === "") {
    return res.status(400).json({
      success: false,
      message: "Please provide news text.",
    });
  }

  // Temporary demo analysis
  const wordCount = text.trim().split(/\s+/).length;

  let trustScore = 75;
  let status = "Needs Verification";

  if (wordCount > 50) {
    trustScore = 82;
    status = "Likely Reliable";
  }

  res.json({
    success: true,
    tool: "Fake News Detector",
    result: {
      status,
      trustScore,
      analyzedWords: wordCount,
      message:
        "This is a preliminary AI-assisted analysis. Verify important information with trusted sources.",
    },
  });
});

// Phishing URL Detection API
app.post("/api/url", (req, res) => {
  const { url } = req.body;

  if (!url || url.trim() === "") {
    return res.status(400).json({
      success: false,
      message: "Please provide a URL.",
    });
  }

  // Temporary demo analysis
  const suspiciousWords = [
    "login",
    "verify",
    "account",
    "secure",
    "update",
    "free",
  ];

  const lowerUrl = url.toLowerCase();

  const detectedWords = suspiciousWords.filter((word) =>
    lowerUrl.includes(word)
  );

  const isSuspicious = detectedWords.length >= 2;

  res.json({
    success: true,
    tool: "Phishing URL Detector",
    result: {
      status: isSuspicious ? "Suspicious" : "Appears Safe",
      trustScore: isSuspicious ? 35 : 90,
      detectedIndicators: detectedWords,
      message: isSuspicious
        ? "This URL contains suspicious patterns and should be verified carefully."
        : "No obvious suspicious patterns were detected in this preliminary check.",
    },
  });
});

// Server Start
app.listen(PORT, () => {
  console.log(`🚀 VerifAI Backend running on http://localhost:${PORT}`);
});