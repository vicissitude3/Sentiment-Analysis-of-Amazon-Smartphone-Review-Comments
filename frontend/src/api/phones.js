import client from "./client";

export async function fetchPhoneFilters() {
  const { data } = await client.get("/phones/filters");
  return data;
}

export async function fetchPhones(params) {
  const { data } = await client.get("/phones", { params });
  return data;
}

export async function fetchPhoneDetail(phoneId) {
  const { data } = await client.get(`/phones/${phoneId}`);
  return data;
}

export async function fetchPhoneComments(phoneId, params = {}) {
  const { data } = await client.get(`/phones/${phoneId}/comments`, { params });
  return data;
}
