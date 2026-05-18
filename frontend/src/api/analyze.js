import client from "./client";

export async function analyzeText(payload) {
  const { data } = await client.post("/analyze", payload);
  return data;
}
