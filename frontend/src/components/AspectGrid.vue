<script setup>
import SentimentPill from "./SentimentPill.vue";

defineProps({
  aspects: {
    type: Array,
    default: () => [],
  },
});
</script>

<template>
  <div class="aspect-grid">
    <article v-for="aspect in aspects" :key="aspect.aspect" class="aspect-card">
      <div class="aspect-card-top">
        <h4>{{ aspect.aspect }}</h4>
        <SentimentPill :sentiment="aspect.sentiment" />
      </div>
      <p class="aspect-confidence">Confidence {{ Number(aspect.confidence || 0).toFixed(2) }}</p>
      <p class="aspect-evidence">
        {{ aspect.evidence || "No explicit evidence phrase was returned for this aspect." }}
      </p>
    </article>
  </div>
</template>
