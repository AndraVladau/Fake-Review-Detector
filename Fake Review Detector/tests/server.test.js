const request = require("supertest");
const express = require("express");
const fs = require("fs-extra");
const path = require("path");
const { spawn } = require("child_process");
jest.mock("child_process");

const app = require("../server");

const sampleData = [
  { text: "This is a great product!" },
  { text: "Terrible experience, would not recommend." }
];

const sampleOutput = JSON.stringify([
  {
    uniqueId: "1",
    productId: "A1",
    name: "Product A",
    specs: "Specs A",
    user: "user1",
    date: "2023-01-01",
    text: "This is a great product!",
    rating: 5,
    site: "etsy",
    label: "Human",
    predictedLabel: "Human",
    confidence: 98
  },
  {
    uniqueId: "2",
    productId: "A2",
    name: "Product B",
    specs: "Specs B",
    user: "user2",
    date: "2023-01-02",
    text: "Terrible experience, would not recommend.",
    rating: 1,
    site: "etsy",
    label: "Bot",
    predictedLabel: "Bot",
    confidence: 85
  }
]);

describe("POST /api/classify", () => {
  it("should return 400 on empty input", async () => {
    const res = await request(app)
      .post("/api/classify")
      .send([]);

    expect(res.status).toBe(400);
    expect(res.body.message).toMatch(/Invalid or empty/);
  });

  it("should return classified reviews from mock Python script", async () => {
    const mockStdout = { on: jest.fn((event, cb) => event === "data" && cb(sampleOutput)) };
    const mockProcess = {
      stdout: mockStdout,
      stderr: { on: jest.fn() },
      stdin: { write: jest.fn(), end: jest.fn() },
      on: jest.fn((event, cb) => event === "close" && cb(0))
    };

    spawn.mockReturnValue(mockProcess);

    const res = await request(app)
      .post("/api/classify")
      .send(sampleData);

    expect(res.status).toBe(200);
    expect(res.body.classified.length).toBe(2);
    expect(res.body.classified[0].label).toBe("Human");
  });

  it("should return 500 on invalid JSON from Python", async () => {
    const mockStdout = { on: jest.fn((event, cb) => event === "data" && cb("INVALID JSON")) };
    const mockProcess = {
      stdout: mockStdout,
      stderr: { on: jest.fn() },
      stdin: { write: jest.fn(), end: jest.fn() },
      on: jest.fn((event, cb) => event === "close" && cb(0))
    };

    spawn.mockReturnValue(mockProcess);

    const res = await request(app)
      .post("/api/classify")
      .send(sampleData);

    expect(res.status).toBe(500);
    expect(res.body.message).toMatch(/Failed to parse/);
  });

  it("should return 500 when Python exits with error code", async () => {
    const mockStdout = { on: jest.fn() };
    const mockStderr = { on: jest.fn((event, cb) => event === "data" && cb("error message")) };
    const mockProcess = {
      stdout: mockStdout,
      stderr: mockStderr,
      stdin: { write: jest.fn(), end: jest.fn() },
      on: jest.fn((event, cb) => event === "close" && cb(1))
    };

    spawn.mockReturnValue(mockProcess);

    const res = await request(app)
      .post("/api/classify")
      .send(sampleData);

    expect(res.status).toBe(500);
    expect(res.body.message).toMatch(/Classification failed/);
  });
});