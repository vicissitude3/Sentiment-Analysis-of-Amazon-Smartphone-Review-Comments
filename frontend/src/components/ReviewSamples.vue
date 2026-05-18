<script setup>
import { computed, ref, watch } from "vue";

import SentimentPill from "./SentimentPill.vue";

const props = defineProps({
  samples: {
    type: Array,
    default: () => [],
  },
});

const page = ref(1);
const pageSize = 5;

const totalPages = computed(() => Math.max(1, Math.ceil(props.samples.length / pageSize)));
const pagedSamples = computed(() => {
  const start = (page.value - 1) * pageSize;
  return props.samples.slice(start, start + pageSize);
});

watch(
  () => props.samples,
  () => {
    page.value = 1;
  },
);

function previousPage() {
  if (page.value > 1) {
    page.value -= 1;
  }
}

function nextPage() {
  if (page.value < totalPages.value) {
    page.value += 1;
  }
}
</script>

<template>
  <section class="sample-list">
    <article v-for="sample in pagedSamples" :key="sample.comment_id" class="sample-card">
      <div class="sample-header">
        <div>
          <p class="sample-user">{{ sample.username }}</p>
          <p class="sample-meta">Comment #{{ sample.comment_id }}</p>
        </div>
        <SentimentPill :sentiment="sample.overall_sentiment" />
      </div>
      <p class="sample-content">{{ sample.content }}</p>
      <p class="sample-meta">
        Score:
        <strong>{{ sample.score ?? "N/A" }}</strong>
      </p>
    </article>

    <div v-if="samples.length > pageSize" class="samples-pagination">
      <button class="ghost-button" type="button" @click="previousPage" :disabled="page === 1">
        Previous
      </button>
      <span class="sample-meta">Page {{ page }} / {{ totalPages }}</span>
      <button class="ghost-button" type="button" @click="nextPage" :disabled="page === totalPages">
        Next
      </button>
    </div>
  </section>
</template>
