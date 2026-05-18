<script setup>
import { computed, onMounted, ref } from "vue";

import { fetchBrandSummary, fetchBrands, fetchPhoneSummary } from "../api/analytics";
import { fetchPhones } from "../api/phones";
import AppShell from "../components/AppShell.vue";
import ReviewSamples from "../components/ReviewSamples.vue";
import StatMetric from "../components/StatMetric.vue";

const brands = ref([]);
const phones = ref([]);
const mode = ref("brand");
const selectedBrand = ref("");
const selectedPhoneId = ref("");
const loading = ref(false);
const errorMessage = ref("");
const summary = ref(null);

const targetLabel = computed(() => {
  if (!summary.value) {
    return "No summary loaded";
  }
  return `${summary.value.target_type}: ${summary.value.target_value}`;
});

async function bootstrapOptions() {
  const [brandOptions, phoneResponse] = await Promise.all([
    fetchBrands(),
    fetchPhones({ page: 1, page_size: 100 }),
  ]);
  brands.value = brandOptions;
  phones.value = phoneResponse.items;
  if (brandOptions.length > 0) {
    selectedBrand.value = brandOptions[0].brand;
  }
  if (phoneResponse.items.length > 0) {
    selectedPhoneId.value = String(phoneResponse.items[0].id);
  }
}

async function loadSummary() {
  loading.value = true;
  errorMessage.value = "";

  try {
    summary.value =
      mode.value === "brand"
        ? await fetchBrandSummary(selectedBrand.value, { max_comments: 30 })
        : await fetchPhoneSummary(Number(selectedPhoneId.value), { max_comments: 30 });
  } catch (error) {
    errorMessage.value = error.message;
  } finally {
    loading.value = false;
  }
}

onMounted(async () => {
  await bootstrapOptions();
  await loadSummary();
});
</script>

<template>
  <AppShell>
    <section class="hero-panel panel split-hero">
      <div>
        <p class="eyebrow">Aggregate Insight View</p>
        <h1>Compare sentiment distribution at brand or phone level.</h1>
        <p class="lead">
          This page maps directly to the analytics summary APIs and presents overall distribution,
          aspect hits, and review samples in a structured report view.
        </p>
      </div>
      <div class="metric-row">
        <StatMetric label="Active target" :value="targetLabel" />
        <StatMetric label="Sample cap" value="30" hint="Configured in frontend query" />
      </div>
    </section>

    <div class="two-column-grid">
      <section class="panel">
        <div class="section-heading">
          <div>
            <p class="eyebrow">Summary Selector</p>
            <h2>Load analytics summary</h2>
          </div>
        </div>

        <div class="filter-grid">
          <label>
            View mode
            <select v-model="mode">
              <option value="brand">Brand summary</option>
              <option value="phone">Phone summary</option>
            </select>
          </label>

          <label v-if="mode === 'brand'">
            Brand
            <select v-model="selectedBrand">
              <option v-for="item in brands" :key="item.brand" :value="item.brand">
                {{ item.brand }} ({{ item.review_count }})
              </option>
            </select>
          </label>

          <label v-else>
            Phone
            <select v-model="selectedPhoneId">
              <option v-for="item in phones" :key="item.id" :value="String(item.id)">
                {{ item.brand }} / {{ item.model }}
              </option>
            </select>
          </label>

          <button class="primary-button" type="button" @click="loadSummary">Refresh Summary</button>
        </div>

        <p v-if="errorMessage" class="form-error">{{ errorMessage }}</p>

        <div v-if="summary" class="result-stack">
          <div class="metric-row">
            <StatMetric label="Target" :value="summary.target_value" />
            <StatMetric label="Total comments" :value="summary.total_comments" />
            <StatMetric label="Samples loaded" :value="summary.samples.length" />
          </div>

          <article class="content-block">
            <h3>Overall sentiment distribution</h3>
            <div class="distribution-list">
              <div v-for="item in summary.overall_distribution" :key="item.label" class="distribution-row">
                <span>{{ item.label }}</span>
                <strong>{{ item.count }}</strong>
              </div>
            </div>
          </article>

          <article class="content-block">
            <h3>Aspect distribution</h3>
            <div class="aspect-summary-list">
              <div v-for="item in summary.aspect_distribution" :key="item.aspect" class="aspect-summary-row">
                <div>
                  <strong>{{ item.aspect }}</strong>
                </div>
                <span>Positive {{ item.positive }}</span>
                <span>Negative {{ item.negative }}</span>
                <span>Not mentioned {{ item.not_mentioned }}</span>
              </div>
            </div>
          </article>
        </div>

        <div v-else-if="loading" class="empty-state">Loading summary...</div>
        <div v-else class="empty-state">Select a brand or phone record to load an analytics report.</div>
      </section>

      <section class="panel">
        <div class="section-heading">
          <div>
            <p class="eyebrow">Supporting Samples</p>
            <h2>Representative review excerpts</h2>
          </div>
        </div>

        <ReviewSamples :samples="summary?.samples || []" />
      </section>
    </div>
  </AppShell>
</template>
