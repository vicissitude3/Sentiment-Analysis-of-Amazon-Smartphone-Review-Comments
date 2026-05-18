<script setup>
import { onMounted, reactive, ref } from "vue";

import { fetchPhoneComments, fetchPhoneDetail, fetchPhoneFilters, fetchPhones } from "../api/phones";
import AppShell from "../components/AppShell.vue";
import SentimentPill from "../components/SentimentPill.vue";
import StatMetric from "../components/StatMetric.vue";

const filters = reactive({
  page: 1,
  page_size: 10,
  brand: "",
  keyword: "",
});

const filterOptions = ref({ brands: [], rams: [] });
const phoneList = ref([]);
const total = ref(0);
const loading = ref(false);
const errorMessage = ref("");

const selectedPhone = ref(null);
const comments = ref([]);
const detailLoading = ref(false);

async function loadFilters() {
  filterOptions.value = await fetchPhoneFilters();
}

async function loadPhones() {
  loading.value = true;
  errorMessage.value = "";

  try {
    const response = await fetchPhones({
      page: filters.page,
      page_size: filters.page_size,
      brand: filters.brand || undefined,
      keyword: filters.keyword || undefined,
    });
    phoneList.value = response.items;
    total.value = response.total;
  } catch (error) {
    errorMessage.value = error.message;
  } finally {
    loading.value = false;
  }
}

async function inspectPhone(phoneId) {
  detailLoading.value = true;
  errorMessage.value = "";

  try {
    const [detail, phoneComments] = await Promise.all([
      fetchPhoneDetail(phoneId),
      fetchPhoneComments(phoneId, { limit: 20 }),
    ]);
    selectedPhone.value = detail;
    comments.value = phoneComments;
  } catch (error) {
    errorMessage.value = error.message;
  } finally {
    detailLoading.value = false;
  }
}

function nextPage() {
  if (filters.page * filters.page_size >= total.value) {
    return;
  }
  filters.page += 1;
  loadPhones();
}

function previousPage() {
  if (filters.page === 1) {
    return;
  }
  filters.page -= 1;
  loadPhones();
}

function applyFilters() {
  filters.page = 1;
  loadPhones();
}

onMounted(async () => {
  await loadFilters();
  await loadPhones();
});
</script>

<template>
  <AppShell>
    <section class="hero-panel panel split-hero">
      <div>
        <p class="eyebrow">Imported Review Browser</p>
        <h1>Browse phone records and raw review snippets.</h1>
        <p class="lead">
          The current dataset is organized around brand-level mobile review imports, so the phone
          records represent grouped review entities rather than exact retail SKUs.
        </p>
      </div>
      <div class="metric-row">
        <StatMetric label="Total loaded records" :value="total" />
        <StatMetric label="Comments per detail view" value="20" hint="Preview cap in frontend" />
      </div>
    </section>

    <div class="two-column-grid explorer-grid">
      <section class="panel">
        <div class="section-heading">
          <div>
            <p class="eyebrow">Query Controls</p>
            <h2>Filter phone list</h2>
          </div>
        </div>

        <div class="filter-grid">
          <label>
            Brand
            <select v-model="filters.brand">
              <option value="">All brands</option>
              <option v-for="brand in filterOptions.brands" :key="brand" :value="brand">
                {{ brand }}
              </option>
            </select>
          </label>

          <label>
            Keyword
            <input v-model.trim="filters.keyword" type="text" placeholder="Search model text" />
          </label>

          <button class="primary-button" type="button" @click="applyFilters">Apply Filters</button>
        </div>

        <p v-if="errorMessage" class="form-error">{{ errorMessage }}</p>

        <div class="phone-list">
          <article v-for="phone in phoneList" :key="phone.id" class="phone-card">
            <div class="phone-card-top">
              <div>
                <p class="eyebrow">{{ phone.brand }}</p>
                <h3>{{ phone.model }}</h3>
              </div>
              <button class="ghost-button" type="button" @click="inspectPhone(phone.id)">Inspect</button>
            </div>
            <div class="phone-meta-grid">
              <span>Reviews {{ phone.review_count }}</span>
              <span>Score {{ phone.total_score ?? "N/A" }}</span>
              <span>RAM {{ phone.ram || "N/A" }}</span>
              <span>CPU {{ phone.cpu || "N/A" }}</span>
            </div>
          </article>
        </div>

        <div class="pagination-row">
          <button class="ghost-button" type="button" @click="previousPage">Previous</button>
          <span>Page {{ filters.page }}</span>
          <button class="ghost-button" type="button" @click="nextPage">Next</button>
        </div>

        <div v-if="loading" class="empty-state">Loading phone records...</div>
      </section>

      <section class="panel">
        <div class="section-heading">
          <div>
            <p class="eyebrow">Record Detail</p>
            <h2>Phone overview and comments</h2>
          </div>
        </div>

        <div v-if="selectedPhone" class="result-stack">
          <div class="metric-row">
            <StatMetric label="Brand" :value="selectedPhone.brand" />
            <StatMetric label="Review count" :value="selectedPhone.review_count" />
            <StatMetric label="Average score" :value="selectedPhone.total_score ?? 'N/A'" />
          </div>

          <article class="content-block">
            <h3>{{ selectedPhone.model }}</h3>
            <p>
              Price {{ selectedPhone.price ?? "N/A" }} | Battery {{ selectedPhone.battery || "N/A" }} |
              Screen {{ selectedPhone.screen_size || "N/A" }}
            </p>
          </article>

          <div class="comment-stack">
            <article v-for="comment in comments" :key="comment.id" class="comment-card">
              <div class="sample-header">
                <div>
                  <p class="sample-user">{{ comment.username }}</p>
                  <p class="sample-meta">Comment #{{ comment.id }}</p>
                </div>
                <SentimentPill :sentiment="comment.score ? `${comment.score} stars` : 'No score'" />
              </div>
              <p class="sample-content">{{ comment.content }}</p>
            </article>
          </div>
        </div>

        <div v-else-if="detailLoading" class="empty-state">Loading selected phone...</div>
        <div v-else class="empty-state">
          Choose a phone record from the list to inspect detail fields and recent comments.
        </div>
      </section>
    </div>
  </AppShell>
</template>
