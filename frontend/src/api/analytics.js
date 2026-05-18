import client from "./client";

export async function fetchBrands() {
  const { data } = await client.get("/analytics/brands");
  return data;
}

export async function fetchBrandSummary(brand, params = {}) {
  const { data } = await client.get(`/analytics/brands/${encodeURIComponent(brand)}/summary`, {
    params,
  });
  return data;
}

export async function fetchPhoneSummary(phoneId, params = {}) {
  const { data } = await client.get(`/analytics/phones/${phoneId}/summary`, {
    params,
  });
  return data;
}
